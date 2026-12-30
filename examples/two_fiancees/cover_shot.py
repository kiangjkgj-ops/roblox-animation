"""the cover picture:  STORY=cover_shot python render.py COVER --frames 0 --res 1080x1920 --spp 48 --out cover ; python cover_make.py"""
from story import *; import story as _s
_s.LEN0["COVER"] = 1.0; _s.STRETCH["COVER"] = 1.0; _s.SHOTS["COVER"] = (0.4, 1.4)
def COVER(s, st):
    st.classroom(); classmates(s, 9, skip=(0, 1, 2, 3)); Y = 3.4
    n = s.actor("noah", X, Y, 0, face="nervous", look=(0, .3), z=-.5); i = s.actor("isa", X + 1.55, Y - 1.5, 6, face="scheme", look=(-.1, 0), z=1.75); e = s.actor("elena", X - 1.6, Y - 2.7, -6, face="tender", look=(.1, 0), z=1.85)
    n.key(0, {"head.nod": 2}); i.key(0, {"head.tilt": -9, "torso.pitch": 7, "head.nod": 2}); e.key(0, {"head.tilt": 9, "torso.pitch": 7, "head.nod": 2}); s.face(i, 0, "scheme", (-.1, 0), "smirk"); s.face(e, 0, "tender", (.1, 0), "smile")
    for a in (n, i, e): a.noblink = 1
    st.area((X, Y + 7, 8), (X, Y, 4), 5, 3, 520, "#fff0dc"); st.area((X + 6, Y - 3, 7), (X + 1.5, Y - 1.5, 4.5), 2, 3, 500, "#6fa8ff"); st.area((X - 6, Y - 3, 7), (X - 1.5, Y - 1.5, 4.5), 2, 3, 500, "#ff4a6a")
    cam(s, (X, Y + 9.6, 4.6), (X, Y - .6, 3.78), 44, (X, Y + 9.6, 4.6), (X, Y - .6, 3.78), 44)
