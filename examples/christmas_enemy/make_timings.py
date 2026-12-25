"""take.json + take.mp3 -> timings.json and audio/vo.wav: one breath after "the wall came down." and a tail for the last crane shot."""
import json, subprocess, wave
import numpy as np
from timings import words, times
GAP_AT, GAP, TAIL = 271, 0.9, 2.6
SR = 48000
x = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','audio/take.mp3','-ar',str(SR),'-ac','1','-f','s16le','-'],capture_output=True,check=True).stdout, np.int16)
cut = (times[GAP_AT-1][1] + times[GAP_AT][0]) / 2
i = int(cut * SR); w = int(.03 * SR)
i = i - w + int(np.argmin(np.convolve(np.abs(x[i-w:i+w]).astype(float), np.ones(200), 'same')))   # quietest spot
y = np.concatenate([x[:i], np.zeros(int(GAP*SR), np.int16), x[i:], np.zeros(int(TAIL*SR), np.int16)])
out = [[round(a + (GAP if k >= GAP_AT else 0), 3), round(b + (GAP if k >= GAP_AT else 0), 3)] for k, (a, b) in enumerate(times)]
f = wave.open('audio/vo.wav', 'w'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(y.tobytes()); f.close()
dur = round(len(y) / SR, 3)
json.dump(dict(words=words, times=out, duration=dur), open('timings.json', 'w'))
print('film length', dur, 's'); assert 90 <= dur <= 120
