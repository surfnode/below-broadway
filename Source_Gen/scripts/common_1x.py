import numpy as np, json, struct

S = 5.0  # Stage scale matching BelowBroadwayTeaser v5 (authored in real cm, exported 5x for Lumen/VSM/Bokeh precision)

def ueg(v):
    """UE cm (x,y,z) -> glTF metres (x,z,y)"""
    v = np.asarray(v, float)
    return np.stack([v[..., 0], v[..., 2], v[..., 1]], -1)

def norm(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

def vnormals(V, F):
    n = np.zeros_like(V)
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    for i in range(3):
        np.add.at(n, F[:, i], fn)
    return norm(n)

class GLB:
    def __init__(s):
        s.b = bytearray()
        s.j = dict(asset=dict(version='2.0'), buffers=[], bufferViews=[], accessors=[], meshes=[], nodes=[], scenes=[dict(nodes=[])], scene=0, materials=[])
        s.m = {}

    def acc(s, a, typ, ct, target=None, mm=False):
        a = np.ascontiguousarray(a, {5126: '<f4', 5125: '<u4', 5123: '<u2'}[ct])
        while len(s.b) % 4:
            s.b.append(0)
        o = len(s.b)
        s.b += a.tobytes()
        bv = dict(bufferView=None, buffer=0, byteOffset=o, byteLength=a.nbytes)
        bv.pop('bufferView')
        if target:
            bv['target'] = target
        s.j['bufferViews'].append(bv)
        d = dict(bufferView=len(s.j['bufferViews']) - 1, componentType=ct, count=len(a), type=typ)
        if mm:
            d['min'] = np.atleast_1d(a.min(0)).tolist()
            d['max'] = np.atleast_1d(a.max(0)).tolist()
        s.j['accessors'].append(d)
        return len(s.j['accessors']) - 1

    def mat(s, n):
        if n not in s.m:
            s.m[n] = len(s.j['materials'])
            s.j['materials'].append(dict(name=n, doubleSided=True))
        return s.m[n]

    def prim(s, p):
        V = ueg(p['V']) * S / 100.0
        F = np.asarray(p['F'])
        N = ueg(p['N']) if p.get('N') is not None else ueg(vnormals(np.asarray(p['V'], float), F))
        F = F[:, [0, 2, 1]]
        at = dict(POSITION=s.acc(V, 'VEC3', 5126, 34962, True), NORMAL=s.acc(norm(N), 'VEC3', 5126, 34962))
        uv = p.get('UV')
        at['TEXCOORD_0'] = s.acc(uv if uv is not None else np.zeros((len(V), 2)), 'VEC2', 5126, 34962)
        if p.get('UV1') is not None:
            at['TEXCOORD_1'] = s.acc(p['UV1'], 'VEC2', 5126, 34962)
        if p.get('J') is not None:
            at['JOINTS_0'] = s.acc(p['J'], 'VEC4', 5123, 34962)
            at['WEIGHTS_0'] = s.acc(p['W'], 'VEC4', 5126, 34962)
        return dict(attributes=at, indices=s.acc(F.ravel(), 'SCALAR', 5125, 34963), material=s.mat(p['mat']))

    def save(s, path):
        while len(s.b) % 4:
            s.b.append(0)
        s.j['buffers'] = [dict(byteLength=len(s.b))]
        js = json.dumps(s.j).encode()
        js += b' ' * (-len(js) % 4)
        with open(path, 'wb') as f:
            f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(s.b)) +
                    struct.pack('<II', len(js), 0x4E4F534A) + js +
                    struct.pack('<II', len(s.b), 0x004E4942) + bytes(s.b))

def save_static(path, name, prims):
    g = GLB()
    g.j['meshes'] = [dict(name=name, primitives=[g.prim(p) for p in prims])]
    g.j['nodes'] = [dict(name=name, mesh=0)]
    g.j['scenes'][0]['nodes'] = [0]
    g.save(path)

def merge(ps):
    out = {}
    off = 0
    F = []
    for p in ps:
        F.append(np.asarray(p['F']) + off)
        off += len(p['V'])
    for k in ps[0]:
        if k == 'F':
            out[k] = np.concatenate(F)
        elif k == 'mat':
            out[k] = ps[0][k]
        elif ps[0][k] is None:
            out[k] = None
        else:
            out[k] = np.concatenate([p[k] for p in ps])
    return out

def orient(p):
    V, F, N = p['V'], p['F'], p['N']
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    bad = (fn * N[F].mean(1)).sum(1) < 0
    F = F.copy()
    F[bad] = F[bad][:, ::-1]
    p['F'] = F
    return p

def tube(P, R, n=10, mat='m', cap=True):
    P = np.asarray(P, float)
    R = np.broadcast_to(R, (len(P),)).astype(float)
    T = norm(np.gradient(P, axis=0))
    u = np.cross(T[0], [0, 0, 1.])
    u = u if np.linalg.norm(u) > .1 else np.cross(T[0], [0, 1., 0])
    U = []
    for t in T:
        u = u - t * np.dot(u, t)
        u = u / np.linalg.norm(u)
        U.append(u)
    U = np.array(U)
    B = np.cross(T, U)
    a = np.linspace(0, 2 * np.pi, n + 1)
    N = U[:, None] * np.cos(a)[None, :, None] + B[:, None] * np.sin(a)[None, :, None]
    V = P[:, None] + N * R[:, None, None]
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    UV = np.stack(np.broadcast_arrays((a / (2 * np.pi))[None, :], L[:, None] * .1), -1).reshape(-1, 2)
    i, j = np.meshgrid(np.arange(len(P) - 1), np.arange(n), indexing='ij')
    q = (i * (n + 1) + j).ravel()
    m = n + 1
    F = np.concatenate([np.stack([q, q + 1, q + m], 1), np.stack([q + 1, q + m + 1, q + m], 1)])
    V = V.reshape(-1, 3)
    N = N.reshape(-1, 3)
    p = orient(dict(V=V, F=F, N=N, UV=UV, mat=mat))
    if cap:
        for e, sg in ((0, -1), (len(P) - 1, 1)):
            o = len(p['V'])
            ring = P[e] + N.reshape(len(P), m, 3)[e] * R[e]
            p['V'] = np.r_[p['V'], P[e][None], ring]
            p['N'] = np.r_[p['N'], np.tile(T[e] * sg, (m + 1, 1))]
            p['UV'] = np.r_[p['UV'], np.zeros((m + 1, 2))]
            f = np.stack([np.full(n, o), o + 1 + np.arange(n), o + 2 + np.arange(n)], 1)
            p['F'] = np.r_[p['F'], f if sg > 0 else f[:, ::-1]]
        p = orient(p)
    return p

def box(c, h, mat='m', uv=.02, R=None):
    c = np.asarray(c, float)
    h = np.asarray(h, float)
    V = []; N = []; UV = []; F = []
    for ax in range(3):
        for sg in (-1, 1):
            a, b = [(1, 2), (0, 2), (0, 1)][ax]
            o = len(V)
            for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                v = np.zeros(3); v[ax] = sg * h[ax]; v[a] = s * h[a]; v[b] = t * h[b]
                n = np.zeros(3); n[ax] = sg
                V.append(v); N.append(n); UV.append([(v[a] + c[a]) * uv, -(v[b] + c[b]) * uv])
            F += [[o, o + 1, o + 2], [o, o + 2, o + 3]]
    V = np.array(V); N = np.array(N)
    if R is not None:
        V = V @ R.T; N = N @ R.T
    return orient(dict(V=V + c, F=np.array(F), N=N, UV=np.array(UV), mat=mat))

def cyl(c, r, h, n=20, mat='m'):
    return tube([np.array(c) + [0, 0, -h * .5], np.array(c) + [0, 0, h * .5]], r, n, mat, cap=True)

def rot(axis, a):
    c, s = np.cos(a), np.sin(a)
    return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]],
                     'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]],
                     'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axis], float)

def sm(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)

def cone(P, a, b, ra, rb):
    a = np.asarray(a, np.float32); b = np.asarray(b, np.float32)
    d = b - a
    h = np.clip(((P - a) @ d) / max(d @ d, 1e-9), 0, 1)
    return np.linalg.norm(P - a - h[..., None] * d, axis=-1) - (ra + (rb - ra) * h)

def ell(P, c, r, R=None):
    q = P - np.asarray(c, np.float32)
    if R is not None:
        q = q @ np.asarray(R, np.float32)
    r = np.asarray(r, np.float32)
    k0 = np.linalg.norm(q / r, axis=-1)
    k1 = np.linalg.norm(q / r ** 2, axis=-1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)

def march(f, lo, hi, h):
    from skimage.measure import marching_cubes
    ax = [np.arange(l, u + h, h, dtype=np.float32) for l, u in zip(lo, hi)]
    P = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
    D = f(P)
    V, F, N, _ = marching_cubes(D, 0, spacing=(h,) * 3)
    V = V + np.array(lo)
    if h >= .15: V = relax(D, V, F, lo, h)
    return orient(dict(V=V, F=F, N=norm(vout(D, V, lo, h)), UV=V[:, :2] * .1))

def relax(D, V, F, lo, h, it=4):
    from scipy.sparse import coo_matrix, diags
    from scipy.ndimage import map_coordinates
    n = len(V); i = np.concatenate([F[:, 0], F[:, 1], F[:, 2]]); j = np.concatenate([F[:, 1], F[:, 2], F[:, 0]])
    A = coo_matrix((np.ones(len(i)), (i, j)), (n, n)).tocsr(); A = ((A + A.T) > 0).astype(float); A = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
    g = np.gradient(D, h); s = lambda f, q: map_coordinates(f, ((q - np.array(lo)) / h).T, order=1, mode='nearest')
    for _ in range(it):
        N = norm(np.stack([s(k, V) for k in g], -1)); d = A @ V - V; V = V + .7 * (d - N * (d * N).sum(1, keepdims=True))   # slide along the surface
        G = np.stack([s(k, V) for k in g], -1); V = V - np.clip(s(D, V) / np.maximum((G * G).sum(1), .2), -.4 * h, .4 * h)[:, None] * G   # and back onto it
    return V

def vout(D, V, lo, h):
    from scipy.ndimage import map_coordinates
    q = ((V - np.array(lo)) / h).T
    return np.stack([map_coordinates(g, q, order=1, mode='nearest') for g in np.gradient(D)], -1)
