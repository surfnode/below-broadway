"""Skinned people for the prologue: two EMTs and the stock worker.

Each person gets one baked performance. A footstep planner lays footprints along a path first, then the legs are solved
to those prints with IK, so a planted foot cannot slide. Gait shape (heel strike, roll, toe-off, pelvis dip/yaw/roll)
follows the curves used for the teaser's walker. Units: cm, UE axes (x forward, y right, z up)."""
import os, sys, json, numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import map_coordinates, gaussian_filter1d
from scipy.optimize import least_squares
from common_1x import *
from set_dressing import read_prims, OUT, place, rev

FPS = 30
ss = lambda x, a=0., b=1.: (lambda u: u * u * (3 - 2 * u))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
_lat = np.random.default_rng(3).normal(size=(48, 48, 48)).astype(np.float32)
def noise3(P, size, seed=0.):
    """Smooth 3D value noise, about unit variance; size may be per-axis."""
    q = np.moveaxis(np.asarray(P, np.float32) / np.asarray(size, np.float32), -1, 0) + 17.3 * seed
    return map_coordinates(_lat, q, order=1, mode='grid-wrap') * 1.6
def align(a, b):
    a = norm(np.asarray(a, float)); b = norm(np.asarray(b, float)); v = np.cross(a, b); c = a @ b
    if c < -.9999: return np.diag([-1., 1, -1])
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)

# ------------------------------------------------------------------ head
def head_sdf(P, age=0., eyes_open=True):
    """Face looks +X, origin between the ears."""
    A = np.abs(P[..., 1]); Q = np.stack([P[..., 0], A, P[..., 2]], -1); x, z = P[..., 0], P[..., 2]
    sub = lambda d, e, k: -sm(-d, e, k)
    d = ell(P, (-1, 0, 3), (9.6, 7.6, 8.6)); d = sm(d, ell(P, (2.2, 0, -3), (6.6, 6.0, 8.2)), 3)
    d = sm(d, cone(Q, (.5, 4.2, -7), (6.2, 1.4, -10), 2.5, 1.8), 2.2); d = sm(d, ell(P, (7.3, 0, -10), (1.7, 2.0, 1.5)), 1.5)
    d = sm(d, ell(Q, (5.4, 4.2, -2.3), (2.4, 1.9, 1.5)), 1.6)
    d = sm(d, cone(Q, (8.0, .8, 2.1), (6.3, 4.6, 2.2), .95, .8), 1.4)
    d = sub(d, ell(Q, (9.3, 3.1, .1), (1.9, 1.8, 1.15)), .9)
    lid = ell(Q, (6.95, 3.1, 0), (1.55, 1.6, 1.5))
    if eyes_open: lid = np.maximum(lid, -ell(Q, (8.3, 3.1, -.12), (1.3, 1.3, .36)))
    else: lid = lid + .12 * np.exp(-((z + .55 + .1 * (A - 3.1) ** 2) / .1) ** 2) * (x > 7)
    d = sm(d, lid, .3)
    d = sm(d, cone(P, (8.5, 0, 1.4), (10.9, 0, -2.8), .75, 1.05), 1.); d = sm(d, ell(P, (11.1, 0, -3.1), (1.2, 1.25, 1.1)), .7)
    d = sm(d, ell(Q, (9.9, 1.25, -3.5), (1.1, .75, .8)), .5); d = sub(d, ell(Q, (10.7, .62, -4.25), (.6, .32, .42)), .2)
    d = sm(d, cone(Q, (9.45, 0, -5.9), (8.4, 2.3, -6.35), .55, .3), .5); d = sm(d, cone(Q, (9.35, 0, -7.0), (8.4, 2.1, -6.5), .68, .3), .5)
    d = d + .32 * np.exp(-((z + 6.42) / .16) ** 2) * ss(x, 7.2, 8.4) * ss(-A, -2.6, -1.9)
    e = ell(Q, (-1.2, 7.7, -1), (2.0, .75, 3.2)); d = sm(d, np.maximum(e, -ell(Q, (-.5, 8.4, -.8), (1.2, .55, 2.0))), .5)
    d = sm(d, cone(P, (-2, 0, -6), (-4.5, 0, -18), 5.3, 5.8), 2.2)
    if age:
        fr = ss(x, 4, 7)
        for k, zz in enumerate((4.1, 5.2, 6.4)): d = d + age * .13 * fr * np.exp(-((z - zz - .22 * np.sin(A * .9 + k)) / .17) ** 2)
        g = lambda a, b, w, h: h * age * np.exp(-(np.maximum(cone(Q, a, b, 0, 0), 0) / w) ** 2)
        d = d + g((9.7, 2.0, -3.4), (8.1, 3.5, -7.4), .32, .26) + g((8.1, 1.7, -1.5), (6.7, 4.3, -1.7), .28, .17)
        for dz in (-.7, 0, .7): d = d + g((5.9, 5.1, .1 + dz * .5), (4.3, 6.1, .2 + dz * 1.6), .15, .11)
        d = d + g((9.3, .55, 2.4), (9.0, .6, 3.5), .16, .14) + age * .07 * noise3(P, 1.1) + age * .05 * noise3(P, .5, 2)
    return d
def skin(m, L=None):
    """UV0 = (flush, stubble) masks from head-local coords, UV1 = pore mapping."""
    V = m['V'] if L is None else L; x, a, z = V[:, 0], np.abs(V[:, 1]), V[:, 2]; n = len(V)
    if L is None: r = np.full(n, .25); b = np.zeros(n)
    else:
        r = np.clip(np.exp(-((x - 11) ** 2 + a ** 2 + (z + 3) ** 2) / 5) + .7 * np.exp(-((x - 7) ** 2 + (a - 4) ** 2 + (z + 3) ** 2) / 9) + .8 * ss(a, 7.3, 8) + 1.1 * np.exp(-((x - 9) ** 2 / 3 + a ** 2 / 4 + (z + 6.5) ** 2 / .7)), 0, 1)
        b = ss(-z, 4.2, 6.2) * ss(x, -1, 2.5) * ss(-z, -99, -98) * ss(z, -13, -10.5) * (1 - np.exp(-((x - 9.2) ** 2 / 3 + a ** 2 / 4 + (z + 6.5) ** 2 / .8)))
    m.update(mat='Skin', UV=np.stack([r, b], 1), UV1=np.stack([m['V'][:, 0] + .5 * m['V'][:, 1], m['V'][:, 2] + .5 * m['V'][:, 1]], 1) * .09); return m
def strands(rng, V, N, w, n, L, wid, flow, mat, lift=.45, curl=.3):
    """Tapered hair ribbons rooted on a surface; w = per-vertex density."""
    i = rng.choice(len(V), n, p=w / w.sum()); p, s = V[i], N[i]; ln = rng.uniform(*L, n)[:, None]
    f = np.asarray(flow(p) if callable(flow) else np.tile(flow, (n, 1)), float)
    d = norm(s * lift + f + rng.normal(0, curl, (n, 3))); sd = norm(np.cross(d, norm(s + rng.normal(0, .5, (n, 3)))))
    d2 = norm(d + f * .7 + rng.normal(0, curl, (n, 3))); p = p - s * .06
    C = [p, p + d * ln * .5, p + d * ln * .5 + d2 * ln * .5]; W = (1., .8, .12)
    X = np.stack([c + g * sd * wid * k for c, k in zip(C, W) for g in (-.5, .5)], 1).reshape(-1, 3); o = np.arange(n)[:, None] * 6
    F = np.concatenate([o + t for t in ([0, 1, 2], [1, 3, 2], [2, 3, 4], [3, 5, 4])]); r = rng.random(n)
    return dict(V=X, F=F, N=np.repeat(norm(s + d * .35), 6, 0), UV=np.stack([np.tile([0, 0, .5, .5, 1, 1.], n), np.repeat(r, 6)], 1), mat=mat)

# ------------------------------------------------------------------ rig
HZ = 90.; KZ = 49.; AZ = 10.; AX = -2.5; TX = 9.5; HW = 9.
B = []; PAR = {}; POS = {}
def bone(n, p, q): B.append(n); POS[n] = np.array(p, float); PAR[n] = q
bone('root', (0, 0, 0), None); bone('pelvis', (AX, 0, HZ + 4), 'root'); bone('spine', (-3.5, 0, 106), 'pelvis'); bone('chest', (-3.5, 0, 122), 'spine')
bone('neck', (-4, 0, 151), 'chest'); bone('head', (-2.5, 0, 160), 'neck')
for s, g in (('L', -1), ('R', 1)):
    bone('uarm' + s, (-3.5, 19 * g, 143), 'chest'); bone('farm' + s, (-3.5, 34.9 * g, 114.6), 'uarm' + s); bone('hand' + s, (-2, 47 * g, 90.5), 'farm' + s)
for s, g in (('L', -1), ('R', 1)):
    bone('thigh' + s, (AX, HW * g, HZ), 'pelvis'); bone('shin' + s, (AX, 8 * g, KZ), 'thigh' + s); bone('foot' + s, (AX, 7 * g, AZ), 'shin' + s); bone('toe' + s, (TX, 7 * g, 2.6), 'foot' + s)
IX = {b: i for i, b in enumerate(B)}; HC = np.array([-1.5, 0, 168.])
def fixed(p, W):
    n = list(W); M = np.stack([np.broadcast_to(np.asarray(W[k], float), (len(p['V']),)) for k in n], 1); M = M / M.sum(1, keepdims=True); k = 4 - len(n)
    p['J'] = np.tile([IX[b] for b in n] + [0] * k, (len(M), 1)); p['W'] = np.c_[M, np.zeros((len(M), k))]; return p
SEG = [('pelvis', (AX, 0, 84), (AX, 0, 97), 17), ('spine', (-3, 0, 103), (-3, 0, 114), 16), ('chest', (-3, 0, 122), (-3, 0, 146), 17), ('neck', (-4, 0, 152), (-3, 0, 158), 7), ('head', (-2, 0, 162), (-1, 0, 176), 9)]
for s, g in (('L', -1), ('R', 1)):
    SEG += [('uarm' + s, (-3.5, 21 * g, 140), (-3.5, 33.7 * g, 117), 7), ('farm' + s, (-3.4, 36 * g, 112.5), (-2, 46 * g, 92.5), 6), ('hand' + s, (-2, 48 * g, 88.5), (-1, 55.5 * g, 73), 5), ('thigh' + s, (AX, 9 * g, 80), (AX, 8 * g, 55), 10)]
def auto(p, only=None, tau=.16):
    """Smooth skinning: weight falls off with distance to each bone segment, in units of that limb's radius."""
    S_ = [q for q in SEG if only is None or q[0] in only]; D = np.stack([cone(p['V'], a, b, 0, 0) / r for _, a, b, r in S_], 1); W = np.exp(-(D - D.min(1, keepdims=True)) / tau)
    o = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, o, 1); ids = np.array([IX[q[0]] for q in S_])[o]
    if o.shape[1] < 4: k = 4 - o.shape[1]; w = np.c_[w, np.zeros((len(w), k))]; ids = np.c_[ids, np.zeros((len(ids), k), int)]
    p['J'] = ids; p['W'] = w / w.sum(1, keepdims=True); return p

def band(m, coord, axis, lo, hi, mat, off=.16):
    """Clean-edged stripe: copy the faces crossing [lo,hi] along an axis, clamp them to it, lift off the cloth."""
    t = coord(m['V']); f = m['F'][((t[m['F']].min(1) < hi) & (t[m['F']].max(1) > lo))]; u, inv = np.unique(f, return_inverse=True)
    V = m['V'][u] + m['N'][u] * off; tt = t[u]; V = V + (np.clip(tt, lo, hi) - tt)[:, None] * np.asarray(axis, float)
    return dict(V=V, F=inv.reshape(-1, 3), N=m['N'][u], UV=V[:, [1, 2]] * .1, J=m['J'][u], W=m['W'][u], mat=mat)
def hand_mesh(grip):
    """Wrist at x = -6.5, knuckles at 3.4, middle fingertip near 12.4; palm faces -z, thumb on -y."""
    def f(P):
        w = 1 - .16 * ss(-P[..., 0], -2, 6); Q = np.stack([P[..., 0] + .6, P[..., 1] / w, P[..., 2]], -1); q = np.abs(Q) - np.float32([3.9, 2.9, .25])
        d = np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - 1.25
        d = sm(d, ell(P, (-1.6, -2.5, -.9), (3.4, 1.7, 1.3)), .8); d = sm(d, ell(P, (-2, 2.6, -.7), (3.2, 1.4, 1.1)), .8)   # heel of the hand
        for fy, L, kx, sp in ((-3.05, 7.3, 3.4, -.10), (-1.0, 8.4, 3.8, -.02), (1.05, 7.8, 3.5, .05), (3.0, 6.1, 2.8, .14)):
            if grip: c = [(kx, fy, .3), (8.2, fy, -1.5), (7.0, fy, -5.0), (4.2, fy, -5.2)]
            else:
                c = [np.array((kx, fy, .2))]
                for l, a in ((.45, .20), (.31, .52), (.24, .80)): c.append(c[-1] + L * l * np.array([np.cos(a), sp, -np.sin(a)]))
            for (u, v), (r0, r1) in zip(zip(c, c[1:]), ((.98, .88), (.88, .78), (.78, .62))): d = sm(d, cone(P, u, v, r0, r1), .35)
            d = sm(d, ell(P, (kx + .2, fy, .75), (.8, .7, .55)), .4)
        t = [(-3, -3, -.7), (1.6, -5, -2.8), (4.4, -4.2, -5.4)] if grip else [(-3, -3, -.6), (.6, -5.3, -1.7), (3.0, -6.0, -2.5), (5.0, -6.2, -3.1)]
        for (u, v), (r0, r1) in zip(zip(t, t[1:]), ((1.45, 1.1), (1.1, .95), (.95, .7))): d = sm(d, cone(P, u, v, r0, r1), .6)
        return sm(d, cone(P, (-5, 0, 0), (-15, 0, .3), 2.35, 3.1), 1.4)
    return march(f, (-16, -9, -8), (15, 7, 4), .27)
def cloth(m, mat, uv=.055):
    m['mat'] = mat; m['UV'] = np.stack([m['V'][:, 1] + .7 * m['V'][:, 0], m['V'][:, 2]], 1) * uv; return m

def build(kind):
    rng = np.random.default_rng(dict(HumanEMTA=1, HumanEMTB=2, HumanWorker=3)[kind]); emt = kind != 'HumanWorker'; P_ = []
    put = lambda *a: P_.extend(a)
    top, leg = ('EMTNavy', 'EMTTrouser') if emt else ('WorkShirt', 'Denim')
    for s, g in (('L', -1), ('R', 1)):
        for p in read_prims('Boot' + s, ('BootLeather', 'LaceDark')):
            p['V'] = p['V'] + [0, 7. * g, 0]; x, z = p['V'][:, 0], p['V'][:, 2]; sh = ss(z, 9, 19); to = ss(x, 6.5, 12.5) * (1 - ss(z, 7, 11))
            put(fixed(p, {'shin' + s: sh, 'foot' + s: (1 - sh) * (1 - to) + 1e-6, 'toe' + s: (1 - sh) * to}))
        z = np.r_[np.linspace(13.5, 30, 46), np.linspace(30.6, 92, 110)]; a = np.linspace(0, 2 * np.pi, 97); Z, A = np.meshgrid(z, a, indexing='ij')
        f = lambda c, w, am, ph, k: am * np.exp(-((Z - c) / w) ** 2) * np.sin(Z * k + ph + 1.6 * np.cos(A - ph) + .7 * np.sin(2 * A + ph))
        r = np.interp(Z, [13, 20, 34, 49, 62, 80, 92], [9.3, 8.6, 8.4, 8.8, 9.6, 11, 11.6]) + f(21, 7, .85, .4, .62) + f(28, 8, .45, 2.1, .5) + f(49, 8, .7, 1.2, .55) * (.6 - .4 * np.cos(A)) + f(84, 9, .6, .3, .4) + .22 * np.sin(5 * A + Z * .11)
        r -= .165 * np.exp(-(np.sin(A) - g) ** 2 / .004)
        bx = lambda z0, z1, a0, w: ss(-np.maximum(np.abs(Z - (z0 + z1) / 2) - (z1 - z0) / 2, (np.abs((A - a0 + np.pi) % (2 * np.pi) - np.pi) - w) * 9), -.3, .3)
        if emt: sd = np.pi / 2 * g % (2 * np.pi); r += .45 * bx(41, 57, 0, .95) + .75 * bx(60, 76, sd, .62) + .35 * bx(72, 77, sd, .66)   # knee patches, cargo pockets
        else: r += .25 * bx(68, 79, np.pi, .7)
        r -= 1.8 * ss(Z, *((74, 80) if emt else (80, 87)))   # tucked in under the shirt hem
        cy = np.interp(Z, [13, 49, 92], [7, 8, 9]) * g
        V = np.stack([AX - .6 + r * 1.08 * np.cos(A) + .9 * np.exp(-((Z - 14) / 5) ** 2) * np.cos(A), cy + r * .95 * np.sin(A), Z + .8 * np.cos(A) * np.exp(-((Z - 14) / 4) ** 2)], -1).reshape(-1, 3)
        n, m = Z.shape; i, j = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing='ij'); q = (i * m + j).ravel()
        F = np.concatenate([np.stack([q, q + 1, q + m], 1), np.stack([q + 1, q + m + 1, q + m], 1)]); N = vnormals(V, F)
        N *= np.sign((N * (V - np.stack([np.full(len(V), AX), np.repeat(cy[:, 0], m), V[:, 2]], 1))).sum(1, keepdims=True) + 1e-9); N[::m] = N[m - 1::m] = norm(N[::m] + N[m - 1::m])
        zz = V[:, 2]; k = ss(zz, KZ - 9, KZ + 9); h = ss(zz, HZ - 9, HZ + 6)
        put(fixed(orient(dict(V=V, F=F, N=N, UV=np.stack([A / np.pi, Z / 30], -1).reshape(-1, 2), mat=leg)), {'shin' + s: 1 - k, 'thigh' + s: k * (1 - h), 'pelvis': k * h + 1e-9}))
        if emt: put(band(P_[-1], lambda v: v[:, 2], (0, 0, 1), 30, 34, 'HiVis'))
    hem = 77 if emt else 84
    def jac(P):
        Q = np.stack([P[..., 0], np.abs(P[..., 1]), P[..., 2]], -1); x, y, z = Q[..., 0], Q[..., 1], Q[..., 2]
        d = ell(P, (-2.6, 0, 131), (12.8, 19, 23)); d = sm(d, ell(P, (-1.8, 0, 100), (14.2, 18.2, 34)), 6); d = sm(d, cone(Q, (-2.6, 2, 106), (-2.6, 7.6, 72), 13.4, 14.6), 5)
        d = sm(d, cone(Q, (-4, 0, 150), (-3.5, 17, 144), 5.6, 6.6), 4)
        arm = sm(cone(Q, (-3.5, 19, 143), (-3.5, 34.9, 114.6), 7.0, 5.8), cone(Q, (-3.5, 34.9, 114.6), (-2, 46.5, 91.5), 5.7, 4.6), 1.5)
        el = np.exp(-((z - 114.6) / 9) ** 2) * ss(y, 26, 30)
        arm = arm + el * .75 * np.sin((z - .8 * y) * .95 + 1.3 * np.cos(x * .4)) + .55 * np.exp(-((z - 97) / 6) ** 2) * np.sin(z * 1.1 + x * .3)
        d = sm(d, arm, 3)
        w = .75 * noise3(P, (9, 9, 6)) + .35 * noise3(P, (4, 4, 2.6), 1)
        d = d + w * (.35 + .65 * np.exp(-((z - 104) / 14) ** 2) + .5 * el)
        fr = ss(x, 2, 5)
        d = d + fr * .35 * np.exp(-(P[..., 1] / .3) ** 2)
        box_ = lambda cy, cz, hy, hz: ss(-np.maximum(np.abs(y - cy) - hy, np.abs(z - cz) - hz), -.25, .25)
        d = d - fr * .45 * (box_(8.5, 131, 4.6, 5.5) + .7 * box_(8.5, 135.5, 4.9, 1.8) + (box_(9.5, 92, 5.5, 6.5) if emt else 0))
        c = np.hypot((x + 3.6) / 1.08, y); d = np.minimum(d, np.maximum(np.abs(c - 7.6 + .12 * (z - 150)) - .55, np.abs(z - 151.5) - (4.6 if emt else 3)))
        cuff = np.where(y > 36, ((Q - np.float32([-2, 46.5, 91.5])) @ norm(np.array([1.5, 11, -22]))).astype(np.float32), -9)  # open the sleeves at the wrist
        return np.maximum(np.maximum(d, hem + .5 * noise3(P, 9, 4) - z), cuff)
    j = auto(cloth(march(jac, (-24, -59, hem - 3), (20, 59, 160), .55), top)); ax = norm(np.array([1.5, 11, -22])); put(j)
    if emt:
        torso = dict(j); keep = np.isin(j['J'][:, 0], [IX[b] for b in ('pelvis', 'spine', 'chest', 'thighL', 'thighR')])
        torso['F'] = j['F'][keep[j['F']].all(1)]
        for lo in (96, 122): put(band(torso, lambda v: v[:, 2], (0, 0, 1), lo, lo + 4.2, 'HiVis'))
        for s, g in (('L', -1), ('R', 1)):
            sl = dict(j); k2 = np.isin(j['J'][:, 0], [IX['farm' + s]]); sl['F'] = j['F'][k2[j['F']].all(1)]; a_ = ax * [1, g, 1]; o = np.array([-3.5, 34.9 * g, 114.6])
            put(band(sl, lambda v, a_=a_, o=o: (v - o) @ a_, a_, 11, 14.6, 'HiVis'))
        put(auto(tube([(11, -9, 141), (11.6, -9, 133)], [1.7, 1.7], 12, 'Torch'), ('chest',)), auto(tube([(11, -10, 141), (10.6, -10, 149)], .35, 8, 'Torch'), ('chest',)))
        put(auto(box((-18, 0, 124), (6, 13, 17), 'MedPack', .03), ('chest',)) if kind == 'HumanEMTB' else auto(tube([(11.5, 7, 143), (12, 12, 141)], .3, 6, 'Torch'), ('chest',)))
        if kind == 'HumanEMTB': put(auto(box((-24.3, 0, 126), (.3, 6, 1.7), 'HiVis'), ('chest',)), auto(box((-24.3, 0, 126), (.35, 1.7, 6), 'HiVis'), ('chest',)))
    else:
        ap = dict(j); V, N = j['V'], j['N']; a_ = (V[:, 0] > -4) & (N[:, 0] > -.1) & (np.abs(V[:, 1]) < np.where(V[:, 2] > 116, 9.5, 19)) & (V[:, 2] < 141)
        f = j['F'][a_[j['F']].all(1)]; u, inv = np.unique(f, return_inverse=True)
        put(dict(V=V[u] + N[u] * .55, F=inv.reshape(-1, 3), N=N[u], UV=V[u][:, [1, 2]] * .05, J=j['J'][u], W=j['W'][u], mat='Apron'))
        th = np.linspace(-1.25, 1.25, 40)   # apron skirt, hangs over the thighs
        zs = np.linspace(52, 90, 30); Z, A = np.meshgrid(zs, th, indexing='ij'); rr = 15.6 + (90 - Z) * .05 + .7 * np.sin(A * 7 + Z * .05) * (90 - Z) / 38
        X = np.stack([-2 + rr * np.cos(A), 1.25 * rr * np.sin(A), Z], -1); n, m_ = Z.shape; i, k = np.meshgrid(np.arange(n - 1), np.arange(m_ - 1), indexing='ij'); q = (i * m_ + k).ravel()
        F = np.concatenate([np.stack([q, q + 1, q + m_], 1), np.stack([q + 1, q + m_ + 1, q + m_], 1)]); V = X.reshape(-1, 3); N = vnormals(V, F); N *= np.sign(N[:, :1] * np.cos(A).reshape(-1, 1) + 1e-6)
        sd = ss(V[:, 1], -9, 9); hh = ss(V[:, 2], 78, 92); put(fixed(orient(dict(V=V, F=F, N=N, UV=V[:, [1, 2]] * .05, mat='Apron')), {'pelvis': hh + .25, 'thighL': (1 - hh) * (1 - sd), 'thighR': (1 - hh) * sd}))
    # head
    hd = march(lambda P: head_sdf(P, dict(HumanEMTA=1., HumanEMTB=.15, HumanWorker=.8)[kind]), (-12, -10, -19), (13.5, 10, 13), .27); L = hd['V'].copy(); LN = hd['N'].copy(); hd['V'] = L + HC
    put(fixed(skin(hd, L), {'head': ss(L[:, 2], -15, -8) + 1e-6, 'neck': 1 - ss(L[:, 2], -15, -8) + 1e-6}))
    H = {'head': 1.}; Hc = 'HairDark' if kind == 'HumanEMTB' else 'Hair'
    for g in (-1, 1):
        e = march(lambda P: np.linalg.norm(P, axis=-1) - 1.14, (-1.4,) * 3, (1.4,) * 3, .12); q = e['V']; iris = (q[:, 0] > .97)[e['F']].all(1)
        for mm, k in (('EyeWhite', ~iris), ('RatEye', iris)): put(fixed(dict(V=q + HC + [6.95, 3.1 * g, 0], F=e['F'][k], N=e['N'], UV=np.stack([q[:, 1], q[:, 2]], 1) / 1.5 + .5, mat=mm), H))
    ab = np.abs(L[:, 1])
    w = ss(L[:, 2] - np.interp(L[:, 0], [-9, -3, 1, 5, 8], [-6, -4, 0, 5, 7]), 0, .8) * (np.hypot(L[:, 0] + 1.2, L[:, 2] + 1) > 3.4)
    put(fixed({**strands(rng, L, LN, w + 1e-9, 9000, (1.2, 2.6), .16, lambda p: np.stack([-.4 + 0 * p[:, 0], 0 * p[:, 0], -.6 * ss(-p[:, 2], -8, 2)], 1), Hc, .25, .18)}, H)); P_[-1]['V'] += HC
    w = np.exp(-((L[:, 2] - 2.5 - .12 * ab) / .42) ** 2) * ss(ab, 1.2, 1.7) * ss(-ab, -5.2, -4.4) * (L[:, 0] > 5)
    put(fixed(strands(rng, L, LN, w + 1e-12, 420, (.6, 1.1), .1, lambda p: np.stack([0 * p[:, 0], np.sign(p[:, 1]), .1 + 0 * p[:, 0]], 1), Hc, .3, .2), H)); P_[-1]['V'] += HC
    if kind != 'HumanEMTB':
        w = skin(dict(V=L), L)['UV'][:, 1]; put(fixed(strands(rng, L, LN, w + 1e-9, 5200, (.4, 1.1), .1, (.1, 0, -.6), Hc, .5, .25), H)); P_[-1]['V'] += HC
    if emt:   # ball cap
        cp = march(lambda P: np.minimum(np.maximum(ell(P, (-1, 0, 3.4), (10.6, 8.7, 9.2)) + .1 * np.exp(-(P[..., 1] / .2) ** 2), 4.2 - P[..., 2]),
                   np.maximum(np.maximum(np.abs(P[..., 2] - 4.5 + .035 * P[..., 1] ** 2 + .05 * (P[..., 0] - 8)) - .28, np.hypot(P[..., 0] - 7.6, P[..., 1] * .95) - 8.2), 6 - P[..., 0])), (-13, -10, 1), (18, 10, 14), .3)
        cloth(cp, top); cp['V'] = cp['V'] + HC; put(fixed(cp, H))
    if emt:
        # block EMT letters, laid onto the jacket (back, or the chest when a pack covers the back)
        back = kind == 'HumanEMTA'; w_, h_, t_ = (5.2, 8., 1.35) if back else (1.7, 2.4, .42); z0 = 133 if back else 137.2; jv = j['V'][(j['V'][:, 0] < -4) if back else (j['V'][:, 0] > 2)]
        for k, bars in enumerate((((0, .5, 0, 1), (.5, .02, 1, 0), (.5, .5, 1, 0), (.5, .98, 1, 0)), ((0, .5, 0, 1), (1, .5, 0, 1), (.27, .66, .55, .62), (.73, .66, -.55, .62)), ((.5, .5, 0, 1), (.5, .98, 1, 0)))):
            for u, v, du, dv in bars:
                L_ = np.linspace(-.5, .5, 14); cy = (k - 1) * w_ * 1.5 + (u - .5) * w_ + L_ * du * w_; cz = z0 + (v - .5) * h_ + L_ * dv * h_; cy = cy if back else -cy + 8.5
                n_ = np.array([0, -dv * h_, du * w_]); n_ = n_ / np.linalg.norm(n_) * t_ / 2; Q = np.stack([0 * L_, cy, cz], 1); V = np.concatenate([Q - n_, Q + n_])
                near = np.argsort((V[:, None, 1] - jv[None, ::3, 1]) ** 2 + (V[:, None, 2] - jv[None, ::3, 2]) ** 2, 1)[:, :6]; V[:, 0] = jv[::3, 0][near].min(1) - .18 if back else jv[::3, 0][near].max(1) + .18
                q = np.arange(13); F = np.concatenate([np.stack([q, q + 1, q + 14], 1), np.stack([q + 1, q + 15, q + 14], 1)]); put(auto(orient(dict(V=V, F=F, N=np.tile([-1. if back else 1., 0, 0], (28, 1)), UV=V[:, 1:] * .1, mat='HiVis')), ('chest', 'spine')))
        th = np.linspace(0, 2 * np.pi, 60); put(auto(tube([(-2.6 + 15.4 * np.cos(a), 19.6 * np.sin(a), 92 + .3 * np.sin(3 * a)) for a in th], 1.0, 8, 'BootLeather', False), ('pelvis',)))
        for y, w, h in ((14, 3.2, 4.2), (-15, 2.6, 5), (6, 2, 3)): put(auto(box((12.6 - .035 * y * y, y, 89.5), (1.7, w, h), 'Black2', .05, R=rot('z', y * .035)), ('pelvis',)))
        if kind == 'HumanEMTB':   # stethoscope round the collar
            c = CubicSpline(np.linspace(0, 1, 8), np.array([(12.2, -7, 121), (12.6, -7.5, 134), (7.5, -9.2, 147), (-6, -9.5, 154.5), (-12.5, 0, 156), (-6, 9.5, 154.5), (7.5, 9.2, 147), (13.2, 5.5, 131)], float))(np.linspace(0, 1, 70)); put(auto(tube(c, .42, 8, 'Torch'), ('chest',))); put(auto(tube([(12.4, -7, 121), (13.6, -7, 121)], 1.9, 18, 'Steel'), ('chest',)))
    else:
        for g in (-1, 1):   # wire glasses, apron straps
            a = np.linspace(0, 2 * np.pi, 40); put(fixed(tube(HC + np.stack([9.6 - .25 * np.abs(np.cos(a)), 3.2 * g + 2.0 * np.cos(a), .1 + 1.6 * np.sin(a)], 1), .11, 6, 'Steel', False), H), fixed(tube(HC + np.array([(9.3, 5.2 * g, .4), (6, 7.2 * g, .6), (-1.5, 8.5 * g, .8), (-3, 8.4 * g, -1)]), .11, 6, 'Steel'), H))
            put(auto(tube([(11.6, 7.5 * g, 139), (8.2, 7.8 * g, 146), (1, 8.2 * g, 151), (-7, 6 * g, 153.5), (-11, 0, 153)], .7, 8, 'Apron', False), ('chest',)))
        put(fixed(tube(HC + np.array([(9.5, -1.2, .4), (10.4, 0, .7), (9.5, 1.2, .4)]), .11, 6, 'Steel'), H)); put(auto(box((14, 6, 133), (.25, 2.4, 1.5), 'Paper2', .1), ('chest',)))
    # hands
    for s, g in (('L', -1), ('R', 1)):
        gr = kind == 'HumanEMTA' and s == 'R'; hm = hand_mesh(gr); dr = norm(POS['hand' + s] - POS['farm' + s]); y_ = np.array([0, g * 1., 0]); zo = norm(y_ - dr * (dr @ y_)); yy = np.cross(zo, dr)
        if g < 0: yy = -yy
        M = np.stack([dr, yy, zo], 1); o = POS['hand' + s] + dr * 6.5; hm['V'] = hm['V'] @ M.T + o; hm['N'] = hm['N'] @ M.T; hm = skin(orient(hm)); put(auto(hm, ('hand' + s, 'farm' + s)))
        if emt: hm['mat'] = 'Glove'
        if gr:
            c = o + dr * 5.2 - zo * 2.6; t = -yy; put(*[fixed(q, {'handR': 1.}) for q in (tube([c - t * 9, c + t * 8, c + t * 9, c + t * 13], [1.6, 1.6, 2.4, 2.6], 20, 'Torch'), tube([c + t * 13, c + t * 13.2], 2.2, 20, 'BusGlow'))])
    by = {}
    for p in P_:
        p.setdefault('UV1', p['UV']); by.setdefault(p['mat'], []).append({k: p[k] for k in ('V', 'F', 'N', 'UV', 'UV1', 'J', 'W', 'mat')})
    return [merge(v) for v in by.values()]

# ------------------------------------------------------------------ performance
DU = .62; W0 = 1.154
# step: step length cm, cyc: s per two steps, half: half the distance between the feet, sway/bob: pelvis cm, twist/roll/arm: degrees, heel: how much the foot rolls, low: bent knees
GAIT = dict(
    EMTA=dict(step=52, cyc=1.27, half=9.0, sway=3.9, bob=1.0, twist=3.2, roll=4.6, arm=13, heel=.72, low=1.3),    # older, heavy, tired knees: slow wide roll
    EMTB=dict(step=62, cyc=1.02, half=6.0, sway=1.6, bob=1.75, twist=7.0, roll=2.6, arm=29, heel=.92, low=1.7),    # younger, in a hurry: long quick narrow steps
    Worker=dict(step=50, cyc=1.10, half=7.6, sway=2.9, bob=.7, twist=4.0, roll=2.4, arm=15, heel=.55, low=1.0))   # end of shift: flat-footed shuffle
PP = CubicSpline([0, .06, .12, .25, .38, .47, .55, .62, .70, .80, .90, .96, 1.], np.array([21, 7, 0, 0, 0, -12, -33, -54, -50, -20, 12, 21, 21.]), bc_type='natural')
ry = lambda a, x, z: np.array([np.cos(a) * x - np.sin(a) * z, np.sin(a) * x + np.cos(a) * z])
def roll(p):
    """Ankle offset in the foot's frame for a planted foot pitched p: rolls over the heel (p>0) or the toe joint (p<0)."""
    pv = np.array([-8.3, -AZ]) if p > 0 else np.array([TX - AX, -AZ]); return pv + [0, AZ] - ry(p, *pv)
Rz = lambda a: np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])

class Perf:
    def __init__(s, pos, yaw, who):
        s.g = g_ = type('G', (), GAIT[who]); s.t = 0.; s.pos = np.array(pos, float); s.yaw = np.radians(yaw); s.T = []; s.K = {}; s.lead = -1
        s.C = {f: [dict(t0=-9., t1=None, p=s.pos + Rz(s.yaw) @ [0, g_.half * g], yaw=s.yaw, al=0., ao=1.)] for f, g in (('L', -1), ('R', 1))}
    def rec(s, t, p, yaw, w=0., g=0.): s.T.append((t, p[0], p[1], yaw, w, g))
    def key(s, t, **k):
        for n, v in k.items(): s.K.setdefault(n, []).append((t, v))
    def hold(s, d): s.rec(s.t, s.pos, s.yaw); s.t += d; s.rec(s.t - 1e-3, s.pos, s.yaw)
    def step(s, f, t0, t1, p, yaw, al=1., ao=1.): c = s.C[f][-1]; c['t1'] = t0; c['ao'] = ao; s.C[f].append(dict(t0=t1, t1=None, p=np.asarray(p, float), yaw=yaw, al=al, ao=1.))
    def turn(s, dyaw, d=None):
        dy = np.radians(dyaw); n = 4 if abs(dyaw) > 120 else 3 if abs(dyaw) > 70 else 2; d = d or .46 * n + .1; f = 'R' if dy > 0 else 'L'; fr = {4: (.45, .6, 1, 1), 3: (.6, 1, 1), 2: (1, 1)}[n]
        for i, q in enumerate(fr):
            y = s.yaw + dy * q; g = 1 if f == 'R' else -1; a = s.t + (d - .1) * i / n; s.step(f, a + .03, a + .43, s.pos + Rz(y) @ [0, (s.g.half + (2 if q < 1 else 0)) * g], y, .15, .45); f = 'L' if f == 'R' else 'R'
        for t in np.arange(0, d, 1 / 240): s.rec(s.t + t, s.pos, s.yaw + dy * ss(t, 0, d - .1))
        s.t += d; s.yaw += dy
    def walk(s, pts, yaw_end, last='R'):
        """Path through pts; last = foot that closes the stance at the end."""
        X = np.vstack([s.pos, np.atleast_2d(np.array(pts, float))]); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; ye = np.radians(yaw_end); dv = lambda a: np.array([np.cos(a), np.sin(a)])
        C = CubicSpline(u, X, bc_type=((1, dv(s.yaw)), (1, dv(ye)))); uu = np.linspace(0, u[-1], 3000); Q = C(uu); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; D = L[-1]; tg = C(uu, 1); Y = np.unwrap(np.arctan2(tg[:, 1], tg[:, 0])); Y += 2 * np.pi * np.round((s.yaw - Y[0]) / 2 / np.pi)
        at = lambda d: (np.array([np.interp(d, L, Q[:, 0]), np.interp(d, L, Q[:, 1])]), float(np.interp(d, L, Y)))
        H = s.g.step; CYC = s.g.cyc; V0 = 2 * H / CYC; q_ = CYC / W0; n = max(1, int(round(D / H))); k = D / (H * n); Ta = .62 * q_; dt = CYC / 2; Tb = .9 * q_; hw = s.g.half; o = {'L': 'R', 'R': 'L'}; f = o[last] if (n - 1) % 2 == 0 else last; first = f
        t0 = s.t; lands = [t0 + Ta + j * dt for j in range(n)]
        for j in range(n):
            p, y = at(H * k * (j + 1)); g = 1 if f == 'R' else -1; lift = t0 + .06 if j == 0 else (t0 + Ta + (DU - .5) * CYC if j == 1 else lands[j - 2] + DU * CYC); s.step(f, lift, lands[j], p + Rz(y) @ [0, hw * g], y); f = o[f]
        p, y = at(D); lift = lands[n - 2] + DU * CYC if n > 1 else t0 + Ta + (DU - .5) * CYC; s.step(f, lift, lands[-1] + .74 * q_, p + Rz(y) @ [0, hw * (1 if f == 'R' else -1)], y, .2)
        h = lambda a, T, d, v0, v1: d * (3 * a ** 2 - 2 * a ** 3) + T * (v0 * (a ** 3 - 2 * a ** 2 + a) + v1 * (a ** 3 - a ** 2)); E = lands[-1] + Tb; prev = 0
        for t in np.arange(t0, E, 1 / 240):
            q = t - t0; px = -.45 * H + h(q / Ta, Ta, .45 * H, 0, V0) if q < Ta else (q - Ta) * V0 if t < lands[-1] else H * (n - 1) + h((t - lands[-1]) / Tb, Tb, .55 * H, V0, 0)
            p, y = at((px + .45 * H) * k); w = np.clip(((px - prev) * 240) / V0, 0, 1) if q else 0; prev = px; s.rec(t, p, y, w, px / (2 * H) + (0 if first == 'L' else .5))
        s.t = E; s.pos, s.yaw = at(D)[0], ye + 2 * np.pi * np.round((at(D)[1] - ye) / 2 / np.pi)
    def kneel(s):
        """Right foot steps forward, left knee goes to the ground."""
        t = s.t; d = Rz(s.yaw); s.step('R', t + .05, t + .72, s.pos + d @ [73, 9], s.yaw, .5); c = s.C['L'][-1]; c['kn'] = (t + .35, t + 1.35); p0 = s.pos.copy(); T = 1.5
        for q in np.arange(0, T, 1 / 240): s.rec(t + q, p0 + d @ [40.5 * ss(q, 0, 1.25), 0], s.yaw)
        s.key(t + .3, pz=0.); s.key(t + 1.4, pz=-41.); s.t += T; s.pos = p0 + d @ [40.5, 0]
    def freeze(s):
        a = np.array(s.T); a = a[np.argsort(a[:, 0], kind='stable')]; s.A = a; tt = np.arange(0, s.t + .5, 1 / 120); sup = np.array([s.down('R', t) - s.down('L', t) for t in tt], float); s.sw = (tt, s.g.sway * gaussian_filter1d(sup, 9, mode='nearest')); s.wv = (tt, gaussian_filter1d(np.interp(tt, a[:, 0], a[:, 4]), 6, mode='nearest'))
    def ch(s, n, t, d=0.):
        k = s.K.get(n)
        if not k: return d
        if t <= k[0][0]: return k[0][1]
        for (a, x), (b, y) in zip(k, k[1:]):
            if t < b: return x + (y - x) * float(ss(t, a, b)) if b > a else y
        return k[-1][1]
    def down(s, f, t): return not any(a['t1'] is not None and a['t1'] < t < b['t0'] for a, b in zip(s.C[f], s.C[f][1:]))
    def foot(s, f, t):
        """-> ankle xyz, foot yaw, foot pitch, toe pitch"""
        CYC = s.g.cyc; PP = lambda u: globals()['PP'](u) * s.g.heel; C = s.C[f]; i = max(k for k, c in enumerate(C) if c['t0'] <= t); c = C[i]
        if c['t1'] is None or t <= c['t1']:
            q = min((t - c['t0']) / CYC, .25); p = float(np.radians(PP(q))) * c['al']
            if c['t1'] is not None: p += np.radians(float(PP(max(DU - (c['t1'] - t) / CYC, .3)))) * c['ao']
            if 'kn' in c: p = -np.radians(52) * float(ss(t, *c['kn']))
            a = roll(p); xy = c['p'] + Rz(c['yaw']) @ [AX + a[0], 0]; return np.r_[xy, a[1]], c['yaw'], p, max(p, 0.)
        n = C[i + 1]; u = (t - c['t1']) / (n['t0'] - c['t1']); p0 = np.radians(float(PP(DU))) * c['ao']; p1 = np.radians(21. * s.g.heel) * n['al']; a0, a1 = roll(p0), roll(p1)
        X0 = c['p'] + Rz(c['yaw']) @ [AX + a0[0], 0]; X1 = n['p'] + Rz(n['yaw']) @ [AX + a1[0], 0]; e = -2 * u ** 3 + 3 * u * u + .45 * (u ** 3 - 2 * u * u + u) + .35 * (u ** 3 - u * u)
        xy = X0 + (X1 - X0) * e; p = p0 * (1 - float(ss(u, .08, .62))) + p1 * float(ss(u, .45, .95)); z = a0[1] + (a1[1] - a0[1]) * u + 3.2 * np.sin(np.pi * u) ** 2; tp = p * min(u / .35, 1)
        g = lambda an, x, zz: np.sin(an) * x + np.cos(an) * zz; tj = z + g(p, TX - AX, 2.6 - AZ); lw = min(z + g(p, -8.3, -AZ), z + g(p, 8, -AZ), tj + g(tp, .5, -2.6), tj + g(tp, 10, -2.6)); z += max(1.6 * np.sin(np.pi * u) - lw, 0)
        return np.r_[xy, z], c['yaw'] + (n['yaw'] - c['yaw']) * float(ss(u)), p, tp
    def upper(s, t, x={}, Rp=None, pp=None):
        c = lambda n, d=0.: np.radians(s.ch(n, t, d) + x.get(n, 0.)); w = float(np.interp(t, *s.wv)); g = 2 * np.pi * float(np.interp(t, s.A[:, 0], s.A[:, 5])); G = {}
        yw = np.radians(s.g.twist) * w * np.cos(g)
        Rs = Rp @ rot('z', c('ty') * .5 - 1.1 * yw) @ rot('y', c('lean') * .5 + .02); G['spine'] = (Rs, pp + Rp @ (POS['spine'] - POS['pelvis'])); Rc = Rs @ rot('z', c('ty') * .5 - 1.1 * yw) @ rot('y', c('lean') * .5); G['chest'] = (Rc, G['spine'][1] + Rs @ (POS['chest'] - POS['spine']))
        cp = G['chest'][1]; Rn = Rc @ rot('z', c('hy') * .4 + .6 * yw) @ rot('y', c('hp') * .4 - c('lean') * .25); G['neck'] = (Rn, cp + Rc @ (POS['neck'] - POS['chest'])); G['head'] = (Rn @ rot('z', c('hy') * .6 + .6 * yw) @ rot('y', c('hp') * .6 - .02 - w * .015 * np.cos(2 * g)), G['neck'][1] + Rn @ (POS['head'] - POS['neck']))
        for f, sg in (('L', -1), ('R', 1)):
            sw = -sg * -1 * np.cos(g) * w * s.ch('arm' + f, t, 1.)
            sp = c('sp' + f, 3) + np.radians(s.g.arm) * sw; el = c('el' + f, 14) + np.radians(9) * w * (1 + sw); U = Rc @ rot('x', sg * c('ab' + f, 7)) @ rot('y', -sp) @ rot('z', -sg * c('tw' + f, 8)); a, b, h = 'uarm' + f, 'farm' + f, 'hand' + f; l1, l2 = POS[b] - POS[a], POS[h] - POS[b]
            S0 = cp + Rc @ (POS[a] - POS['chest']); E0 = S0 + U @ [0, 0, -np.linalg.norm(l1)]; F = U @ rot('y', -el); H0 = E0 + F @ [0, 0, -np.linalg.norm(l2)]; A2 = align(l2, [0, 0, -1]); W = F @ rot('z', -sg * c('pr' + f)) @ rot('y', -c('wr' + f))
            G[a] = (U @ align(l1, [0, 0, -1]), S0); G[b] = (F @ rot('z', -sg * c('pr' + f) * .4) @ A2, E0); G[h] = (W @ A2, H0); G['tip' + f] = H0 + W @ [0, 0, -11.]
        return G
    def pelvis(s, t, x={}):
        a = s.A; f = lambda i: float(np.interp(t, a[:, 0], a[:, i])); w = float(np.interp(t, *s.wv)); g = 2 * np.pi * f(5); y = f(3); R = rot('z', y + w * np.radians(s.g.twist) * np.cos(g)) @ rot('x', w * np.radians(s.g.roll) * np.sin(g)) @ rot('y', .05 * w + np.radians(s.ch('pl', t)))
        sw = float(np.interp(t, *s.sw)); q = np.array([f(1), f(2)]) + Rz(y) @ [AX, sw]; return R, np.r_[q, 88.2 - s.g.low - w * s.g.bob * (1 + np.cos(2 * g)) + s.ch('pz', t) + x.get('pz', 0.) + 4], y
    def pose(s, t, x={}):
        Rp, pp, yaw = s.pelvis(t, x); G = {'root': (np.eye(3), np.r_[pp[:2] * 1., 0.]), 'pelvis': (Rp, pp)}; G.update(s.upper(t, x, Rp, pp)); err = 0
        for f, sg in (('L', -1), ('R', 1)):
            ak, fy, p, tp = s.foot(f, t); O = rot('z', fy + sg * .12); hip = pp + Rp @ (POS['thigh' + f] - POS['pelvis']); l1 = np.linalg.norm(POS['shin' + f] - POS['thigh' + f]); l2 = np.linalg.norm(POS['foot' + f] - POS['shin' + f]); d = ak - hip; D = np.linalg.norm(d); Dc = min(D, (l1 + l2) * .9985)
            if D > Dc: hip = ak - d / D * Dc; err = max(err, D - Dc)
            u = (ak - hip) / Dc; ca = (l1 * l1 + Dc * Dc - l2 * l2) / (2 * l1 * Dc); pole = np.r_[Rz(.5 * (yaw + fy)) @ [1, .1 * sg], 0]; pole -= u * (pole @ u); pole /= np.linalg.norm(pole); kn = hip + u * l1 * ca + pole * l1 * np.sqrt(max(0, 1 - ca * ca)); fw = np.r_[Rz(.5 * (yaw + fy)) @ [1, 0], 0]
            def lim(a, b, r0):   # aim the bone while keeping its hinge axis square to the facing direction
                z = -norm(b - a); yv = norm(np.cross(z, fw - z * (fw @ z))); return np.stack([np.cross(yv, z), yv, z], 1) @ align(r0, [0, 0, -1])
            Fo, To = O @ rot('y', -p), O @ rot('y', -tp); G.update({'thigh' + f: (lim(hip, kn, POS['shin' + f] - POS['thigh' + f]), hip), 'shin' + f: (lim(kn, ak, POS['foot' + f] - POS['shin' + f]), kn), 'foot' + f: (Fo, ak), 'toe' + f: (To, ak + Fo @ (POS['toe' + f] - POS['foot' + f]))})
        s.err = max(getattr(s, 'err', 0), err); return G
    def reach(s, t, f, tip, pr=0., wr=0., guess=(40, 10, 10, 60)):
        """Arm angles that put the fingertips-ish point of hand f at a world target at time t."""
        Rp, pp, _ = s.pelvis(t); sv = dict(s.K); n = ['sp' + f, 'ab' + f, 'tw' + f, 'el' + f]
        def fn(v):
            for k, a in zip(n, v): s.K[k] = [(0, a)]
            s.K['pr' + f] = [(0, pr)]; s.K['wr' + f] = [(0, wr)]; return np.r_[s.upper(t, {}, Rp, pp)['tip' + f] - tip, (v - guess) * .01]
        r = least_squares(fn, guess, bounds=([-50, -25, -60, 4], [170, 100, 90, 145])); e = np.linalg.norm(fn(r.x)[:3]); s.K = sv; print(f'   reach {f} miss {e:.1f} cm', r.x.round()); return dict(zip(n, r.x), **{'pr' + f: pr, 'wr' + f: wr})
    def at(s, t, bone, rest):
        """Where a point given in the rest pose is at time t, moving with a bone."""
        Rp, pp, _ = s.pelvis(t); R, o = {**s.upper(t, {}, Rp, pp), 'pelvis': (Rp, pp)}[bone]; return o + R @ (np.array(rest, float) - POS[bone])
    def clip(s, T, x=None):
        out = []
        for i in range(int(round(T * FPS)) + 1): G = s.pose(s.t, x(i / FPS)) if x else s.pose(min(i / FPS, s.t)); out.append([G[b] for b in B])
        return out

def write(path, prims, clips):
    from scipy.spatial.transform import Rotation
    C = np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]], float); g = GLB(); sk = [g.prim(p) for p in prims]; nb = len(B); nodes = []
    for b in B:
        d = dict(name=b, translation=(ueg(POS[b] - (POS[PAR[b]] if PAR[b] else 0)) * S / 100).tolist(), children=[IX[c] for c in B if PAR[c] == b])
        if not d['children']: d.pop('children')
        nodes.append(d)
    ibm = np.tile(np.eye(4), (nb, 1, 1)); ibm[:, :3, 3] = -ueg(np.array([POS[b] for b in B])) * S / 100; nm = os.path.basename(path)[:-4]
    g.j['meshes'] = [dict(name=nm, primitives=sk)]; nodes.append(dict(name='HumanMesh', mesh=0, skin=0)); g.j['nodes'] = nodes; g.j['scenes'][0]['nodes'] = [0, nb]
    g.j['skins'] = [dict(joints=list(range(nb)), skeleton=0, inverseBindMatrices=g.acc(ibm.transpose(0, 2, 1).reshape(nb, 16), 'MAT4', 5126))]; g.j['animations'] = []
    for name, fr in clips.items():
        tt = g.acc(np.arange(len(fr)) / FPS, 'SCALAR', 5126, mm=True); ch = []; sa = []
        for b in B:
            i = IX[b]; R = np.array([f[i][0] for f in fr]); p = np.array([f[i][1] for f in fr])
            if PAR[b]: k = IX[PAR[b]]; Rq = np.array([f[k][0] for f in fr]); pq = np.array([f[k][1] for f in fr]); R = Rq.transpose(0, 2, 1) @ R; p = np.einsum('nji,nj->ni', Rq, p - pq)
            q = Rotation.from_matrix(C @ R @ C).as_quat()
            for k in range(1, len(q)):
                if q[k] @ q[k - 1] < 0: q[k] = -q[k]
            for pth, a, ty in (('translation', ueg(p) * S / 100, 'VEC3'), ('rotation', q, 'VEC4')): sa.append(dict(input=tt, output=g.acc(a, ty, 5126), interpolation='LINEAR')); ch.append(dict(sampler=len(sa) - 1, target=dict(node=i, path=pth)))
        g.j['animations'].append(dict(name=name, channels=ch, samplers=sa))
    g.save(path)

wob = lambda t, T, a, k=1: a * .5 * (1 - np.cos(2 * np.pi * k * t / T))   # loops cleanly from zero
def emt_a():
    """Older medic. Plods down the gutter line with the torch, thumbs his shoulder radio on the way, stops short of the drain, rests a hand on his hip."""
    p = Perf((880, 12), 180, 'EMTA'); p.key(0, spR=2, elR=34, abR=9, twR=0, wrR=-52, armR=.3, lean=5); p.walk([(500, 8), (92, 14)], 180, 'R'); E = p.t
    p.t = E + 1.5; p.rec(p.t, p.pos, p.yaw); p.freeze(); fr = dict(spL=3, abL=10, twL=8, elL=18, prL=0, wrL=0)
    for t, v in ((0, (8, 6)), (1.6, (4, 26)), (3.0, (14, -8)), (4.6, (18, 20)), (E - 1.6, (10, -14)), (E + .3, (26, 10)), (p.t, (22, 14))): p.key(t, hp=v[0], hy=v[1])
    p.key(E - .8, lean=5, ty=0); p.key(E + .4, lean=12, ty=6); p.key(p.t, lean=2, ty=8)          # stoops, then straightens his back
    r0 = 2.6; mic = p.reach(r0 + .8, 'L', p.at(r0 + .8, 'chest', (15, -8, 139)), 50, 0, (50, 5, 40, 120)); hip = p.reach(p.t, 'L', p.at(p.t, 'pelvis', (1, -20, 95)), 0, -35, (-25, 45, 20, 80))
    p.key(0, **fr, armL=1.); p.key(r0, **fr, armL=1.); p.key(r0 + .8, **mic, armL=0.); p.key(r0 + 2.3, **mic, armL=0.); p.key(r0 + 3.2, **fr, armL=1.); p.key(E + .2, **fr); p.key(p.t, **hip)
    return p, lambda t: dict(hy=wob(t, 8, -46), hp=wob(t, 8, 7, 2), ty=wob(t, 8, -16), lean=wob(t, 8, 2.4), pz=wob(t, 8, -1.2), spR=wob(t, 8, 9, 2), elR=wob(t, 8, -8)), 8.
def emt_b():
    """Younger medic. Hurries along the sidewalk with a hand on the pack strap, looks around, drops to a knee by Pops and feels for a pulse."""
    p = Perf((884, 58), 180, 'EMTB'); p.walk([(700, 58), (448, 58)], 180, 'R'); E = p.t; p.kneel(); K = p.t; p.t = K + 1.0; p.rec(p.t, p.pos, p.yaw); p.freeze()
    for t, v in ((0, (2, 0)), (.9, (0, -34)), (1.7, (4, 6)), (2.5, (12, 24)), (E - .4, (20, 12)), (K, (20, -22))): p.key(t, hp=v[0], hy=v[1])
    p.key(0, lean=6, ty=0); p.key(E - .9, lean=9, ty=0); p.key(E, lean=4, ty=0); p.key(K, lean=34, ty=-38)
    fr = lambda s: {'sp' + s: 3, 'ab' + s: 6, 'tw' + s: 8, 'el' + s: 34, 'pr' + s: 0, 'wr' + s: 0}; ts = 1.2
    st = p.reach(ts, 'L', p.at(ts, 'chest', (15, -8, 128)), 60, 10, (40, 5, 40, 115)); l = p.reach(p.t, 'L', (386, 102, 36), 60, 0, (45, 20, 5, 35)); r = p.reach(p.t, 'R', (405, 92, 48), 60, 0, (60, 0, 30, 45))
    p.key(0, **st, armL=.05); p.key(E - .7, **st, armL=.05); p.key(E + .1, **fr('L'), armL=1.); p.key(K - .1, **fr('L')); p.key(p.t, **l); p.key(0, **fr('R')); p.key(K - .1, **fr('R')); p.key(p.t, **r)
    return p, lambda t: dict(hy=wob(t, 6, -9) + 7 * np.sin(2 * np.pi * t / .75) * float(ss(t, 2.2, 2.7) * (1 - ss(t, 4.0, 4.5))), hp=wob(t, 6, 6, 2), lean=wob(t, 6, 1.8, 2), spL=wob(t, 6, -1.8, 2), elR=wob(t, 6, 14, 3)), 6.
SHELF = ((200, 131, 117), (224, 131, 117))
def worker():
    """Sorts stock at the +Y rack; hears gnawing, crosses to the tubs, slaps the top one, peers into the cage, goes back."""
    p = Perf((212, 101), 90, 'Worker'); p.hold(.35); p.turn(160); t1 = p.t; p.walk([(178, 5), (138, -56), (64, -76)], 180, 'L'); t2 = p.t; slap = t2 + .55; p.hold(3.3); t3 = p.t; p.turn(-170); p.walk([(140, -58), (188, 20), (212, 101)], 90 - 0, 'L'); t4 = p.t; p.hold(1.0); p.freeze()
    free = dict(spR=3, abR=7, twR=8, elR=14, prR=0, wrR=0, spL=3, abL=7, twL=8, elL=14, prL=0, wrL=0); p.K['pz'] = [(0, 0.)]
    base = dict(hp=12, hy=0, lean=8, ty=0); K0 = p.K; p.K = {**{k: [(0, v)] for k, v in base.items()}}
    hs = {**p.reach(0, 'R', np.array(SHELF[0]), 20, 0, (70, 5, 10, 45)), **p.reach(0, 'L', np.array(SHELF[1]), 20, 0, (70, 5, 10, 45))}
    p.K = {k: [(0, v)] for k, v in dict(lean=14, ty=-10, hp=8, hy=0).items()}; sl = p.reach(slap, 'R', np.array((14, -80, 147.5)), 85, 12, (75, 5, 10, 30)); up = dict(sl); up['spR'] += 34; up['elR'] = sl['elR'] + 25
    p.K = {'pz': [(0, 0.)]}; p.key(0, **hs, **base); p.key(.75, **free, hp=6, hy=22, lean=3, ty=8); p.key(t1, **free, hp=6, hy=0, lean=5, ty=0)
    p.key(t2 - .25, **free, hp=8, hy=0, lean=5, ty=0); p.key(slap - .16, **{**free, **up}, hp=10, hy=0, lean=7, ty=8); p.key(slap, **{**free, **sl}, lean=14, ty=-10, hp=8, hy=0); p.key(slap + .75, **{**free, **sl}, lean=14, ty=-10, hp=14, hy=-8)
    p.key(slap + 1.35, **free, lean=17, ty=-26, hp=22, hy=-38); p.key(t3 - .25, **free, lean=17, ty=-26, hp=24, hy=-34); p.key(t3 + .35, **free, hp=6, hy=0, lean=5, ty=0); p.key(t4 - .1, **free, hp=6, hy=0, lean=5, ty=0); p.key(t4 + .9, **hs, **base)
    print(f'   worker slap at {slap:.2f}s, leaves {t3:.2f}s, ends {p.t:.2f}s'); return p, lambda t: dict(hy=wob(t, 6, 16), spR=wob(t, 6, 13, 2), elR=wob(t, 6, -12, 2), spL=wob(t, 6, 7), elL=wob(t, 6, -9), lean=wob(t, 6, 2, 2)), 6.

def main(names):
    for nm, f in (('HumanEMTA', emt_a), ('HumanEMTB', emt_b), ('HumanWorker', worker)):
        if names and nm not in names: continue
        p, idle, T = f(); fr = p.clip(p.t); idl = p.clip(T, idle); sl = 0
        for i in range(1, len(fr)):   # planted-foot slide between frames, measured at the ball of the foot
            t = i / FPS
            for s in 'LR':
                c = [c for c in p.C[s] if c['t0'] + .16 < t - 1 / FPS and (c['t1'] is None or t < c['t1'] - .34)]
                if c and 'kn' not in c[-1]: sl = max(sl, np.linalg.norm(fr[i][IX['toe' + s]][1] - fr[i - 1][IX['toe' + s]][1]))
        ft = min(f_[IX['toe' + s]][1][2] for f_ in fr for s in 'LR'); write(f'{OUT}/{nm}.glb', build(nm), dict(Perform=fr, Idle=idl)); print(nm, f'{p.t:.2f}s  max planted slide {sl:.3f} cm/frame  lowest toe joint {ft:.2f} (rest 2.6)  hip overreach {p.err:.2f} cm')
if __name__ == '__main__': main(sys.argv[1:])
