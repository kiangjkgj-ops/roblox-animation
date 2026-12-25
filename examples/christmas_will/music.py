"""Original orchestral arrangement for the film (public-domain carols: God Rest Ye Merry, Greensleeves / What Child Is This,
Joy to the World), played by FluidSynth with the free FluidR3 GM orchestra -> audio/music.wav (48 kHz stereo)."""
import json, os, subprocess, random
import mido, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
TM = json.load(open('timings.json')); END = TM['duration']; T = lambda i: TM['times'][i][0]
CH = dict(strings=(0, 48), trem=(1, 44), pizz=(2, 45), horn=(3, 60), tpt=(4, 56), celesta=(5, 8), harp=(6, 46), choir=(7, 52), flute=(8, 73), timp=(10, 47), cello=(11, 42), bells=(12, 14), tbn=(13, 57), slow=(14, 49), piano=(15, 0))
PAN = dict(strings=50, trem=44, pizz=78, horn=40, tpt=74, celesta=86, harp=34, choir=64, flute=56, timp=64, cello=82, bells=92, tbn=80, slow=60, piano=60)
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

# 1. war: God Rest Ye Merry, full brass (0 - "On one side")
on1, on2, we, but, cross, before, into = T(18), T(26), T(34), T(50), T(56), T(62), T(73)
b = (on1 - .15) / 17
GR = "E4 B4 B4 A4 G4 F#4 E4 D4 E4 F#4 G4 A4 B4".split()
CHD = [("E3", "B3", "G3"), ("E3", "B3", "G3"), ("E3", "G3", "B3"), ("D3", "A3", "F#3"), ("C3", "G3", "E3"), ("B2", "F#3", "D#3"), ("E3", "B3", "G3"), ("E3", "B3", "G3")]
drum(0, 49, 118); drum(0, 36, 120); n('timp', 0, .8, 'E2', 125); n('tbn', 0, 1.2, ['E2', 'B2', 'E3'], 118)
for i, q in enumerate(GR):
    d = b * (1 if i < 12 else 4)
    n('horn', b * i, d * .97, q, 112); n('tpt', b * i, d * .95, up(q, 1), 100); n('strings', b * i, d, [q, up(q, 1)], 104)
for i, c in enumerate(CHD):
    t = i * 2 * b; n('tbn', t, 2 * b, c, 92); n('cello', t, 2 * b, up(c[0], -1), 105); n('timp', t, .5, 'E2' if i % 2 == 0 else 'B1', 104)
    for k in range(4): n('strings', t + k * b / 2, b * .4, c, 70)
    drum(t, 36, 90); drum(t + b, 38, 66)
n('horn', 13 * b + 3 * b, b, 'D4', 70)
# 2. the two peoples
for k, q in enumerate("G5 E5 C5 E5 G5 C6 B5 G5".split()): n('celesta', on1 + k * .3, .5, q, 84); n('pizz', on1 + k * .3, .3, ["C4", "G3"][k % 2], 80)
n('slow', on1, on2 - on1, ["C4", "E4", "G4"], 62); n('flute', on1 + .3, 2, 'E5', 60)
n('cello', on2, 2.9, ["A1", "A2", "E2"], 96); n('choir', on2, 3.0, ["A3", "C4", "E4"], 74); n('timp', on2, .6, 'A1', 90)
for k, q in enumerate("E5 C5 B4 A4".split()): n('celesta', on2 + 1.5 + k * .38, .6, q, 72)
# 3. suspicion: pizzicato
t = we; k = 0; PZ = "E3 G3 B3 G3 E3 A#3 B3 G3".split()
while t < but - .1:
    n('pizz', t, .2, [PZ[k % 8]] + ([up(PZ[k % 8], 1)] if k % 2 else []), 88); 
    if k % 4 == 0: n('cello', t, .9, ["E2", "D#2", "D2", "C#2"][(k // 4) % 4], 80)
    t += .31; k += 1
n('tbn', T(39) - .1, .9, ['A#2', 'E3', 'G3'], 84); n('tbn', T(47), .8, ['A2', 'D#3', 'F#3'], 78)
# 4. storm and mystery
n('trem', but, cross - but + .2, ["E3", "G3", "B3"], 74); n('trem', cross, before - cross, ["D#3", "F#3", "C4"], 84); roll(cross - 1.4, cross, 'E2', 30, 96)
n('choir', cross, before - cross, ["B3", "D#4", "A4"], 74); n('horn', but + .4, 2.2, 'B3', 64)
for k, q in enumerate("B5 E6 D#6 B5 F#6 D#6".split()): n('celesta', but + 1 + k * .62, .8, q, 58)
t = before; k = 0
while t < into - .15:
    n('strings', t, .1, [["E3", "E4"], ["E3", "E4"], ["F3", "F4"], ["E3", "E4"]][k % 4], 92 + k * .8); 
    if k % 4 == 0: n('timp', t, .3, 'E2', 98); n('cello', t, .3, 'E2', 100)
    t += .135; k += 1
n('tpt', T(65), .5, ["A#3", "E4"], 84); drum(into - .05, 49, 60)
# 5. Luna: Greensleeves on celesta and harp, then strings; montage chorus
GV = [("A4", 1)], [("C5", 2), ("D5", 1)], [("E5", 1.5), ("F#5", .5), ("E5", 1)], [("D5", 2), ("B4", 1)], [("G4", 1.5), ("A4", .5), ("B4", 1)], [("C5", 2), ("A4", 1)], [("A4", 1.5), ("G#4", .5), ("A4", 1)], [("B4", 2), ("G#4", 1)], [("E4", 2), ("A4", 1)], \
     [("C5", 2), ("D5", 1)], [("E5", 1.5), ("F#5", .5), ("E5", 1)], [("D5", 2), ("B4", 1)], [("G4", 1.5), ("A4", .5), ("B4", 1)], [("C5", 1.5), ("B4", .5), ("A4", 1)], [("G#4", 1.5), ("F#4", .5), ("G#4", 1)], [("A4", 3)]
GVC = "Am Am G G Am Am E E Am Am G G Am E Am".split()
GC = [("G5", 3)], [("G5", 1.5), ("F#5", .5), ("E5", 1)], [("D5", 2), ("B4", 1)], [("G4", 1.5), ("A4", .5), ("B4", 1)], [("C5", 2), ("A4", 1)], [("A4", 1.5), ("G#4", .5), ("A4", 1)], [("B4", 2), ("G#4", 1)], [("E4", 3)]
GCC = "C C G G Am Am E E".split()
TRI = dict(Am=("A3", "C4", "E4"), G=("G3", "B3", "D4"), E=("E3", "G#3", "B3"), C=("C3", "G3", "E4"), F=("F3", "A3", "C4"), Dm=("D3", "A3", "F4"))
def line(insts, t, bars, bar):
    for br in bars:
        u = t
        for q, d in br:
            for ins, o, v in insts: n(ins, u, d * bar / 3 * 1.02, up(q, o), v)
            u += d * bar / 3
        t += bar
    return t
def harp(t, chords, bar, v, inst='harp'):
    for c in chords:
        x = TRI[c]; seq = [x[0], x[1], x[2], up(x[0], 1), x[2], x[1]]
        for k, q in enumerate(seq): n(inst, t + k * bar / 6, bar / 3, q, v)
        t += bar
ev, until = T(110), T(135)
bar = (ev - into) / 16
n('celesta', into + bar * 2 / 3, bar / 3, 'A5', 70)
# last bar resolves on the pickup: 15 bars
line([('celesta', 1, 84), ('flute', 0, 52)], into + bar, GV[1:8], bar)
line([('flute', 0, 84), ('celesta', 1, 56), ('slow', 0, 48)], into + bar * 8, GV[8:], bar)
harp(into + bar, GVC, bar, 62)
for i, c in enumerate(GVC): n('slow', into + bar * (i + 1), bar * 1.05, TRI[c], 44 + i * 1.2)
bar = (until - ev) / 11
line([('strings', 0, 88), ('flute', 1, 72), ('horn', -1, 62)], ev, GC, bar); harp(ev, GCC + ["Am", "F", "E"], bar, 74)
for i, c in enumerate(GCC + ["F", "F", "E"]): n('slow', ev + bar * i, bar * 1.05, TRI[c], 66 + i * 2); n('cello', ev + bar * i, bar, up(TRI[c][0], -1), 72 + i * 2)
u = ev + bar * 8; n('choir', u, bar * 3, ["A4", "C5", "F5"], 82); n('strings', u, bar * 2, ["C5", "F5", "A5"], 92); n('strings', u + 2 * bar, bar, ["B4", "E5", "G#5"], 82)
for k in range(9): n('celesta', u + k * bar / 3, .6, "C6 F6 A6 F6 C6 A5 G#5 B5 E6".split()[k], 74)
# 6. discovered
g = T(139) - .55; nc = T(146) - .12
drum(g, 49, 100); n('tbn', g, .9, ["E2", "A#2", "E3"], 116); n('tpt', g, .7, ["E4", "A#4"], 100); n('timp', g, .6, 'E2', 118)
n('trem', until, g - until, ["E4", "G#4"], 46)
t = g + .28; k = 0
while t < nc - .5:
    n('strings', t, .1, [["A3", "A4"], ["C4", "C5"], ["B3", "B4"], ["G#3", "G#4"]][(k // 2) % 4], 104); 
    if k % 3 == 0: n('timp', t, .2, 'A1', 100); drum(t, 36, 80); n('cello', t, .3, 'A1', 106)
    t += .14; k += 1
n('horn', T(142), 1.5, ["A3", "E4"], 108); n('horn', T(144), .8, ["C4", "F4"], 108); n('choir', T(142), nc - T(142), ["A4", "C5", "E5"], 90)
# 7. throne: organ-like choir and low brass, then his answer
wa, rf, xm = T(151), T(166), T(172)
n('tbn', nc, 2.5, ["A2", "E3", "A3", "C4"], 94); n('choir', nc, 2.6, ["A3", "E4", "A4", "C5"], 88); n('timp', nc, .8, 'A1', 112); drum(nc, 49, 60); n('bells', nc, 2, 'A4', 80)
seg = (rf - wa) / 3
for i, c in enumerate((("F2", "C3", "F3", "A3"), ("D2", "A2", "D3", "F3"), ("E2", "B2", "E3", "G#3"))):
    n('tbn', wa + i * seg, seg, c, 78); n('choir', wa + i * seg, seg, [up(q, 1) for q in c[1:]], 70); n('timp', wa + i * seg, .5, c[0] if c[0] != "D2" else "D2", 92); n('cello', wa + i * seg, seg, c[0], 90)
n('slow', rf, 1.4, ["F3", "A3", "C4", "F4"], 78); n('strings', rf + .2, 1.2, "A4", 78); n('strings', T(168), xm - T(168), ["B3", "D4", "G4", "B4"], 92); n('horn', T(168), 1.7, 'D4', 92); n('strings', T(170), 1.1, "D5", 96)
# 8. Christmas morning: march, building to the run
ran, th, dr, sa = T(181), T(188), T(191) + .02, T(194)
b = (ran - xm) / 8
for i in range(8):
    t = xm + i * b; n('timp', t, .3, 'E2' if i % 2 == 0 else 'B1', 92); drum(t, 36, 70)
    for q in (0, .5, .75): drum(t + q * b, 38, 58 if q else 72)
for i, q in enumerate("E4 B4 B4 A4 G4 F#4 E4 D4".split()): n('horn', xm + i * b, b * .97, [q, up(q, -1)], 98); 
n('trem', xm, ran - xm, ["E3", "B3", "E4"], 70); n('cello', xm, ran - xm, 'E2', 90); n('tbn', xm + 4 * b, 4 * b, ["C3", "G3"], 74)
b = (th - ran) / 8
for i, q in enumerate("E4 F#4 G4 A4 B4 C5 D5 E5".split()):
    n('strings', ran + i * b, b, [q, up(q, 1)], 92 + i * 3); n('tpt', ran + i * b, b * .9, q, 72 + i * 4)
    for k in range(3): n('strings', ran + i * b + k * b / 3, b * .22, ["E3", "G3", "B3"], 88)
    n('timp', ran + i * b, .2, 'E2', 90 + i * 3)
n('horn', ran, th - ran, ["C4", "G4"], 86)
n('strings', th, .9, ["E4", "B4", "E5"], 62); n('trem', th + .8, sa - th - .9, ["E5", "B5"], 40)       # breath held
for k, q in enumerate("B6 G6 E6 B5".split()): n('celesta', dr + .05 + k * .16, .8, q, 88)
# 9. stop
n('timp', sa + .32, 1, 'E2', 122); drum(sa + .32, 49, 84); n('tbn', sa + .32, 1.0, ["E2", "B2", "E3"], 108)
n('slow', sa + 1.2, T(201) - sa - 1.1, ["C4", "E4", "G4"], 56)
# 10. the truth: piano + strings, Greensleeves remembered
he, kr, res, lu, fo, low = T(201), T(216), T(221), T(236), T(240), T(250)
bar = (kr - he) / 6
harp(he, ["Am", "Am", "F", "Dm", "E", "E"], bar, 60, 'piano')
line([('celesta', 1, 76), ('piano', 0, 72)], he, [GV[1], GV[2], [("F5", 2), ("E5", 1)], [("D5", 1.5), ("C5", .5), ("A4", 1)], [("B4", 3)], [("G#4", 3)]], bar)
for i, c in enumerate(["Am", "Am", "F", "Dm", "E", "E"]): n('slow', he + i * bar, bar * 1.05, TRI[c], 52); n('choir', he + i * bar, bar, up(TRI[c][2], 1), 46)
n('cello', kr, res - kr, ["F2", "C3", "A3"], 82); n('horn', kr + .3, 1.9, ["A3", "C4"], 70)
bar = (T(230) - res) / 3
for i, c in enumerate(("Dm", "Am", "E")):
    n('strings', res + i * bar, bar, [up(q, 1) for q in TRI[c]], 92); n('tbn', res + i * bar, bar, [up(q, -1) for q in TRI[c]], 84); n('timp', res + i * bar, .4, "A1", 96); n('horn', res + i * bar, bar, up(TRI[c][2], 0), 96)
rai = T(230); n('slow', rai, lu - rai, ["F3", "A3", "C4", "F4"], 74); n('flute', rai, 1, 'A5', 76); n('flute', rai + 1, 1, 'G5', 76); harp(rai, ["F", "C"], (lu - rai) / 2, 74)
n('strings', lu, fo - lu, ["E4", "G4", "C5", "E5"], 90); n('horn', lu, 1.9, "G4", 80); n('celesta', lu + .2, 1, "E6", 74)
n('slow', fo, low - fo, ["A3", "C4", "E4"], 60); n('choir', fo, 2.0, ["A4", "E5"], 60); n('cello', fo, low - fo, "A2", 70); n('celesta', T(246), .8, "C6", 60); n('celesta', T(248), .8, "B5", 60); n('celesta', T(249), 1, "A5", 60)
# 11. lowering, then the wall
an, dn, fin = T(258), T(268), T(271)
h = (an - low) / 4
for i, (c, top) in enumerate(((("F2", "C3", "A3"), "C5"), (("C3", "G3", "E4"), "E5"), (("G2", "D3", "B3"), "D5"), (("A2", "E3", "C#4"), "E5"))): n('slow', low + i * h, h * 1.05, c, 66 + 5 * i); n('strings', low + i * h, h, top, 74 + 5 * i); n('horn', low + i * h, h, c[2], 64 + 4 * i)
h = (fin - .25 - an) / 6
for i, (c, top) in enumerate(((("D3", "A3", "F#4"), "F#5"), (("G2", "D3", "B3"), "G5"), (("E3", "B3", "G4"), "B5"), (("G2", "D3", "B3"), "B5"), (("A2", "E3", "C#4"), "A5"), (("A2", "E3", "C#4", "G4"), "C#6"))):
    n('strings', an + i * h, h, [top, up(top, -1)], 86 + 6 * i); n('tbn', an + i * h, h, c, 66 + 7 * i); n('choir', an + i * h, h, [up(q, 1) for q in c[1:]], 80 + 6 * i); n('horn', an + i * h, h, up(top, -1), 80 + 6 * i); n('cello', an + i * h, h, c[0], 90)
roll(dn - .3, fin - .25, 'A1', 50, 120); snroll(fin - 1.5, fin - .25, 30, 96)
# 12. Joy to the World
J0 = fin - .22; pe = T(287); b = (pe - .1 - J0) / 16
drum(J0, 49, 120); n('timp', J0, .8, 'D2', 122)
JW = [("D5", 1), ("C#5", .75), ("B4", .25), ("A4", 1.5), ("G4", .5), ("F#4", 1), ("E4", 1), ("D4", 1.5), ("A4", .5), ("B4", 1.5), ("B4", .5), ("C#5", 1.5), ("C#5", .5), ("D5", 3)]
u = J0
for q, d in JW:
    n('tpt', u, d * b * .96, q, 104); n('strings', u, d * b, [q, up(q, 1)], 106); n('horn', u, d * b, up(q, -1) if q != "D4" else "D4", 98); n('bells', u, d * b, up(q, 0), 74); n('choir', u, d * b, q, 88); u += d * b
for i, (c, d) in enumerate(((("D3", "A3", "F#4"), 2), (("D3", "A3", "F#4"), 2), (("A2", "E3", "C#4"), 2), (("D3", "A3", "F#4"), 2), (("G2", "D3", "B3"), 2), (("A2", "E3", "C#4"), 2), (("D3", "A3", "F#4"), 4))):
    t = J0 + 2 * i * b; n('tbn', t, d * b, c, 88); n('cello', t, d * b, up(c[0], -1), 100); n('timp', t, .4, 'D2' if c[0][0] != 'A' else 'A1', 104); n('timp', t + b, .4, 'A1', 84); drum(t, 36, 80); drum(t + b, 38, 50)
    for k in range(4): n('harp', t + k * b / 2, .5, up(c[k % 3], 1), 84); n('celesta', t + k * b / 2, .4, up(c[(k + 1) % 3], 2), 74)
# peace: a held breath of light, then the last great chord
n('slow', pe - .1, 1.3, ["D4", "F#4", "A4", "D5"], 72); n('celesta', pe, 1.5, ["F#6", "A6"], 84); n('bells', pe, 2, "D5", 88); n('choir', pe - .1, END - pe, ["D4", "A4", "D5", "F#5"], 90)
roll(pe + .4, pe + 1.15, 'D2', 40, 112); t = pe + 1.15; drum(t, 49, 116)
n('strings', t, END - t - .35, ["D4", "A4", "D5", "F#5", "A5", "D6"], 108); n('tpt', t, END - t - .5, ["D5", "F#5", "A5"], 100); n('horn', t, END - t - .4, ["D4", "A4"], 100); n('tbn', t, END - t - .4, ["D2", "A2", "D3"], 100); n('timp', t, 1, 'D2', 122); n('bells', t, 2, ["D5", "A5"], 100)
for k, q in enumerate("D5 F#5 A5 D6 F#6 A6".split()): n('harp', t + k * .06, 1.2, q, 92)

mid = mido.MidiFile(ticks_per_beat=500); tr = mido.MidiTrack(); mid.tracks.append(tr)
tr.append(mido.MetaMessage('set_tempo', tempo=500000))
VOL = dict(tpt=74, tbn=84, horn=92, celesta=108, harp=112, choir=84, flute=96, piano=100, trem=92, pizz=116, slow=100)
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
