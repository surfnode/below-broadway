"""Set pieces the first prologue build never had: Pops, bus, ambulance, EMT upper bodies, backroom stock, set-edge closures.
Authored in real cm. Stage pieces use street-stage coordinates (add the stage ox in the level builder)."""
import os, json, struct, numpy as np
from common_1x import *
from prologue_meshes import save_group, place, rev, grid, OUT

rng = np.random.default_rng(77)
SKIN = lambda m, v=.35: (m.update(mat='RatBody', UV=np.stack([np.ones(len(m['V'])), np.full(len(m['V']), v)], 1)), m)[1]
def cloth(f, lo, hi, h, mat, uv=.05):
    m = march(f, lo, hi, h); m['mat'] = mat
    m['UV'] = np.stack([m['V'][:, 0] + .4 * m['V'][:, 1], m['V'][:, 2] + .6 * m['V'][:, 1]], 1) * uv
    return m
def folds(P, a=.5):
    # long creases running round the limb/body, domain-warped so they never form a regular bump grid
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    w = x * .30 + 1.7 * np.sin(z * .11 + y * .07) + 1.1 * np.sin(y * .13 - z * .05 + 2)
    v = x * .13 - z * .16 + 1.5 * np.sin(x * .06 + y * .09)
    return a * (.9 - 1.5 * np.abs(np.sin(w)) ** .7 * (.55 + .45 * np.sin(v)))

def _glb(path):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]
    return bytearray(b), json.loads(b[20:20 + n]), 28 + n
def _view(b, j, base, i, n, t='<f4'):
    a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]
    return np.ndarray((a['count'], n), t, b, base + v.get('byteOffset', 0) + a.get('byteOffset', 0))
def read_prims(name, mats):
    b, j, base = _glb(os.path.join(OUT, name + '.glb')); out = []
    for p in j['meshes'][0]['primitives']:
        m = j['materials'][p['material']]['name']
        if m not in mats: continue
        g = lambda k, n: _view(b, j, base, p['attributes'][k], n).astype(float)
        out.append(orient(dict(V=g('POSITION', 3)[:, [0, 2, 1]] * 100 / S, N=g('NORMAL', 3)[:, [0, 2, 1]], UV=g('TEXCOORD_0', 2),
                               F=_view(b, j, base, p['indices'], 1, '<u4').reshape(-1, 3).astype(int), mat=m)))
    return out

def fix_mirrored_signs():
    """UE is left-handed: on walls seen looking toward +Y, U must fall as X rises. Idempotent."""
    path = os.path.join(OUT, 'Props.glb'); b, j, base = _glb(path); done = []
    for p in j['meshes'][0]['primitives']:
        m = j['materials'][p['material']]['name']
        if m not in ('Marker', 'PosterA', 'PosterB'): continue
        V = _view(b, j, base, p['attributes']['POSITION'], 3); U = _view(b, j, base, p['attributes']['TEXCOORD_0'], 2)
        F = _view(b, j, base, p['indices'], 1, '<u4').ravel().reshape(-1, 3)
        lab = np.arange(len(V))                         # connected pieces = individual posters
        while True:
            l2 = lab.copy(); np.minimum.at(l2, F.ravel(), np.repeat(lab[F].min(1), 3))
            if (l2 == lab).all(): break
            lab = l2
        for k in np.unique(lab):
            s = lab == k
            if V[s, 2].mean() <= 0 or np.ptp(V[s, 0]) < 1e-4: continue
            if np.polyfit(V[s, 0], U[s, 0], 1)[0] > 0: U[s, 0] = 1 - U[s, 0]; done.append(m)
    open(path, 'wb').write(b); print('unmirrored', done)

def rbox(c, h, r, mat, n=6, uv=.01):
    """Box extruded along X with rounded Y/Z corners."""
    a = np.concatenate([np.linspace(k * np.pi / 2, (k + 1) * np.pi / 2, n) for k in range(4)])
    cy = np.repeat([1, -1, -1, 1], n) * (h[1] - r) + r * np.cos(a); cz = np.repeat([1, 1, -1, -1], n) * (h[2] - r) + r * np.sin(a)
    m = len(a); q = np.arange(m); k = (q + 1) % m; ps = []
    V = np.concatenate([np.stack([np.full(m, sx * h[0]), cy, cz], 1) for sx in (-1, 1)]); N = np.tile(np.stack([0 * a, np.cos(a), np.sin(a)], 1), (2, 1))
    ps.append(orient(dict(V=V + c, F=np.r_[np.stack([q, k, q + m], 1), np.stack([k, k + m, q + m], 1)], N=N, UV=np.stack([V[:, 0], V[:, 2] + V[:, 1]], 1) * uv, mat=mat)))
    for sx in (-1, 1):
        V = np.r_[[[sx * h[0], 0, 0]], np.stack([np.full(m, sx * h[0]), cy, cz], 1)]
        ps.append(orient(dict(V=V + c, F=np.stack([0 * q, q + 1, k + 1], 1), N=np.tile([sx, 0, 0.], (m + 1, 1)), UV=V[:, 1:] * uv, mat=mat)))
    return ps
def wheel(x, y, r, w):
    pr = [(.1, -w * .3), (r * .5, -w * .35), (r * .55, -w / 2), (r * .93, -w / 2), (r, -w * .3), (r, w * .3), (r * .93, w / 2), (r * .55, w / 2), (r * .5, w * .35), (.1, w * .3)]
    return place([rev(pr, 'Black', 40)], rot('x', np.pi / 2), (x, y, r)) + place([rev([(.1, -w * .37), (r * .5, -w * .37), (r * .5, w * .37), (.1, w * .37)], 'Metal', 28)], rot('x', np.pi / 2), (x, y, r))

def bus():
    """12 m city bus, nose +X, centred on its footprint."""
    L, W, H = 600, 127, 300
    b = rbox((0, 0, 168), (L, W, 132), 16, 'BusOrange') + rbox((0, 0, H + 6), (L * .7, W * .75, 12), 8, 'AmbWhite') + [box((0, 0, 32), (L - 14, W - 6, 10), 'Black')]
    for sy in (-1, 1):
        for i in range(8):
            x = -505 + i * 137
            b += [box((x, sy * (W + .3), 205), (62, .5, 46), 'BusGlow'), box((x + 66, sy * (W + .8), 205), (3.5, .8, 48), 'Black')]
        b += [box((0, sy * (W + .5), 105), (L - 4, .6, 5), 'AmbWhite')]
        for x in (-330, 395): b += wheel(x, sy * (W - 13), 49, 28)
        b += [box((L + 1, sy * 92, 75), (1.6, 17, 10), 'Bulb'), box((-L - 1, sy * 105, 90), (1.6, 9, 16), 'LampRed')]
    b += [box((L + .6, 0, 190), (1, 112, 62), 'GlassDark'), box((L + 1, 0, 275), (1, 78, 11), 'BusGlow'), box((L + 1, 0, 45), (4, 118, 10), 'Black')]
    save_group('MetroBus', b)

def ambulance():
    """Parked nose-out at the alley mouth; open rear doors face the alley (-X). Origin = rear bumper centre on the ground."""
    b = [box((150, 0, 62), (150, 104, 4), 'Metal'), box((150, 0, 262), (150, 104, 4), 'AmbWhite'), box((298, 0, 160), (3, 104, 100), 'AmbWhite')]
    for sy in (-1, 1):
        b += [box((150, sy * 104, 162), (150, 3, 102), 'AmbWhite'), box((150, sy * 107.4, 120), (150, .5, 11), 'CapRed'), box((150, sy * 107.4, 215), (55, .6, 20), 'GlassDark')]
        D = place([box((0, 51, 0), (2.4, 51, 97), 'AmbWhite'), box((-2.8, 51, 45), (.5, 33, 24), 'GlassDark'), box((-2.8, 51, -30), (.5, 50, 9), 'CapRed')], np.diag([1, sy, 1.]) @ rot('z', np.radians(118)), (-2, sy * 104, 162))
        b += D + [box((-3, sy * 88, 252), (3, 13, 7), 'LampRed' if sy < 0 else 'LampBlue'), box((-3, sy * 94, 48), (3, 8, 7), 'LampRed')]
        for x in (75, 430): b += wheel(x, sy * 88, 39, 26)
        b += [box((90, sy * 78, 92), (75, 22, 26), 'DoorPaint'), box((150, sy * 98, 200), (120, 5, 30), 'AmbWhite')]
    b += [box((150, 0, 257), (110, 16, 1.2), 'BusGlow'), box((-14, 0, 46), (14, 92, 3), 'Metal'),
          box((100, 0, 88), (92, 26, 4), 'Black'), box((100, 0, 95), (88, 24, 4), 'Paper')]
    b += [tube([(x, y, 66), (x, y, 85)], 1.6, 10, 'Metal') for x in (30, 170) for y in (-20, 20)]
    b += rbox((370, 0, 128), (72, 98, 78), 14, 'AmbWhite') + rbox((478, 0, 92), (40, 94, 42), 14, 'AmbWhite') + [box((440, 0, 172), (4, 84, 28), 'GlassDark'), box((255, 0, 42), (255, 90, 10), 'Black')]
    b += [box((335, sy * 50, 212), (14, 42, 7), 'LampRed' if sy < 0 else 'LampBlue') for sy in (-1, 1)]
    save_group('Ambulance', b)

def closures():
    """Dead-end passage beside Pops (wall opening x 330..430) and the ground missing west of x=-160."""
    xs = np.linspace(-420, -158, 60); ys = np.linspace(-240, 41, 60); X, Y = np.meshgrid(xs, ys, indexing='ij')
    b = [grid(xs, ys, .12 + .25 * np.sin(X * .06) * np.cos(Y * .05), 'Asphalt', 1 / 60),
         box((380, 206, 12.2), (54, 57, 3), 'Concrete', 1 / 70), box((436, 207, 400), (5, 57, 400), 'Brick', 1 / 180), box((380, 266, 400), (60, 5, 400), 'Brick', 1 / 180),
         box((380, 259.6, 120), (45, 1.6, 104), 'DoorPaint', 1 / 100), box((380, 258, 45), (43, .5, 14), 'Metal'), box((412, 256.5, 118), (1.6, 2.4, 8), 'Metal')]
    b += [box((380 + s * 47.5, 258.6, 121), (3, 3, 106), 'Metal') for s in (-1, 1)] + [box((380, 258.6, 228), (50, 3, 3), 'Metal'), box((380, 252, 240), (12, 7, 4), 'Metal'), box((380, 251, 235.4), (9, 5, .8), 'BusGlow')]
    b += [tube([(424, 252, 15), (424, 252, 700)], 4, 14, 'Metal'), box((348, 236, 33), (14, 18, 18), 'Cardboard', 1 / 45), box((350, 238, 62), (11, 13, 11), 'Cardboard', 1 / 45)]
    save_group('AlleyClosure', b)

def backroom():
    b = []
    def rack(x0, x1, y0, y1, levels, top):
        for x in (x0, x1):
            for y in (y0, y1): b.append(tube([(x, y, 0), (x, y, top)], 1.5, 10, 'Metal'))
        for z in levels:
            b.append(box(((x0 + x1) / 2, (y0 + y1) / 2, z), ((x1 - x0) / 2, (y1 - y0) / 2, .7), 'Metal'))
            b.extend(box(((x0 + x1) / 2, y, z - 1.8), ((x1 - x0) / 2, .8, 1.8), 'Metal') for y in (y0, y1))
    def ctn(x, y, z, w, d, h, yaw=0.):
        R = rot('z', yaw); b.extend(place([box((0, 0, h), (w, d, h), 'Cardboard', 1 / 45), box((0, 0, 2 * h + .1), (w, 2.4, .15), 'Paper'), box((0, d + .1, h * 1.75), (2.4, .15, h * .25), 'Paper'), box((0, -d - .1, h * 1.75), (2.4, .15, h * .25), 'Paper')], R, (x, y, z)))
    tubs = []
    def tub(x, y, z, w=30, d=20, h=11):
        t = .5; tubs.extend([box((x, y, z + 2.2), (w - .8, d - .8, 1.9), 'ShavingsBed', 1 / 18), box((x, y, z + .3), (w, d, .3), 'CageClear')])
        tubs.extend([box((x + s * (w - t), y, z + h), (t, d, h), 'CageClear') for s in (-1, 1)] + [box((x, y + s * (d - t), z + h), (w - 2 * t, t, h), 'CageClear') for s in (-1, 1)])
        tubs.extend([box((x + s * (w + .3), y, z + 2 * h), (1.1, d + 1.4, .8), 'CageRim') for s in (-1, 1)] + [box((x, y + s * (d + .3), z + 2 * h), (w, 1.1, .8), 'CageRim') for s in (-1, 1)])
        tubs.append(box((x, y - d - .4, z + h), (6, .3, 4), 'Paper')); tubs.append(box((x, y + d + .4, z + h), (6, .3, 4), 'Paper'))
        tubs.extend(tube([(x + k, y - d, z + 2 * h + .9), (x + k, y + d, z + 2 * h + .9)], .22, 6, 'Metal', False) for k in np.linspace(-w + 2, w - 2, 15))
    for z in (87.2, 119): tub(-10, -82, z, 32, 22, 12.6)
    def sack(x, y, z, yaw):
        m = march(lambda P: np.maximum(np.abs(P[..., 2]) - 8.5, 0) + ell(P, (0, 0, 0), (33, 21, 9.5)) + .5 * np.sin(P[..., 0] * .35) * np.sin(P[..., 1] * .4), (-36, -24, -11), (36, 24, 11), 1.1)
        m['mat'] = 'CupPaper'; b.extend(place([m, box((0, 0, 9.3), (15, 10, .3), 'CapRed')], rot('z', yaw), (x, y, z + 9)))
    # frame under the two tubs that floated beside the cart, plus lower stock
    rack(-46, 26, -108, -57, (30, 58, 85, 115.6), 185); tub(-10, -82, 31); ctn(-28, -82, 58.8, 14, 18, 11); ctn(6, -80, 58.8, 13, 16, 10, .08)
    # long wall racks
    rack(60, 240, -172, -128, (14, 62, 110, 158), 205); rack(40, 190, 130, 170, (14, 62, 110, 158), 205)
    for k, z in enumerate((14.8, 62.8, 110.8, 158.8)):
        for i, x in enumerate(np.arange(94, 225, 66)):
            if (k + i) % 3: tub(x, -149, z)
            else: ctn(x - 12, -150, z, 17, 17, 14, .06 * (i - 1)); ctn(x + 20, -148, z, 12, 15, 10 + 2 * k, -.1)
        for i, x in enumerate((64, 100, 134, 168)):
            if (i + k) % 4 != 1: ctn(x, 150, z, 14, 16, 9 + 3 * ((i * 7 + k * 3) % 4), .05 * (i - 2))
            else: b.extend(place([rev([(.1, 0), (6.5, 0), (6.5, 17), (4, 20), (4, 23), (.1, 23)], 'GlassGreen', 28)], np.eye(3), (x + dx, 150, z)) [0] for dx in (-9, 7))
    for i, (x, y, yaw) in enumerate(((262, -140, .1), (264, -138, -.12), (260, -141, .2), (263, -139, 0))): sack(x, y, i * 16.5, np.pi / 2 + yaw)
    ctn(300, 142, 0, 26, 24, 22, .15); ctn(298, 143, 44.4, 20, 20, 15, -.1); ctn(250, 150, 0, 18, 18, 18, -.2)
    # mop bucket + mop
    b.extend(place([rev([(.1, 1), (15, 1), (18, 30), (18.8, 30.5), (17.2, 30.5), (14.2, 2.5), (.1, 2.5)], 'BusOrange', 36)], np.eye(3), (308, -118, 3)))
    b.extend([tube([(308, -118, 8), (318, -166, 150)], 1.3, 10, 'Wood'), box((308, -118, 33), (8, 10, 3), 'Metal')])
    save_group('BackroomStock', b); save_group('BackroomTubs', tubs)

if __name__ == '__main__':
    fix_mirrored_signs(); bus(); ambulance(); closures(); backroom(); print('DONE set_dressing')
