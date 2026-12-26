"""Better voices (ElevenLabs) fitted to the film's existing timing, so no picture has to be drawn again.
python voices_hq.py get [ids]   -> audio/hq/<id>.mp3 + .json (uses allowance: only missing or named lines)"""
import base64, json, os, sys, urllib.request, urllib.error
from lines import LINES
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H); os.makedirs("audio/hq", exist_ok=True)
VOICE = dict(narr="onwK4e9ZLuTAKqWW03F9", chet="N2lVS1w4EtoT3dr4eOWO", noah="TX3LPaxmHKxFdv7VOQHJ", kai="bIHbv24MWmeRgasZH58o", santa="nPczCjzI2devNBz1zQrb")
SET = dict(narr=(.5, .3), chet=(.38, .5), noah=(.42, .4), kai=(.5, .2), santa=(.5, .35))        # stability, style
def get(i, sp, text, o):
    st, sty = SET[sp]
    body = dict(text="Nooooooooooo!" if o.get("shout") else text, model_id=os.environ.get("MODEL", "eleven_v4"),
                voice_settings=dict(stability=st, similarity_boost=.8, style=sty, speed=dict(h1=1.12, h4=1.15, c1=1.1).get(i, float(o.get("speed", 1.0)))))
    r = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/%s/with-timestamps?output_format=mp3_44100_128" % VOICE[sp],
                               data=json.dumps(body).encode(), headers={"xi-api-key": "proxy-injected", "Content-Type": "application/json"})
    try: d = json.load(urllib.request.urlopen(r, timeout=120))
    except urllib.error.HTTPError as e: sys.exit("%s HTTP %d %s" % (i, e.code, e.read()[:400].decode()))
    open("audio/hq/%s.mp3" % i, "wb").write(base64.b64decode(d["audio_base64"])); json.dump(d.get("alignment"), open("audio/hq/%s.json" % i, "w")); print("got", i, flush=True)
if __name__ == "__main__" and sys.argv[1:2] == ["get"]:
    want = sys.argv[2:]
    for i, sp, _g, text, o in LINES:
        if (want and i in want) or (not want and not os.path.exists("audio/hq/%s.mp3" % i)): get(i, sp, text, o)
    sys.exit()
import re, subprocess
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; bp = lambda x, a, b: sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), x)
PAUSE = dict(c4=.16, c1=.34, s3=.36, c7=.34, h1=.22, n7=.36); MAXR = 1.22; ROOM = dict(h4=.85)      # h4 may run on over the picture of the sleigh
def load(i):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", "audio/hq/%s.mp3" % i, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"], capture_output=True, check=True); return np.frombuffer(r.stdout, np.float32).astype(float)
def tighten(x, cap):
    """cut the silence at both ends and shorten long pauses inside; returns sound + a time map (old s -> new s)"""
    h = 240; e = np.array([np.sqrt(np.mean(x[k:k + h] ** 2)) for k in range(0, len(x) - h, h)]); on = e > e.max() * .02
    idx = np.where(on)[0]; a, b = max(0, idx[0] - 6), min(len(on), idx[-1] + 14); keep = np.zeros(len(on), bool); keep[a:b] = True; k = idx[0]; c = int(cap * SR / h)
    while k < idx[-1]:
        if not on[k]:
            j = k
            while not on[j]: j += 1
            if j - k > c: keep[k + c // 2:j - (c - c // 2)] = False
            k = j
        else: k += 1
    segs = []; k = 0
    while k < len(keep):
        if keep[k]:
            j = k
            while j < len(keep) and keep[j]: j += 1
            s = x[k * h:j * h].copy(); f = 144; s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f); segs.append(s); k = j
        else: k += 1
    cum = np.concatenate([[0], np.cumsum(keep)]) * h / SR
    return np.concatenate(segs), lambda t: float(np.interp(t, np.arange(len(cum)) * h / SR, cum))
def stretch(x, r, semi=0):
    if abs(r - 1) < .01 and not semi: return x
    sf.write("/tmp/_a.wav", x, SR); subprocess.run(["rubberband", "-q", "-3", "-F", "-p", str(semi), "-t", str(1 / r), "/tmp/_a.wav", "/tmp/_b.wav"], check=True, capture_output=True); return sf.read("/tmp/_b.wav")[0]
def words(i, text):
    d = json.load(open("audio/hq/%s.json" % i)); s = "".join(d["characters"]); out = []
    for m in re.finditer(r"\S+", s): out.append((m.group(), d["character_start_times_seconds"][m.start()], d["character_end_times_seconds"][m.end() - 1]))
    return out
def main():
    T = json.load(open("timings.json")); old = T["lines"]; ids = [l[0] for l in LINES]; vo = np.zeros(int(T["duration"] * SR) + 1); lines, W = {}, []
    for k, (i, sp, _g, text, o) in enumerate(LINES):
        x = load(i); x, mp = tighten(x, PAUSE.get(i, .20)); t0, t1 = old[i][0], old[i][1]; nxt = old[ids[k + 1]][0] if k + 1 < len(ids) else 1e9
        room = min(max(0, nxt - t1 - .14), ROOM.get(i, .30)); r = 1.0; d = len(x) / SR
        if o.get("shout"): r = d / (t1 - t0 - .25)
        else: r = float(np.clip(d / (t1 - t0 + room), .92, 9))
        x = stretch(x, r, -2.0 if sp == 'santa' else 0); ws = [(w, mp(a) / r, mp(b) / r) for w, a, b in words(i, text)]
        if o.get("shout"):
            ir = np.random.RandomState(1).randn(int(.8 * SR)) * np.exp(-np.arange(int(.8 * SR)) / SR * 6); ir /= np.sqrt((ir ** 2).sum()); x = (np.pad(x, (0, len(ir) - 1)) + .22 * fftconvolve(x, ir))[: int(2.5 * SR)]; x[-9000:] *= np.linspace(1, 0, 9000); ws = [("Nooo!", 0, 2.3)]
        a = np.abs(x); x = x / np.sqrt(np.mean(x[a > a.max() * .05] ** 2)) * (.15 if o.get("shout") else .115); x = np.tanh(x * 1.1) / 1.1
        n = int(t0 * SR); m = min(len(x), len(vo) - n); vo[n:n + m] += x[:m]; e = t0 + len(x) / SR
        lines[i] = [round(t0, 3), round(e, 3), sp]; W += [[w, round(t0 + p, 3), round(t0 + q, 3), sp, i] for w, p, q in ws]
        print("%-4s speed x%.2f  over %+.2f  gap to next %.2f%s" % (i, r, e - t1, nxt - e, "   <-- FAST" if r > MAXR else ""))
    sf.write("audio/vo.wav", vo, SR); json.dump(dict(lines=lines, words=W, duration=T["duration"]), open("timings_voice.json", "w"))
main()
