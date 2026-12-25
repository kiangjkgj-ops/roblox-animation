"""Voices (Kokoro, offline) -> audio/vo.wav, timings.json: {"lines": {id: [t0, t1, speaker]}, "words": [[w, t0, t1, speaker, id]], "duration"}"""
import json, os, re, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt, fftconvolve
from lines import LINES, TAIL
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H)
MD = os.environ.get("KOKORO", "/home/user/models"); SR = 48000
from kokoro_onnx import Kokoro
K = Kokoro(MD + "/kokoro.onnx", MD + "/voices.bin")
mix = lambda *p: sum(K.get_voice_style(n) * w for n, w in p)
V = dict(narr=(mix(("bm_george", .75), ("bm_lewis", .25)), "en-gb", 1.02, -.6), chet=(mix(("am_onyx", .7), ("am_michael", .3)), "en-us", 1.0, -1.5),
         noah=(mix(("am_puck", .8), ("am_liam", .2)), "en-us", 1.0, 1.4), kai=(mix(("am_eric", 1.0),), "en-us", 1.0, .3), santa=(mix(("am_fenrir", .6), ("am_onyx", .4)), "en-us", .95, -3.6))
def shift(x, sr, st, stretch=1.0):
    sf.write("/tmp/_a.wav", x, sr); subprocess.run(["rubberband", "-q", "-3", "-F", "-p", str(st), "-t", str(stretch), "/tmp/_a.wav", "/tmp/_b.wav"], check=True, capture_output=True); return sf.read("/tmp/_b.wav")[0]
def trim(x):
    e = np.convolve(np.abs(x), np.ones(480) / 480, "same"); i = np.where(e > e.max() * .025)[0]; return x[max(0, i[0] - 700):i[-1] + 2200]
bp = lambda x, a, b: sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), x)
import pocketsphinx as PS
dec = PS.Decoder(samprate=16000, lm=None)
for w, p in dict(omicron="OW M AH K R AA N", gamma="G AE M AH", nu="N UW", pledging="P L EH JH IH NG", gpa="JH IY P IY EY", nooo="N OW", chet="CH EH T", **{"learner's": "L ER N ER Z"}, brotherhood="B R AH DH ER HH UH D").items():
    if dec.lookup_word(w) is None: dec.add_word(w, p, True)
def align(x, text):
    ws = text.split(); keys = [re.sub(r"[^a-z']", "", w.lower().replace("thirty-nine", "thirtynine")) for w in ws]
    if dec.lookup_word("thirtynine") is None: dec.add_word("thirtynine", "TH ER T IY N AY N", True)
    y = resample_poly(x, 1, 3); y = (y / np.abs(y).max() * 28000).astype(np.int16)
    try:
        dec.set_align_text(" ".join(keys)); dec.start_utt(); dec.process_raw(y.tobytes(), full_utt=True); dec.end_utt()
        s = [(q.word, q.start_frame / 100, (q.end_frame + 1) / 100) for q in dec.seg() if q.word[0] not in "<[("]
        if len(s) == len(ws): return [(w, a, b) for w, (_, a, b) in zip(ws, s)]
        print("align count", text, len(s))
    except Exception as e: print("align failed", text, e)
    L = np.cumsum([0] + [len(w) + 1.5 for w in ws]); L = L / L[-1] * len(x) / SR
    return [(w, L[i], L[i + 1]) for i, w in enumerate(ws)]
t, parts, lines, words = 0.0, [], {}, []
for i, sp, gap, text, o in LINES:
    st, lang, spd, semi = V[sp]
    x, sr = K.create("Nooooooo!" if o.get("shout") else text, voice=st, speed=spd * o.get("speed", 1.0), lang=lang)
    x = shift(np.asarray(x, float), sr, semi)
    x = resample_poly(x, SR // 1000, sr // 1000); x = trim(x)
    if o.get("shout"):                                           # a two-second wail that bends down at the end
        n = len(x); f = shift(x, SR, 5, 2.1 * SR / n); k = np.linspace(0, 1, len(f)); pos = np.cumsum(1.0 - .30 * np.clip((k - .35) / .65, 0, 1) ** 1.3 + .012 * np.sin(k * 60)); x = np.interp(pos, np.arange(len(f)), f)[: int(2.3 * SR)]
        x = np.tanh(x / np.abs(x).max() * 2.2); ir = np.random.RandomState(1).randn(int(.9 * SR)) * np.exp(-np.arange(int(.9 * SR)) / SR * 6); ir /= np.sqrt((ir ** 2).sum()); x = (np.pad(x, (0, len(ir) - 1)) + .30 * fftconvolve(x, ir))[: int(2.5 * SR)]; x[-9000:] *= np.linspace(1, 0, 9000)
    if sp == "chet" and i in ("c5", "c6"): x = np.tanh(bp(x / np.abs(x).max(), 420, 3300) * 2.6) * .8          # on the phone
    if sp == "santa": x = x + .5 * sosfilt(butter(2, 190, "low", fs=SR, output="sos"), x)
    a = np.abs(x); x = x / np.sqrt(np.mean(x[a > a.max() * .05] ** 2)) * (.16 if o.get("shout") else .115); x = np.tanh(x * 1.1) / 1.1
    t += gap; t0 = t; d = len(x) / SR
    lines[i] = [round(t0, 3), round(t0 + d, 3), sp]
    words += [[w, round(t0 + a, 3), round(t0 + b, 3), sp, i] for w, a, b in align(x, text)]
    parts.append((t0, x)); t = t0 + d
    print("%-4s %-6s %6.2f-%6.2f %s" % (i, sp, t0, t, text))
D = round((t + TAIL) * 24) / 24
vo = np.zeros(int(D * SR) + 1)
for t0, x in parts: k = int(t0 * SR); vo[k:k + len(x)] += x
sf.write("audio/vo.wav", vo, SR); json.dump(dict(lines=lines, words=words, duration=D), open("timings.json", "w")); print("duration", D)
