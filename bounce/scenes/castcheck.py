"""Line up characters: CAST=a,b,c [FACE=smile] python bounce/run.py bounce/scenes/castcheck.py --sheet-only"""
import os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim  # noqa
def build():
    names = os.environ["CAST"].split(",")
    S = anim.Scene("castcheck", duration=3 / 24, set_name="north_pole")
    for i, n in enumerate(names):
        a = S.actor("a%d" % i, avatar=n, x=(len(names) - 1) * 2.4 - i * 4.8, y=2, yaw=0)
        a.face(0, os.environ.get("FACE", "smile"))
        if "guard" in n or os.environ.get("ARM"): a.key(0, {"rarm.swing": 70}); 
    w = len(names) * 4.8
    d = float(os.environ.get("DIST", w * 1.75 / .55 * .62))
    z = float(os.environ.get("TZ", 3.2))
    for k, (az, el) in enumerate(((0, 4), (35, 8), (160, 10))):
        S.cut(k / 24, tx=0, ty=2, tz=z, dist=d, az=az, el=el, fov=50)
    return S
