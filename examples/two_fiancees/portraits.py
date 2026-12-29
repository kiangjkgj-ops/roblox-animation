"""python portraits.py -> art/p_NAME.png : photo portraits used on files, photographs and the torn painting"""
import bl
import sys
for w, e, bg, sz in (("noah", "deadpan", "#8fa3b4", (560, 590)), ("isa", "smug", "#d8c08a", (560, 590)), ("elena", "annoyed", "#a894c4", (560, 590)), ("vincent", "boss", "#3a2a2c", (560, 560)), ("moretti", "scheme", "#c9a65a", (560, 770)), ("volkov", "glare", "#5a2a26", (560, 770))):
    if len(sys.argv) > 1 and w not in sys.argv: continue
    s, cam = bl.setup(*sz, 24); bl.world("#fff0dc", .8); bl.sun((48, 0, 155), 3.0, "#ffe2bc"); bl.Mesh().box(bl.mat(bg), (0, -3, 4), (30, .2, 30)).build(bevel=0); p = bl.Student(w, bl.X.get(w, w)); p.set_face(e); bl.aim(cam, (0, 14, 4.6), (0, 0, 4.35 if sz[1] < 700 else 3.9), 13.5 if sz[1] < 700 else 18); s.render.filepath = bl.A + "/p_%s.png" % w; bl.bpy.ops.render.render(write_still=True)
