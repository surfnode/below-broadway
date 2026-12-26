"""Pops, asleep on his side along the sidewalk facing the street, one arm round the duffel mouth (hand at x~312). Stage coords, cm."""
import numpy as np
from common_1x import *
from set_dressing import read_prims, save_group, place, cloth, folds
from human import head_sdf, skin, strands, noise3, ss
G = 15.4
def quilt(P, a, b, ra, rb, step=6.4, seed=0):
    """Padded coat tube: stitched rings with puckers radiating from every seam."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); t = (P - a) @ ((b - a) / L); s = np.abs((t / step + .5) % 1 - .5) * step
    pk = noise3(P, (1.7, 1.7, 1.7), seed) * .30 * np.exp(-(s / 1.5) ** 2) + noise3(P, 5, seed + 1) * .28
    return cone(P, a, b, ra, rb) + .95 * np.exp(-(s / .62) ** 2) - .35 + pk
def main():
    rng = np.random.default_rng(12); arm = [(392, 103, 27), (357, 89, 22.5), (327, 94.5, 19.6)]
    def torso(P, plain=False):
        Q = (lambda P, a, b, ra, rb, **k: cone(P, a, b, ra, rb)) if plain else quilt
        d = Q(P, (386, 117, 35), (442, 119, 32), 17, 16); d = sm(d, ell(P, (392, 115, 46), (11, 11, 10)), 5)
        d = sm(d, Q(P, arm[0], arm[1], 8.4, 7.2, seed=2), 2.5); d = sm(d, Q(P, arm[1], arm[2], 7.2, 5.8, seed=3), 1.2)
        d = sm(d, Q(P, (393, 108, 49), (415, 93, 38), 8, 6.8, seed=4), 2.5); d = sm(d, Q(P, (415, 93, 38), (398, 88, 26), 6.7, 5.5, seed=5), 1.2)
        # stand-up collar, open at the throat
        c = np.array([379.5, 117, 30.]); r = np.hypot((P[..., 1] - c[1]) / 1.12, P[..., 2] - c[2] - .15 * (P[..., 0] - c[0])); d = sm(d, np.maximum(np.abs(r - 9.2) - .9, np.abs(P[..., 0] - c[0]) - 4.6 + .3 * noise3(P, 3)), 1)
        return np.maximum(d, G - P[..., 2])
    def legs(P):
        w = .45 * noise3(P, (6, 6, 4), 7) + .22 * noise3(P, 2.6, 8)
        d = cone(P, (440, 119, 26), (478, 90, 23), 10.5, 8); d = sm(d, cone(P, (478, 90, 23), (518, 113, 21.5), 8, 5.8), 2)
        e = cone(P, (440, 119, 39), (482, 94, 37), 10.5, 8); e = sm(e, cone(P, (482, 94, 37), (520, 116, 33.5), 8, 5.8), 2)
        return np.maximum(sm(d, e, 1.5) + w, G - P[..., 2])
    def blanket(P):
        i = np.minimum(torso(P, True), legs(P)); d = sm(sm(torso(P, True), legs(P), 9), cone(P, (440, 116, 24), (505, 104, 20), 15, 13), 8) - 2.4
        e = 2.2 * np.sin(P[..., 1] * .21) + 1.2 * np.sin(P[..., 2] * .5) + .5 * noise3(P, 2.4, 9)
        d = d + folds(P, .62) + .4 * noise3(P, (7, 3, 3), 10) + .10 * noise3(P, .9, 11); d = np.maximum(np.maximum(d, 424 + e - P[..., 0]), P[..., 0] - 507 + e)
        return np.maximum(np.maximum(d, .4 - i), G - .2 - P[..., 2])
    parts = [cloth(torso, (315, 74, G - 1), (464, 142, 64), .55, 'PopsCoat'), cloth(legs, (425, 74, G - 1), (532, 134, 54), .6, 'Denim'), cloth(blanket, (415, 64, G - 1), (518, 144, 64), .62, 'Blanket', .04)]
    # head: local face +X -> street (-Y), crown -> -X
    R = np.array([[0, 0, -1.], [-1, 0, 0], [0, 1, 0]]); c = np.array([364.5, 114.5, 28.3])
    def put(m): m['V'] = m['V'] @ R.T + c; m['N'] = m['N'] @ R.T; parts.append(orient(m)); return m
    h = march(lambda P: head_sdf(P, 1., False), (-12, -10, -18.5), (13.5, 10, 13), .23); L, N = h['V'].copy(), h['N'].copy(); put(skin(h, L))
    ab = np.abs(L[:, 1]); den = skin(dict(V=L), L)['UV'][:, 1]; mou = np.exp(-((L[:, 2] + 4.9) / .55) ** 2) * ss(-ab, -3.2, -2.6) * (L[:, 0] > 8) * (ab > .25)
    beard = lambda p: np.stack([.25 * ss(p[:, 0], 3, 8), .15 * np.sign(p[:, 1]), -1 + 0 * p[:, 0]], 1)
    put(strands(rng, L, N, den + 1e-9, 26000, (1.2, 3.6), .15, beard, 'Hair', .3, .3)); put(strands(rng, L, N, mou + 1e-12, 2600, (1., 1.9), .13, lambda p: np.stack([.2 + 0 * p[:, 0], .75 * np.sign(p[:, 1]), -.8 + 0 * p[:, 0]], 1), 'Hair', .3, .2))
    brow = np.exp(-((L[:, 2] - 2.5 - .1 * ab) / .5) ** 2) * ss(ab, .9, 1.5) * ss(-ab, -5.4, -4.4) * (L[:, 0] > 5); put(strands(rng, L, N, brow + 1e-12, 900, (.8, 1.7), .12, lambda p: np.stack([.2 + 0 * p[:, 0], np.sign(p[:, 1]), .3 + 0 * p[:, 0]], 1), 'Hair', .5, .35))
    side = ss(L[:, 2], -7, -4) * ss(-L[:, 2], -5, -3) * (L[:, 0] < 1.5) * (np.hypot(L[:, 0] + 1.2, L[:, 2] + 1) > 3.2); put(strands(rng, L, N, side + 1e-9, 11000, (1.8, 4.2), .15, (-.35, 0, -.8), 'Hair', .25, .28))
    lash = np.exp(-((L[:, 2] + .62) / .14) ** 2) * (np.abs(ab - 3.1) < 1.3) * (L[:, 0] > 7.3); put(strands(rng, L, N, lash + 1e-12, 160, (.3, .55), .05, (.6, 0, -.6), 'HairDark', .4, .2))
    # chunky ribbed knit with a turned-up cuff
    def beanie(P):
        q = P - np.float32([-.8, 0, 2.4]); an = np.arctan2(q[..., 1], q[..., 0]); rib = .20 * np.cos(an * 34); kn = .07 * np.sin(P[..., 2] * 9 + 2.2 * np.abs(np.sin(an * 17)))
        cut = 3.4 - .16 * P[..., 0] - P[..., 2]; d = ell(P, (-1, 0, 3.2), (10.7, 8.8, 10.6)) + rib + kn + .3 * noise3(P, 4, 13); f = np.maximum(ell(P, (-1, 0, 3.2), (11.5, 9.6, 11.2)) + rib * 1.2 + kn, np.abs(cut + 2.0) - 2.0)
        return np.minimum(np.maximum(d, cut), f)
    b = cloth(beanie, (-13.5, -11, 0), (12, 11, 15.5), .2, 'Beanie', .12); put(b)
    def hand(P):
        d = ell(P, (0, 0, 2.6), (6.8, 4.5, 2.0))
        for fy, fl in ((-3.3, 5.6), (-1.1, 6.6), (1.1, 6.2), (3.2, 5.0)):
            k = 5 + fl * .55; d = sm(d, cone(P, (5, fy, 2.5), (k, fy * 1.04, 2.6), 1.0, .86), .5); d = sm(d, cone(P, (k, fy * 1.04, 2.6), (5 + fl, fy, 1.1), .86, .7), .3); d = sm(d, ell(P, (4.6, fy, 3.5), (.85, .75, .6)), .5); d = sm(d, ell(P, (k, fy * 1.04, 3.1), (.7, .8, .5)), .35)
            d = d + .10 * np.exp(-((P[..., 0] - k) / .12) ** 2) * (P[..., 2] > 2.8) * (np.abs(P[..., 1] - fy) < 1) - .12 * ss(-np.hypot((P[..., 0] - 4.4 - fl) / .75, (P[..., 1] - fy) / .55), -1.05, -.9) * (P[..., 2] > 1.3)
            d = sm(d, cone(P, (-3, fy * .55, 4.1), (4.2, fy, 3.9), .28, .25), .6)
        d = sm(d, cone(P, (0, -4, 2.1), (5.4, -7, 1.3), 1.3, .92), .8); d = sm(d, cone(P, (-6, 0, 3), (-14, 0, 4), 2.8, 3.3), 1.2); return np.maximum(d + .03 * noise3(P, .6, 5), .1 - P[..., 2])
    parts.extend(place([skin(march(hand, (-15, -10, 0), (14, 8, 9), .2))], rot('z', np.pi), (319, 95, G)))
    boots = read_prims('BootL', ('BootLeather', 'LaceDark')); parts.extend(place(boots, R, (541, 112, 22.5)) + place(boots, R, (543, 116, 34.5)))
    parts.append(cloth(lambda P: np.maximum(cone(P, (364, 97, 17.4), (364, 135, 17.4), 3.9, 3.9) + .5 * noise3(P, (4, 6, 3), 3) - 1.2 * np.exp(-((P[..., 0] - 364) / 4) ** 2), G - P[..., 2]), (355, 92, G - 1), (373, 140, 23), .35, 'Twill'))
    for p in parts: p.setdefault('UV1', p['UV'])
    save_group('PopsBody', parts); print('PopsBody', sum(len(p['F']) for p in parts), 'tris')
if __name__ == '__main__': main()
