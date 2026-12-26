"""Subtitles: short phrases in sync with the words, one colour per speaker, placed clear of faces -> captions.json [[t0, t1, text, style, height]]"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "../../bounce/tools"), H]
import caption_place as CP, story
FPS = story.FPS
FIX = dict(c4=.76, n1b=.76, n5=.13, n1c=.76, c2=.76, c3=.82, c6=.80, s1=.76, s2=.80, s3=.80)      # clear of eyes, mouths, the neon sign, the contest sign and the photograph
VT = json.load(open(os.path.join(H, "timings_voice.json")))                  # the real voices; story.TM keeps the timing the pictures were drawn to
def CUTS(i): return [c[0] for c in story.build(i).cuts]
def phrases():
    tm = VT; out = []
    for i in tm["lines"]:
        ws = [w for w in tm["words"] if w[4] == i]; cur = []; G = []
        for w in ws:
            if cur and (len(" ".join(q[0] for q in cur + [w]).replace("two point", "2.")) > 19 or len(cur) == 4 or cur[-1][0][-1] in ".,!?"): G.append(cur); cur = []
            cur.append(w)
        if cur and G and len(cur) == 1 and len(" ".join(q[0] for q in G[-1] + cur)) <= 19 and G[-1][-1][0][-1] not in ".,!?": G[-1] += cur; cur = []
        if cur: G.append(cur)
        for k, g in enumerate(G):
            t1 = G[k + 1][0][1] if k + 1 < len(G) else tm["lines"][i][1] + .12
            out.append([g[0][1], min(t1, g[-1][2] + .5), " ".join(w[0] for w in g).replace("two point four", "2.4").replace("...", "…"), "sp_" + g[0][3]])
    return out
def main():
    boxes = CP.face_boxes(H, story); out = []
    shots = []                                                             # one height per line and shot: the words never hop around mid-sentence
    for i, (_, a, b, *_r) in enumerate(story.SEGMENTS): shots += [a + e for e in CUTS(i)]
    P = phrases(); key = lambda c: (sum(1 for q in shots if q <= (c[0] + c[1]) / 2 + 1e-6), next(i for i, l in VT["lines"].items() if l[0] - .01 <= c[0] <= l[1] + .01)); K = [key(c) for c in P]
    for c, k in zip(P, K):
        g = [q for q, kk in zip(P, K) if kk == k]; f0, f1 = int(round(g[0][0] * FPS)), int(round(g[-1][1] * FPS)); w = max(len(q[2]) for q in g)
        out.append([round(c[0], 3), round(c[1], 3), c[2], c[3], FIX.get(k[1]) or CP.pick_baseline(boxes, f0, f1, width=.048 * w + .04)])
    json.dump(out, open(os.path.join(H, "captions.json"), "w"), indent=0); return out
if __name__ == "__main__":
    for c in main(): print("%6.2f %5.2f %-6s %.2f %s" % (c[0], c[1] - c[0], c[3][3:], c[4], c[2]))
