"""Original score for My Two Fiancees Want Me Dead (written for this film), played by FluidSynth with the free FluidR3 GM orchestra -> audio/music.wav"""
import os, random, subprocess, mido
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H); import story
CH = dict(piano=(0, 0), strings=(1, 49), pizz=(2, 45), harp=(3, 46), celesta=(4, 8), clar=(5, 71), bassoon=(6, 70), cello=(7, 42), guitar=(8, 24), flute=(10, 73), choir=(11, 52), bass=(12, 32), timp=(13, 47), harpsi=(14, 6), trem=(15, 44)); PAN = dict(piano=60, strings=54, pizz=78, harp=36, celesta=88, clar=46, bassoon=80, cello=72, guitar=48, flute=76, choir=64, bass=64, timp=58, harpsi=42, trem=52)
EV = []; r = random.Random(7); N = {n: i for i, n in enumerate("C C# D D# E F F# G G# A A# B".split())}; N.update(Eb=3, Ab=8, Bb=10, Db=1, Gb=6); p = lambda s: N[s[:-1]] + 12 * (int(s[-1]) + 1)
S = story.at; A = story.tmap
def n(i, t, d, q, v):
    for x in (q.split() if isinstance(q, str) else q): EV.append((max(0, t + r.uniform(-.005, .005)), d, CH[i][0], p(x), int(max(1, min(127, v + r.uniform(-4, 4))))))
def drum(t, k, v): EV.append((max(0, t), .2, 9, k, v))
def tune(i, t, s, b, v):
    for tok in s.split():
        q, d = tok.split(":"); d = float(d)
        if q != "-": n(i, t, d * b * .97, q, v)
        t += d * b
def oompah(t0, t1, seq, b, v=68, hat=True, i="pizz"):
    k, t = 0, t0
    while t < t1 - .04: lo, up = seq[k % len(seq)]; n("bass", t, b * .5, lo, v + 8); n(i, t + b / 2, .15, up, v); hat and drum(t + b / 2, 42, 34); hat and k % 2 and drum(t, 37, 40); t += b; k += 1
def stab(t, ch, v=100): n("pizz", t, .3, ch, v); n("strings", t, .24, ch, v - 14); drum(t, 36, 80)
def pad(t, L, bar, v, i="strings"):
    for lo, up in L: n(i, t, bar * 1.06, up, v); n("cello", t, bar, lo, v + 4); t += bar
def arp(t, L, bar, v, i="piano", k8=8):
    for lo, up in L: a = up.split(); s = bar / k8; n(i, t, bar, lo, v + 2); [n(i, t + s * k, s * 2.4, a[(0, 1, 2, 1, 2, 1, 2, 1)[k % 8] % len(a)], v - 6 - 3 * (k % 2)) for k in range(1, k8)]; t += bar
def run(t, d, seq, v, i="harp", up=2): q = seq.split(); [n(i, t + d * k / len(q), 1.2, x, v + up * k) for k, x in enumerate(q)]
def rise(t, d, a, z, v0, v1, i="trem", m=14): [EV.append((t + d * k / m, d / m * 1.3, CH[i][0], round(p(a) + (p(z) - p(a)) * k / m), int(v0 + (v1 - v0) * k / m))) for k in range(m)]
# ---- 1 the loser: a sneaky little march in C minor, clarinet with its hands in its pockets
CM = [("C2", "Eb4 G4"), ("G2", "Eb4 G4"), ("C2", "Eb4 G4"), ("G2", "D4 F4"), ("Ab2", "C4 Eb4"), ("Eb2", "C4 Eb4"), ("G2", "B3 F4"), ("G2", "B3 D4")]; b = .34
run(0, .3, "G4 C5 Eb5 G5", 74, "harp"); oompah(.02, 2.7, CM, b, 70); LOSER = "G4:.5 Ab4:.5 G4:.5 Eb4:.5 C4:1 -:.5 C5:.5 B4:.5 G4:.5 F4:.5 D4:.5 Eb4:1"; tune("clar", 0.02, LOSER, b, 74)
t = S("A_city"); n("timp", t, .8, "C2", 92); n("choir", t, 1.5, "C3 G3 Eb4", 66); n("strings", t, 1.4, "C3 G3 C4 Eb4", 74); n("piano", t, 1, "C1 C2", 88); t = S("A_boss"); n("timp", t, .8, "Ab1", 92); n("strings", t, 1.6, "Ab2 Eb3 C4 Ab4", 76); n("choir", t, 1.6, "Ab2 Eb3 C4", 66); n("piano", t, 1, "Ab1 Ab2", 88); [n("cello", t + k * .39, .25, q, 80) for k, q in enumerate(("Ab2", "Ab2", "G2", "F2"))]
t = S("A_vault"); n("strings", t, 1.6, "F3 Ab3 C4 F4", 70); run(t, .6, "F5 Ab5 C6 F6 Ab6 C7", 66, "celesta"); [drum(t + .3 * k, 81, 60) for k in range(5)]; tune("harpsi", t, "C5:1 Ab4:1 F4:1 Ab4:1 B4:1", .3, 72)
t = S("A_bump"); oompah(t, t + .4, CM, .2, 72); stab(t + .5, "B3 D4 F4 Ab4", 104); drum(t + 1.24, 49, 40); n("bassoon", t + 1.3, .28, "G2", 84); n("bassoon", t + 1.62, .5, "C2", 84); oompah(t + 2.0, S("A_exist"), CM[2:], .33, 52, False)
t = S("A_exist"); tune("piano", t, "G4:1 Ab4:1 G4:1 Eb4:1 C4:3", .37, 62); n("cello", t, 2.5, "C2 G2", 54); t = S("A_pick"); tune("clar", t + .1, "C4:.5 Eb4:.5 G4:.5", .3, 60); n("pizz", A(14.05), .2, "G4", 80); n("pizz", A(14.22), .3, "C4", 84)
# ---- 2 father: a slow black tango
t = S("B_walk"); tune("clar", t, "G4:.5 Ab4:.5 G4:.5 Eb4:.5 C4:1", .36, 66); oompah(t, t + 1.15, CM, .36, 58); t = S("B_gate"); n("timp", t, 1, "C2", 100); n("choir", t, 1.6, "C3 G3 C4 Eb4", 74); n("strings", t, 1.4, "C3 G3 Eb4 G4", 80); n("piano", t, 1.2, "C1 C2", 96); n("bells" if 0 else "celesta", t + .7, 1, "G5", 56)
TG = [("C2", "Eb3 G3 C4"), ("C2", "Eb3 G3 C4"), ("Ab1", "C3 Eb3 Ab3"), ("G1", "B2 F3 G3")]; b = .62; t = S("B_vin1")
for k in range(int((S("B_no") - t) / b)): lo, up = TG[(k // 4) % 4]; n("cello", t + k * b, b * .5, lo.replace("1", "2"), 66 if k % 4 else 78); k % 2 and n("pizz", t + k * b, .15, up, 54); k % 4 == 3 and n("cello", t + k * b + b / 2, .2, lo.replace("1", "2"), 66)
tune("bassoon", S("B_noah1", .1), "Eb3:.5 D3:.5 C3:1 -:1 G2:1", .62, 58); stab(S("B_photos", .15), "Eb4 G4 C5", 82); stab(S("B_photos", .65), "D4 F4 B4", 84); tune("clar", S("B_noah2"), "C4:.5 Eb4:.5 G4:.5 C5:1.5", .5, 58); n("timp", A(28.95), 1.2, "C2", 104); n("piano", A(28.95), 1.2, "C1 C2", 96); n("bassoon", S("B_unf", 1.0), .22, "G2", 76); n("bassoon", S("B_unf", 1.2), .2, "C2", 76)
# ---- 3a the Morettis: a glittering waltz
WZ = [("F2", "A3 C4 F4"), ("D2", "A3 D4 F4"), ("G2", "Bb3 D4 G4"), ("C2", "G3 Bb3 E4")]; t0 = S("C_pal"); b = (S("C_lib") - t0) / 12
def waltz(t, L, b, v):
    for lo, up in L: n("bass", t, b, lo, v + 6); n("cello", t, b, lo, v); [n("harpsi", t + b * k, .2, up, v - 4) for k in (1, 2)]; n("strings", t, b * 3, up, v - 18); t += 3 * b
run(t0 - .05, .5, "C4 F4 A4 C5 F5 A5 C6", 60); waltz(t0, WZ, b, 72); tune("strings", t0, "A5:2 G5:1 F5:2 A5:1 D6:2 C6:1 Bb5:1 A5:1 G5:1", b, 78); tune("flute", t0, "A5:2 G5:1 F5:2 A5:1 D6:2 C6:1 Bb5:1 A5:1 G5:1", b, 62)
t0 = S("C_lib"); b = (S("C_fort") - t0) / 6; waltz(t0, [WZ[0], WZ[3]], b, 58); tune("celesta", t0, "C6:1 A5:1 F5:1 E5:1 G5:1", b, 64); n("celesta", S("C_queen", .45), .4, "Bb5", 70); n("celesta", S("C_queen", .72), .8, "F6", 74); n("pizz", S("C_queen", .75), .3, "F3", 88)
# ---- 3b the Volkovs: iron and drums
t0 = S("C_fort"); b = (S("C_tear") - t0) / 16
for k in range(16):
    (k % 4 in (0, 3)) and n("timp", t0 + k * b, .4, "D2", 96 if k % 4 == 0 else 78); n("cello", t0 + k * b, b * .7, ("D2", "D2", "F2", "D2", "D2", "A2", "Ab2", "G2")[k % 8], 84); k % 4 == 2 and drum(t0 + k * b, 38, 58)
for k, q in enumerate(("D3 A3 D4 F4", "Bb2 F3 Bb3 D4", "G2 D3 Bb3 D4", "A2 E3 A3 Db4")): n("choir", t0 + 4 * k * b, 4 * b, q, 70); n("strings", t0 + 4 * k * b, 4 * b, q, 66 if k < 2 else 50)
[(drum(S("C_din", .1 + k * .33), 36, 60), drum(S("C_din", .26 + k * .33), 42, 40)) for k in range(8)]; tune("guitar", S("C_head"), "D4:.5 F4:.5 A4:.5 D5:.5 C5:.5 A4:.5", .36, 70)      # what is in her headphones
t = S("C_tear"); n("trem", t, 1.25, "D4 Ab4", 60); n("cello", t, 1.25, "D2", 66); n("strings", t + 1.27, 1.3, "Ab3 D4 F4 B4", 90); n("timp", t + 1.27, 1.4, "D2", 108); n("piano", t + 1.27, 1.5, "D1 D2 Ab2", 100); t = S("C_fix"); n("cello", t, 1.2, "C2 G2", 44); tune("clar", t + .15, "G4:.5 Ab4:.5 G4:.5 Eb4:.5 C4:1", .34, 58); n("pizz", A(47.05), .2, "G3", 70)
# ---- 4 the scandal: school comedy at full speed
t = S("D_sleep"); tune("celesta", t, "G5:1 E5:1 C5:1 E5:1", .42, 48); n("strings", t, 1.6, "C4 E4 G4", 34); n("celesta", S("D_sleep", 1.15), .8, "C6", 66)
GM = [("C2", "E4 G4"), ("G2", "E4 G4"), ("A2", "C4 E4"), ("E2", "C4 E4"), ("F2", "A3 C4"), ("C2", "G3 C4"), ("G2", "B3 F4"), ("G2", "B3 D4")]; t = S("D_isa"); tune("flute", t, "E5:1 G5:1 C6:1.5 B5:.5 A5:1", .4, 62); n("harp", t, 2, "C3 G3 C4 E4 G4", 58); n("strings", t, 2.1, "C4 E4 G4", 48); run(t + 1.95, .2, "C6 E6 G6", 50, "celesta")
t = S("D_student"); stab(t + .6, "B3 D4 F4 Ab4", 108); b = .27; oompah(t + .75, S("D_bag"), CM, b, 74); tune("clar", t + .75, "G4:.5 Ab4:.5 G4:.5 Eb4:.5 G4:.5 Ab4:.5 G4:.5 F4:.5 C5:1", b, 74); t = S("D_bag"); stab(t + .3, "C4 Eb4 G4 C5", 110); oompah(t + .6, S("D_gl1"), CM, b, 66)
for q, c in (("D_gl1", "C4 Db4 G4"), ("D_gl2", "D4 Eb4 A4")): n("trem", S(q), 1.3, c, 72); n("timp", S(q), .8, "C2", 84); [n("pizz", S(q, .2 + .2 * k), .1, ("G4", "Ab4")[k % 2], 66) for k in range(5)]
stab(S("D_gl2", 1.35), "C4 Gb4 B4", 96); t = S("D_ref"); oompah(t, S("D_dead", .9), CM, .31, 64); tune("bassoon", t, "C3:.5 D3:.5 Eb3:1 G2:1 Ab2:.5 G2:.5 F2:1 G2:1 C3:1 -:1", .31, 70); rise(S("D_boys"), 1.4, "C4", "C5", 46, 72); stab(S("D_dead", .02), "B3 D4 F4 Ab4", 88); [EV.append((S("D_dead", .3 + k * .06), .1, CH["celesta"][0], 91 - 2 * k, 60)) for k in range(12)]; n("bassoon", A(63.3), .3, "C2", 80)
# ---- 5 something real: the rooftop song in F
R1 = [("F2", "A3 C4 F4"), ("C3", "G3 C4 E4"), ("D3", "F3 A3 D4"), ("Bb2", "F3 Bb3 D4")]; R2 = [("G2", "Bb3 D4 F4"), ("C3", "G3 Bb3 E4")]; t0 = S("E_door"); bar = (S("E_quiet") - t0) / 4; RT = "C5:1 F5:1 A5:1.5 G5:.5 E5:1 G5:1 C6:2 A5:1 F5:1 D5:1 F5:1 D5:1 F5:1 Bb5:2"
arp(t0, R1, bar, 58, "guitar"); pad(t0, R1, bar, 38); tune("piano", t0, RT, bar / 4, 64)
t0 = S("E_quiet"); bar = (S("E_diff") - t0) / 2; pad(t0, [("D3", "F3 A3 D4"), ("Bb2", "F3 A3 D4")], bar, 42); arp(t0, [("D3", "F3 A3 D4"), ("Bb2", "F3 A3 D4")], bar, 48); tune("piano", t0, "A4:2 D5:2 C5:1 Bb4:1 D5:2", bar / 4, 56)
t0 = S("E_diff"); bar = (S("F_walk") - t0) / 4; pad(t0, [R2[0], R2[1], R1[0], R1[3]], bar, 54); arp(t0, [R2[0], R2[1], R1[0], R1[3]], bar, 60); tune("piano", t0, "Bb4:1 D5:1 F5:1.5 D5:.5 E5:1 G5:1 C6:2 A5:1 F5:1 C5:2 D5:1 F5:1 Bb5:2", bar / 4, 70); tune("strings", t0 + 2 * bar, "A5:2 F5:2 D5:2 F5:2", bar / 4, 52)
# ---- 6 night: the same song, then it breaks
t0 = S("F_walk"); bar = (S("F_shatter") - t0) / 2; pad(t0, [R1[0], R1[3]], bar, 36); arp(t0, [R1[0], R1[3]], bar, 50, "guitar"); tune("celesta", t0, "C5:1 F5:1 A5:1.5 G5:.5 F5:1 D5:1", bar / 4, 54)
t = S("F_shatter", .2); n("strings", t, .5, "B3 C4 F4 Gb4 B4", 116); n("piano", t, 2, "C1 Db1 C2", 112); n("timp", t, 1.4, "C2", 116); t = S("F_freeze"); n("trem", t, 1.9, "B4 C5", 54); n("bass", t, 1.9, "C2", 60)
for k in range(5): drum(t + .1 + k * .4, 36, 70); drum(t + .22 + k * .4, 36, 50)
t0 = S("F_chaos"); m = 18; b = (S("F_hands") - t0) / m
for k in range(m): n("cello", t0 + k * b, b * .7, ("C3", "C3", "Eb3", "C3", "Gb3", "C3", "F3", "Eb3")[k % 8], 96); n("pizz", t0 + k * b, .1, "C4" if k % 2 else "C4 Eb4", 72); k % 4 == 0 and (drum(t0 + k * b, 41, 100), n("timp", t0 + k * b, .4, "C2", 100)); k % 4 == 3 and drum(t0 + k * b, 45, 80)
n("strings", t0, 1.25, "C4 Eb4 Gb4 C5", 80); n("strings", t0 + 1.25, 1.2, "Db4 F4 Ab4 Db5", 86); n("choir", t0, 2.5, "C3 Gb3 C4", 76)
t = S("F_hands"); n("cello", t, 2.6, "C2 G2", 50); n("strings", t, 2.5, "Eb4 G4", 34); [(drum(t + k * .8, 36, 44), drum(t + .15 + k * .8, 36, 32)) for k in range(3)]; t0 = S("F_n1"); bar = (S("G_lib") - t0) / 2; CS = [("C3", "Eb3 G3 C4"), ("Ab2", "Eb3 Ab3 C4")]; pad(t0, CS, bar, 44); arp(t0, CS, bar, 48); tune("piano", t0, "G4:1 C5:1 Eb5:1.5 D5:.5 C5:1 Ab4:1 G4:2", bar / 4, 58)
# ---- 7 two contracts: a clock, a low string, her music box
def clock(t0, t1, v=52, q=("G5", "Gb5")): [n("celesta", t0 + k * .43, .1, q[k % 2], v) for k in range(int((t1 - t0) / .43))]
clock(S("G_lib"), S("G_phone")); n("cello", S("G_lib"), 4.4, "C2 G2", 52); n("trem", S("G_lib"), 1.3, "Eb4 G4", 34); t = S("G_phone"); n("piano", t + .05, 2, "C1 C2 Gb2", 84); n("strings", t + .05, 1.6, "C4 Gb4 B4", 58); clock(S("G_int"), S("G_room"), 44); tune("harpsi", S("G_int", .5), "F5:1 E5:1 Db5:1 C5:2", .36, 62); n("strings", S("G_int", 1.6), 1, "C4 E4 Ab4", 48)
t = S("G_room"); n("cello", t, 2.2, "D2 A2", 48); tune("piano", t, "A4:1 D5:1 F5:1", .36, 52); t = S("G_ph2"); n("piano", t + .05, 2, "D1 D2 Ab2", 82); n("strings", t + .05, 1.2, "D4 Ab4 Db5", 58); t = S("G_file"); n("timp", t, 1, "D2", 92); n("choir", t, 1.7, "D3 Ab3 D4", 70); n("trem", t, 1.6, "D4 F4 Ab4", 58); rise(t + .8, .75, "D4", "D5", 44, 74)
t = S("G_look"); n("strings", t, 1.1, "D3 A3 F4", 40); t = S("G_mem"); n("harp", t, 1.4, "Bb2 F3 Bb3 D4 F4", 58); tune("celesta", t, "D5:1 F5:1 Bb5:2", .25, 62); t = S("G_tear"); n("strings", t, 1.15, "D3 A3 D4 F4", 44); tune("piano", t, "A4:1 D5:1", .5, 56); t = S("G_isa"); n("piano", t, 1.6, "C1 C2 Gb2", 100); n("timp", t, 1.2, "C2", 108); n("strings", t, 1.15, "C4 Eb4 Gb4 B4", 88); n("choir", t, 1.15, "C3 Gb3 C4", 84)
# ---- 8 good morning, darling
t0 = S("H_isa"); oompah(t0, S("H_smile"), GM, .34, 58); tune("flute", t0, "E5:.5 F5:.5 E5:.5 C5:.5 G4:1 -:.5 G5:.5 F5:.5 D5:.5 B4:.5 G4:.5 C5:1", .34, 60); tune("clar", S("H_sigh"), LOSER, .34, 64); tune("clar", S("H_both", .3), "G4:.5 Ab4:.5 G4:.5 Eb4:.5 C4:1 -:1 C4:1", .34, 58)
t = S("H_smile"); n("trem", t, 1.15, "C4 Eb4 Gb4", 50); n("cello", t, 1.15, "C2", 60); rise(t, 1.1, "C5", "C6", 40, 82); t = S("X_title"); n("timp", t, 2, "C2", 118); n("piano", t, 3, "C1 C2 G2", 112); n("strings", t, 2.6, "C3 G3 C4 Eb4 G4", 92); n("choir", t, 2.8, "C3 G3 C4 Eb4", 84); drum(t, 49, 70); tune("celesta", t + .7, "G5:.5 Ab5:.5 G5:.5 Eb5:.5 C5:1.5", .4, 66); n("pizz", t + 3.2, .3, "G3", 80); n("pizz", t + 3.5, .4, "C3", 86)
mf = mido.MidiFile(ticks_per_beat=480); tr = mido.MidiTrack(); mf.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo", tempo=500000)); k = lambda s: int(s * 960); M = []
for nm, (c, pg) in CH.items(): M += [(0, 0, mido.Message("program_change", channel=c, program=pg)), (0, 1, mido.Message("control_change", channel=c, control=10, value=PAN[nm])), (0, 1, mido.Message("control_change", channel=c, control=91, value=62))]
for t, d, c, q, v in EV: M += [(k(t), 3, mido.Message("note_on", channel=c, note=q, velocity=v)), (k(t + d), 2, mido.Message("note_off", channel=c, note=q))]
last = 0
for t, _, m in sorted(M, key=lambda x: (x[0], x[1])): m.time = t - last; last = t; tr.append(m)
mf.save("audio/score.mid"); subprocess.run(["fluidsynth", "-ni", "-q", "-g", ".6", "-r", "48000", "-o", "synth.reverb.room-size=.7", "-o", "synth.reverb.level=.5", "-F", "audio/music.wav", "/usr/share/sounds/sf2/FluidR3_GM.sf2", "audio/score.mid"], check=True); print(len(EV), "notes")
