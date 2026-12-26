"""Original score for Between the Lines (written for this film), played by FluidSynth with the free FluidR3 GM orchestra -> audio/music.wav"""
import os, random, subprocess, mido
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H); import story
CH = dict(piano=(0, 0), strings=(1, 49), pizz=(2, 45), harp=(3, 46), celesta=(4, 8), clar=(5, 71), bassoon=(6, 70), cello=(7, 42), guitar=(8, 24), flute=(10, 73), bells=(11, 14), bass=(12, 32)); PAN = dict(piano=60, strings=54, pizz=78, harp=36, celesta=88, clar=74, bassoon=50, cello=70, guitar=44, flute=84, bells=90, bass=64)
EV = []; r = random.Random(2); N = {n: i for i, n in enumerate("C C# D D# E F F# G G# A A# B".split())}; p = lambda s: N[s[:-1]] + 12 * (int(s[-1]) + 1)
def n(i, t, d, q, v):
    for x in ([q] if isinstance(q, str) else q): EV.append((max(0, t + r.uniform(-.006, .006)), d, CH[i][0], p(x), int(max(1, min(127, v + r.uniform(-4, 4))))))
def drum(t, k, v): EV.append((max(0, t), .2, 9, k, v))
def tune(i, t, s, b, v):
    for tok in s.split():
        q, d = tok.split(":"); d = float(d)
        if q != "-": n(i, t, d * b * .97, q, v)
        t += d * b
C = dict(D=("D2", "F#3 A3 D4"), A=("C#2", "E3 A3 C#4"), Bm=("B1", "F#3 B3 D4"), G=("G1", "G3 B3 D4"), Em=("E2", "G3 B3 E4"), A7=("A1", "G3 A3 C#4"), Gm=("G1", "G3 A#3 D4"), Fm=("F#2", "F#3 A3 C#4"))
def pad(t, chords, bar, v, i="strings"):
    for c in chords: n(i, t, bar * 1.05, C[c][1].split(), v); n("cello", t, bar, C[c][0].replace("1", "2"), v + 4); t += bar
def arp(t, chords, bar, v, i="piano"):
    for c in chords:
        a = C[c][1].split(); s = bar / 8; n(i, t, bar, C[c][0].replace("1", "2"), v + 2); [n(i, t + s * k, s * 2.4, a[(0, 1, 2, 1, 2, 1, 2, 1)[k]], v - 6 - 3 * (k % 2)) for k in range(1, 8)]; t += bar
cut = story.CUTS
# 1. sunrise, then two rivals: harp and strings open the gate, plucked strings do the sneaking
pad(0, ["D"], 1.65, 62); pad(1.65, ["A"], 1.65, 66); arp(0, ["D", "A"], 1.65, 70, "harp"); tune("flute", .1, "A4:1 D5:1 F#5:2 E5:1 C#5:1 A5:2", 3.2 / 8, 66)
b = (7.3 - 3.3) / 8; t = 3.3
for k in range(8): n("bass", t + k * b, b * .5, ("B2", "F#2", "B2", "F#2", "G2", "D2", "F#2", "A#2")[k], 78); n("pizz", t + (k + .5) * b, .15, (["B3", "D4"], ["B3", "D4"], ["B3", "D4"], ["B3", "D4"], ["B3", "D4"], ["B3", "D4"], ["A#3", "C#4"], ["A#3", "E4"])[k], 70); drum(t + (k + .5) * b, 42, 34)
tune("clar", t, "F#4:.5 G4:.5 F#4:.5 D4:.5 B3:1 -:.5 B4:.5 A4:.5 G4:.5 F#4:.5 E4:.5 C#4:1", b, 72); tune("bassoon", t + 4 * b, "G2:1 F#2:1 E2:1 F#2:1", b, 64)
n("pizz", cut[2] + .32, .3, ["B2", "F#3", "D4"], 98)                                # the exam lands
n("celesta", 7.42, .5, "F#6", 60); n("celesta", 7.55, .8, "B6", 62); n("pizz", 8.68, .2, "F#4", 78); n("pizz", 8.9, .2, "F#3", 76)
n("bassoon", 9.08 + .85, .30, "C#3", 74); n("bassoon", 9.98, .4, "B2", 78)            # deadpan answer
# 2. the letter: love theme; the title lands on the last chord
bar = (15.9 - 10.4) / 4; pad(10.4, ["G", "A7", "Fm", "Bm"], bar, 62); arp(10.4, ["G", "A7", "Fm", "Bm"], bar, 70); TH = "B4:1 D5:1 F#5:1.5 E5:.5 C#5:1 E5:1 A5:1.5 G5:.5 F#5:1 E5:.5 D5:.5 C#5:1 A4:1 D5:3 C#5:1"; tune("piano", 10.4, TH, bar / 4, 84); tune("strings", 10.4, TH, bar / 4, 60)
n("bells", 15.9, 2, ["D5", "A5"], 60); n("strings", 15.9, 2.0, ["D3", "A3", "F#4", "D5"], 74); n("harp", 15.9, 2, ["D3", "A3", "D4", "F#4", "A4"], 82); [n("harp", 15.98 + i * .07, 1.2, q, 72) for i, q in enumerate("D5 F#5 A5 D6 F#6".split())]
# 3. rain: one lonely piano
bar = 2.2; arp(17.75, ["Bm", "G", "Em", "Fm", "Bm"], bar, 54); pad(17.75, ["Bm", "G", "Em", "Fm", "Bm"], bar, 40); tune("piano", 17.75, "-:2 F#5:1 E5:1 D5:3 B4:1 G4:2 B4:1 A4:1 F#4:2 -:2 D5:1 C#5:1 B4:2", bar / 4, 66); n("celesta", 21.55, .5, "B5", 52); n("celesta", 21.8, .5, "F#5", 50); n("celesta", 22.14, 1.2, "D5", 54)
tune("clar", 26.5, "-:2 D4:.5 F#4:.5 A4:1", .55, 50)
# 4. the sun comes out
[n("harp", 29.6 + i * .085, 1.5, q, 66 + i) for i, q in enumerate("A2 E3 A3 C#4 E4 G4 A4 C#5 E5 G5 A5 C#6".split())]; pad(29.6, ["A7"], 1.5, 64)
bar = 1.75; pad(31.1, ["D", "G"], bar, 56); arp(31.1, ["D", "G"], bar, 66, "guitar"); tune("flute", 31.1, "F#5:1 A5:1 D5:2 B4:1 D5:1 G5:2", bar / 4, 58)
n("celesta", 34.62, .3, "A5", 62); n("celesta", 34.8, .3, "F#5", 60); n("celesta", 34.98, .3, "A5", 60); n("celesta", 35.16, .9, "D6", 62); pad(34.6, ["A7"], 1.5, 46)
bar = 1.36; pad(36.1, ["G", "A7", "Fm", "Bm"][:3], bar, 60); arp(36.1, ["G", "A7", "Fm"], bar, 68); tune("piano", 36.1, "B4:1 D5:1 F#5:1.5 E5:.5 C#5:1 E5:1 A5:1.5 G5:.5 F#5:2 E5:1 D5:1", bar / 4, 78)
n("strings", 40.18, 1.4, ["G3", "B3", "D4", "A4"], 62); n("cello", 40.18, 1.4, "G2", 60); n("celesta", 40.2, .4, "F#5", 62); n("celesta", 40.45, .4, "A5", 62); n("celesta", 40.72, .9, "C#6", 66)      # she is there; the question stays open
def write():
    mf = mido.MidiFile(ticks_per_beat=480); tr = mido.MidiTrack(); mf.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo", tempo=500000)); k = lambda s: int(s * 960); M = []
    for nm, (c, pg) in CH.items(): M += [(0, 0, mido.Message("program_change", channel=c, program=pg)), (0, 1, mido.Message("control_change", channel=c, control=10, value=PAN[nm])), (0, 1, mido.Message("control_change", channel=c, control=91, value=62))]
    for t, d, c, q, v in EV: M += [(k(t), 3, mido.Message("note_on", channel=c, note=q, velocity=v)), (k(t + d), 2, mido.Message("note_off", channel=c, note=q))]
    last = 0
    for t, _, m in sorted(M, key=lambda x: (x[0], x[1])): m.time = t - last; last = t; tr.append(m)
    mf.save("audio/score.mid"); subprocess.run(["fluidsynth", "-ni", "-q", "-g", ".7", "-r", "48000", "-o", "synth.reverb.room-size=.7", "-o", "synth.reverb.level=.5", "-F", "audio/music.wav", "/usr/share/sounds/sf2/FluidR3_GM.sf2", "audio/score.mid"], check=True)
write()
