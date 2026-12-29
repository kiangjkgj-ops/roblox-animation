"""python portrait.py OUT who:expr:x-look ... : heads side by side, to check faces"""
import sys, bl
q = [a.split(":") for a in sys.argv[2:]]; s, cam = bl.setup(330 * len(q), 420, 8); bl.world("#ffe8c8", .7); bl.sun((48, 0, 160), 3.2, "#ffdcb0"); bl.Mesh().box(bl.mat("#b9a184"), (0, -3, 4), (60, .2, 30)).build(bevel=0)
for i, (w, e, *l) in enumerate(q):
    p = bl.Student(w + str(i), bl.X.get(w, w)); p.root.location = ((len(q) - 1) * 1.5 - i * 3, 0, 0); p.set_face(e, (float(l[0]) if l else 0, 0), l[1] if len(l) > 1 else None)
bl.aim(cam, (0, 40, 5.2), (0, 0, 4.5), 5.4); s.render.filepath = sys.argv[1]; bl.bpy.ops.render.render(write_still=True)
