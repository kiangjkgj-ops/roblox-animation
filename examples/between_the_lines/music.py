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
# ---------------------------------------------------------------- scenes 3-7
S0 = lambda x, d=0: story.SHOTS[x][0] + d
C.update(F=("F2", "F3 A3 C4"), Cm=("C2", "D#3 G3 C4"), E7=("E2", "G#3 D4 E4"))
def sneak(t0, t1, seq, b, v=70, hat=True):
    """bouncy plucked strings: bass on the beat, chords off it"""
    k = 0; t = t0
    while t < t1 - .05:
        lo, up = seq[k % len(seq)]; n("bass", t, b * .5, lo, v + 6); n("pizz", t + b / 2, .15, up.split(), v)
        if hat: drum(t + b / 2, 42, 36); (k % 2 == 1) and drum(t, 37, 44)
        t += b; k += 1
def stab(t, ch, v=100): n("pizz", t, .3, ch.split(), v); n("strings", t, .22, ch.split(), v - 14); drum(t, 36, 80)
def slide_up(t, d, a, z, v, i="celesta"):
    q = p(z) - p(a); m = 12
    for k in range(m): EV.append((t + d * k / m, d / m * 1.4, CH[i][0], p(a) + round(q * k / m), v))
RIV = [("B2", "D4 F#4"), ("F#2", "D4 F#4"), ("G2", "B3 D4"), ("F#2", "A#3 E4"), ("B2", "D4 F#4"), ("D3", "F#4 A4"), ("E2", "G3 B3 E4"), ("F#2", "A#3 C#4 E4")]
# 5. rivals: quick and cheeky
b = .325; sneak(S0("T_reach"), S0("T_stare", .45), RIV, b, 74); tune("clar", S0("T_reach"), "F#4:.5 G4:.5 F#4:.5 D4:.5 B3:.5 D4:.5 F#4:1 B4:1", b, 76); stab(S0("T_reach", .55), "B3 D4 F#4")
stab(S0("T_stare", .5), "A#3 C#4 E4 G4", 104); [n("strings", S0("T_stare", .55) + k * .07, .06, ("A#4", "B4")[k % 2], 62 + k * 2) for k in range(15)]
sneak(S0("T_seat"), S0("T_tap"), RIV, b, 72); tune("flute", S0("T_seat"), "D5:.5 F#5:.5 B5:1 A5:.5 F#5:.5 D5:1", b, 70); n("bassoon", S0("T_seat", 1.05), .3, "C#3", 82); n("bassoon", S0("T_seat", 1.4), .45, "B2", 82)
for k in range(5): n("pizz", S0("T_tap", .08 + k * .24), .1, ("F#4", "F4")[k % 2], 62)
n("cello", S0("T_angry"), 1.0, "F#2", 74); [n("strings", S0("T_angry") + k * .1, .1, q, 52 + 4 * k) for k, q in enumerate("F#3 G3 G#3 A3 A#3 B3 C4 C#4 D4".split())]; stab(S0("T_angry", .95), "F#3 A#3 C#4 G4", 92); n("cello", S0("T_angry", 1.0), 1.5, ["F#2", "C#3"], 60)
sneak(S0("T_grin"), S0("T_bed", -.3), RIV[:4], b, 70); tune("clar", S0("T_grin"), "B4:.5 A4:.5 F#4:.5 D4:.5 B3:1 F#4:.5 B4:.5", b, 74)
# 6. her room, then his face
bar = 1.7; pad(S0("T_bed"), ["G", "A7"], bar, 50); arp(S0("T_bed"), ["G", "A7"], bar, 58, "celesta"); tune("piano", S0("T_bed"), "B4:1 D5:1 F#5:1.5 E5:.5 C#5:1 E5:1 A5:2", bar / 4, 70)
pad(S0("T_cooked"), ["Fm"], 1.5, 52); arp(S0("T_cooked"), ["Fm"], 1.4, 62); slide_up(S0("T_cooked", .75), .75, "F#4", "F#6", 58); n("bassoon", S0("T_cooked", 2.35), .25, "C#3", 78); n("bassoon", S0("T_cooked", 2.62), .35, "B2", 80)
# 7. operation reveal: a tiny heist
HEIST = [("E2", "G3 B3 E4"), ("E2", "G3 B3 E4"), ("G2", "B3 E4"), ("A2", "C#4 E4"), ("A#2", "C#4 E4"), ("B2", "D#4 A4"), ("E2", "G3 B3 E4"), ("B2", "D#4 F#4")]
b = .365; sneak(S0("U_board"), S0("U_flaw"), HEIST, b, 72); tune("bassoon", S0("U_board"), "E3:.5 G3:.5 A3:.5 A#3:.5 B3:1 E3:1 G3:.5 F#3:.5 E3:1 B2:1", b, 66); stab(S0("U_flaw", .12), "E3 G#3 B3 E4", 98); n("bells", S0("U_flaw", .14), 1.2, ["E5", "B5"], 70); slide_up(S0("U_flaw", .2), .5, "E5", "E6", 60, "harp")
sneak(S0("U_mira"), S0("U_mflaw"), HEIST, b, 72); tune("clar", S0("U_mira"), "E4:.5 G4:.5 A4:.5 A#4:.5 B4:1 E4:1 G4:.5 F#4:.5 E4:1 B3:1 E4:1", b, 66); stab(S0("U_mflaw", .12), "G3 B3 D4 G4", 98); n("bells", S0("U_mflaw", .14), 1.2, ["G5", "D6"], 70); slide_up(S0("U_mflaw", .2), .5, "G5", "G6", 58, "harp")
b = .425; sneak(S0("U_hide"), S0("U_lib", 1.4), HEIST, b, 62); [n("strings", S0(q), .9, c.split(), 58) for q, c in (("U_susn", "E4 F4"), ("U_susm", "G4 G#4"))]; tune("bassoon", S0("U_lib"), "E3:1 D3:1 C#3:1", b, 72)
tune("celesta", S0("U_place"), "E5:.5 G5:.5 B5:.5 E6:1", .36, 62); stab(S0("U_horn", .1), "D#4 F#4 A4 C5", 112); n("strings", S0("U_horn", .1), .75, ["D#4", "A4", "C5"], 96); stab(S0("U_horm", .1), "E4 G4 A#4 C#5", 114); n("strings", S0("U_horm", .1), .75, ["E4", "A#4", "C#5"], 100)
tune("bassoon", S0("U_zero", .1), "E3:2 D3:2 C#3:2 C3:2", .33, 62); n("bass", S0("U_zero", .1), .5, "E2", 66); z = story.words("nar")[-1][1]; n("pizz", z + .42, .3, "E3", 80); n("pizz", z + .62, .3, "B2", 80); n("pizz", z + .84, .5, "E2", 86)
# 8. eighty-four percent: the lonely piano comes back
bar = 2.35; q = ["Bm", "G", "Em", "Fm"]; t = S0("V_exam", .25); n("piano", t, 2.4, ["B2", "F#3"], 58); n("strings", t + .3, 3.4, ["B3", "D4"], 38); tune("piano", S0("V_fade", .6), "F#5:1 E5:1 D5:2 B4:2", .55, 58); pad(S0("V_whisper"), ["Em", "Gm"], 2.15, 42); arp(S0("V_window"), ["Gm"], 2.8, 48)
t = S0("V_find"); arp(t, q, bar, 54); pad(t, q, bar, 40); tune("piano", t, "-:2 F#5:1 E5:1 D5:3 B4:1 G4:2 B4:1 A4:1 F#4:4", bar / 4, 58)
t = S0("V_write", .9); bar = (S0("V_read") - t) / 2; pad(t, ["G", "A7"], bar, 48); arp(t, ["G", "A7"], bar, 58); tune("piano", t, "B4:1 D5:1 F#5:1.5 E5:.5 C#5:1 E5:1 A5:2", bar / 4, 68)
t = S0("V_read"); bar = 1.72; pad(t, ["Fm", "Bm", "G", "A7"], bar, 58); arp(t, ["Fm", "Bm", "G", "A7"], bar, 60, "harp"); tune("strings", t, "A5:1.5 G5:.5 F#5:1 E5:.5 D5:.5 C#5:1 A4:1 D5:2 B4:1 D5:1 G5:2 F#5:2 E5:2", bar / 4, 60); tune("piano", t + 2 * bar, "B4:1 D5:1 G5:2 F#5:2 E5:2", bar / 4, 64)
# 9. the discovery: morning, a tumble, a cold drop, a heartbeat
sneak(S0("W_enter"), S0("W_enter", 1.0), [("D3", "F#4 A4"), ("A2", "E4 G4")], .34, 64); tune("flute", S0("W_enter"), "A4:.5 D5:.5 F#5:.5 A5:.5 B5:.5 A5:.5", .34, 64); slide_up(S0("W_enter", 1.0), .55, "A6", "A4", 62)
n("celesta", S0("W_note", .15), 1, "F#5", 60); n("celesta", S0("W_note", .6), 1, "E5", 58); n("celesta", S0("W_note", 1.05), 1.2, "C#5", 58); n("strings", S0("W_note"), 2.1, ["B2", "F#3", "C#4"], 46)
t = S0("W_shock"); n("cello", t, 1.1, "F2", 76); [n("strings", t + k * .09, .1, x, 50 + 5 * k) for k, x in enumerate("B3 C4 C#4 D4 D#4 E4 F4 F#4 G4 G#4 A4 A#4".split())]; stab(t + 1.12, "B3 F4 A#4 D5", 112); [(drum(t + 1.15 + k * .42, 36, 92), drum(t + 1.29 + k * .42, 36, 70)) for k in range(6)]
for k in range(5): n("pizz", S0("W_flash") + k * .3, .2, ["B3 D4 F#4", "C4 E4 G4", "C#4 E4 A#4", "D4 F4 B4", "D#4 G4 C5"][k].split(), 92 + 4 * k)
stab(S0("W_grab", .3), "F#3 A#3 E4 G4", 100); [n("pizz", S0("W_what", .9 + k * .42), .15, ("B2", "F#2")[k % 2], 60) for k in range(3)]; n("bassoon", S0("W_nothing", 1.25), .25, "C#3", 70); n("bassoon", S0("W_nothing", 1.5), .4, "B2", 72); n("strings", S0("W_narrow"), 1.1, ["A#3", "B3"], 56)
# 10. golden evening: the love theme, her answer, the open ending
bar = 2.1; t = S0("X_alone"); pad(t, ["Bm", "G"], bar, 48); arp(t, ["Bm", "G"], bar, 58, "guitar"); tune("piano", t, "-:1 F#5:1 E5:1 D5:1 B4:2 A4:2", bar / 4, 62); n("celesta", S0("X_open", .8), .8, "A#5", 66); n("celesta", S0("X_open", 1.0), 1, "E6", 64)
n("strings", S0("X_msg"), 2.2, ["A2", "E3", "B3"], 48); t = S0("X_rise", .5); [n("harp", t + k * .11, 1.6, x, 58 + k * 2) for k, x in enumerate("A2 E3 A3 C#4 E4 G4 A4 C#5 E5 G5 A5 C#6 E6 A6".split())]; n("strings", t, 1.7, ["A3", "C#4", "G4"], 66); n("strings", S0("X_rise", 2.2), 1.35, ["D3", "A3", "F#4", "D5"], 72)
bar = 1.2; pad(S0("X_ghost"), ["G", "A7"], bar, 52); arp(S0("X_ghost"), ["G", "A7"], bar, 58); slide_up(S0("X_red", .25), .7, "F#4", "F#6", 60); pad(S0("X_soft"), ["Fm"], 1.8, 54); tune("piano", S0("X_soft"), "C#5:1 E5:1 A5:2", .45, 66)
t = S0("X_eyes"); bar = 1.33; pad(t, ["G", "A7", "Bm"], bar, 64); arp(t, ["G", "A7", "Bm"], bar, 66); TH2 = "B4:1 D5:1 F#5:1.5 E5:.5 C#5:1 E5:1 A5:1.5 G5:.5 F#5:4"; tune("piano", t, TH2, bar / 4, 80); tune("strings", t, TH2, bar / 4, 62)
t = S0("X_black"); drum(t, 36, 90); n("strings", t + .02, 2.0, ["G2", "D3", "B3", "F#4", "A4"], 60); n("celesta", t + .4, .5, "F#5", 66); n("celesta", t + .65, .5, "A5", 66); n("celesta", t + .92, 1.3, "C#6", 70)
def write():
    mf = mido.MidiFile(ticks_per_beat=480); tr = mido.MidiTrack(); mf.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo", tempo=500000)); k = lambda s: int(s * 960); M = []
    for nm, (c, pg) in CH.items(): M += [(0, 0, mido.Message("program_change", channel=c, program=pg)), (0, 1, mido.Message("control_change", channel=c, control=10, value=PAN[nm])), (0, 1, mido.Message("control_change", channel=c, control=91, value=62))]
    for t, d, c, q, v in EV: M += [(k(t), 3, mido.Message("note_on", channel=c, note=q, velocity=v)), (k(t + d), 2, mido.Message("note_off", channel=c, note=q))]
    last = 0
    for t, _, m in sorted(M, key=lambda x: (x[0], x[1])): m.time = t - last; last = t; tr.append(m)
    mf.save("audio/score.mid"); subprocess.run(["fluidsynth", "-ni", "-q", "-g", ".7", "-r", "48000", "-o", "synth.reverb.room-size=.7", "-o", "synth.reverb.level=.5", "-F", "audio/music.wav", "/usr/share/sounds/sf2/FluidR3_GM.sf2", "audio/score.mid"], check=True)
write()
