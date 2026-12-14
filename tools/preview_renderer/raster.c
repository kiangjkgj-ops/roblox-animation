// Tiny z-buffered, perspective-correct textured triangle rasterizer.
// Triangle record (22 floats):
//  0..14 : 3 x (sx, sy, iw, u*iw, v*iw)   iw = 1/z (bigger = nearer)
//  15..17: base rgb (0..1)
//  18    : shade (light multiplier)
//  19    : texture id (-1 = none)
//  20    : mode  0 flat, 1 tex over base (alpha blend), 2 tex * base, alpha-tested
//  21    : emissive (0/1)
#include <math.h>
#include <stdint.h>

static inline float edge(float ax, float ay, float bx, float by, float px, float py) {
    return (bx - ax) * (py - ay) - (by - ay) * (px - ax);
}

void raster(const float *tris, int n, int W, int H, uint8_t *rgb, float *zb, uint8_t *em,
            const uint8_t *texbuf, const int64_t *texoff, const int *texw, const int *texh) {
    for (int i = 0; i < n; i++) {
        const float *t = tris + (long)i * 22;
        float x0 = t[0], y0 = t[1], w0 = t[2], u0 = t[3], v0 = t[4];
        float x1 = t[5], y1 = t[6], w1 = t[7], u1 = t[8], v1 = t[9];
        float x2 = t[10], y2 = t[11], w2 = t[12], u2 = t[13], v2 = t[14];
        float area = edge(x0, y0, x1, y1, x2, y2);
        if (fabsf(area) < 1e-6f) continue;
        int minx = (int)floorf(fminf(x0, fminf(x1, x2))), maxx = (int)ceilf(fmaxf(x0, fmaxf(x1, x2)));
        int miny = (int)floorf(fminf(y0, fminf(y1, y2))), maxy = (int)ceilf(fmaxf(y0, fmaxf(y1, y2)));
        if (minx < 0) minx = 0; if (miny < 0) miny = 0;
        if (maxx > W - 1) maxx = W - 1; if (maxy > H - 1) maxy = H - 1;
        if (minx > maxx || miny > maxy) continue;
        float br = t[15], bg = t[16], bb = t[17], sh = t[18];
        int tid = (int)t[19], mode = (int)t[20], emis = (int)t[21];
        const uint8_t *tx = 0; int tw = 0, th = 0;
        if (tid >= 0) { tx = texbuf + texoff[tid]; tw = texw[tid]; th = texh[tid]; }
        float inv = 1.0f / area;
        for (int y = miny; y <= maxy; y++) {
            float py = y + 0.5f;
            for (int x = minx; x <= maxx; x++) {
                float px = x + 0.5f;
                float a = edge(x1, y1, x2, y2, px, py) * inv;
                float b = edge(x2, y2, x0, y0, px, py) * inv;
                float c = 1.0f - a - b;
                if (a < 0 || b < 0 || c < 0) continue;
                float iw = a * w0 + b * w1 + c * w2;
                long idx = (long)y * W + x;
                if (iw <= zb[idx]) continue;
                float r = br, g = bg, bl = bb;
                if (tx && mode) {
                    float u = (a * u0 + b * u1 + c * u2) / iw;
                    float v = (a * v0 + b * v1 + c * v2) / iw;
                    u -= floorf(u); v -= floorf(v);
                    int ix = (int)(u * tw), iy = (int)(v * th);
                    if (ix >= tw) ix = tw - 1; if (iy >= th) iy = th - 1;
                    const uint8_t *p = tx + ((long)iy * tw + ix) * 4;
                    float al = p[3] / 255.f;
                    if (mode == 1) {
                        r = br * (1 - al) + p[0] / 255.f * al;
                        g = bg * (1 - al) + p[1] / 255.f * al;
                        bl = bb * (1 - al) + p[2] / 255.f * al;
                    } else {
                        if (al < 0.5f) continue;
                        r = br * p[0] / 255.f; g = bg * p[1] / 255.f; bl = bb * p[2] / 255.f;
                    }
                }
                float s = emis ? 1.0f : sh;
                r *= s; g *= s; bl *= s;
                zb[idx] = iw;
                rgb[idx * 3 + 0] = (uint8_t)(r > 1 ? 255 : (r < 0 ? 0 : r * 255));
                rgb[idx * 3 + 1] = (uint8_t)(g > 1 ? 255 : (g < 0 ? 0 : g * 255));
                rgb[idx * 3 + 2] = (uint8_t)(bl > 1 ? 255 : (bl < 0 ? 0 : bl * 255));
                em[idx] = (uint8_t)emis;
            }
        }
    }
}
