"""Multi-voice dialogue: every line spoken by its own character voice (Kokoro, Edge, an open model or ElevenLabs;
see "voice providers" below), with exact word timings.

    python audio_tools/dialogue.py <clip_dir> [--target 120]

Reads <clip_dir>/lines.json:
    {"voices": {"narrator": ["am_michael", 1.0], "noah": ["am_puck", 1.08], ...},   voice, speed
     "lead": 0.15,
     "lines": [{"scene": 1, "who": "noah", "text": "ONE CENT?!", "say": "One cent?!", "after": 1.2}, ...]}
`text` is what the captions show (and what plan.json beats use); `say` (optional) is what the voice reads.
`after` is the silence after the line, for action. Voices named "mayor"/"unknown" can be given an effect with
"fx": {"mayor": "radio", "unknown": "phone"} in lines.json.

Writes:
  script.txt              every line's text, in order (one line per line)
  audio/vo.wav            48 kHz mono, all voices
  timings.json            {"words", "times", "duration"} like vo_prep.py
  audio/lines_timing.json per line: who, scene, start, end, first/last word index
With --target, all the `after` gaps are scaled (0.5x-2x) so the whole thing lands near that many seconds.
"""
import json
import os
import sys
import wave

import numpy as np
from scipy.signal import butter, resample_poly, sosfilt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from narrate import SR, aligner, fill, norm, tidy  # noqa: E402


def effect(a, kind):
    if kind == "phone":
        sos = butter(4, [400, 3200], btype="band", fs=SR, output="sos")
        b = sosfilt(sos, a)
        return np.tanh(b * 3.0) / np.tanh(3.0)
    if kind == "radio":
        sos = butter(4, [250, 5000], btype="band", fs=SR, output="sos")
        b = sosfilt(sos, a)
        d = int(0.045 * SR)                     # small room slap, like a recording on speakers
        b[d:] += 0.22 * b[:-d]
        return b
    return a


# ------------------------------------------------------------------ voice providers
# A character's voice in lines.json is [voice, speed] or [voice, speed, {options}]. The voice names its provider:
#   "am_michael"                         Kokoro (free, offline; the default)
#   "edge:en-US-BrianNeural"            Microsoft Edge neural voices (free, online). options: {"pitch": "+10Hz"}
#   "chatterbox:<ref.wav>"              open expressive model (free, offline after download; slow on CPU). The
#                                        reference clip sets the voice; options: {"exaggeration": 0.6}
#   "elevenlabs:<voice id>"             ElevenLabs (needs ELEVENLABS_API_KEY in keys.env; free tier ~10k chars/month)
# A line may add "rate" (e.g. 1.1), "pitch" ("+8Hz", Edge only) and "exaggeration" (chatterbox) for its delivery.
_KOKORO = None


def _decode(path):
    """Any audio file -> float32 mono at SR."""
    import subprocess
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def say_kokoro(text, voice, speed, opt, tmp):
    global _KOKORO
    if _KOKORO is None:
        from kokoro_onnx import Kokoro
        cache = os.path.join(os.path.expanduser("~"), ".cache", "kokoro")
        _KOKORO = Kokoro(os.path.join(cache, "kokoro-v1.0.onnx"), os.path.join(cache, "voices-v1.0.bin"))
    lang = "en-gb" if voice[:1] == "b" else "en-us"
    samples, sr = _KOKORO.create(text, voice=voice, speed=float(speed), lang=lang)
    assert sr == SR
    return np.asarray(samples, dtype=np.float32)


def say_edge(text, voice, speed, opt, tmp):
    import asyncio
    import certifi
    ca = "/root/.ccr/ca-bundle.crt"                 # behind an inspecting proxy (cloud sessions) use its CA
    if os.path.exists(ca):
        certifi.where = lambda: ca
    import edge_tts
    rate = "%+d%%" % round((float(speed) - 1.0) * 100)
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy") or None
    path = os.path.join(tmp, "edge_line.mp3")
    for attempt in range(3):
        try:
            asyncio.run(edge_tts.Communicate(text, voice, rate=rate, pitch=opt.get("pitch", "+0Hz"),
                                             proxy=proxy).save(path))
            break
        except Exception:  # noqa: BLE001
            if attempt == 2:
                raise
    return _decode(path)


def say_chatterbox(text, voice, speed, opt, tmp):
    """Runs in its own Python (torch is large): CHATTERBOX_PY, default ~/venv_cb/bin/python."""
    import subprocess
    py = os.environ.get("CHATTERBOX_PY", os.path.join(os.path.expanduser("~"), "venv_cb", "bin", "python"))
    out = os.path.join(tmp, "cb_line.wav")
    code = ("import sys,torchaudio as ta\nfrom chatterbox.tts import ChatterboxTTS\n"
            "m=ChatterboxTTS.from_pretrained(device='cpu')\n"
            "w=m.generate(sys.argv[1],audio_prompt_path=sys.argv[2],exaggeration=float(sys.argv[3]),cfg_weight=0.4)\n"
            "ta.save(sys.argv[4],w,m.sr)\n")
    subprocess.run([py, "-c", code, text, voice, str(opt.get("exaggeration", 0.55)), out], check=True,
                   env=dict(os.environ, HF_HUB_OFFLINE=os.environ.get("HF_HUB_OFFLINE", "0")))
    a = _decode(out)
    if abs(float(speed) - 1.0) > 0.02:                 # chatterbox has no speed control: time-stretch
        import subprocess as sp
        p2 = os.path.join(tmp, "cb_line_s.wav")
        sp.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-af", "atempo=%.3f" % float(speed), p2], check=True)
        a = _decode(p2)
    return a


def say_elevenlabs(text, voice, speed, opt, tmp):
    """ElevenLabs text to speech. The key comes from ELEVENLABS_API_KEY or keys.env; in a cloud session the network
    proxy adds the saved key itself, so a placeholder is sent. options: model (default eleven_v4), stability, style.
    The key needs the "Text to Speech" permission."""
    import urllib.error
    import urllib.request
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    try:
        import settings
        key = settings.key("ELEVENLABS_API_KEY")
    except Exception:  # noqa: BLE001
        key = None
    body = dict(text=text, model_id=opt.get("model", "eleven_v4"),
                voice_settings=dict(stability=opt.get("stability", 0.4), similarity_boost=0.8,
                                    style=opt.get("style", 0.35), speed=max(0.7, min(1.2, float(speed)))))
    req = urllib.request.Request(
        "https://api.elevenlabs.io/v1/text-to-speech/%s?output_format=mp3_44100_128" % voice,
        data=json.dumps(body).encode(),
        headers={"xi-api-key": key or "proxy-injected", "Content-Type": "application/json", "Accept": "audio/mpeg"})
    path = os.path.join(tmp, "el_line.mp3")
    for attempt in range(3):
        try:
            open(path, "wb").write(urllib.request.urlopen(req, timeout=180).read())
            break
        except urllib.error.HTTPError as e:
            msg = e.read()[:300].decode("utf8", "replace")
            if e.code in (401, 403) or attempt == 2:
                raise RuntimeError("ElevenLabs said no (HTTP %d): %s" % (e.code, msg))
    return _decode(path)


SAY = {"kokoro": say_kokoro, "edge": say_edge, "chatterbox": say_chatterbox, "elevenlabs": say_elevenlabs}


def speak(text, spec, ln, tmp):
    voice, speed = spec[0], float(spec[1])
    opt = dict(spec[2]) if len(spec) > 2 else {}
    for k in ("pitch", "exaggeration", "style", "stability"):
        if k in ln:
            opt[k] = ln[k]
    speed *= float(ln.get("rate", 1.0))
    prov, _, name = voice.partition(":") if ":" in voice else ("kokoro", "", voice)
    return SAY[prov](text, name, speed, opt, tmp)


def level(a):
    """Same loudness for every character: scale the voiced part to one RMS, then keep peaks under 0.95."""
    v = a[np.abs(a) > 0.02]
    r = float(np.sqrt((v ** 2).mean())) if len(v) else 0.0
    if r > 0:
        a = a * (0.12 / r)
    pk = float(np.abs(a).max() or 1)
    return a * (0.95 / pk) if pk > 0.95 else a


def main():
    clip = os.path.abspath(sys.argv[1])
    target = float(sys.argv[sys.argv.index("--target") + 1]) if "--target" in sys.argv else None
    cfg = json.load(open(os.path.join(clip, "lines.json"), encoding="utf8"))
    align = aligner()
    fx = cfg.get("fx", {})
    tmp = os.path.join(clip, "audio", "_lines")
    os.makedirs(tmp, exist_ok=True)

    takes = []
    for ln in cfg["lines"]:
        a = speak(ln.get("say", ln["text"]), cfg["voices"][ln["who"]], ln, tmp)
        a = tidy(np.asarray(a, dtype=np.float32), SR, max_pause=0.45)
        a = effect(a, fx.get(ln["who"]))
        a = level(a)                                   # every character equally loud (RMS, not peak)
        fade = int(0.004 * SR)
        a[:fade] *= np.linspace(0, 1, fade); a[-fade:] *= np.linspace(1, 0, fade)
        takes.append(a)
        print("%-9s %5.2fs  %s" % (ln["who"], len(a) / SR, ln["text"]))

    speech = sum(len(a) for a in takes) / SR
    gaps = [ln.get("after", 0.3) for ln in cfg["lines"]]
    lead = cfg.get("lead", 0.15)
    k = 1.0
    if target:
        k = float(np.clip((target - speech - lead) / max(sum(gaps), 1e-6), 0.5, 2.0))
    out = [np.zeros(int(lead * SR), dtype=np.float32)]
    pos, words, times, info = lead, [], [], []
    for ln, a, g in zip(cfg["lines"], takes, gaps):
        toks = [w for w in ln["text"].split() if norm(w)]
        T = fill(align(a, toks), toks, len(a) / SR)
        i0 = len(words)
        words += toks
        times += [[round(pos + s, 3), round(pos + e, 3)] for s, e in T]
        info.append(dict(who=ln["who"], scene=ln.get("scene"), text=ln["text"], start=round(pos, 3),
                         end=round(pos + len(a) / SR, 3), first_word=i0, last_word=len(words) - 1))
        out += [a, np.zeros(int(g * k * SR), dtype=np.float32)]
        pos += len(a) / SR + g * k
    audio = np.concatenate(out)
    for i in range(1, len(times)):                     # every word gets at least one frame
        times[i][0] = max(times[i][0], round(times[i - 1][0] + 0.034, 3))
        times[i][1] = max(times[i][1], times[i][0] + 0.02)
    dur = len(audio) / SR
    os.makedirs(os.path.join(clip, "audio"), exist_ok=True)
    w = wave.open(os.path.join(clip, "audio", "vo.wav"), "w")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000)
    w.writeframes((np.clip(resample_poly(audio, 2, 1), -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    json.dump(dict(words=words, times=times, duration=round(dur, 3)), open(os.path.join(clip, "timings.json"), "w"))
    json.dump(info, open(os.path.join(clip, "audio", "lines_timing.json"), "w"), indent=1)
    open(os.path.join(clip, "script.txt"), "w", encoding="utf8").write("\n".join(ln["text"] for ln in cfg["lines"]) + "\n")
    print("dialogue: %d lines, %d words, speech %.1fs, gaps x%.2f, total %.1fs" % (len(takes), len(words), speech, k, dur))


if __name__ == "__main__":
    main()
