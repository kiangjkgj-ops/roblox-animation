"""Multi-voice dialogue: every line spoken by its own character voice (free, offline Kokoro), with exact word timings.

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


def main():
    clip = os.path.abspath(sys.argv[1])
    target = float(sys.argv[sys.argv.index("--target") + 1]) if "--target" in sys.argv else None
    cfg = json.load(open(os.path.join(clip, "lines.json"), encoding="utf8"))
    from kokoro_onnx import Kokoro
    cache = os.path.join(os.path.expanduser("~"), ".cache", "kokoro")
    tts = Kokoro(os.path.join(cache, "kokoro-v1.0.onnx"), os.path.join(cache, "voices-v1.0.bin"))
    align = aligner()
    fx = cfg.get("fx", {})

    takes = []
    for ln in cfg["lines"]:
        voice, speed = cfg["voices"][ln["who"]]
        lang = "en-gb" if voice[:1] == "b" else "en-us"
        samples, sr = tts.create(ln.get("say", ln["text"]), voice=voice, speed=float(speed), lang=lang)
        assert sr == SR
        a = tidy(np.asarray(samples, dtype=np.float32), SR, max_pause=0.3)
        a = effect(a, fx.get(ln["who"]))
        a = a / (np.abs(a).max() or 1) * 0.9          # every character equally loud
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
