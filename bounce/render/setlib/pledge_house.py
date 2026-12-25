"""pledge_house: in front of the chapter house. Wall at y -8, porch y -8..0 (z .7), balcony floor z 11.7 (y -8..-.6), walk to +y. stage: sad (bool), sign (bool)."""
import random
import sets as S, xmas_kit as X, pledge_kit as P
def build(rng, lk):
    st = lk.get("stage", {}); r = random.Random(4); X.ground(); X.mountains(random.Random(4)); P.frat_house(0, -8, 0, sad=st.get("sad", True))
    X.town("santa", r, -190, 190, -190, -46, step=26, keep=lambda x, y: abs(x) < 26 and y > -60); X.town("santa", r, -130, 130, 62, 130, step=28); B = X.Batch("yard")
    pv = X.m("path", "#a9a4b4", .85); B.box((0, 21, .03), (6.5, 40, .1), pv); B.box((0, 26, .04), (160, 9, .1), S._noise_mat("road", "#6d7086", "#8b8fa6", scale=26, rough=.8, bump=.2))
    for sx in (-1, 1): X.lamp(B, sx * 8, 14, "santa", 1.1); X.pine(B, sx * 23, -4, 1.6, "santa", r, lights=not st.get("sad", True)); X.pine(B, sx * 30, 6, 1.3, "santa", r); X.lamp(B, sx * 26, 20, "santa", 1.1)
    P.snow_yards(B, r, 4, 18, 0); [P.FX.loft(B, [(0, 2.6), (.5, .6)], X.m("p_snow", "#f2f6ff", .6), 9, (sx * r.uniform(9, 22), r.uniform(3, 17), 0)) for sx in (-1, 1) for _ in range(6)]; B.build()
    if st.get("sign", True): P.yard_sign(-13, 7, 12)
    S.point((0, -3.5, 9.8), "#ffc27a", 520, .8); S.point((0, 7, 17), "#ffd9a0", 1500, 1.5); S.point((9, 11, 8), "#ffc27a", 800, 1.0); S.point((-9, 11, 8), "#ffc27a", 800, 1.0)
