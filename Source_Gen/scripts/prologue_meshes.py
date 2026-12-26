"""Sculpted Prologue 0.1 Backroom & 0.2/0.3 Broadway Shelter props (authored in real cm, exported at S=5.0)."""
import os, numpy as np
from scipy.ndimage import zoom
from scipy.interpolate import CubicSpline
from common_1x import *

OUT = os.path.join(os.path.dirname(__file__), '..', 'meshes')
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(42)

def save_group(name, prims):
    by_mat = {}
    for p in prims:
        p2 = {k: p[k] for k in ('V', 'F', 'N', 'UV', 'mat') if k in p}
        by_mat.setdefault(p['mat'], []).append(p2)
    save_static(os.path.join(OUT, f'{name}.glb'), name, [merge(v) for v in by_mat.values()])

def noise2d(shape, step, oct=4, p=.5, lo=24., seed=0):
    r = np.random.default_rng(seed); out = np.zeros(shape); a = 1.0; w = lo / step
    for _ in range(oct):
        k = [int(np.ceil(s / w)) + 4 for s in shape]; g = r.normal(size=k)
        out += a * zoom(g, [(s + 3 * w) / kk for s, kk in zip(shape, k)], order=3)[:shape[0], :shape[1]]
        a *= p; w = max(w / 2, 1.01)
        if w <= 1.02: break
    return out

def grid(xs, ys, Z, mat, uv=1 / 35.0):
    X, Y = np.meshgrid(xs, ys, indexing='ij'); V = np.stack([X, Y, Z], -1)
    dx = np.gradient(Z, xs, axis=0); dy = np.gradient(Z, ys, axis=1)
    N = norm(np.stack([-dx, -dy, np.ones_like(Z)], -1)); n, m = Z.shape
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing='ij')
    q = (i * m + j).ravel()
    F = np.concatenate([np.stack([q, q + m, q + 1], 1), np.stack([q + 1, q + m, q + m + 1], 1)])
    return orient(dict(V=V.reshape(-1, 3), F=F, N=N.reshape(-1, 3), UV=np.stack([X * uv, Y * uv], -1).reshape(-1, 2), mat=mat))

def surf(V, mat, uv, wrap=False):
    n, m = V.shape[:2]; i, j = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing='ij')
    q = (i * m + j).ravel(); F = np.concatenate([np.stack([q, q + 1, q + m], 1), np.stack([q + 1, q + m + 1, q + m], 1)])
    P = V.reshape(-1, 3); N = vnormals(P, F)
    if wrap:
        K = N.reshape(n, m, 3); K[:, 0] = K[:, -1] = norm(K[:, 0] + K[:, -1]); N = K.reshape(-1, 3)
    return orient(dict(V=P, F=F, N=N, UV=np.asarray(uv, float).reshape(-1, 2), mat=mat))

def rev(pr, mat, n=48, rep=1.):
    pr = np.array(pr, float); a = np.linspace(0, 2 * np.pi, n + 1)
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(pr, axis=0).T))]
    R, A = np.meshgrid(pr[:, 0], a, indexing='ij'); Zz = np.repeat(pr[:, 1:2], n + 1, 1)
    V = np.stack([R * np.cos(A), R * np.sin(A), Zz], -1)
    p = surf(V, mat, np.stack([A / (2 * np.pi) * rep, np.repeat((L / max(L[-1], 1e-4))[:, None], n + 1, 1)], -1), wrap=True)
    return p

def place(P, R, o):
    out = []
    for p in P:
        q = dict(p)
        q['V'] = p['V'] @ R.T + np.array(o, float)
        q['N'] = p['N'] @ R.T
        out.append(orient(q))
    return out

def quadp(o, u, v, mat, warp=.0):
    o, u, v = [np.array(k, float) for k in (o, u, v)]
    n = norm(np.cross(u, v))
    a, b = np.meshgrid(np.linspace(0, 1, 18), np.linspace(0, 1, 22), indexing='ij')
    h = warp * (np.sin(a * 7 + b * 4) * np.sin(b * 9) + 1.2 * np.clip(a + b - 1.5, 0, 1) * 3)
    V = o + a[..., None] * u + b[..., None] * v + n * h[..., None]
    p = surf(V, mat, np.stack([a, 1 - b], -1))
    if (p['N'] @ n).mean() < 0: p['N'] = -p['N']
    return orient(p)

# ==============================================================================
# SCENE 0.1: SCULPTED BREEDER BIN, WIRE RACK LID, BACKROOM & SDF WORKER HAND
# ==============================================================================
def build_scene01():
    # 1. Breeder Bin (68 x 48 x 28 cm) — dark charcoal industrial polypropylene tub + sculpted pine shavings bed!
    xs = np.linspace(-32.5, 32.5, 72); ys = np.linspace(-22.5, 22.5, 52)
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    nz = noise2d(X.shape, 0.9, 4, 0.55, 11.0, 3); nz /= max(nz.std(), 1e-5)
    # Heaped warm nesting corner in back-left (-X, -Y), lower flat clear area near escape corner (+X, +Y)
    nest = 2.1 * np.exp(-(((X + 20) / 14) ** 2 + ((Y + 11) / 12) ** 2))
    edge_heap = 0.85 * (np.clip((np.abs(X) - 24) / 8, 0, 1) ** 2 + np.clip((np.abs(Y) - 15) / 7, 0, 1) ** 2)
    clear_corner = 1.0 - 0.85 * np.exp(-(((X - 26) / 10) ** 2 + ((Y - 15) / 9) ** 2))
    Z = (1.05 + 0.35 * nz + nest + edge_heap) * clear_corner
    Z = np.clip(Z, 0.25, 4.2)
    hz = lambda x, y: Z[np.clip(np.searchsorted(xs, x), 0, len(xs) - 1), np.clip(np.searchsorted(ys, y), 0, len(ys) - 1)]

    bin_parts = [
        grid(xs, ys, Z, 'ShavingsBed', 1 / 18.0),
        # Dark scuffed industrial tub bottom & 4 walls (escape cutout at X=+33.2, Y in [9.0, 21.5], Z in [0.4, 6.2])
        box((0, 0, -0.6), (34.0, 24.0, 0.6), 'CageRim'),
        box((-33.3, 0, 14.0), (0.7, 24.0, 14.0), 'CageClear'),
        box((0, -23.3, 14.0), (34.0, 0.7, 14.0), 'CageClear'),
        box((0, 23.3, 14.0), (34.0, 0.7, 14.0), 'CageClear'),
        box((33.3, -7.5, 14.0), (0.7, 16.5, 14.0), 'CageClear'),   # Front wall left of gap
        box((33.3, 16.2, 17.1), (0.7, 7.2, 10.9), 'CageClear'),    # Front wall above 6.2 cm escape gap!
        # Molded heavy rim lip + side carry handles
        box((0, -24.3, 27.5), (35.2, 1.2, 0.8), 'CageRim'),
        box((0, 24.3, 27.5), (35.2, 1.2, 0.8), 'CageRim'),
        box((-34.5, 0, 27.5), (1.3, 24.5, 0.8), 'CageRim'),
        box((34.5, 0, 27.5), (1.3, 24.5, 0.8), 'CageRim'),
        box((-35.6, 0, 25.8), (1.2, 9.5, 1.1), 'CageRim'),
        # Stainless steel corner food dish at (+16, -15)
        *place([rev([(0.1, 0.2), (4.2, 0.2), (5.0, 2.3), (4.7, 2.35), (3.9, 0.45), (0.1, 0.45)], 'Metal', 40)], np.eye(3), (17.0, -15.5, 0.9)),
    ]

    # 950 Thin Curled 3D Pine Wood-Curl Ribbons hugging the bedding!
    curls = []
    for i in range(950):
        cx = rng.uniform(-31.0, 31.0); cy = rng.uniform(-21.0, 21.0)
        cz = float(hz(cx, cy)) + 0.04
        L = rng.uniform(0.9, 2.6); w = rng.uniform(0.22, 0.58)
        ang = rng.uniform(0, 6.28); curl_k = rng.uniform(0.8, 2.4) * rng.choice([-1, 1])
        s = np.linspace(0, 1, 6)
        arc_x = s * L * np.cos(s * curl_k * 0.7)
        arc_z = 0.28 * L * np.sin(s * np.pi) * rng.uniform(0.4, 1.2)
        C = np.stack([arc_x, 0 * s, arc_z], 1)
        R = rot('z', ang) @ rot('x', rng.normal(0, 0.22))
        sd = np.array([0, w * 0.5, 0])
        V = (np.stack([C - sd, C + sd], 1).reshape(-1, 3)) @ R.T + [cx, cy, cz]
        N = np.tile((np.array([0, 0, 1.0]) @ R.T), (12, 1))
        q = np.arange(5) * 2
        F = np.concatenate([np.stack([q, q + 1, q + 2], 1), np.stack([q + 1, q + 3, q + 2], 1)])
        UV = np.stack([np.repeat(s, 2), np.tile([0., 1.], 6)], 1)
        curls.append(orient(dict(V=V, F=F, N=N, UV=UV, mat='WoodCurl')))
    bin_parts.append(merge(curls))

    # 75 Brown Cylindrical Lab-Chow Food Pellets in & around dish
    pellets = []
    for i in range(75):
        if i < 45:
            px, py = 17.0 + rng.normal(0, 1.9), -15.5 + rng.normal(0, 1.9); pz = 1.45 + rng.uniform(0, 0.6)
        else:
            px, py = rng.uniform(-24, 26), rng.uniform(-19, 14); pz = float(hz(px, py)) + 0.26
        a = rng.uniform(0, 6.28); d = np.array([np.cos(a), np.sin(a), rng.normal(0, .15)])
        pellets.append(tube([np.array([px, py, pz]) - d * 0.55, np.array([px, py, pz]) + d * 0.55], 0.28, 8, 'Pellet'))
    bin_parts.append(merge(pellets))
    save_group('BreederBin', bin_parts)

    # 2. Galvanized Steel Wire-Mesh Lid + Hanging Glass Water Bottle & Ball-Bearing Sipper Tube!
    wire = []
    for x in np.linspace(-33.5, 33.5, 24):
        wire.append(tube([(x, -23.5, 28.5), (x, 23.5, 28.5)], 0.20, 7, 'Metal', False))
    for y in (-23.5, -12.0, 0.0, 12.0, 23.5):
        wire.append(tube([(-33.8, y, 28.8), (33.8, y, 28.8)], 0.30, 8, 'Metal', False))
    # Hanging water bottle + angled stainless sipper spout poking down at (-6, 17, 15..28)
    wire += place([rev([(0.1, 0), (3.8, 0), (4.0, 16), (2.0, 19), (1.8, 21)], 'GlassGreen', 32)], np.eye(3), (-6, 17, 31.0))
    wire += place([rev([(2.0, 0), (2.0, 2.5), (0.5, 2.6)], 'Metal', 24)], np.eye(3), (-6, 17, 28.6))
    wire.append(tube([(-6, 17, 28.8), (-6, 17, 22.5), (-6, 13.0, 14.5)], 0.42, 10, 'Metal', True))
    save_group('BinWireLid', wire)

    # 3. Cracked Semi-Translucent Corner Latch + Rusted Spring Wire Clip
    latch = [
        box((0, 0, 0), (0.9, 6.2, 3.0), 'Polycarb'),
        tube([(0.8, -5.8, 1.2), (1.2, 0.0, 0.4), (0.8, 5.8, -0.6)], 0.34, 8, 'Metal'),
        tube([(0.9, -1.8, 2.8), (1.1, -1.6, -2.6)], 0.30, 8, 'Metal'),
    ]
    save_group('CornerLatch', latch)

    # 4. Tubular Stainless Steel Rolling Utility Cart + Multi-Flap Cardboard Cartons Staircase
    def carton(o, h, yaw, op=.45):
        w, d, t = h
        Q = [box((0, 0, .3), (w, d, .3), 'Cardboard', 1 / 45)] + \
            [box((sx * w, 0, t), (.35, d, t), 'Cardboard', 1 / 45) for sx in (-1, 1)] + \
            [box((0, sy * d, t), (w, .35, t), 'Cardboard', 1 / 45) for sy in (-1, 1)]
        Q.append(box((0, 0, 2 * t - .3), (w, d, .3), 'Cardboard', 1 / 45))  # closed top: an open carton is an inescapable 60 cm pit
        for sx in (-1, 1):
            Q += place([box((sx * w * .5, 0, 0), (w * .48, d, .28), 'Cardboard', 1 / 45)], rot('y', -sx * op), (sx * w, 0, 2 * t))
        return place(Q, rot('z', yaw), o)

    cart = [
        box((0, 0, 85.4), (62.0, 38.0, 1.0), 'Metal'),
        box((0, 0, 46.0), (60.0, 36.0, 0.9), 'Metal'),
        box((0, 0, 12.0), (60.0, 36.0, 0.9), 'Metal'),
    ]
    for sx in (-1, 1):
        for sy in (-1, 1):
            cart.append(tube([(sx * 59, sy * 35, 8), (sx * 59, sy * 35, 88)], 1.45, 12, 'Metal'))
            cart += place([rev([(0.1, -1.8), (4.6, -1.8), (4.6, 1.8), (0.1, 1.8)], 'Black', 24)], rot('x', np.pi / 2), (sx * 56, sy * 33, 4.6))
    cart.append(tube([(60, -35, 88), (66, -35, 97), (66, 35, 97), (60, 35, 88)], 1.35, 12, 'Metal'))
    # Step-down cartons beside cart (+X) so rat hops cleanly 86 -> 60 -> 34 -> 14 -> 0 cm!
    cart += carton((82, 14, 0), (19, 21, 30), 0.12, 0.03)
    cart += carton((114, 18, 0), (17, 19, 17), -0.18, 0.03)
    cart += carton((142, 12, 0), (15, 16, 7), 0.08, 0.03)
    save_group('UtilityCart', cart)

    # 5. Wholesale Backroom Architecture + Conduits + Steel Service Door (with exact 4.6 cm bottom squeeze gap!)
    room = [
        grid(np.linspace(-130, 380, 45), np.linspace(-185, 185, 35), np.zeros((45, 35)), 'Concrete', 1 / 75.0),
        box((-125, 0, 135), (5, 185, 135), 'Brick', 1 / 120),
        box((125, -180, 135), (255, 5, 135), 'Brick', 1 / 120),
        box((125, 180, 135), (255, 5, 135), 'Brick', 1 / 120),
        box((125, 0, 265), (255, 185, 4), 'Concrete', 1 / 90),
        # Front brick wall at X = 350 with steel service doorway Y in [-48, 48]
        box((350, -116, 135), (6, 68, 135), 'Brick', 1 / 120),
        box((350, 116, 135), (6, 68, 135), 'Brick', 1 / 120),
        box((350, 0, 238), (6, 52, 27), 'Brick', 1 / 120),
        # Steel doorframe + heavy painted steel alley door suspended at Z = 4.6 cm!
        box((348, -50, 110), (3.5, 3.0, 110), 'Metal'),
        box((348, 50, 110), (3.5, 3.0, 110), 'Metal'),
        box((350, 0, 108.3), (2.4, 47.5, 103.7), 'DoorPaint', 1 / 100),
        box((347.4, 0, 24.0), (0.3, 44.0, 14.0), 'Metal'),         # Stainless kickplate right at rat eye-level!
        box((350, 0, 4.9), (3.2, 47.5, 0.45), 'Black'),            # Rusted rubber weather-stripping lip
        tube([(345, -36, 98), (341, -36, 98), (341, 36, 98), (345, 36, 98)], 1.2, 10, 'Metal'), # Panic push-bar
        # Baseboards & steel electrical conduits along brick walls
        box((125, -174, 5.5), (245, 1.0, 5.5), 'Wood'),
        box((125, 174, 5.5), (245, 1.0, 5.5), 'Wood'),
        tube([(-90, 173, 35), (340, 173, 35)], 1.6, 10, 'Metal'),
        tube([(210, 173, 12), (210, 173, 240)], 1.4, 10, 'Metal'),
        box((210, 170, 95), (12, 4, 16), 'Metal'),
        # Adjacent stacked breeder tubs on rack (-Y side)
        box((-10, -82, 86), (34, 24, 1.0), 'Metal'),
        # Twin-tube industrial fluorescent ceiling hood
        box((30, 0, 252), (72, 14, 4), 'Metal'),
        tube([(-36, -3.5, 246), (96, -3.5, 246)], 1.8, 12, 'Bulb'),
        tube([(-36, 3.5, 246), (96, 3.5, 246)], 1.8, 12, 'Bulb'),
        # Wet exterior alley asphalt beyond steel door
        grid(np.linspace(350, 560, 20), np.linspace(-185, 185, 20), np.full((20, 20), -0.2), 'Asphalt', 1 / 60.0),
    ]
    save_group('BackroomShell', room)

    # 6. Marched-SDF Stock Worker Hand & Forearm (organic fingers, knuckles, thumb & work-coat cuff!)
    def hand_sdf(P):
        d = ell(P, (0, 0, 0), (8.2, 5.6, 2.1))  # Palm
        for fy, fl, fx in ((-3.9, 6.2, 7.2), (-1.4, 7.2, 7.8), (1.3, 6.8, 7.6), (3.8, 5.4, 6.8)):
            d = sm(d, cone(P, (fx - 1.5, fy, 0.1), (fx + fl, fy * 1.06, -0.5), 1.15, 0.85), 0.7)
        d = sm(d, cone(P, (1.5, -4.8, -0.2), (6.5, -8.8, -0.8), 1.35, 0.95), 0.9)  # Thumb
        d = sm(d, cone(P, (-6.5, 0, 0.4), (-22.0, 0, 3.2), 4.2, 5.4), 1.2)         # Wrist/forearm
        return d
    hm = march(hand_sdf, (-24, -12, -4), (18, 10, 10), 0.35)
    hm['mat'] = 'RatBody'; hm['UV'] = np.stack([np.ones(len(hm['V'])), np.full(len(hm['V']), 0.45)], 1)
    cuff = tube([(-12, 0, 1.4), (-28, 0, 4.2)], [5.2, 6.4], 24, 'Coat')
    save_group('WorkerHand', [hm, cuff])


# ==============================================================================
# SCENES 0.2 & 0.3: BROADWAY SIDEWALK SHELTER (Sits on Teaser Curb/Ground/Walls!)
# ==============================================================================
def build_broadway_shelter():
    # 1. Theater Overhang Marquee Canopy & Storm-Drain Interior Ledge (fits Teaser Curb.glb at y=42..150, z=15!)
    awning = [
        # Ribbed metal theater marquee overhang protecting clear sidewalk alcove (x in [245, 415], y in [42, 150], z = 235)
        box((330, 96, 236), (88, 55, 4.5), 'Metal'),
        box((330, 41, 233), (88, 2.0, 7.5), 'Brass'),
        tube([(248, 148, 175), (248, 46, 232)], 1.6, 10, 'Metal'),
        tube([(412, 148, 175), (412, 46, 232)], 1.6, 10, 'Metal'),
        # Dry concrete interior storm-drain shelf right behind Teaser Curb.glb bars (x in [-33, 33], y in [43, 105], z = -1.6)
        box((0, 74, -2.4), (33.5, 31.0, 0.9), 'Concrete', 1 / 50.0),
    ]
    save_group('BroadwayAwning', awning)

    # 2. Pops' Warped Corrugated Cardboard Mat + Wrinkled SDF Open Canvas Duffel Bag
    def duffel_sdf(P):
        # An even cloth shell with an open front mouth toward (-X, -Y); the cut edge carries a rolled hem so it never thins out
        outer = sm(ell(P, (0, 0, 9.5), (24.0, 13.5, 10.5)), ell(P, (-14, 0, 8.5), (12.0, 12.5, 9.2)), 3.0)
        outer = outer + 0.45 * np.sin(P[..., 0] * 0.35 + P[..., 2] * 0.25) * np.cos(P[..., 1] * 0.3) + .22 * np.sin(P[..., 0] * 1.1 + 2 * np.sin(P[..., 2] * .4)) * np.exp(-((P[..., 2] - 13) / 5) ** 2)
        outer = -sm(-outer, P[..., 2] - .15, .8)      # flat base
        mouth = ell(P, (-16.0, -9.0, 8.8), (13.5, 11.0, 7.2))
        shell = -sm(-(np.abs(outer + .55) - .5), mouth, .4)
        return np.maximum(sm(shell, np.hypot(outer + .55, mouth) - .8, .35), -P[..., 2])
    df = march(duffel_sdf, (-29, -18, -0.5), (28, 18, 22), 0.3)
    # box-mapped cloth: every face takes its texture from the side it looks at, so nothing stretches at the hem or inside
    V, F = df['V'], df['F']; ax = np.abs(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])).argmax(1)
    u, inv = np.unique(np.stack([F.ravel(), np.repeat(ax, 3)], 1), axis=0, return_inverse=True); W = V[u[:, 0]]; k = u[:, 1]
    df = dict(V=W, N=df['N'][u[:, 0]], F=inv.reshape(-1, 3), mat='DuffelCanvas', UV=np.where((k == 0)[:, None], W[:, [1, 2]], np.where((k == 1)[:, None], W[:, [0, 2]], W[:, [0, 1]])) * .06)
    mat_a = quadp((-52, -32, 0.25), (104, 0, 0), (0, 62, 0), 'Cardboard', warp=0.22)
    mat_b = quadp((-46, -28, 0.55), (88, 4, 0), (-3, 54, 0), 'Cardboard', warp=0.18)
    save_group('PopsDuffel', [mat_a, mat_b, df])

    # 3. Pops' Sculpted SDF Weathered Hand, Knuckles & Folded Heavy Wool Coat Sleeve
    def pops_hand_sdf(P):
        d = ell(P, (0, 0, 2.4), (6.8, 4.8, 2.0))
        for fy, fl, curl_z in ((-3.3, 5.6, -0.6), (-1.1, 6.4, -0.5), (1.1, 6.0, -0.7), (3.2, 4.8, -0.9)):
            d = sm(d, cone(P, (5.2, fy, 2.3), (5.2 + fl * .65, fy, 2.1), 1.05, 0.88), 0.6)
            d = sm(d, cone(P, (5.2 + fl * .65, fy, 2.1), (5.2 + fl, fy * .95, 1.2 + curl_z * .3), 0.88, 0.72), 0.45)
        d = sm(d, cone(P, (1.5, -4.2, 1.9), (6.2, -7.2, 1.1), 1.25, 0.88), 0.7)
        return np.maximum(d, 0.1 - P[..., 2])
    ph = march(pops_hand_sdf, (-9, -10, 0), (15, 8, 7), 0.24)
    ph['mat'] = 'RatBody'; ph['UV'] = np.stack([np.ones(len(ph['V'])), np.full(len(ph['V']), 0.35)], 1)
    sleeve_pts = [(-5.0, 0, 3.2), (-14.0, 2.0, 4.8), (-28.0, 5.0, 7.2), (-44.0, 9.0, 10.5)]
    cuff = tube([(-2.5, 0, 2.8), (-8.5, 1.0, 3.8)], [4.4, 5.0], 28, 'Twill')
    coat = tube(sleeve_pts, [5.6, 7.2, 8.8, 10.2], 32, 'Coat')
    save_group('PopsArm', [ph, cuff, coat])

    # 4. Fluted 21-Crimp Metal Bottle Cap with Glinting Water Meniscus!
    a = np.linspace(0, 2 * np.pi, 65); rr = 1.55 + .11 * np.cos(21 * a)
    ring = np.stack([rr * np.cos(a), rr * np.sin(a), 0 * a + 0.05], 1)
    top = np.stack([1.42 * np.cos(a), 1.42 * np.sin(a), 0 * a + 0.78], 1)
    rim_in = np.stack([1.32 * np.cos(a), 1.32 * np.sin(a), 0 * a + 0.22], 1)
    Vc = np.r_[ring, top, rim_in, [[0, 0, 0.20]]]
    k = np.arange(64)
    Fc = np.concatenate([
        np.stack([k, k + 1, k + 65], 1), np.stack([k + 1, k + 66, k + 65], 1),
        np.stack([k + 65, k + 66, k + 130], 1), np.stack([k + 66, k + 131, k + 130], 1),
        np.stack([k + 130, k + 131, np.full(64, 195)], 1)
    ])
    cap_shell = orient(dict(V=Vc, F=Fc, N=vnormals(Vc, Fc), UV=Vc[:, :2] * .2, mat='CapRed'))
    meniscus = cyl((0, 0, 0.58), 1.34, 0.16, 32, 'Water')
    save_group('BottleCap', [cap_shell, meniscus])

    # 5. Sculpted Perforated Saltine Cracker
    xs_c = np.linspace(-2.4, 2.4, 28); ys_c = np.linspace(-2.4, 2.4, 28)
    Xc, Yc = np.meshgrid(xs_c, ys_c, indexing='ij')
    Zc = 0.42 + 0.05 * np.sin(Xc * 4) * np.cos(Yc * 4)
    for dx in (-1.2, 0.0, 1.2):
        for dy in (-1.2, 0.0, 1.2):
            Zc -= 0.22 * np.exp(-(((Xc - dx) / 0.22) ** 2 + ((Yc - dy) / 0.22) ** 2))
    cracker_top = grid(xs_c, ys_c, Zc, 'Cardboard', 1 / 5.0)
    cracker_base = box((0, 0, 0.20), (2.4, 2.4, 0.18), 'Cardboard', 1 / 5.0)
    save_group('SaltineCracker', [cracker_base, cracker_top])

    # 6. Marched-SDF Torn Crusty Sourdough Bread Heel
    def bread_sdf(P):
        d = ell(P, (0, 0, 1.3), (3.8, 2.4, 1.6))
        d += 0.18 * np.sin(P[..., 0] * 2.3) * np.cos(P[..., 1] * 2.7 + P[..., 2] * 1.9)
        d = np.maximum(d, -P[..., 2])
        d = np.maximum(d, P[..., 0] - 2.4 + 0.35 * np.sin(P[..., 1] * 3.1))  # Torn crumb face!
        return d
    bm = march(bread_sdf, (-4.5, -3.2, -0.2), (3.5, 3.2, 3.5), 0.14)
    bm['mat'] = 'Wood'; bm['UV'] = bm['V'][:, :2] * 0.18
    save_group('BreadCrust', [bm])

    # 7. Steel Broadway Street Newspaper Vending Box
    rack = [
        box((0, 0, 42), (21, 17, 36), 'DoorPaint', 1 / 60),
        box((0, 0, 82), (22, 18, 6), 'DoorPaint', 1 / 60),
        box((0, -17.3, 60), (16, 0.5, 13), 'News', 1 / 34, R=np.diag([-1., 1, 1])),
        box((0, -17.6, 60), (17.5, 0.4, 14.5), 'Metal'),
        box((-17, -14, 3), (3, 3, 3), 'Metal'), box((17, -14, 3), (3, 3, 3), 'Metal'),
        box((-17, 14, 3), (3, 3, 3), 'Metal'), box((17, 14, 3), (3, 3, 3), 'Metal'),
    ]
    save_group('NewspaperRack', rack)

    # 8. Smooth 240-Segment Twisted CubicSpline Atmospheric Scent Ribbon
    pts = [(0, 0, 2.2), (22, 5, 3.4), (48, -4, 2.8), (76, 6, 4.2), (105, -3, 3.5), (135, 4, 5.0)]
    n = 240; t = np.linspace(0, 1, n); C = CubicSpline(np.linspace(0, 1, len(pts)), np.array(pts, float))(t)
    T = norm(np.gradient(C, axis=0))
    a = .55 * np.sin(t * 9) + .45 * np.sin(t * 21 + 1)
    up = np.stack([-T[:, 1] * np.sin(a), T[:, 0] * np.sin(a), np.cos(a)], 1)
    ks = np.linspace(-1, 1, 7)
    Vr = (C[:, None] + up[:, None] * ks[None, :, None] * 2.1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(n - 1), np.arange(6), indexing='ij'); q = (i * 7 + j).ravel()
    Fr = np.concatenate([np.stack([q, q + 1, q + 7], 1), np.stack([q + 1, q + 8, q + 7], 1)])
    save_static(os.path.join(OUT, 'ScentRibbon.glb'), 'ScentRibbon', [
        dict(V=Vr, F=Fr, N=np.tile([0, 0, 1.], (len(Vr), 1)), UV=np.stack([np.repeat(t, 7), np.tile((ks + 1) / 2, n)], 1), mat='Scent')
    ])

if __name__ == '__main__':
    build_scene01()
    build_broadway_shelter()
    print("DONE sculpted 5x prologue_meshes.")
