"""Original score of "Pledges Have to Win Christmas" (all tunes written for this film), played by FluidSynth with the free FluidR3 GM orchestra -> audio/music.wav."""
import json, os, subprocess, random
import mido, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
TM = json.load(open('timings.json')); END = TM['duration']; T = lambda i: 0
CH = dict(strings=(0, 48), trem=(1, 44), pizz=(2, 45), horn=(3, 60), tpt=(4, 56), celesta=(5, 8), harp=(6, 46), timp=(10, 47), cello=(11, 42), bells=(12, 14), slow=(7, 49), piano=(15, 0), vibes=(8, 11), bass=(14, 32), bone=(13, 57))
PAN = dict(vibes=80, bass=60, bone=80, strings=50, trem=44, pizz=78, horn=40, tpt=74, celesta=86, harp=34, timp=64, cello=82, bells=92, slow=60, piano=60)
EV = []; r = random.Random(4)
N = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
def p(s): return N[s[:-1]] + 12 * (int(s[-1]) + 1)
def n(inst, t, d, note, v):
    for q in ([note] if isinstance(note, str) else note):
        EV.append((max(0, t + r.uniform(-.006, .006)), d, CH[inst][0], p(q), int(max(1, min(127, v + r.uniform(-4, 4))))))
def drum(t, note, v): EV.append((max(0, t), .3, 9, note, int(v)))
def roll(t0, t1, note, v0, v1, step=.07):
    k = int((t1 - t0) / step)
    for i in range(k): n('timp', t0 + i * step, step * 1.3, note, v0 + (v1 - v0) * i / k)
def snroll(t0, t1, v0, v1):
    k = int((t1 - t0) / .055)
    for i in range(k): drum(t0 + i * .055, 38, v0 + (v1 - v0) * i / k)
def swell(inst, t0, t1, notes, v): n(inst, t0, t1 - t0, notes, v)
def up(s, o): return s[:-1] + str(int(s[-1]) + o)


A = lambda i, d=0.0: TM['lines'][i][0] + d
Z = lambda i, d=0.0: TM['lines'][i][1] + d
W = lambda i, w: next(q[1] for q in TM['words'] if q[4] == i and q[0].lower().strip(".,!?") == w)
CHORD = dict(G=("G3", "B3", "D4"), C=("G3", "C4", "E4"), D=("F#3", "A3", "D4"), Em=("G3", "B3", "E4"), Am=("A3", "C4", "E4"), Dm=("F3", "A3", "D4"), Gm=("G3", "A#3", "D4"), A=("E3", "A3", "C#4"), F=("F3", "A3", "C4"), Bb=("F3", "A#3", "D4"), E=("E3", "G#3", "B3"))
ROOTN = dict(G="G2", C="C2", D="D2", Em="E2", Am="A2", Dm="D2", Gm="G2", A="A2", F="F2", Bb="A#2", E="E2")
def tune(insts, t, notes, b):
    for q, d in notes:
        if q:
            for ins, o, v in insts: n(ins, t, d * b * .96, up(q, o), v)
        t += d * b
    return t
def pads(t, chords, bar, v, bass=True):
    for c in chords:
        n('slow', t, bar * 1.04, CHORD[c], v)
        if bass: n('cello', t, bar, ROOTN[c], v + 10)
        t += bar

# 1. Christmas Eve: a little snow-globe waltz; it goes sour as soon as the fraternity appears
bro, noah, bas = W('n1b', 'more'), A('n1c', -.1), A('c1', -.12)
b = bro / 15; pads(0, ["G", "C", "G", "Am", "D"], 3 * b, 58)
tune([('celesta', 1, 88), ('harp', 0, 66)], 0, [("D4", 1), ("G4", 1), ("B4", 1), ("C5", 2), ("A4", 1), ("B4", 1.5), ("G4", .5), ("D4", 1), ("E4", 1), ("C5", 1), ("B4", 1), ("A4", 3)], b)
for k in range(5):
    for j in (1, 2): n('pizz', (3 * k + j) * b, .2, CHORD[["G", "C", "G", "Am", "D"][k]][1:], 58)
b = (noah - bro) / 6; [n('bone', bro + i * b, b * .9, q, 74 - 4 * i) for i, q in enumerate(("G2", "F#2", "F2", "E2"))]; n('trem', bro, noah - bro, ["G3", "A#3", "C#4"], 44); n('pizz', bro + 4.2 * b, .3, ["D#3", "D#4"], 70); n('pizz', bro + 5 * b, .3, ["D3", "D4"], 74)
n('slow', noah, bas - noah, ["D3", "F3", "A3"], 46); [n('celesta', noah + .5 + i * .95, .8, q, 56) for i, q in enumerate(("A5", "F5", "D5", "C#5"))]
# 2. the basement: a held low note and a clock
stop = A('c4', -.25); n('cello', bas, stop - bas, ["D2", "D3"], 62); n('trem', A('c2'), A('h1', -.2) - A('c2'), ["D3", "G#3"], 42)
t = bas + .3; k = 0
while t < stop - .4: n('pizz', t, .15, ["D3", "F3", "D3", "G#3"][k % 4], 60 + 6 * (k % 2)); t += .62; k += 1
n('timp', A('c3', .02), .8, 'D2', 84); n('bone', W('c3', 'christmas'), 1.3, ["D2", "A2"], 66)
# 3. the plan: finger-snap heist, walking bass; the snowman ends it
WALK = {"Dm": "D2 F2 A2 G#2", "Gm": "G2 A#2 D3 C#3", "A": "A2 G2 E2 C#2", "Bb": "A#2 A2 G2 F2"}
RIFF = [[("D4", .5), ("F4", .5), (None, .5), ("G#4", .5), ("A4", 1), (None, 1)], [("A4", .5), ("G#4", .5), ("F4", .5), ("D4", .5), (None, 2)], [("G4", .5), ("A#4", .5), (None, .5), ("C#5", .5), ("D5", 1), (None, 1)], [("C#5", .5), (None, .5), ("A4", .5), (None, .5), ("E4", .5), ("C#4", .5), (None, 1)]]
def heist(t0, t1, bpm, v=80, brass=False, start=0, riff=True, hats=True):
    b = 60 / bpm; t = t0; k = start
    PR = ("Dm", "Dm", "Gm", "A", "Dm", "Bb", "Gm", "A")
    while t < t1 - .06:
        c = PR[(k // 4) % 8]; j = k % 4; sw = b * .64
        n('bass', t, b * .8, WALK[c].split()[j], v + 18); n('pizz', t, .2, WALK[c].split()[j], v - 8)
        if hats:
            drum(t, 42, v - 30)
            if t + sw < t1: drum(t + sw, 42, v - 40)
            if j % 2: drum(t, 39 if not brass else 38, v - 26)
            if brass and j % 2 == 0: drum(t, 36, v)
        if j == 0 and riff:
            u = t
            for q, d in RIFF[(k // 4) % 4]:
                if q and u < t1 - .05: n('vibes', u, d * b * .9, up(q, 1), v); n('pizz', u, .2, q, v - 4); brass and n('tpt', u, d * b * .7, q, v - 6)
                u += d * b
        if brass and j == 3 and t + sw < t1: n('bone', t + sw, .14, CHORD[c], v + 6); n('tpt', t + sw, .12, up(CHORD[c][2], 1), v)
        t += b; k += 1
    return k
s3, crash, h0 = A('n2', -.12), Z('h2', .22) + .78, Z('h2', 2.45)
k = heist(s3, A('k1', -.15), 126, 78); heist(A('k1', -.15), Z('h2', .1), 126, 62, riff=False, start=k); roll(Z('h2', .2), crash, 'D2', 40, 112); n('trem', Z('h2', .1), crash - Z('h2', .1), ["D4", "G#4", "D5"], 84)
n('pizz', crash + 1.05, .3, ["D3", "D4"], 78)
# 4. the heist itself
c1, c2, dg, c3, j0 = Z('h2', 2.45) + 8.05, Z('c5', .16), Z('h3', .55), A('c6', -.15), Z('c6', .30); c1 = A('c5', -.15)
pop = h0 + 1.72; k = heist(h0, c1, 144, 92, True); drum(pop, 49, 92); n('bone', pop, .6, ["D2", "D3", "G#3"], 104)
heist(c1, dg, 144, 60, start=k, riff=False, hats=False); n('trem', c2, dg - c2, ["D4", "F4"], 36)
b = .085; t = dg; q = "D5 D#5 E5 F5 F#5 F5 E5 D#5".split(); k = 0
while t < c3 - .05: n('strings', t, b * .9, q[k % 8], 92); n('pizz', t, .1, up(q[k % 8], -1), 80); (k % 4 == 0) and (drum(t, 36, 84), n('bass', t, .2, "D2", 96)); (k % 4 == 2) and drum(t, 38, 70); t += b; k += 1
n('pizz', Z('c6', -.02), .3, ["D3"], 76)
# 5. the workshop, the ride home, the first cold note
j1, j2, home, own, bad, st, e5 = A('h4', -.15), Z('h4', .15), Z('h4', .15) + 1.15, W('n3', 'noah') - .1, A('n4', -.15), W('n4', 'stolen') - .1, Z('n4', .35)
[n('celesta', j0 + i * .14, 1.2, q, 80 - i) for i, q in enumerate("G4 D5 G5 A5 B5 D6 G6 B6".split())]; n('strings', j0, j1 - j0 + .3, ["G4", "B4", "D5", "A5"], 70); n('slow', j0, j2 - j0, ["G2", "D3", "B3"], 60)
n('harp', j2, 1.0, "G4", 84); [n('harp', j2 + i * .055, 1, q, 84) for i, q in enumerate("B4 D5 G5 B5 D6 G6".split())]; snroll(home - .7, home, 26, 88)
b = (bad - home) / 9; drum(home, 49, 100)
tune([('tpt', 0, 92), ('horn', -1, 88), ('strings', 1, 86)], home, [("G4", .75), ("B4", .25), ("D5", 1.5), ("E5", .5), ("C5", 1), ("B4", .75), ("A4", .25), ("B4", 1), ("D5", 1), ("G5", 2)], b)
for i, c in enumerate(["G", "G", "C", "D", "G", "Em", "C", "D", "G"]): n('bone', home + i * b, b * .8, CHORD[c], 72); n('cello', home + i * b, b, ROOTN[c], 92); n('timp', home + i * b, .3, "G2" if i % 2 == 0 else "D2", 84); drum(home + (i + .5) * b, 38, 48); n('bells', home + i * b, b, CHORD[c][2], 60)
n('trem', bad, st - bad, ["G3", "A#3", "D4"], 56); n('cello', bad, st - bad, "G2", 74); n('bone', st, 1.4, ["D#2", "A2", "D#3"], 98); n('timp', st, 1, 'D#2', 104); n('trem', st, e5 - st, ["D#4", "A4"], 50)
# 6. party... and nothing at all from the first knock
kn = e5 + 1.05; op = kn + 1.95; b = .24; t = e5; k = 0
while t < kn - .03:
    drum(t, 36 if k % 2 == 0 else 38, 96); drum(t + b / 2, 42, 60); n('bass', t, .18, ["G2", "G2", "C3", "D3", "G2"][k % 5], 100); n('tpt', t, .15, ["B4", "D5", "E5", "D5", "G5"][k % 5], 90); n('bone', t, .14, CHORD["G"], 84); t += b; k += 1
rv = op + .55; n('cello', op + .2, 1.9, ["D2", "A2"], 74); n('timp', rv, 1.2, 'D2', 112); n('bone', rv, 1.5, ["D2", "A2", "D3"], 92); n('horn', rv + .05, 1.4, ["F3", "A3"], 66)
pt = Z('s1', .22); [n('pizz', pt + .14 + i * .09, .1, q, 88) for i, q in enumerate("D4 F4 G#4 B4 D5".split())]; n('pizz', pt + .9, .2, "D3", 66)
t = A('h5'); k = 0
while t < Z('h5') - .1: n('pizz', t, .12, ["D3", "A3"][k % 2], 52); t += .5; k += 1
n('trem', Z('h5', .35), A('s2') - Z('h5', .35), ["D3", "D#3"], 58); n('cello', Z('h5', .3), A('s2') - Z('h5', .3), "D2", 80)
n('vibes', Z('c7', .1), .8, ["D5", "G#5"], 54)
# 7. the photograph; then Chet
v1, v2, w1 = A('n6', -.12), W('n6', 'last') - .1, A('c8', -.08); b = (v1 - A('n5', -.1)) / 4
for i, (c, top) in enumerate((("Dm", "A4"), ("Bb", "D5"), ("F", "F5"), ("C", "G5"))): n('slow', A('n5', -.1) + i * b, b * 1.05, CHORD[c], 58 + 8 * i); n('strings', A('n5', -.1) + i * b, b, [top, up(top, -1)], 66 + 9 * i); n('cello', A('n5', -.1) + i * b, b, ROOTN[c], 74 + 6 * i); i > 1 and n('horn', A('n5', -.1) + i * b, b, up(top, -1), 70 + 8 * i)
b = (A('s3', -.3) - v1) / 8; tune([('cello', 0, 92)], v1, [("D4", 1.5), ("C4", .5), ("A#3", 1), ("A3", 1), ("G3", 1.5), ("F3", .5), ("E3", 2)], b); n('slow', v1, 4 * b, CHORD["Gm"], 42); n('slow', v1 + 4 * b, 4 * b, CHORD["A"], 42)
dr = W('s3', 'dropped') - .1; n('bone', dr, .5, ["D2", "D3"], 112); n('timp', dr, .6, 'D2', 118); drum(dr, 49, 50)
n('strings', w1, 2.3, ["D5", "F5", "A5"], 104); n('bone', w1, 2.2, ["D2", "A2", "F3"], 98); n('horn', w1, 2.2, ["A3", "D4"], 98); roll(w1, w1 + 1.9, 'D2', 100, 60); drum(w1, 49, 96); n('strings', w1 + 1.3, 1.1, ["D5", "E5", "A#5"], 88)
s8 = A('n7', -.12); a0 = Z('c8', .3); h = Z('s4', .25); b = (h - a0) / 4
for i, (c, top) in enumerate((("G", "B4"), ("C", "C5"), ("Am", "E5"), ("D", "F#5"))): n('slow', a0 + i * b, b * 1.05, CHORD[c], 50 + 6 * i); n('strings', a0 + i * b, b, top, 60 + 9 * i); n('harp', a0 + i * b, .8, up(CHORD[c][1], 1), 66)
drum(h, 49, 84); n('tpt', h, .7, ["G4", "B4", "D5"], 92); n('strings', h, .8, ["G5", "B5"], 92); n('timp', h, .5, 'G2', 100); n('bells', h, 1, "G5", 84)
# 8. Christmas morning: the first waltz again, now as a march for everybody but Chet
z2, ln = W('n7', 'and') - .12, A('h6', -.55); b = (z2 - s8) / 8
tune([('strings', 0, 86), ('horn', -1, 74), ('celesta', 1, 78)], s8, [("D4", .5), ("G4", .5), ("B4", .5), ("C5", 1), ("A4", .5), ("B4", .75), ("G4", .25), ("D5", 1), ("E5", 1), ("D5", 1), ("G5", 1)], b)
for i, c in enumerate(["G", "C", "G", "Em", "C", "D", "G", "G"]): n('bone', s8 + i * b, b * .7, CHORD[c], 58); n('cello', s8 + i * b, b, ROOTN[c], 84); n('bells', s8 + (i + .5) * b, .5, CHORD[c][2], 56); drum(s8 + i * b, 36, 58); drum(s8 + (i + .5) * b, 38, 36)
t = z2; k = 0
while t < ln: n('pizz', t, .2, "G2 D3 A#2 D3 F#2 D3 F2 D3".split()[k % 8], 78); (k % 2 == 0) and n('bass', t, .3, "G2 A#2 F#2 F2".split()[(k // 2) % 4], 76); t += .42; k += 1
tune([('vibes', 0, 70)], z2 + .42, [("D5", 1), ("A#4", 1), ("G4", 2), ("A4", 1), ("F#4", 1), ("D4", 2)], .42)
e1 = Z('h6', .25); [n('pizz', e1 + .35 + i * .7, .2, q, 66) for i, q in enumerate(("G3", "F#3", "F3"))]; bl = END - .75
n('pizz', bl, .2, ["G2", "G3"], 104); n('timp', bl, .5, 'G2', 90); n('bone', bl, .28, ["G2", "D3"], 92)

mid = mido.MidiFile(ticks_per_beat=500); tr = mido.MidiTrack(); mid.tracks.append(tr)
tr.append(mido.MetaMessage('set_tempo', tempo=500000))
VOL = dict(vibes=104, bass=112, bone=84, tpt=74, horn=92, celesta=108, harp=112, piano=100, trem=92, pizz=116, slow=100)
M = [(0, 0, mido.Message('program_change', channel=c, program=g)) for c, g in CH.values()]
for k, (c, g) in CH.items(): M += [(0, 1, mido.Message('control_change', channel=c, control=10, value=PAN[k])), (0, 1, mido.Message('control_change', channel=c, control=91, value=70)), (0, 1, mido.Message('control_change', channel=c, control=7, value=VOL.get(k, 100)))]
M.append((0, 1, mido.Message('program_change', channel=9, program=48)))
last = {}
for t, d, c, q, v in sorted(EV):                       # a repeated note ends the earlier one first
    if (c, q) in last and last[c, q][1] > t: last[c, q][1] = t - .004
    last[c, q] = e = [t, t + d, c, q, v]; M.append((t, 3, e))
out = []
for t, o, m in M:
    if o < 3: out.append((0, o, m))
    else: out += [(m[0], 3, mido.Message('note_on', channel=m[2], note=m[3], velocity=m[4])), (max(m[1], m[0] + .02), 2, mido.Message('note_off', channel=m[2], note=m[3]))]
out.sort(key=lambda e: (e[0], e[1])); now = 0
for t, o, m in out:
    k = int(round(t * 1000)); tr.append(m.copy(time=k - now)); now = k
os.makedirs('audio', exist_ok=True); mid.save('audio/music.mid')
subprocess.run(['fluidsynth', '-ni', '-q', '-g', '0.5', '-r', '48000', '-o', 'synth.reverb.active=1', '-o', 'synth.reverb.room-size=0.75', '-o', 'synth.reverb.level=0.7', '-F', 'audio/music_raw.wav', '/usr/share/sounds/sf2/FluidR3_GM.sf2', 'audio/music.mid'], check=True, capture_output=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'audio/music_raw.wav', '-t', str(END), '-af', 'highpass=f=30,acompressor=threshold=-20dB:ratio=2:attack=20:release=250,afade=t=out:st=%.2f:d=0.5' % (END - .5), '-ar', '48000', '-ac', '2', 'audio/music.wav'], check=True)
import wave
f = wave.open('audio/music.wav'); x = np.frombuffer(f.readframes(f.getnframes()), np.int16).reshape(-1, 2) / 32768
print('music %.2f s, peak %.2f, notes %d' % (len(x) / 48000, abs(x).max(), len(EV)))
db = [20 * np.log10(np.sqrt((x[int(a * 48000):int((a + 2) * 48000)] ** 2).mean()) + 1e-6) for a in range(0, int(END) - 1, 2)]
print('loudness every 2 s:', ' '.join('%d' % v for v in db)); assert abs(x).max() < .999 or print('CLIPPING')
