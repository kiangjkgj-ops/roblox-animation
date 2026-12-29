"""python pick.py : best take of each line, long gaps between words shortened, slightly quicker -> vo/ID.wav, words.json, vo.json"""
import json, os, subprocess, numpy as np, soundfile as sf
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H); C = json.load(open("cand/words.json")); L = json.load(open("lines.json")); W, V = {}, {}; S = 48000
KEEP = dict(n2a=1.18, s2=1.16, n5d=1.15, e1=1.15, e4=1.0, n5b=1.0, n6b=1.0, i3=1.0, v3=1.0, n8b=1.0, n2c=1.0, e6=1.0, n5c=1.08, n6c=1.1, n6d=1.05, v1=1.1, v2=1.1); TAKE = {}
for l in L:
    i = l["id"]; n = TAKE.get(i) or min((1, 2), key=lambda k: sf.info(f"cand/{i}_{k}.wav").duration); x = sf.read(f"cand/{i}_{n}.wav")[0]; ws = C[f"{i}_{n}"]; q = KEEP.get(i, 1.15 if l.get("nar") else 1.08); mx = .20 if i not in ("v1", "v2", "n5b") else .32
    h = 240; e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, "same")); quiet = e < .02 * np.percentile(e, 97); cuts = []; k = 0
    while k < len(x):
        if quiet[k]:
            j = k
            while j < len(x) and quiet[j]: j += 1
            if k > 0 and j < len(x) and (j - k) / S > mx: m = int(mx * S / 2); cuts.append((k + m, j - m))
            k = j
        k += 1
    out, p, f = [], 0, 96
    for a, b in cuts: seg = x[p:a].copy(); seg[-f:] *= np.linspace(1, 0, f); out.append(seg); x[b:b + f] *= np.linspace(0, 1, f); p = b
    out.append(x[p:]); y = np.concatenate(out); sh = lambda t: t - sum(max(0, min(t, b / S) - a / S) for a, b in cuts)
    sf.write("/tmp/claude-0/s/131961190011/scratchpad/_p.wav", y, S); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/claude-0/s/131961190011/scratchpad/_p.wav", "-af", f"rubberband=tempo={q}:formant=preserved:transients=smooth" if os.environ.get("RB") else f"atempo={q}", "-ar", str(S), f"vo/{i}.wav"], check=True)
    V[i] = round(sf.info(f"vo/{i}.wav").duration, 3); W[i] = [[w, round(sh(t) / q, 3)] for w, t in ws]
json.dump(W, open("words.json", "w"), ensure_ascii=False); json.dump(V, open("vo.json", "w")); O = json.load(open("vo_temp.json")); print("old %.1f new %.1f" % (sum(O.values()), sum(V.values()))); print({i: (O[i], V[i]) for i in V})
