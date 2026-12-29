"""python cut.py : audio/takes/GROUP_n.mp3 (several lines in one recording) -> audio/cand/ID_n.wav + words, checked against the script"""
import json, glob, re, os, sys, difflib, subprocess, numpy as np, soundfile as sf, sherpa_onnx
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H); os.makedirs("cand", exist_ok=True); d = glob.glob("/opt/kokoro/asr/sherpa*")[0]
rec = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=d + "/encoder.int8.onnx", decoder=d + "/decoder.int8.onnx", joiner=d + "/joiner.int8.onnx", tokens=d + "/tokens.txt", model_type="nemo_transducer", num_threads=2)
norm = lambda s: re.sub(r"[^a-z']", "", s.lower().replace("é", "e")); T = {l["id"]: l["text"] for l in json.load(open("lines.json"))}
GR = json.load(open("groups.json")); OUT = json.load(open("cand/words.json")) if os.path.exists("cand/words.json") else {}
load = lambda p, r: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ar", str(r), "-ac", "1", "-"], capture_output=True, check=True).stdout, np.float32)
def hear(x16):
    b = np.concatenate([np.zeros(4800), x16, np.zeros(8000)]).astype("float32"); s = rec.create_stream(); s.accept_waveform(16000, b); rec.decode_stream(s); ws = []
    for t, ts in zip(s.result.tokens, s.result.timestamps):
        if t.startswith(" ") or not ws: ws.append([t.strip(), ts - .3])
        else: ws[-1][0] += t
    return ws
for g in (sys.argv[1:] or GR):
    for p in sorted(glob.glob(f"takes/{g}_[0-9]*.mp3")):
        n = p[:-4].split("_")[-1]; x = load(p, 48000); ids = GR[g]; hop = 480; e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, "same")[::hop]); on = e > max(.004, .035 * np.percentile(e, 95))
        seg = []; k = 0                                                         # stretches of sound between silences
        for i in np.flatnonzero(on):
            if seg and i - seg[-1][1] <= 12: seg[-1][1] = i
            else: seg.append([i, i])
        ws = hear(load(p, 16000)); ref = [(q, w) for q in ids for w in re.sub(r"\.\.\.", " ", T[q]).split()]
        sm = difflib.SequenceMatcher(None, [norm(w) for _, w in ref], [norm(w[0]) for w in ws], autojunk=False); at = {}
        for i, j, m in sm.get_matching_blocks():
            for q in range(m): at[i + q] = ws[j + q][1]
        for q in ids:
            ix = [i for i, r_ in enumerate(ref) if r_[0] == q]; got = [at[i] for i in ix if i in at]
            if not got: print("??", q, n, "not found", [w[0] for w in ws]); continue
            nxt = [at[i] for i in range(ix[-1] + 1, len(ref)) if i in at][:1] or [len(x) / 48000]; mids = [(a * .01, b * .01) for a, b in seg if b - a > 4]
            S = [s for s in mids if s[1] > got[0] - .02 and (s[0] < got[-1] + .25 or ix[-1] not in at) and s[0] < nxt[0] - .1]
            a, b = S[0][0], S[-1][1]; a = max(0, a - .03); b = min(b + .10, len(x) / 48000); y = x[int(a * 48000):int(b * 48000)].copy(); f = 480; y[:f] *= np.linspace(0, 1, f); y[-2 * f:] *= np.linspace(1, 0, 2 * f)
            st = [at.get(i) for i in ix]; st = [None if v is None else max(0, v - a) for v in st]; st[0] = min(st[0] or 0, .05); kn = [i for i, v in enumerate(st) if v is not None] + [len(st)]
            for u, v in zip(kn, kn[1:]):
                c = [len(norm(ref[ix[i]][1])) + 1.5 for i in range(u, v)]; end = (b - a) * .97 if v == len(st) else st[v]; acc = 0
                for i in range(u, v): st[i] = st[u] + (end - st[u]) * acc / sum(c); acc += c[i - u]
            sf.write(f"cand/{q}_{n}.wav", y, 48000); OUT[f"{q}_{n}"] = [[ref[i][1], round(float(v), 3)] for i, v in zip(ix, st)]
            miss = [ref[i][1] for i in ix if i not in at]; print("%s %-4s take %s %.2fs %s" % ("ok" if not miss else "??", q, n, b - a, miss or ""))
json.dump(OUT, open("cand/words.json", "w"), ensure_ascii=False)
