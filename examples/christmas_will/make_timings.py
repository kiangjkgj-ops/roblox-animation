"""take.json + take.mp3 -> timings.json and audio/vo.wav: Will's reading with the long pauses shortened and a small speed-up
(same pitch), one breath after "the wall came down." and a tail for the last crane shot."""
import json, subprocess, wave, sys
import numpy as np
from timings import words, times
GAP_AT, GAP, TAIL = 271, 0.7, 2.6
SR = 48000; TEMPO = float(sys.argv[1]) if len(sys.argv) > 1 else 1.08; KEEP, KEEP_PARA = .22, .34
paras = open('script.txt', encoding='utf8').read().strip().split('\n\n'); ends = set(np.cumsum([len(p.split()) for p in paras]).tolist())
x = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','audio/take.mp3','-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True,check=True).stdout, np.float32)
H = SR // 100; e = np.array([np.sqrt(np.mean(x[i:i+H]**2)) for i in range(0, len(x) - H, H)]); quiet = e < 10 ** (-38 / 20)
cuts = []; i = 0                                              # (start, end) of audio taken out, always inside true silence
while i < len(quiet):
    if not quiet[i]: i += 1; continue
    j = i
    while j < len(quiet) and quiet[j]: j += 1
    a, b = i / 100, j / 100
    k = min(range(1, len(times)), key=lambda q: abs((times[q-1][1] + times[q][0]) / 2 - (a + b) / 2))
    keep = KEEP_PARA if k in ends else KEEP
    if i == 0: keep = .06
    if b - a > keep + .03: cuts.append(((a + b) / 2 - (b - a - keep) / 2, (a + b) / 2 + (b - a - keep) / 2))
    i = j
out, p = [], 0
F = int(.004 * SR)
for a, b in cuts:
    s = x[p:int(a * SR)].copy(); s[-F:] *= np.linspace(1, 0, F); s[:F] *= np.linspace(0, 1, F); out.append(s); p = int(b * SR)
out.append(x[p:]); y = np.concatenate(out)
def m(t): return (t - sum(min(b, t) - a for a, b in cuts if t > a)) / TEMPO
y = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af','atempo=%.4f' % TEMPO,'-f','s16le','-'],input=y.tobytes(),capture_output=True,check=True).stdout, np.int16)
tm = [[m(a), m(b)] for a, b in times]
cut = (tm[GAP_AT-1][1] + tm[GAP_AT][0]) / 2; i = int(cut * SR); w = int(.05 * SR)
i = i - w + int(np.argmin(np.convolve(np.abs(y[i-w:i+w]).astype(float), np.ones(200), 'same')))
y = np.concatenate([y[:i], np.zeros(int(GAP*SR), np.int16), y[i:], np.zeros(int(TAIL*SR), np.int16)])
tm = [[round(a + (GAP if k >= GAP_AT else 0), 3), round(b + (GAP if k >= GAP_AT else 0), 3)] for k, (a, b) in enumerate(tm)]
f = wave.open('audio/vo.wav', 'w'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(y.tobytes()); f.close()
dur = round(len(y) / SR, 3); json.dump(dict(words=words, times=tm, duration=dur), open('timings.json', 'w'))
print('film length', dur, 's; pauses cut', len(cuts), 'words/min %.0f' % (len(words) / (dur - GAP - TAIL) * 60)); assert 90 <= dur <= 120
