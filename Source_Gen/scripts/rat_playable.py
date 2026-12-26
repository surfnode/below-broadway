import os, numpy as np
from scipy.spatial import cKDTree
from common_1x import *

rng = np.random.default_rng(7)
OUT = os.path.join(os.path.dirname(__file__), '..', 'meshes')
os.makedirs(OUT, exist_ok=True)

# ---------- Full Teaser-v5 Norway rat skeleton (authored in real cm, exported at S=5.0) ----------
B = []; PAR = {}; POS = {}
def bone(n, p, par):
    B.append(n); POS[n] = np.array(p, float); PAR[n] = par

bone('root', (0, 0, 0), None)
bone('pelvis', (-6, 0, 5), 'root')
bone('spine', (-3.5, 0, 5.5), 'pelvis')
bone('chest', (1, 0, 5.2), 'spine')
bone('neck', (4.4, 0, 4.9), 'chest')
bone('head', (6.9, 0, 5.0), 'neck')
bone('dangle', (11.0, 0, 3.75), 'head')
bone('lidL', (9.1, -1.22, 5.52), 'head'); bone('lidR', (9.1, 1.22, 5.52), 'head')
ER = .60; EL = .90; NC = np.array([11.90, 0, 4.60])
bone('eyeL', (9.1, -1.22, 5.52), 'head'); bone('eyeR', (9.1, 1.22, 5.52), 'head')
bone('lloL', (9.1, -1.22, 5.52), 'head'); bone('lloR', (9.1, 1.22, 5.52), 'head')
bone('earL', (6.75, -1.3, 6.2), 'head'); bone('earR', (6.75, 1.3, 6.2), 'head')
bone('nose', (10.4, 0, 4.25), 'head')

def WK(sg, c, r=1.6, ln=3.6, da=0.):
    b = np.array([10.5 + .28 * c, (.92 - .10 * c) * sg, 4.05 + .12 * r - .2])
    a = .35 + .28 * c + da
    e = np.array([np.cos(a + .9) * .6, np.sin(a + .55) * sg, (r - 1.6) * .17])
    e /= np.linalg.norm(e)
    ln = ln * (1 - .12 * c)
    return lambda s: b + e * ln * s + np.array([-.7, 0, -.75]) * s ** 2 * ln * .28

for _s, _g in (('L', -1), ('R', 1)):
    for _c in range(4):
        bone(f'w{_s}{_c}a', WK(_g, _c)(0.), 'nose')
        bone(f'w{_s}{_c}b', WK(_g, _c)(.42), f'w{_s}{_c}a')

tx = np.linspace(-9, -28, 10)
tz = .55 + 3.3 * np.exp(-(-9 - tx) / 4.5)
for i in range(9):
    bone(f'tail{i}', (tx[i], 0, tz[i]), 'pelvis' if i == 0 else f'tail{i-1}')

LEG = {}
for s, sg in (('L', -1), ('R', 1)):
    LEG['h' + s] = [(-5.6, 2.0 * sg, 4.4), (-3.5, 2.75 * sg, 2.7), (-6.9, 2.55 * sg, .85), (-3.7, 2.85 * sg, .32)]
    LEG['f' + s] = [(3.2, 1.5 * sg, 3.9), (2.0, 1.95 * sg, 2.35), (3.5, 1.8 * sg, .85), (4.7, 1.85 * sg, .3)]
    for k, par in (('h', 'pelvis'), ('f', 'chest')):
        L = LEG[k + s]
        bone(k + s + '0', L[0], par)
        bone(k + s + '1', L[1], k + s + '0')
        bone(k + s + '2', L[2], k + s + '1')

IX = {b: i for i, b in enumerate(B)}
def EYE(sg): return np.array([9.1, 1.22 * sg, 5.52])
def EAX(sg): v = np.array([.42, sg * .86, .26]); return v / np.linalg.norm(v)
def ss(t, a, b): x = np.clip((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)

def toes(k, sg, claw=False):
    L = np.array(LEG[k][3]); out = []
    for a, l in (((-.50, .95), (-.24, 1.24), (0, 1.32), (.24, 1.24), (.50, .92)) if k[0] == 'h' else ((-.52, .80), (-.17, .98), (.18, .97), (.54, .78))):
        d = np.array([np.cos(a), np.sin(a), 0])
        b = L + [-.05, np.sin(a) * .32, 0]
        out.append((.165, .115, b, b + d * l + [0, 0, -.12]) if not claw else (b + d * (l - .03) + [0, 0, -.10], d))
    if k[0] == 'f' and not claw:
        out.append((.12, .10, L + [-.25, -.18 * sg, 0], L + [.02, -.42 * sg, -.08]))
    return out

def body(P):
    d = ell(P, (-5.5, 0, 4.75), (4.3, 2.6, 2.85))
    d = sm(d, ell(P, (-1.5, 0, 5.0), (4.9, 2.45, 2.65)), 1.5)
    d = sm(d, ell(P, (2.6, 0, 4.7), (3.6, 2.1, 2.35)), 1.3)
    d = sm(d, cone(P, (4, 0, 4.9), (7, 0, 5.05), 2.05, 1.7), 1.0)
    d = sm(d, ell(P, (7.8, 0, 5.05), (2.35, 1.82, 1.78)), .8)
    d = sm(d, cone(P, (8.6, 0, 4.90), (10.90, 0, 4.42), 1.56, .98), .8)
    d = sm(d, cone(P, (8, 0, 4.05), (10.55, 0, 3.62), 1.12, .52), .16)
    d = sm(d, ell(P, (11.22, 0, 4.12), (.72, .74, .66)), .35)
    for sg in (-1, 1):
        d = sm(d, ell(P, (10.72, .60 * sg, 4.08), (.98, .60, .66)), .3)
        d = sm(d, ell(P, (8.3, 1.02 * sg, 4.42), (1.35, .82, .88)), .45)
        d = sm(d, ell(P, (8.95, 1.08 * sg, 5.47), (.92, .56, .78)), .3)
        d = np.maximum(d, -(np.linalg.norm(P - EYE(sg).astype(np.float32), axis=-1) - ER))
    pts = np.stack([tx, 0 * tx, tz], 1); rr = np.linspace(.70, .10, 10)
    for i in range(9):
        d = sm(d, cone(P, pts[i], pts[i + 1], rr[i], rr[i + 1]), .9 if i == 0 else .05)
    for s, sg in (('L', -1), ('R', 1)):
        h = LEG['h' + s]
        d = sm(d, ell(P, (-4.9, 2.05 * sg, 3.55), (2.55, 1.2, 2.15)), .45)
        d = sm(d, cone(P, h[0], h[1], 1.35, .85), .45)
        d = sm(d, cone(P, h[1], h[2], .9, .42), .3)
        d = sm(d, cone(P, h[2], h[3], .40, .36), .15)
        f = LEG['f' + s]
        d = sm(d, cone(P, f[0], f[1], 1.25, .75), .6)
        d = sm(d, cone(P, f[1], f[2], .68, .36), .25)
        d = sm(d, cone(P, f[2], f[3], .36, .3), .12)
        for k_ in ('h', 'f'):
            for r0, r1, b_, e_ in toes(k_ + s, sg):
                d = sm(d, cone(P, b_, e_, r0, r1), .06)
        d = sm(d, ell(P, (6.20, 1.22 * sg, 6.05), (.62, .50, .55)), .45)
    return d

def seg(V, a, b):
    a = np.array(a, float); b = np.array(b, float); d = b - a
    h = np.clip(((V - a) @ d) / max(d @ d, 1e-9), 0, 1)
    return np.linalg.norm(V - a - h[:, None] * d, axis=1)

def skin(V):
    D = np.full((len(V), len(B)), 99.)
    def s(n, a, b, r): D[:, IX[n]] = np.minimum(D[:, IX[n]], np.maximum(seg(V, a, b) - r, 0))
    s('pelvis', (-7.5, 0, 5), (-4.8, 0, 5.2), 2.7); s('spine', (-3.6, 0, 5.4), (.4, 0, 5.3), 2.7)
    s('chest', (1.2, 0, 5), (4, 0, 4.9), 2.2); s('neck', (4.8, 0, 4.9), (6.4, 0, 5), 1.8)
    s('head', (7.4, 0, 5.1), (12, 0, 4.3), 1.3); s('head', (6.7, -1.4, 6.4), (6.7, 1.4, 6.4), 1.3)
    for i in range(9): s(f'tail{i}', (tx[i], 0, tz[i]), (tx[i + 1], 0, tz[i + 1]), .4 if i else .5)
    for k, L in LEG.items():
        r = (1.2, .6, .35) if k[0] == 'h' else (.8, .5, .3)
        for i in range(3): s(f'{k}{i}', L[i], L[i + 1], r[i])
        e = np.array(L[3]); s(f'{k}2', L[3], e + [1.1, 0, -.1], .5)
    w = np.exp(-(D / .55) ** 2) + 1e-9 / (D + .01) ** 4
    J = np.argsort(-w, 1)[:, :4]; W = np.take_along_axis(w, J, 1); W /= W.sum(1, keepdims=True)
    def over(n, k):
        i = k > 1e-4; W[i, 0] += W[i, 3]; J[i, 3] = IX[n]; W[i] *= (1 - k[i])[:, None]; W[i, 3] = k[i]
    over('nose', .92 * ss(V[:, 0], 10.2, 11.5))
    return J, W

def rigid(p, n):
    m = len(p['V']); p['J'] = np.tile([IX[n], 0, 0, 0], (m, 1)); p['W'] = np.tile([1., 0, 0, 0], (m, 1)); return p

def ball(c, r, mat, n=20):
    a, b = np.meshgrid(np.linspace(0, 2 * np.pi, 2 * n + 1), np.linspace(0, np.pi, n + 1))
    N = np.stack([np.sin(b) * np.cos(a), np.sin(b) * np.sin(a), np.cos(b)], -1).reshape(-1, 3)
    m = 2 * n + 1
    i, j = np.meshgrid(np.arange(n), np.arange(2 * n), indexing='ij'); q = (i * m + j).ravel()
    F = np.concatenate([np.stack([q, q + 1, q + m], 1), np.stack([q + 1, q + m + 1, q + m], 1)])
    return orient(dict(V=np.array(c) + N * r, F=F, N=N, UV=np.zeros((len(N), 2)), mat=mat))

def inear(P):
    k = np.zeros(len(P), bool)
    for sg in (-1, 1):
        q = (P - [6.78, 1.56 * sg, 7.02]) @ (rot('z', .78 * sg) @ rot('x', -.42 * sg) @ rot('y', -.20))
        k |= (np.abs(q[:, 1]) < .62) & (q[:, 2] > -.95) & (q[:, 0] > -.45) & (q[:, 0] < .75)
    return k

def pinna(sg, hair_scale=1.0):
    """Full Teaser-v5 thin cupped ear: rolled helix, antihelix fold, concha bowl, dark canal, tragus + ear hair."""
    R = rot('z', .78 * sg) @ rot('x', -.42 * sg) @ rot('y', -.20); c = np.array([6.78, 1.56 * sg, 7.02])
    nr, na = 44, 96; rho = np.linspace(0, 1, nr); ph = np.linspace(0, 2 * np.pi, na + 1)
    Rh, Ph = np.meshgrid(rho, ph, indexing='ij'); fr = np.sign(R[0, 1])
    s_ = np.clip((Rh - .84) / .16, 0, 1); rr = np.where(Rh < .84, Rh, .84 + .16 * np.sin(s_ * 2.1))
    edge = 1 - .03 * np.sin(3 * Ph + sg) - (.16 * np.exp(-((Ph - 2.35) / .11) ** 2) if sg < 0 else 0)
    y = .95 * rr * edge * np.cos(Ph); z = 1.24 * rr * edge * np.sin(Ph); y = y * (.60 + .40 * ss(z, -1.5, .0))
    bowl = np.exp(-((y / .40) ** 2 + ((z + .22) / .42) ** 2)); can = np.exp(-(((y - fr * .05) / .16) ** 2 + ((z + .34) / .20) ** 2))
    x = .66 * rr ** 2 + .16 * (1 - np.cos(s_ * 2.1)) - .34 * bowl - .30 * can + .085 * np.exp(-((rr - .60) / .07) ** 2) * ss(z, -.45, .15) + .022 * np.sin(rr * 34) * ss(rr, .35, .6) * (1 - ss(rr, .78, .86)) * ss(z, -.2, .5) - .20 * ss(z, .6, 1.45)
    I = np.stack([x, y, z], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(nr - 1), np.arange(na), indexing='ij'); q = (i * (na + 1) + j).ravel(); w = na + 1
    F = np.concatenate([np.stack([q, q + 1, q + w], 1), np.stack([q + 1, q + w + 1, q + w], 1)])
    N = vnormals(I, F); N *= np.sign(N[:, :1] + 1e-9)
    G2 = I.reshape(nr, w, 3); NG = N.reshape(nr, w, 3); NG[:, 0] = NG[:, -1] = norm(NG[:, 0] + NG[:, -1]); NG[0] = norm(NG[0].mean(0)); N = NG.reshape(-1, 3)
    th = (.035 + .09 * (1 - Rh)).reshape(-1, 1); O = I - N * th; dk = (np.clip(can * 1.1 + .35 * bowl, 0, 1)).reshape(-1)
    mk = lambda V_, N_, s0: orient(dict(V=V_ @ R.T + c, F=F, N=N_ @ R.T, UV=np.stack([dk if s0 == 0 else 0 * dk, np.full(len(I), s0)], 1), UV1=np.stack([y.ravel() * .4, z.ravel() * .4], 1), mat='RatEar'))
    e0 = (nr - 1) * w + np.arange(na); m = len(I)
    rimF = np.concatenate([np.stack([e0, e0 + 1, e0 + m], 1), np.stack([e0 + 1, e0 + 1 + m, e0 + m], 1)])
    VV = np.r_[I, O] @ R.T + c; NN = norm(np.stack([0 * y, y, z], -1).reshape(-1, 3) + 1e-6); NN = np.r_[NN, NN] @ R.T
    rimP = orient(dict(V=VV, F=rimF, N=NN, UV=np.stack([np.zeros(2 * m), np.full(2 * m, .5)], 1), UV1=np.zeros((2 * m, 2)), mat='RatEar'))
    tg = ball((0, 0, 0), 1, 'RatEar', 14); tg['V'] = tg['V'] * [.13, .14, .27] @ R.T + np.array([.16, fr * .36, -.50]) @ R.T + c
    tg['N'] = norm(tg['N'] / [.13, .14, .27]) @ R.T; tg['UV'] = np.tile([.05, 0.], (len(tg['V']), 1)); tg['UV1'] = tg['V'][:, 1:] * .4
    b = 'earL' if sg < 0 else 'earR'
    ear = rigid(merge([mk(I, N, 0), mk(O, -N, 1), rimP, tg]), b)
    hs = []
    for V_, N_, cnt, ln, lf, ba in ((O, -N, int(4800 * hair_scale), .17, .22, 0.), (I, N, int(1400 * hair_scale), .13, .45, .9)):
        if cnt < 10: continue
        k = rng.integers(0, len(I), cnt * 3); r_ = Rh.ravel()[k]
        k = k[(rng.random(len(k)) < np.clip(r_ * 1.2, 0, 1)) & ((ba == 0) | (r_ > .55)) & (z.ravel()[k] > -1.25)][:cnt]; n_ = len(k)
        p_ = V_[k] + rng.normal(0, .012, (n_, 3)); nn = N_[k]
        fw = np.stack([0 * k, .55 * y.ravel()[k], .5 + z.ravel()[k] * .5], 1) + rng.normal(0, .22, (n_, 3))
        fw = norm(fw - nn * (fw * nn).sum(1, keepdims=True)); dd = norm(fw + nn * lf); L_ = ln * rng.uniform(.6, 1.3, n_)[:, None]
        sd_ = norm(np.cross(dd, nn)) * .0075
        hs.append(orient(dict(V=np.stack([p_ - sd_, p_ + sd_, p_ + dd * L_], 1).reshape(-1, 3) @ R.T + c,
                              F=np.arange(n_)[:, None] * 3 + [0, 1, 2], N=np.repeat(nn, 3, 0) @ R.T,
                              UV=np.stack([np.tile([.15, .15, .9], n_), np.repeat(rng.random(n_) * .7, 3)], 1),
                              UV1=np.tile([ba, 0.], (3 * n_, 1)), mat='RatFur')))
    return ear, (rigid(merge(hs), b) if hs else None)

def build_rat(n_fur=96000, voxel=0.088, hair_scale=1.0):
    m = march(body, (-29.5, -4.6, -.1), (12.9, 4.6, 8.6), voxel)
    V, F, N = m['V'], m['F'], m['N']; J, W = skin(V)
    tail = (np.where((J >= IX['tail0']) & (J <= IX['tail8']), W, 0)).sum(1)
    paw = np.clip((1.35 - V[:, 2]) / .5, 0, 1) * (V[:, 0] > -7.6) * (np.abs(V[:, 1]) > .9)
    bare = np.clip(np.maximum(np.where(V[:, 0] < -9.6, 1, tail ** 3 * .8), paw), 0, 1)
    belly = np.clip((4.0 - V[:, 2]) / 3.0 + (-N[:, 2]) * .25, 0, 1) * (1 - bare)
    m.update(UV=np.stack([bare, np.where(V[:, 0] < -9.6, np.clip(.5 - N[:, 2] * .5, 0, 1) * .8, belly)], 1),
             UV1=np.stack([V[:, 0] * .1, V[:, 1] * .1 + V[:, 2] * .13], 1), J=J, W=W, mat='RatBody')
    prims = [m]

    # Full Teaser-v5 2-segment curved & cKDTree-clumped fur blades!
    fa = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1) / 2
    face = np.clip((V[F[:, 0], 0] - 6) / 3, 0, 1); pr = fa * (1 - bare[F].mean(1)) ** 2 * (1 + 1.3 * face); pr /= pr.sum()
    n = n_fur; t = rng.choice(len(F), n, p=pr); u = rng.random((n, 2)); fl = u.sum(1) > 1; u[fl] = 1 - u[fl]
    bc = np.stack([1 - u.sum(1), u[:, 0], u[:, 1]], 1)
    P = (V[F[t]] * bc[..., None]).sum(1); Nn = norm((N[F[t]] * bc[..., None]).sum(1)); src = F[t][np.arange(n), bc.argmax(1)]
    hx = np.clip((P[:, 0] - 5.5) / 5.5, 0, 1); L = (.95 - .78 * hx ** .7) * rng.uniform(.7, 1.2, n)
    guard = rng.random(n) < .05; L[guard] *= 1.45
    L *= np.where(P[:, 2] < 2.2, .5, 1) * (1 - .7 * bare[src])
    ed = np.min([np.linalg.norm(P - EYE(sg), axis=1) for sg in (-1, 1)], 0)
    L *= np.clip((ed - ER) / .65, .26, 1); nd = np.linalg.norm(P - NC, axis=1); L *= np.clip((nd - .1) / 1.6, .24, 1)
    flow = np.stack([-np.ones(n), np.sign(P[:, 1]) * .12 * np.ones(n), -.35 * np.ones(n)], 1) + rng.normal(0, .16, (n, 3))
    flow = norm(flow - Nn * (flow * Nn).sum(1, keepdims=True))
    lift = np.where(guard, .42, .26) + rng.normal(0, .06, n)
    d1 = norm(flow + Nn * (lift + .22)[:, None]); d2 = norm(flow + Nn * (lift - .12)[:, None] + [0, 0, -.12])
    M = P + d1 * L[:, None] * .5; T = M + d2 * L[:, None] * .5
    g = rng.choice(n, min(5200, n // 4), replace=False); _, ni = cKDTree(P[g]).query(P)
    cl = (rng.uniform(.25, .72, n) * (1 - .6 * hx))[:, None]
    T = T * (1 - cl) + T[g[ni]] * cl; M = M * (1 - cl * .35) + M[g[ni]] * cl * .35
    keep = (ed > ER + .05) & (nd > .21) & ~inear(P)
    w = keep * np.where(guard, .018, .0225) * rng.uniform(.8, 1.3, n) * (1 - .45 * hx)
    side = norm(np.cross(d1, Nn)) * w[:, None]
    Vv = np.stack([P - Nn * .02 - side, P - Nn * .02 + side, M - side * .75, M + side * .75, T], 1).reshape(-1, 3)
    o = np.arange(n)[:, None] * 5; Fv = np.concatenate([o + [0, 1, 2], o + [1, 3, 2], o + [2, 3, 4]])
    NN = np.repeat(norm(Nn * .8 + d1 * .15), 5, 0); rnd = rng.random(n); by = belly[src]
    UV = np.stack([np.tile([0, 0, .5, .5, 1.], n), np.repeat(rnd, 5)], 1)
    UV1 = np.stack([np.repeat(by, 5), np.repeat(guard * 1., 5)], 1)
    prims.append(orient(dict(V=Vv, F=Fv, N=NN, UV=UV, UV1=UV1, J=np.repeat(J[src], 5, 0), W=np.repeat(W[src], 5, 0), mat='RatFur')))

    # Eyes (with corneal bulge), furry spherical eyelids, lid rims, sculpted SDF nose, claws, whiskers, teeth
    ex = []; ld = []; rim = []
    for sg in (-1, 1):
        e = ball(EYE(sg), ER, 'RatEye', 36); ax = EAX(sg); n_ = e['N']
        u1 = norm(np.cross(ax, [0, 0, 1.])); u2 = np.cross(ax, u1)
        an = np.arccos(np.clip(n_ @ ax, -1, 1)); ph = np.arctan2(n_ @ u2, n_ @ u1)
        e['UV'] = np.stack([.5 + .5 * an / np.pi * 2 * np.cos(ph) * .5, .5 + .5 * an / np.pi * 2 * np.sin(ph) * .5], 1)
        e['V'] = e['V'] + ax * (.030 * np.exp(-(an / .55) ** 2))[:, None]
        ex.append(rigid(e, 'eyeL' if sg < 0 else 'eyeR'))
        up = np.array([0, 0, 1.]) - ax * ax[2]; up /= np.linalg.norm(up)
        for nm, d_ in (('lid', 1), ('llo', -1)):
            th = EL + 1.35; cx = np.cos(th) * ax + np.sin(th) * up * d_; e1 = np.cross(ax, up); e2 = np.cross(cx, e1)
            g1, g2 = np.meshgrid(np.linspace(.02, 1.35, 26), np.linspace(0, 2 * np.pi, 55), indexing='ij')
            N_ = (np.cos(g1)[..., None] * cx + np.sin(g1)[..., None] * (np.cos(g2)[..., None] * e1 + np.sin(g2)[..., None] * e2)).reshape(-1, 3)
            i_, j_ = np.meshgrid(np.arange(25), np.arange(54), indexing='ij'); q_ = (i_ * 55 + j_).ravel()
            n0 = nm + ('L' if sg < 0 else 'R')
            c = orient(dict(V=EYE(sg) + N_ * (ER + .055), F=np.concatenate([np.stack([q_, q_ + 1, q_ + 55], 1), np.stack([q_ + 1, q_ + 56, q_ + 55], 1)]), N=N_, UV=np.zeros((len(N_), 2)), mat='RatLid'))
            ld.append(rigid(c, n0))
            rim.append(rigid(tube(EYE(sg) + N_[-55:] * (ER + .045), .034, 7, 'RatLidEdge', False), n0))
        a_ = np.linspace(0, 2 * np.pi, 41); o1 = norm(np.array([1, 0, -.12]) - ax * (np.array([1, 0, -.12]) @ ax))
        o2 = np.cross(ax, o1) * (1 if np.cross(ax, o1)[2] > 0 else -1)
        pt = np.array([EYE(sg) + ER * (np.cos(EL * (1 + .10 * np.cos(q))) * ax + np.sin(EL * (1 + .10 * np.cos(q))) * (np.cos(q) * o1 + np.sin(q) * o2 * .88)) for q in a_])
        rim.append(rigid(tube(pt, .040 + .010 * np.sin(a_) ** 2, 7, 'RatLid', False), 'head'))
    prims.append(merge(ld + [r_ for r_ in rim if r_['mat'] == 'RatLid']))
    prims.append(merge([r_ for r_ in rim if r_['mat'] == 'RatLidEdge']))

    # Short fur on eyelids
    Z = []
    for k_, p_ in enumerate(ld):
        sg = -1 if k_ < 2 else 1; hx_ = np.cross(EAX(sg), [0, 0, 1.]); hx_ /= np.linalg.norm(hx_); fl_ = -hx_ * np.sign(hx_[0])
        v_, f_ = p_['V'], p_['F']; ar = np.linalg.norm(np.cross(v_[f_[:, 1]] - v_[f_[:, 0]], v_[f_[:, 2]] - v_[f_[:, 0]]), axis=1)
        m_cnt = max(400, int(2400 * hair_scale)); t = rng.choice(len(f_), m_cnt, p=ar / ar.sum()); bc = rng.dirichlet((1, 1, 1), m_cnt)
        q = (v_[f_[t]] * bc[..., None]).sum(1); nn = norm(q - EYE(sg))
        dd = norm(fl_ - nn * (nn @ fl_)[:, None] + nn * .16 + rng.normal(0, .14, (m_cnt, 3)))
        sd = norm(np.cross(dd, nn)) * .012; LL = rng.uniform(.18, .32, m_cnt)[:, None]
        VV = np.stack([q - sd, q + sd, q + dd * LL], 1).reshape(-1, 3); o = np.arange(m_cnt)[:, None] * 3
        Z.append(rigid(orient(dict(V=VV, F=o + [0, 1, 2], N=np.repeat(nn, 3, 0), UV=np.stack([np.tile([.15, .15, 1.], m_cnt), np.repeat(rng.random(m_cnt) * .7, 3)], 1), UV1=np.tile([.0, 0.], (3 * m_cnt, 1)), mat='RatFur')), B[p_['J'][0, 0]]))

    # Sculpted SDF rhinarium nose with carved comma-slit nostrils!
    def nose_sdf(P):
        d = ell(P, (11.98, 0, 4.34), (.27, .37, .26)); d = sm(d, ell(P, (12.02, 0, 4.22), (.2, .16, .24)), .1)
        for sg in (-1, 1):
            d = sm(d, ell(P, (11.98, .22 * sg, 4.28), (.23, .17, .19)), .07)
            d = np.maximum(d, -ell(P, (12.17, .235 * sg, 4.31), (.13, .055, .085), rot('x', .5 * sg)))
        return np.maximum(d, -(np.hypot(P[..., 1], P[..., 0] - 12.27) - .045))
    no = march(nose_sdf, (11.5, -.6, 3.8), (12.5, .6, 4.8), .024)
    no['mat'] = 'RatNose'; no['UV'] = no['V'][:, 1:] * 1.2; q_ = no['V'] - [11.98, 0, 4.32]
    no['UV1'] = np.stack([np.clip(np.hypot(q_[:, 1], q_[:, 2]) / .36 - (q_[:, 0]) * 1.5, 0, 1), 0 * q_[:, 0]], 1)
    no['V'] = q_ * [.72, .62, .66] + NC
    prims.append(rigid(no, 'nose'))

    cl = []
    for k, L in LEG.items():
        for q, dr in toes(k, 1 if k[1] == 'R' else -1, True):
            cl.append(rigid(tube([q - dr * .03, q + dr * .13 + [0, 0, .03], q + dr * .27 - [0, 0, .05]], [.062, .046, .008], 7, 'RatClaw', False), k + '2'))
    prims.append(merge(cl))

    # Tail bristles & paw hair
    tl = (V[:, 0] < -9.6) * 1.; pw = paw * (V[:, 2] > .35)
    for mk, cnt, ln, lf, fwv in ((tl, int(4200 * hair_scale), .22, .22, (-1., 0, .0)), (pw, int(2800 * hair_scale), .20, .3, (1., 0, -.3))):
        if cnt < 20: continue
        p_ = fa * mk[F].mean(1); t = rng.choice(len(F), cnt, p=p_ / p_.sum()); u = rng.random((cnt, 2)); fl = u.sum(1) > 1; u[fl] = 1 - u[fl]
        bc = np.stack([1 - u.sum(1), u[:, 0], u[:, 1]], 1); q = (V[F[t]] * bc[..., None]).sum(1)
        nn = norm((N[F[t]] * bc[..., None]).sum(1)); sr = F[t][np.arange(cnt), bc.argmax(1)]
        fw = np.tile(fwv, (cnt, 1)); fw = norm(fw - nn * (fw * nn).sum(1, keepdims=True) + rng.normal(0, .2, (cnt, 3)))
        dd = norm(fw + nn * lf); LL = ln * rng.uniform(.6, 1.3, cnt)[:, None]; sd = norm(np.cross(dd, nn)) * .0085
        VV = np.stack([q - sd, q + sd, q + dd * LL], 1).reshape(-1, 3); o = np.arange(cnt)[:, None] * 3
        Z.append(orient(dict(V=VV, F=o + [0, 1, 2], N=np.repeat(nn, 3, 0), UV=np.stack([np.tile([.2, .2, 1.], cnt), np.repeat(rng.random(cnt) * .7, 3)], 1), UV1=np.tile([.55, 0.], (3 * cnt, 1)), J=np.repeat(J[sr], 3, 0), W=np.repeat(W[sr], 3, 0), mat='RatFur')))

    for sg in (-1, 1):
        E_, H_ = pinna(sg, hair_scale); prims.append(E_)
        if H_ is not None: Z.append(H_)
    prims[1] = merge([prims[1]] + Z)
    prims.append(merge(ex))

    wh = []
    for sg in (-1, 1):
        for r in range(5):
            for c in range(4):
                s = np.linspace(0, 1, 16)
                q = np.array([WK(sg, c, r, rng.uniform(2.9, 5.4), rng.normal(0, .09))(x) for x in s])
                p = tube(q, .0092 * (1 - .88 * s) * (1.2 - .06 * c), 5, 'RatWhisker', False)
                k = ss(np.linalg.norm(p['V'] - q[0], axis=1) / max(np.linalg.norm(q[-1] - q[0]), 1e-4), .15, .70)
                nm = 'L' if sg < 0 else 'R'
                p['J'] = np.tile([IX[f'w{nm}{c}a'], IX[f'w{nm}{c}b'], 0, 0], (len(k), 1))
                p['W'] = np.stack([1 - k, k, 0 * k, 0 * k], 1)
                wh.append(p)
    prims.append(merge(wh))
    prims.append(merge([rigid(box((11.15, .1 * sg, 3.83), (.06, .085, .22), 'RatTooth'), 'nose') for sg in (-1, 1)]))
    return prims

# ---------- In-Place Biomechanical Gameplay Animation Generator ----------
FPS = 30
def align(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); v = np.cross(a, b); c = a @ b
    if c < -.9999: return -np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)

def perform_inplace(T, ctl):
    n = int(round(T * FPS))
    out = []
    for f in range(n + 1):
        u = f / max(n, 1)
        t = u * T
        c = dict(cycles=0, v=0., stride=12., duty=.60, crouch=0., pitch=0., hyaw=0., sniff=.45,
                 bd=0., tr=0., ear=.1, wh=.5, wf=.15, upright=0., curl=0., fold=0., jump=0., gnaw=0., lunge=0., sq=0., splay=0., stretch=0.)
        c.update(ctl(u, t))
        v = c['v']; mv = np.clip(v / 14.0, 0, 1); bd = c['bd']; tr = c['tr']
        ph = (u * c['cycles']) if c['cycles'] > 0 else 0.0
        w = 2 * np.pi * ph
        wb = w + 2 * np.pi * .54
        br = np.sin(2 * np.pi * u * max(1, round(T * 1.2))) * .11 * (1 - mv)
        upr = c['upright']; crl = c['curl']; jmp = c['jump']; gnw = c['gnaw']; lng = c['lunge']

        def off(X):
            X6 = (X + 1) / 6.0
            if upr > 0.01:
                dx = -upr * max(0.0, X + 5.5) * 0.55
                dz = upr * max(0.0, X + 5.5) * 0.65
                return np.array([dx, 0.0, dz + br])
            if jmp > 0.01:
                return np.array([jmp * X6 * 1.4, 0.0, jmp * (1.8 + 0.55 * X6)])
            return np.array([
                c['stretch'] * X6 - bd * .55 * np.cos(wb) * X6 + lng * 2.2 * np.sin(np.pi * u),
                (1 - .8 * bd) * mv * .35 * np.sin(w + X * .28) + crl * (X + 5.0) * .24,
                bd * (.45 + .55 * np.cos(wb - 2 * np.pi * .46) + .95 * np.cos(wb) * (1 - X6 * X6) + 1.0 * X6 * np.cos(wb - 2 * np.pi * .32))
                + (1 - bd) * mv * (.14 + .12 * tr) * np.cos(2 * w + X * .32) + br - c['crouch'] * 1.65 - crl * 0.45
            ])

        def bR(X):
            if upr > 0.01: return rot('y', -upr * 0.88)
            if crl > 0.01: return rot('z', crl * (X + 6.0) * 0.16) @ rot('y', crl * 0.18)
            d = off(X + .5) - off(X - .5)
            return rot('z', d[1] * 1.2) @ rot('y', -d[2] - jmp * 0.12) @ rot('x', mv * .08 * np.sin(w + X * .30 + .6))

        G = {'root': (np.eye(3), np.zeros(3))}
        for b in ('pelvis', 'spine', 'chest'):
            r = POS[b]; G[b] = (bR(r[0]), r + off(r[0]))

        R0, p0 = G['chest'][0], G['chest'][1] + G['chest'][0] @ (POS['neck'] - POS['chest'])
        sn = c['sniff']
        gnaw_bob = gnw * (0.22 * np.sin(2 * np.pi * u * 6.0))
        bob = sn * (.06 * np.sin(2 * np.pi * u * 5.0)) + gnaw_bob
        RN = R0 @ rot('z', c['hyaw'] * .45) @ rot('y', c['pitch'] * .45 + bob * .35 + upr * 0.45)
        G['neck'] = (RN, p0)
        ph_ = p0 + RN @ (POS['head'] - POS['neck'])
        RH = RN @ rot('z', c['hyaw'] * .55) @ rot('y', c['pitch'] * .55 + bob + upr * 0.35)
        G['head'] = (RH, ph_)
        G['dangle'] = (RH, ph_ + RH @ (POS['dangle'] - POS['head']))

        PH = lambda b: ph_ + RH @ (POS[b] - POS['head'])
        bl = 1.0 if (0.45 < u < 0.51 and c['cycles'] == 0) else 0.0
        for sd_, sg in (('L', -1), ('R', 1)):
            sq = np.clip(c['sq'] + crl * 0.96, 0, 1)
            ax = EAX(sg); hx = np.cross(ax, [0, 0, 1.]); hx /= np.linalg.norm(hx)
            K = np.array([[0, -hx[2], hx[1]], [hx[2], 0, -hx[0]], [-hx[1], hx[0], 0]])
            ro = lambda M, a: np.eye(3) + np.sin(a) * M + (1 - np.cos(a)) * M @ M
            u_ = max(bl, sq * (.42 + .56 * sq ** 4)); l_ = max(bl, min(1, sq * 1.05))
            G['lid' + sd_] = (RH @ ro(K, -(1.24 * u_ + .13 * (1 - u_))), PH('lid' + sd_))
            G['llo' + sd_] = (RH @ ro(K, .62 * l_ - .03), PH('llo' + sd_))
            cl_ = ss(.5 * (u_ + l_), .45, 1.); bk_ = -RH @ ax * .075 * cl_
            G['eye' + sd_] = (RH, PH('eye' + sd_) + bk_)
            for q_ in ('lid', 'llo'): G[q_ + sd_] = (G[q_ + sd_][0], G[q_ + sd_][1] + bk_)
            ea = c['ear']
            G['ear' + sd_] = (RH @ rot('z', -sg * (.28 * ea + .10 * np.sin(2 * np.pi * u * 2 + sg))) @ rot('y', .22 * ea - 1.2 * c['fold']), PH('ear' + sd_))

        wp = 2 * np.pi * u * max(4, round(T * 6))
        NR = RH @ rot('y', sn * .09 * np.sin(wp)) @ rot('z', .05 * sn * np.sin(wp * .5))
        pn = PH('nose'); G['nose'] = (NR, pn)
        en = c['wh']
        for sd_, sg in (('L', -1), ('R', 1)):
            for q_ in range(4):
                p_ = wp - q_ * .38 + (sg > 0) * .35
                fw = .38 * c['wf'] + .26 * en * np.sin(p_)
                Ra = NR @ rot('z', -sg * fw)
                pa = pn + NR @ (POS[f'w{sd_}{q_}a'] - POS['nose'])
                G[f'w{sd_}{q_}a'] = (Ra, pa)
                G[f'w{sd_}{q_}b'] = (Ra @ rot('z', -sg * .18 * en * np.sin(p_ - 1.0)), pa + Ra @ (POS[f'w{sd_}{q_}b'] - POS[f'w{sd_}{q_}a']))

        Rt, pt = G['pelvis']; prev = pt + Rt @ (POS['tail0'] - POS['pelvis'])
        for i in range(9):
            amp = .06 + .12 * mv
            a = crl * (0.34 * (i + 1)) + amp * (i * .18 + .4) * np.sin(w - i * .45 + 2 * np.pi * u * (1 - mv))
            r = POS[f'tail{i}']; e = np.array([tx[i + 1], 0, tz[i + 1]]) - r
            pitch_t = bd * (.22 + .26 * np.cos(wb - .6 - i * .38)) + jmp * (-0.35 + i * 0.08) + upr * (-0.15)
            Rz = rot('z', a) @ rot('y', pitch_t)
            G[f'tail{i}'] = (Rz, prev.copy()); prev = prev + Rz @ e
            prev[2] = max(prev[2], .22)

        for k, L in LEG.items():
            L = [np.array(q) for q in L]
            is_fore = (k[0] == 'f')
            sg = -1 if k[1] == 'L' else 1
            Rb, pb = G['chest' if is_fore else 'pelvis']
            hip = pb + Rb @ (L[0] - POS['chest' if is_fore else 'pelvis'])

            if crl > 0.01:
                # True tucked sleeping huddle pose: paws tucked snug beneath warm belly & chin!
                toe = hip + (np.array([1.8, -0.5 * sg, -1.3]) if is_fore else np.array([1.6, -0.6 * sg, -1.6]))
                RF = rot('y', 0.25)
            elif upr > 0.01 and is_fore:
                flut = np.sin(2 * np.pi * u * 3.0 + (0 if sg < 0 else np.pi)) * 1.1
                toe = hip + np.array([3.6 + flut * .5, sg * 0.5, 0.2 + flut * .6])
                RF = rot('y', -0.7)
            elif jmp > 0.01:
                toe = np.array(L[3]) + (np.array([2.6, 0, 1.4]) if is_fore else np.array([-3.4, 0, 0.8]))
                RF = rot('y', -0.5 if is_fore else 0.7)
            elif gnw > 0.01 and is_fore:
                toe = np.array(L[3]) + np.array([1.8, 0, 1.2 + 0.3 * np.sin(2 * np.pi * u * 6.0)])
                RF = rot('y', -0.3)
            else:
                o3 = dict(hL=(0, 0, 0), fR=(.85, .96, .50), hR=(.50, .50, .07), fL=(.35, .46, .58))[k]
                q = (ph + .54 + (o3[0] * (1 - tr) + o3[1] * tr) * (1 - bd) + o3[2] * bd) % 1.0
                du = c['duty']; A = c['stride'] * du * mv * (1 - (.28 if is_fore else .10) * bd)
                if q < du:
                    dx = A * (.5 - q / du); dz = 0.0; pt_ = (.55 if not is_fore else .25) * mv * ss(q / du, .55, 1.0)
                else:
                    s = (q - du) / max(1e-4, 1 - du); e_ = s * s * (3 - 2 * s)
                    dx = A * (e_ - .5); dz = (.9 + .8 * tr) * np.sin(np.pi * s) * mv
                    pt_ = ((.55 if not is_fore else .25) * (1 - ss(s, .15, .8))) * mv
                RF = rot('z', sg * .5 * c['splay']) @ rot('y', pt_)
                toe = np.array(L[3]) + np.array([dx + c['splay'] * (.9 if is_fore else -.7), sg * c['splay'] * (1.0 if is_fore else 1.25), dz * (1 - .35 * c['splay'])])

            ank = toe + RF @ (L[2] - L[3])
            l1 = np.linalg.norm(L[1] - L[0]); l2 = np.linalg.norm(L[2] - L[1])
            d = ank - hip; D = max(np.linalg.norm(d), 1e-5); Dc = np.clip(D, abs(l1 - l2) + .05, (l1 + l2) * .995)
            u_ = d / D; ank2 = hip + u_ * Dc
            ca = np.clip((l1 * l1 + Dc * Dc - l2 * l2) / (2 * l1 * Dc), -1.0, 1.0)
            pole = np.array([1. if not is_fore else -1., .35 * np.sign(L[0][1]), .1])
            pole -= u_ * (pole @ u_); pole /= max(np.linalg.norm(pole), 1e-5)
            kn = hip + u_ * l1 * ca + pole * l1 * np.sqrt(max(0, 1 - ca * ca))
            G[k + '0'] = (align(L[1] - L[0], kn - hip), hip)
            G[k + '1'] = (align(L[2] - L[1], ank2 - kn), kn)
            G[k + '2'] = (RF, ank2)

        out.append([(G[b][0], G[b][1]) for b in B])
    return out

C = np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]], float)
def quat(R):
    from scipy.spatial.transform import Rotation
    return Rotation.from_matrix(R).as_quat()

def write_skinned(path, mesh_name, prims, clips):
    g = GLB(); sk = [g.prim(p) for p in prims]; nb = len(B); nodes = []
    for b in B:
        t = POS[b] - (POS[PAR[b]] if PAR[b] else 0)
        d = dict(name=b, translation=(ueg(t) * S / 100.0).tolist(), children=[IX[c] for c in B if PAR[c] == b])
        if not d['children']: d.pop('children')
        nodes.append(d)
    ibm = np.tile(np.eye(4), (nb, 1, 1)); ibm[:, :3, 3] = -ueg(np.array([POS[b] for b in B])) * S / 100.0
    g.j['meshes'] = [dict(name=mesh_name, primitives=sk)]
    nodes.append(dict(name=mesh_name + 'Node', mesh=0, skin=0)); g.j['nodes'] = nodes; g.j['scenes'][0]['nodes'] = [0, nb]
    g.j['skins'] = [dict(joints=list(range(nb)), skeleton=0, inverseBindMatrices=g.acc(ibm.transpose(0, 2, 1).reshape(nb, 16), 'MAT4', 5126))]
    g.j['animations'] = []
    for nm, fr in clips.items():
        tt = g.acc(np.arange(len(fr)) / FPS, 'SCALAR', 5126, mm=True); ch = []; sa = []
        for b in B:
            i = IX[b]; Rw = np.array([f[i][0] for f in fr]); pw = np.array([f[i][1] for f in fr])
            if PAR[b]:
                j = IX[PAR[b]]; Rp = np.array([f[j][0] for f in fr]); pp = np.array([f[j][1] for f in fr])
                Rl = Rp.transpose(0, 2, 1) @ Rw; pl = np.einsum('nji,nj->ni', Rp, pw - pp)
            else:
                Rl, pl = Rw, pw
            q = quat(C @ Rl @ C)
            for k in range(1, len(q)):
                if q[k] @ q[k - 1] < 0: q[k] = -q[k]
            for pth, a, ty in (('translation', ueg(pl) * S / 100.0, 'VEC3'), ('rotation', q, 'VEC4')):
                sa.append(dict(input=tt, output=g.acc(a, ty, 5126), interpolation='LINEAR'))
                ch.append(dict(sampler=len(sa) - 1, target=dict(node=i, path=pth)))
        g.j['animations'].append(dict(name=nm, channels=ch, samplers=sa))
    g.save(path)

def generate_clips():
    c = {}
    c['Idle'] = perform_inplace(2.0, lambda u, t: dict(v=0, crouch=.22, pitch=.05 * np.sin(2 * np.pi * u), hyaw=.18 * np.sin(2 * np.pi * u), sniff=.7, wh=.65, ear=.2))
    c['Sniff'] = perform_inplace(1.6, lambda u, t: dict(v=0, crouch=.08, pitch=-.28 + .08 * np.sin(2 * np.pi * u * 2), hyaw=.38 * np.sin(2 * np.pi * u), sniff=1.4, wh=1.1, wf=.65, ear=.75))
    c['Walk'] = perform_inplace(0.9, lambda u, t: dict(cycles=2, v=24, stride=10.0, duty=.70, crouch=.28, pitch=.08, sniff=.55, wh=.5, ear=.15))
    c['Trot'] = perform_inplace(0.7, lambda u, t: dict(cycles=3, v=64, stride=13.5, duty=.52, tr=1.0, crouch=.20, pitch=.03, sniff=.25, wh=.35, ear=-.25))
    c['Gallop'] = perform_inplace(0.6, lambda u, t: dict(cycles=3, v=110, stride=18.0, duty=.44, tr=1.0, bd=.65, crouch=.14, pitch=-.03, sniff=.1, wh=.3, ear=-.55))
    c['Bound'] = perform_inplace(0.55, lambda u, t: dict(cycles=3, v=155, stride=22.0, duty=.38, tr=1.0, bd=1.0, crouch=.08, pitch=-.06, sniff=.05, wh=.25, ear=-.75))
    c['FlattenIdle'] = perform_inplace(1.6, lambda u, t: dict(v=0, crouch=1.42 + .03 * np.sin(2 * np.pi * u), pitch=.02 + .03 * np.sin(2 * np.pi * u), hyaw=.16 * np.sin(2 * np.pi * u), ear=-.85, fold=.8, wh=.6, wf=.1, sniff=.6, sq=.12, splay=1., stretch=.55))
    c['FlattenCrawl'] = perform_inplace(0.9, lambda u, t: dict(cycles=2, v=22, stride=9.0, duty=.72, crouch=1.42, pitch=.02, ear=-.85, fold=.8, wh=.55, wf=.2, sniff=.4, splay=1., stretch=.55))
    c['Climb'] = perform_inplace(0.8, lambda u, t: dict(cycles=2, v=22, stride=9.5, duty=.66, tr=.6, crouch=.62, pitch=-.12, sniff=.3, wh=.5, wf=.3, ear=-.1, splay=.65, stretch=.4))
    c['ClimbIdle'] = perform_inplace(2.4, lambda u, t: dict(v=0, crouch=.72, pitch=-.20 + .10 * np.sin(2 * np.pi * u * 2), hyaw=.42 * np.sin(2 * np.pi * u), sniff=1.1, wh=.9, wf=.4, ear=.3, splay=.75, stretch=.4))
    c['Jump'] = perform_inplace(0.8, lambda u, t: dict(v=0, jump=1.0, crouch=0, pitch=-.18, ear=-.6, wh=.4, sniff=.1))
    c['Gnaw'] = perform_inplace(0.9, lambda u, t: dict(v=0, gnaw=1.0, crouch=.45, pitch=.26, ear=-.3, wh=.6, sniff=.8))
    c['BoxGuard'] = perform_inplace(1.2, lambda u, t: dict(v=0, upright=1.0, ear=.6, wh=.8, wf=.5, sniff=.5))
    c['LungeBite'] = perform_inplace(0.45, lambda u, t: dict(v=0, lunge=1.0, crouch=.35, pitch=-.15, ear=-.8, wh=.9, wf=.7))
    c['Drink'] = perform_inplace(1.2, lambda u, t: dict(v=0, crouch=.55, pitch=.42 + .06 * np.sin(2 * np.pi * u * 4), ear=.2, wh=.4, sniff=.5))
    c['CurlRest'] = perform_inplace(2.4, lambda u, t: dict(v=0, curl=1.0, crouch=.85, pitch=.28, ear=-.45, wh=.12, sniff=.10, sq=1.0))
    return c

if __name__ == '__main__':
    print("Building full Teaser-v5 5x Hero Rat (96k curved clumped fur ribbons) + 14 clips...")
    P_hero = build_rat(n_fur=96000, voxel=0.088, hair_scale=1.0)
    cl = generate_clips()
    write_skinned(os.path.join(OUT, 'RatPlayable.glb'), 'RatPlayable', P_hero, cl)

    print("Building lightweight sleeping sibling rat (22k fur ribbons)...")
    P_sib = build_rat(n_fur=22000, voxel=0.11, hair_scale=0.35)
    write_skinned(os.path.join(OUT, 'RatSibling.glb'), 'RatSibling', P_sib, {'Sleep': cl['CurlRest']})
    print("DONE hero verts:", sum(len(p['V']) for p in P_hero), "sibling verts:", sum(len(p['V']) for p in P_sib))
