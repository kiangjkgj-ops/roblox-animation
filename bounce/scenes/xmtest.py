"""Look at one xmas set: XSET, XLOOK (json), XFILM (json), XCAM="tx,ty,tz,dist,az,el,fov;..." """
import os, sys, json
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim  # noqa
def build():
    cams = [list(map(float, c.split(","))) for c in os.environ["XCAM"].split(";")]
    S = anim.Scene("xm", duration=len(cams) / 24, set_name=os.environ["XSET"])
    S.look = json.loads(os.environ.get("XLOOK", '{"base":"xm_night"}'))
    S.film = json.loads(os.environ.get("XFILM", '{}')) or {"base": 20}
    S.film["module"] = "xmas_fx"
    for n, x, y, yaw in json.loads(os.environ.get("XACT", '[["noah",1.8,2,0],["xm_luna",-1.8,2,0]]')):
        a = S.actor(n, avatar=n, x=x, y=y, yaw=yaw); a.face(0, "smile")
        if "guard" in n: a.key(0, {"rarm.swing": 62})
    for k, c in enumerate(cams):
        S.cut(k / 24, tx=c[0], ty=c[1], tz=c[2], dist=c[3], az=c[4], el=c[5], fov=c[6])
    return S
