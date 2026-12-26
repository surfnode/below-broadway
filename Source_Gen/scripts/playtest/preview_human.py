"""Fast offline look at human.py output (no engine): python playtest/preview_human.py out.png"""
import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..')); import human as H
from PIL import Image, ImageDraw
COL = dict(Glove=(60,110,200), Black2=(35,35,40), Steel=(190,190,200), Paper2=(230,230,220), Skin=(205,150,120), EMTNavy=(60,75,115), WorkShirt=(120,60,55), Apron=(60,90,70), Twill=(70,70,80), EMTTrouser=(50,54,68), Denim=(60,80,120), HiVis=(230,235,120), BootLeather=(70,50,35), Hair=(150,145,140), HairDark=(50,35,28), Torch=(30,30,30), EyeWhite=(235,235,230), RatEye=(20,15,10), MedPack=(180,40,30), LaceDark=(30,25,20), BusGlow=(255,250,220))
def soup(P):
    out = []
    for p in P:
        t = p['F']; e = p['V'][t]; ar = np.linalg.norm(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]), axis=1); n = np.clip((ar * 14).astype(int) + 1, 1, 60); i = np.repeat(np.arange(len(t)), n); r = np.random.default_rng(0).dirichlet((1, 1, 1), len(i))
        mix = lambda a: np.einsum('ij,ijk->ik', r, a[t[i]]); k = t[i, 0]; out.append((mix(p['V']), mix(p['N']), p['J'][k], p['W'][k], np.tile(COL.get(p['mat'], (200, 0, 200)), (len(i), 1))))
    return [np.concatenate(x) for x in zip(*out)]
REST = np.array([H.POS[b] for b in H.B])
def draw(S, fr, eye, at, scale, wh):
    V, N, J, W, C = S
    if fr is not None:
        R = np.array([f[0] for f in fr]); p = np.array([f[1] for f in fr]); V2 = np.zeros_like(V); N2 = np.zeros_like(N)
        for k in range(4): r = R[J[:, k]]; V2 += W[:, k:k+1] * (np.einsum('nij,nj->ni', r, V - REST[J[:, k]]) + p[J[:, k]]); N2 += W[:, k:k+1] * np.einsum('nij,nj->ni', r, N)
        V, N = V2, H.norm(N2)
    f = H.norm(np.subtract(at, eye).astype(float)); rt = H.norm(np.cross([0, 0, 1.], f)); up = np.cross(f, rt); q = V - at; w, h = wh
    x = (w / 2 + q @ rt * scale).astype(int); y = (h / 2 - q @ up * scale).astype(int); d = q @ f; ok = (x >= 0) & (x < w) & (y >= 0) & (y < h); o = np.argsort(-d[ok]); im = np.full((h, w, 3), 28, np.uint8)
    sh = .25 + .75 * np.clip(np.abs(N @ H.norm(-f + .7 * up + .5 * rt)) if False else N @ H.norm(-f + .7 * up + .5 * rt), 0, 1); im[y[ok][o], x[ok][o]] = np.clip(C * sh[:, None], 0, 255)[ok][o]; return Image.fromarray(im)
if __name__ == '__main__':
    rows = []
    for nm, f in (('HumanEMTA', H.emt_a), ('HumanEMTB', H.emt_b), ('HumanWorker', H.worker)):
        p, idle, T = f(); S = soup(H.build(nm)); ts = dict(HumanEMTA=(1.2, 1.5, 1.8, 3.6, p.t - 1.2, p.t), HumanEMTB=(1.0, 1.25, 1.5, 3.4, 5.6, p.t), HumanWorker=(0, 1.2, 3., 6.1, 7.6, 9.8))[nm]; r = []
        for t in ts:
            G = p.pose(t); fr = [G[b] for b in H.B]; c = np.r_[G['pelvis'][1][:2], 85]; y = p.pelvis(t)[2]; v = H.Rz(y) @ [.35, -1]; r.append(draw(S, fr, c + [v[0] * 100, v[1] * 100, 10], c, 1.75, (230, 350)))
        r += [draw(S, None, H.HC + [100, 55, 5], H.HC, 11, (300, 350)), draw(S, None, H.HC + [100, 0, 0], H.HC, 11, (300, 350)), draw(S, None, [100, 20, 110], [0, 0, 88], 1.75, (230, 350))]
        im = Image.new('RGB', (sum(i.width for i in r), 350)); x = 0
        for i in r: im.paste(i, (x, 0)); x += i.width
        rows.append(im)
    o = Image.new('RGB', (rows[0].width, 350 * len(rows)))
    for i, r in enumerate(rows): o.paste(r, (0, 350 * i))
    o.save(sys.argv[1])
