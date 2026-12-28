#!/usr/bin/env python3
"""Builds meadow.glb, the film set for Charly: a working plant that has grown into its meadow. The hives are the servers;
halls lie under the turf, pipes run through the grass, a ropeway carries the honey. Charly runs it all from the control
room in the hollow tree. Painted like an animation background: flat colour, one low sun, hard-edged shade, thin ink.

    python3 build_meadow.py path/to/build-charly-3d.py [out.glb]

Units and axes are Charly's: Charly is 2.4 units tall, Y is up, and the tree opens to +Z. The set has one animation,
'world', a loop of 8 seconds: fans, rotors, steam, the ropeway, lamps, worker bees, clouds. The town plan
(streets, plots, who was built when) is worked out below, under 'the town'."""
import importlib.util, json, struct, sys
from pathlib import Path
import numpy as np
spec = importlib.util.spec_from_file_location('charly', sys.argv[1]); C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
V, Rot, eu, mesh, split, su, cap, ell, cyl, slab, solid, move, ink, seg, rect, stroke, hexagon, K, PROP, unit, grid_tri = (getattr(C, n) for n in
    'V Rot eu mesh split su cap ell cyl slab solid move ink seg rect stroke hexagon K PROP unit grid_tri'.split())
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union
from shapely import affinity as AF
HERE = Path(__file__).resolve().parent; OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE/'meadow.glb'
rng = np.random.default_rng(7)
INK, BARK, LEAF = '#1D1A1E', '#2E211B', '#2A3A28'                 # outlines: things, wood, foliage
SKYS = ['#F1DDB2', '#E6D8BB', '#CBD3C4', '#A6C4C6', '#7FAFBE', '#5C97AF', '#437F9D']         # from the horizon up
HILL1, HILL2, HILL3, GRASS, GRASS2, GRASS3, GRASSD = '#9FB5AE', '#7E9C88', '#64865F', '#6F8A40', '#82994A', '#94A655', '#46603F'
HONEY, CREAM, WHITE, DARK = C.HONEY, C.CREAM, C.WHITE, C.DARK

# ---------- parts: (vertices, triangles, colour, is outline) ----------
def noise(v): x, y, z = v.T; return np.sin(1.9*x+1.1*y+1.7)+np.sin(1.3*y-1.6*z+.4)+np.sin(1.5*z+.9*x-2.2)
def paint(parts, line=INK, w=None):            # take Charly's parts and give their outline a colour (and a weight)
    o = []
    for v, n, t, col, ol in parts:
        if ol is True: o.append((v+n*((C.brush(v, n)) if w is None else w*(1+.16*noise(v))[:, None]), t[:, ::-1], line, True))
        elif ol == 'hull': o.append((v, t, line, True))
        else: o.append((v, t, line if col == C.BLACK and line != INK else col, False))
    return o
def shape(f, lo, hi, h, col, line, w, fold=1.):          # an organic solid with its brush line
    v, n, t = mesh(f, V(*lo), V(*hi), h); k = np.clip(f(v+n*fold)/fold*1.1, .2, 1)[:, None] if fold else 1
    return [(v, t, col, False), (v+n*w*(1+.16*noise(v))[:, None]*k, t[:, ::-1], line, True)]
def place(parts, pos=(0, 0, 0), yaw=0, s=1., R=None):
    R = R or eu(y=yaw); return [(R.apply(v*s)+V(*pos), t, c, o) for v, t, c, o in parts]
CUBE = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float); QF = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
CT = np.array([t for q in QF for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))])
def rod(a, b, r, col, sides=4):                # a cheap inked edge or stick
    a, b = V(*a), V(*b); u = unit(b-a); x = unit(np.cross(u, [.31, .2, .93])); y = np.cross(u, x); th = np.arange(sides)*2*np.pi/sides+.78; c = np.cos(th)[:, None]*x+np.sin(th)[:, None]*y
    v = np.vstack([a+c*r, b+c*r]); i = np.arange(sides); j = (i+1) % sides; t = np.vstack([np.c_[i, j, j+sides], np.c_[i, j+sides, i+sides], [(0, k+1, k) for k in range(1, sides-1)], [(sides, sides+k, sides+k+1) for k in range(1, sides-1)]])
    return [(v, t, col, False)]
def boxy(c, b, col, line=INK, w=.07, edge=.028):          # a plank or a crate, drawn edges included
    c, b = V(*c), V(*b); j = 1+.0*CUBE; o = [(CUBE*b*j+c, CT, col, False), (CUBE*(b+w*(1+.25*np.sin(CUBE.sum(1)*2.1+c.sum())[:, None]))+c, CT[:, ::-1], line, True)]
    if edge:
        for p in range(8):
            for q in range(p+1, 8):
                if abs(CUBE[p]-CUBE[q]).sum() == 2: o += rod(CUBE[p]*b+c, CUBE[q]*b+c, edge, line)
    return o
def flat(poly, z, col, R=None, pos=(0, 0, 0), s=1., both=False):     # a painted decal
    p = AF.scale(poly, s, s, origin=(0, 0)); v = []; T = []
    from mapbox_earcut import triangulate_float64
    for g in getattr(p, 'geoms', [p]):
        if g.is_empty or g.geom_type != 'Polygon': continue
        g = C.ccw(g); r = [np.array(g.exterior.coords)[:-1]]+[np.array(i.coords)[:-1] for i in g.interiors]; q = np.vstack(r); t = triangulate_float64(q, np.cumsum([len(x) for x in r])).reshape(-1, 3).astype(int)
        a = np.cross(np.c_[q[t[:, 1]]-q[t[:, 0]], 0*t[:, 0]], np.c_[q[t[:, 2]]-q[t[:, 0]], 0*t[:, 0]])[:, 2]; t[a < 0] = t[a < 0][:, ::-1]; T.append(t+sum(len(x) for x in v)); v.append(q)
    v = np.vstack(v); t = np.vstack(T); v = np.c_[v, np.full(len(v), z)]; v = (R.apply(v) if R else v)+V(*pos); return [(v, np.vstack([t, t[:, ::-1]]) if both else t, col, False)]
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
FONT = HERE/'JetBrainsMono-ExtraBold.ttf'
def text(s, size):                             # lettering as a shape, centred
    ps = [Polygon(q) for q in TextPath((0, 0), s, size=size, prop=FontProperties(fname=str(FONT))).to_polygons() if len(q) > 3]; g = Polygon()
    for p in sorted(ps, key=lambda q: -q.area): p = p.buffer(0); g = g.difference(p) if g.contains(p.representative_point()) else g.union(p)
    x0, y0, x1, y1 = g.bounds; return AF.translate(g, -(x0+x1)/2, -(y0+y1)/2).simplify(size*.004)

# ---------- the lie of the land ----------
KINDS = ['charly', 'ai', 'deploy', 'desktop', 'devtools', 'platform', 'services', 'verify']
from shapely.prepared import prep
def ss(a, b, x): return C.ss(a, b, x)
# ---------- the meadow: hives stand where there is room, each among its own flowers, and paths have been worn between them ----------
C0 = V(0, -4)                                  # the tree
def path_x(z): z = np.asarray(z, float); return 5.2*np.sin((z-15)/11.)*ss(20, 34, z)*(1-.5*ss(64, 80, z))
SQ = (0, 17.2, 7.0)                            # a small paved place under the tree
_z = np.linspace(4, 128, 160); MAIN = np.c_[path_x(_z), _z]
def _wob(c, w):
    d = np.gradient(c, axis=0); d = np.c_[-d[:, 1], d[:, 0]]/np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]; k = np.arange(len(c)); return Polygon(np.vstack([c+d*(w+.14*w*np.sin(k*1.3))[:, None], (c-d*(w+.14*w*np.sin(k*.9+1))[:, None])[::-1]])).buffer(0)
SQUARE = Polygon([(SQ[0]+(SQ[2]+.5*np.sin(3*t+1)+.35*np.sin(5*t))*np.cos(t), SQ[1]+(SQ[2]*.92+.4*np.sin(4*t))*np.sin(t)) for t in np.linspace(0, 2*np.pi, 48, endpoint=False)])
PAVED = unary_union([_wob(MAIN, 1.75), SQUARE]).buffer(.5).buffer(-.5)
HALLS = [(-36, 6, 40, 13.5, 6.6, 14), (46.5, 10, -44, 14, 7.0, 14), (-45, 62, 30, 11.5, 4.9, 9), (40, 63, -26, 12, 5.2, 9)]      # x, z, turn, half length, height, depth
WT = (-58, 30); CHIM, COOL = (-29, -17), (22.5, -19.5)        # the stack stands behind the boiler hall; the repository behind the tree, on the ropeway's side
STA_LOW, STA_TOP = (61, 37), (27.2, -8.8)      # ropeway: out in the flower fields, and at the store's door
ROPE_D = unit(V(STA_TOP[0]-STA_LOW[0], 0, STA_TOP[1]-STA_LOW[1])); PYLONS = (.30, .62); WELL = (0., 17.2); LINDENS = ((-7.8, 20.6), (-8.3, 13.2))        # the monument in the middle of the place, and the trees beside it
SPOTS = {'home': (0, -2.9, 0), 'door': (-.4, 8.6, 0), 'path': (3.7, 19.9, 0), 'flowers': (-4.5, 76, 12), 'swing': (-15.5, 5.2, -63), 'station': (54.6, 40.2, -40)}      # x, z, turn: places kept clear for Charly
def obox(x, z, yaw, x0, z0, x1, z1): a = np.radians(yaw); return Polygon([(x+u*np.cos(a)+v*np.sin(a), z-u*np.sin(a)+v*np.cos(a)) for u, v in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))])
FOOT = lambda h: obox(h[0], h[1], h[2], -2.72*h[6], -2.3*h[6], 2.62*h[6], 3.1*h[6])
FIXED = unary_union([Point(*C0).buffer(15), SQUARE.buffer(1), Point(*CHIM).buffer(5), Point(*COOL).buffer(11), Point(*WT).buffer(7), Point(*SPOTS['swing'][:2]).buffer(5), Point(*STA_LOW).buffer(9), Point(*STA_TOP).buffer(4)]+[obox(h[0], h[1], h[2], -h[3], -h[5], h[3], 7) for h in HALLS]+[Point(STA_LOW[0]+(STA_TOP[0]-STA_LOW[0])*t, STA_LOW[1]+(STA_TOP[1]-STA_LOW[1])*t).buffer(2.4) for t in PYLONS]+[Point(-3, 78).buffer(9), obox((STA_LOW[0]+STA_TOP[0])/2, (STA_LOW[1]+STA_TOP[1])/2, float(np.degrees(np.arctan2(ROPE_D[0], ROPE_D[2]))), -2.2, -32, 2.2, 32), Point(*SPOTS['station'][:2]).buffer(9), _wob(MAIN, 1.75).buffer(.6)])
# Who lives where: OpenCharly's own area hives nearest the tree, the Linux distributions out to the west, the backends and
# the substrates to the east; in each part the older projects stand nearer the tree.
QUARTER = dict(near=['charly', 'verify', 'platform', 'services', 'ai', 'desktop', 'devtools', 'deploy'], west=['debian', 'fedora', 'rhel', 'ubuntu', 'arch', 'centos', 'manjaro', 'rocky', 'almalinux', 'endeavouros', 'archarm', 'cachyos', 'omarchy'],
    east=['qemu', 'libvirt', 'local', 'docker', 'vm', 'containerd', 'kubernetes', 'podman', 'pod', 'krun', 'kubevirt', 'firecracker', 'kindcluster', 'yours'])
SIZE = dict(charly=1.12, krun=.98, archarm=.98); ROWS = []
PLOTS = json.load(open(Path(__file__).resolve().parent/'plots.json'))['plots']         # 80 numbered places; name a hive there and it is built
_row = lambda p: [p['x'], p['z'], p['turn'], p['no'], p['hive'], p['part'], p['size'], float(np.clip((np.hypot(p['x'], p['z']+4)-20)/30, 0, 1))]
HIVES = [_row(p) for p in PLOTS if p['hive']]; FREE = [_row(p) for p in PLOTS if not p['hive']]      # a free site is plain meadow; only the map shows it
def ahead(h, f, r=0.): a = np.radians(h[2]); return h[0]+np.sin(a)*f+np.cos(a)*r, h[1]+np.cos(a)*f-np.sin(a)*r
BUILT = unary_union([FOOT(h) for h in HIVES]); BUILTP = prep(BUILT.buffer(.25))
def trails():                                  # every new hive wears the easiest way to a path that is already there
    from skimage.graph import MCP_Geometric; from scipy.ndimage import gaussian_filter, gaussian_filter1d
    x0, z0, n, m = -112, -44, 225, 160; q = np.random.default_rng(3); ground_ = 1+1.6*np.clip(gaussian_filter(q.normal(size=(n, m)), 3.2)*8+.5, 0, 1.6); X, Z = np.meshgrid(np.arange(n)+x0, np.arange(m)+z0, indexing='ij'); no = prep(unary_union([FOOT(h).buffer(1.1) for h in HIVES]+[Point(h[0], h[1]).buffer(5.) for h in FREE]+[Point(*C0).buffer(9.5), Point(*WELL).buffer(3.2), Point(*CHIM).buffer(4), Point(*COOL).buffer(10), Point(*WT).buffer(5), Point(*STA_LOW).buffer(5.2)]+[obox(h[0], h[1], h[2], -h[3], -h[5], h[3], 1.5) for h in HALLS])); cost = np.array([[60. if no.contains(Point(a, b)) else 1. for b in Z[0]] for a in X[:, 0]])*ground_
    net = np.zeros((n, m), bool); o = []
    for x, z in MAIN: i, j = int(round(x-x0)), min(int(round(z-z0)), m-1); net[i, j] = True
    goals = sorted([(ahead(h, 3.9*h[6]), .62) for h in HIVES]+[((h[0]+np.sin(np.radians(h[2]))*2.6, h[1]+np.cos(np.radians(h[2]))*2.6), .8) for h in HALLS]+[((55.4, 41), .7), ((WT[0]+4.6, WT[1]+3.4), .6), ((26.2, -4.2), .7)], key=lambda g_: np.hypot(g_[0][0], g_[0][1]-10))
    for (gx, gz), w in goals:
        c = np.where(net, .22, cost); s = (int(np.clip(round(gx-x0), 0, n-1)), int(np.clip(round(gz-z0), 0, m-1)))
        if net[s]: continue
        M = MCP_Geometric(c); D_, _ = M.find_costs([s]); D_ = np.where(net, D_, np.inf); e = np.unravel_index(np.argmin(D_), D_.shape); P = np.array(M.traceback(e), float); [net.__setitem__((int(a), int(b)), True) for a, b in P]; P = np.vstack([[gx, gz], (P+[x0, z0])[1:]])
        if len(P) < 3: continue
        L = np.array([np.interp(np.linspace(0, len(P)-1, len(P)*2), np.arange(len(P)), P[:, k]) for k in (0, 1)]).T; S = np.c_[gaussian_filter1d(L[:, 0], 2.6, mode='nearest'), gaussian_filter1d(L[:, 1], 2.6, mode='nearest')]; S[0] = P[0]; S[-1] = P[-1]; o.append((S, w))
    return o
TRAILS = trails(); LANES = [(MAIN, 1.75)]; WORN = unary_union([_wob(c, w) for c, w in TRAILS]+[Point(*c[0]).buffer(1.15) for c, w in TRAILS]).buffer(.35).buffer(-.35).difference(PAVED); STREETS = unary_union([PAVED, WORN]); STREETP = prep(STREETS); STREETM = prep(STREETS.buffer(.15))
HSPOTS = {'hive-'+h[4]: (*ahead(h, 3.1*h[6]+1.35, 1.9), h[2]) for h in HIVES if h[4] != 'yours'}          # Charly can call at every hive
_t = np.random.default_rng(21); ORCHARD = []
while len(ORCHARD) < 56:                       # fruit trees, singly and in twos, never in front of a door
    x, z = _t.uniform(-104, 104), _t.uniform(-34, 106); p_ = Point(x, z)
    if np.hypot(x, z) > 107 or any(np.hypot(x-h[0], z-h[1]) < 6.4 for h in FREE) or FIXED.intersects(p_.buffer(1.5)) or STREETS.intersects(p_.buffer(1.6)) or BUILT.intersects(p_.buffer(2.4)) or any(obox(h[0], h[1], h[2], -4, 0, 4, 14).contains(p_) for h in HIVES) or any(obox(h[0], h[1], h[2], -3, 0, 3, 11).contains(p_) for h in FREE) or any(np.hypot(x-a, z-b) < 6 for a, b, _ in ORCHARD): continue
    ORCHARD.append((x, z, float(_t.uniform(1.5, 2.5))))
def land0(x, z):
    r = np.hypot(x, z+2); return -9.5*(1-np.exp(-(np.maximum(r-12, 0)/31)**2))+(.55*np.sin(x*.13+1)*np.cos(z*.11)+.35*np.sin(x*.07-z*.16+2))*ss(16, 32, r)
PADS = [(SQ[0], SQ[1], 6.6, 11)]+[(h[0], h[1], 3.4*h[6], 6.4*h[6]) for h in HIVES+FREE]+[(x, z, 1.4, 3.2) for k, (x, z, _) in SPOTS.items() if k != 'path']+[(h[0], h[1], h[3]*.9, h[3]*1.45) for h in HALLS]+[(*CHIM, 4, 9), (*COOL, 10, 17), (*WT, 5, 9), (*STA_LOW, 6, 10), (*STA_TOP, 3, 5)]
def land(x, z):                                # hives and film spots stand on level ground
    x, z = np.asarray(x, float), np.asarray(z, float); y = land0(x, z)
    for px, pz, a, b in PADS: w = 1-ss(a, b, np.hypot(x-px, z-pz)); y = y*(1-w)+float(land0(px, pz))*w
    return y
_front = prep(unary_union([obox(h[0], h[1], h[2], -h[3]*.97, -.9, h[3]*.97, 1.4) for h in HALLS]+[Point(*c).buffer(q) for c, q in ((CHIM, 2.8), (COOL, 9.2), (WT, 4.4), (STA_TOP, 3.2), (STA_LOW, 3.6))]+[Point(x, z).buffer(1.9) for x, z, _ in SPOTS.values()]+[Point(x, z).buffer(1.25) for x, z, _ in HSPOTS.values()]+[obox(x, z, a, -1.4, 0, 1.4, 5) for x, z, a in (SPOTS['flowers'], SPOTS['swing'], SPOTS['station'])]))
def clear(x, z, m=0.):                         # False where nothing may grow
    if np.hypot(x, z+4) < 10.2+m: return False
    q = Point(x, z); return not (STREETM.contains(q) or BUILTP.contains(q) or _front.contains(q))
NODES = []                                     # name, parts, position, animation
def add(name, parts, pos=(0, 0, 0), yaw=0, **kw): NODES.append(dict(name=name, parts=parts, pos=V(*pos), yaw=yaw, **kw))

# ---------- light: one low sun. Every surface is either in light or in shade, with a hard painted edge between ----------
L_ = unit(V(-.60, .56, .57)); EMIT = {'#FFC861', '#FFE0A0', '#F2A33A', '#5FD38A', '#E4553B', '#7FD1C7', '#BFEDE4', '#F7EBD0', '#C4A277', '#54392B'}
import fast_simplification
def lighten(parts, keep):                      # the same shape from fewer triangles
    G = {}; o = []
    for v, t, c, ol in parts: G.setdefault((c, ol), []).append((v, t))
    for (c, ol), L in G.items():
        off = np.cumsum([0]+[len(v) for v, _ in L[:-1]]); v = np.vstack([v for v, _ in L]); t = np.vstack([t+k for (_, t), k in zip(L, off)]); u, inv = np.unique(np.round(v, 5), axis=0, return_inverse=True); t = inv.ravel()[t]; t = t[(t[:, 0] != t[:, 1])&(t[:, 1] != t[:, 2])&(t[:, 0] != t[:, 2])]
        if len(t) > 120: u, t = fast_simplification.simplify(u.astype(np.float32), t.astype(np.int32), 1-keep, agg=3); u, t = u.astype(float), t.astype(int)
        o.append((u, t, c, ol))
    return o
EMB = {}
def badge(kind):
    if kind not in EMB: EMB[kind] = lighten(emblem(kind), .22)
    return EMB[kind]
_hex = lambda c: np.array([int(c[i:i+2], 16) for i in (1, 3, 5)], float)
def mixc(a, b, t): return '#%02X%02X%02X' % tuple(int(round(q)) for q in np.clip(_hex(a)*(1-t)+_hex(b)*t, 0, 255))
def shade(c):                                  # cool shade on neutrals, warm shade on honey, copper and brick
    h = _hex(c); w = np.clip((h[0]-h[2])/max(h.max(), 1)*1.5-.25, 0, 1)*(h[0] > h[1]*1.05); k = np.array([.60, .63, .72])*(1-w)+np.array([.70, .58, .50])*w; return '#%02X%02X%02X' % tuple(int(round(q)) for q in np.clip(h*k+np.array([5, 7, 14])*(1-w), 0, 255))
def relight(parts, thr=.10):
    o = []
    for v, t, c, ol in parts:
        if ol or c in EMIT or c in (INK, BARK, LEAF): o.append((v, t, c, ol)); continue
        p = v[t]; fn = np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0]); a = np.linalg.norm(fn, axis=1); ok = a > 1e-9; p, fn, a, t = p[ok], fn[ok], a[ok], t[ok]
        if not len(t): continue
        _, inv = np.unique(np.round(v, 3), axis=0, return_inverse=True); inv = inv.ravel(); N = np.zeros((inv.max()+1, 3)); [np.add.at(N, inv[t[:, k]], fn) for k in range(3)]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); fn = fn/a[:, None]
        cn = N[inv[t]]; near = (cn*fn[:, None]).sum(-1, keepdims=True) > .86; g = (np.where(near, cn, fn[:, None])@L_)-thr; s = g > 0; k = s.sum(1); lit, dark = [p[k == 3]], [p[k == 0]]
        for want in (1, 2):                    # one corner alone on its side of the edge
            m = k == want
            if not m.any(): continue
            q, h = p[m], g[m]; lone = (s[m] == (want == 1)).argmax(1); r = np.arange(len(q)); A, B, D = (q[r, (lone+j) % 3] for j in range(3)); ga, gb, gd = (h[r, (lone+j) % 3] for j in range(3)); P = A+(B-A)*(ga/(ga-gb))[:, None]; Q = A+(D-A)*(ga/(ga-gd))[:, None]
            x, y = (lit, dark) if want == 1 else (dark, lit); x.append(np.stack([A, P, Q], 1)); y += [np.stack([P, B, D], 1), np.stack([P, D, Q], 1)]
        for S, col in ((lit, c), (dark, shade(c))):
            S = np.concatenate(S)
            if len(S): o.append((S.reshape(-1, 3), np.arange(len(S)*3).reshape(-1, 3), col, False))
    return o
SHADOWS = []                                   # what the sun throws on the meadow
def cast(v, y):
    v = v[v[:, 1] > y-.2]
    if len(v) > 2: SHADOWS.append(MultiPoint(v[:, [0, 2]]-L_[[0, 2]]*((v[:, 1:2]-y)/L_[1])).convex_hull)
from shapely.geometry import MultiPoint
from shapely.prepared import prep

# ---------- ground and sky ----------
def ground():
    R, h = 134, 1.4; g = np.arange(-R, R+h, h); X, Z = np.meshgrid(g, g, indexing='ij'); n = len(g); v = np.stack([X, land(X, Z), Z], -1).reshape(-1, 3); i = np.arange(n*n).reshape(n, n)
    a, b, c, d = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel(); t = np.vstack([np.c_[a, d, c], np.c_[a, c, b]]); t = t[(np.hypot(v[t][:, :, 0], v[t][:, :, 2]).min(1) < R)]; up = np.tile([0., 1, 0], (len(v), 1))
    tone = lambda v: np.sin(v[:, 0]*.11+1.3*np.sin(v[:, 2]*.07))+np.sin(v[:, 2]*.13-v[:, 0]*.05+2)-.45+.35*np.sin(v[:, 0]*.9+v[:, 2]*.4)*np.sin(v[:, 2]*.7)
    v, up, L, D = split(v, up, t, tone(v)); v, up, L, L2 = split(v, up, L, tone(v)+1.0); v = v.copy(); sink = lambda v: v[:, 1]*0+land(v[:, 0], v[:, 2])-.5*(1-ss(4.6, 5.6, np.maximum(abs(v[:, 0])*1.25, abs(v[:, 2]+3.2)))); v[:, 1] = sink(v)
    use = lambda t: (lambda u, k: (v[u], k.reshape(-1, 3)))(*np.unique(t, return_inverse=True)); P = [(*use(D), GRASS, False), (*use(L2), GRASS2, False), (*use(L), GRASS3, False)]
    way = PAVED; disc = Point(0, 0).buffer(131)
    dark = unary_union(SHADOWS).buffer(.3).buffer(-.3).simplify(.05).intersection(disc); inside = rect(-4.4, -8, 4.4, 1.9)
    def lay(poly, y, col, h=1.):
        for q in getattr(poly, 'geoms', [poly]):
            if q.is_empty or q.geom_type != 'Polygon' or q.area < .05: continue
            a, t = grid_tri(q, h); w = np.c_[a[:, 0], 0*a[:, 0], a[:, 1]]; w[:, 1] = sink(w)+y; f = np.cross(w[t[:, 1]]-w[t[:, 0]], w[t[:, 2]]-w[t[:, 0]]); t = np.where(f[:, 1:2] < 0, t[:, ::-1], t); P.append((w, t, col, False))
    # setts: the path is paved, uneven, with grass in the joints
    lay(way, .045, '#A89B80'); lay(WORN, .04, '#B3A672'); lay(dark.difference(inside), .075, GRASSD); lay(dark.intersection(way), .095, shade('#A89B80')); lay(dark.intersection(WORN), .095, shade('#B3A672')); r = np.random.default_rng(4); S = []
    done = None; free = prep(PAVED.buffer(-.12))
    def sett(x, z, a, w=.27, d=.24):
        q = Point(x, z)
        if r.uniform() > .13 and free.contains(q) and not (done is not None and done.contains(q)): S.append(AF.rotate(rect(x-w, z-d, x+w, z+d), a+r.uniform(-7, 7)))
    for q in np.arange(.9, SQ[2], .62):        # the square is laid in rings round its middle
        n = int(2*np.pi*q/.66)
        for k in range(n): t = 2*np.pi*k/n+q; sett(SQ[0]+q*np.cos(t), SQ[1]+q*.94*np.sin(t), 90-np.degrees(t)+180)
    have = [SQUARE.buffer(-.35)]; done = prep(unary_union(have))
    for c, w in LANES:
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
        for i_, e in enumerate(np.arange(.3, d[-1], .62)):
            p = np.array([np.interp(e, d, c[:, k]) for k in (0, 1)]); g_ = np.array([np.interp(min(e+.5, d[-1]), d, c[:, k])-np.interp(max(e-.5, 0), d, c[:, k]) for k in (0, 1)]); g_ /= np.linalg.norm(g_)
            for u in np.arange(-w, w+.1, .66): u = u+(.33 if i_ % 2 else 0); sett(p[0]-g_[1]*u, p[1]+g_[0]*u, 90+np.degrees(np.arctan2(g_[1], g_[0])))
        have.append(_wob(c, w)); done = prep(unary_union(have))
    pd = prep(dark)
    for q in S: k = pd.contains(q.centroid); col = [('#C9BC9C', '#B8AA8A', '#D3C8AC'), tuple(shade(c) for c in ('#C9BC9C', '#B8AA8A', '#D3C8AC'))][k][int(q.centroid.x*50) % 3]; c = np.array(q.exterior.coords)[:4]; w = np.c_[c[:, 0], sink(np.c_[c[:, 0], 0*c[:, 0], c[:, 1]])+.115, c[:, 1]]; P.append((w, np.array([(0, 1, 2), (0, 2, 3)]) if np.cross(w[1]-w[0], w[2]-w[0])[1] > 0 else np.array([(0, 2, 1), (0, 3, 2)]), col, False))
    add('Ground', P); return pd
def sky():
    v, n, t = mesh(lambda p: np.linalg.norm(p, axis=-1)-1, V(-1, -1, -1), V(1, 1, 1), .16); P = []; rest = t; e = lambda v: .012*np.sin(np.arctan2(v[:, 0], v[:, 2])*5)+.008*np.sin(np.arctan2(v[:, 0], v[:, 2])*13+1)
    for lim, col in zip((.045, .11, .19, .30, .46, .68), SKYS): v, n, lo, rest = split(v, n, rest, v[:, 1]+e(np.array(v))-lim); P.append((np.array(v)*330, lo[:, ::-1], col, False))
    P.append((np.array(v)*330, rest[:, ::-1], SKYS[6], False)); add('Sky', P)
    add('Sun', flat(Point(0, 0).buffer(9.5, quad_segs=16), 0, '#F7EBD0', both=True), (-190, 82, -165)); r = np.random.default_rng(12)
    def cloud(name, a, y, s, tall, d):         # cumulus: a lit side, a body, a shaded foot, all cut out hard
        R = 262; balls = []
        for q in range(26):
            u = r.uniform(-1, 1); top = tall*(1-abs(u)**1.4)*r.uniform(.45, 1); w = r.uniform(2.6, 5.2)*(1.15-.5*abs(u)); balls += [(u*13, h, w*r.uniform(.8, 1.1)) for h in np.arange(0, top, 3.2)]
        B = unary_union([Point(x*s, h*s).buffer(w*s, quad_segs=5) for x, h, w in balls]).intersection(rect(-99, -2.2*s, 99, 199)).buffer(.3).simplify(.07); mv = lambda x, y: AF.translate(B, x*s, y*s); body = B.intersection(mv(1.5, -1.6)); foot = body.intersection(mv(3.6, -4.2)); foot = unary_union([foot, B.intersection(rect(-99, -9, 99, .8*s))])
        # a few inner billows, lit again
        inn = unary_union([Point((x-.5)*s, (h+.4)*s).buffer(w*s*.55, quad_segs=5).difference(Point((x+.45)*s, (h-.6)*s).buffer(w*s*.62, quad_segs=5)) for x, h, w in balls[::3]]).intersection(body.buffer(-.4)).simplify(.07)
        p = V(np.cos(a)*R, y, np.sin(a)*R); yaw = np.degrees(np.arctan2(-p[0], -p[2])); ph = r.uniform(); Q = flat(B, 0, '#F4E9D2', both=True)+flat(body, .25, '#D9D3CB', both=True)+flat(foot, .5, '#A9B3BC', both=True)+(flat(inn, .7, '#EDE2CD', both=True) if not inn.is_empty else [])
        add(name, Q, p, yaw, move=lambda t, y=np.radians(yaw): V(np.cos(y), 0, -np.sin(y))*d*np.sin(2*np.pi*(t+ph)))
    for k, (a, y, s, tall) in enumerate(((-2.35, 30, 2.5, 15), (-1.15, 27, 3.1, 17), (-1.72, 46, 1.7, 7), (-.35, 33, 2.3, 12), (-2.95, 35, 2.1, 9), (.5, 30, 1.6, 8), (1.5, 30, 1.8, 10), (2.5, 30, 1.7, 8), (-.75, 92, 1.2, 3), (-2.05, 106, 1.1, 3))): cloud(f'Cloud{k+1}', a, y, s, tall, 1.6)
    for k, (r0, y0, amp, col, nw, tr) in enumerate(((133, -9.8, 8.5, HILL3, 5, 1), (166, -8, 20, HILL2, 4, 1), (204, -8, 36, HILL1, 3, 0))):       # wooded hills, paler with distance
        a = np.linspace(0, 2*np.pi, 721); top = y0+amp*(.55+.45*np.sin(a*nw+k*1.7)*np.cos(a*(nw-1)+k))+amp*.08*np.sin(a*11+k)
        if tr: q = np.random.default_rng(k); wood = np.clip(np.sin(a*7+k*2)+.35, 0, 1); top = top+wood*(1.3+.9*abs(np.sin(a*97+k))+.7*abs(np.sin(a*61)))*(1.+.35*k)
        c = np.c_[np.cos(a)*r0, a*0, np.sin(a)*r0]; i = np.arange(720); f = np.vstack([np.c_[i, i+721, i+722], np.c_[i, i+722, i+1]]); f = np.vstack([f, f[:, ::-1]]); lo, hi = c.copy(), c.copy(); lo[:, 1] = -30; hi[:, 1] = top; Q = [(np.vstack([lo, hi]), f, col, False)]
        if tr: b1, b2 = hi*[.997, 1, .997], hi*[.997, 1, .997]; b1[:, 1] = y0+amp*(.55+.45*np.sin(a*nw+k*1.7)*np.cos(a*(nw-1)+k))-.6+.5*np.sin(a*50); b2[:, 1] = np.maximum(b1[:, 1]+.01, top-.35-.5*abs(np.sin(a*83))); Q.append((np.vstack([b1, b2]), f, mixc(col, '#1F3A3A', .30), False)); b1 = b1*[.998, 1, .998]; b0 = b1.copy(); b0[:, 1] -= 2.2+1.2*np.sin(a*9); Q.append((np.vstack([b0-[0, .25, 0], b0]), f, mixc(col, '#1F3A3A', .16), False))
        add(f'Hills{k+1}', Q)

# ---------- building materials ----------
PLASTER, PLAST2, CONC, STEEL, STEEL2, GALV, COPPER, NIGHT = '#E6DCC6', '#D3C6AB', '#9A9489', '#58616A', '#3E454D', '#A7AEAF', '#A8653B', '#2A2A33'
PAL = ['#B4502E', '#C98A2B', '#2F6480', '#3E7563', '#33343D', '#8C3B3A', '#E6DCC6', '#6A5A86', '#8D9A5B']
ACC = dict(charly=('#C98A2B', '#33343D'), ai=('#6A5A86', '#33343D'), deploy=('#B4502E', '#33343D'), desktop=('#A98A5C', '#2F6480'), devtools=('#2F6480', '#C98A2B'), platform=('#3E7563', '#33343D'), services=('#8A7B3C', '#8C3B3A'), verify=('#8C3B3A', '#33343D'))
W, D, H = 2.15, 1.95, .98; LEDS = {k: [] for k in 'abc'}; GLOW = []; FANS = []; STACKS = []; ROTORS = []; LAMPS = {k: [] for k in 'abc'}
def grid_axis(b, r, n): i = np.linspace(-1, 1, n); return np.r_[-1, -1+r/b*.45, i*(1-r/b), 1-r/b*.45, 1]
def block(c, b, col, r=.22, w=.05, n=(2, 2, 2), line=INK, top=True):       # a soft-cornered storey, fine enough to be bent
    b = V(*b); r = min(r, b.min()*.9); o = []; vs, ns, ts, off = [], [], [], 0
    for ax in range(3):
        u, v = [a for a in range(3) if a != ax]; gu, gv = grid_axis(b[u], r, n[u]), grid_axis(b[v], r, n[v]); U, Q = np.meshgrid(gu, gv, indexing='ij'); nu, nv = U.shape; i = np.arange(nu*nv).reshape(nu, nv)
        q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
        for s in (-1, 1):
            p = np.zeros((nu*nv, 3)); p[:, ax] = s; p[:, u] = U.ravel(); p[:, v] = Q.ravel(); p = p*b; k = np.clip(p, -(b-r), b-r); d = p-k; d /= np.linalg.norm(d, axis=1, keepdims=True); t = np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); x = k+d*r
            f = np.cross(x[t[:, 1]]-x[t[:, 0]], x[t[:, 2]]-x[t[:, 0]]); t = np.where(((f*d[t[:, 0]]).sum(1) < 0)[:, None], t[:, ::-1], t); vs.append(x); ns.append(d); ts.append(t+off); off += len(x)
    v, n_, t = np.vstack(vs)+V(*c), np.vstack(ns), np.vstack(ts); return [(v, t, col, False), (v+n_*w*(1+.2*noise(v*1.7))[:, None], t[:, ::-1], line, True)]
def lathe(prof, col, w=.05, k=18, pos=(0, 0, 0), line=INK):                  # a turned body: columns, domes, straw
    p = np.array(prof, float); d = np.gradient(p, axis=0); a = np.arange(k)*2*np.pi/k; m = len(p); v = np.stack([p[:, 0:1]*np.cos(a), np.repeat(p[:, 1:2], k, 1), p[:, 0:1]*np.sin(a)], -1).reshape(-1, 3); N = np.stack([d[:, 1:2]*np.cos(a), np.repeat(-d[:, 0:1], k, 1), d[:, 1:2]*np.sin(a)], -1).reshape(-1, 3); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    i = np.arange((m-1)*k).reshape(m-1, k); j = np.roll(i, -1, 1); t = np.vstack([np.stack([i, i+k, j+k], -1).reshape(-1, 3), np.stack([i, j+k, j], -1).reshape(-1, 3)]); v = v+V(*pos)
    return [(v, t, col, False)]+([(v+N*w*(1+.2*noise(v*2))[:, None], t[:, ::-1], line, True)] if w else [])
def tess(poly, h=.28): return grid_tri(poly, h)
def blob(w, h, r, seed=None, n=7):             # an uneven rounded opening; no two are the same
    q = seed or rng; a = np.linspace(0, 2*np.pi, n, endpoint=False)+q.uniform(-.16, .16, n); e = 4; rad = (abs(np.cos(a))**e+abs(np.sin(a))**e)**(-1/e)*q.uniform(.86, 1.12, n); p = Polygon(np.c_[np.cos(a)*rad*w, np.sin(a)*rad*h]); return p.buffer(-r*.5).buffer(r, quad_segs=3).buffer(-r*.5, quad_segs=3)
def on_wall(side, half):                       # maps a flat drawing onto one wall of a storey
    R = eu(y=side); return lambda v, z: R.apply(np.c_[v, np.full(len(v), half+z)])
def draw(poly, z, col, put, h=.75): v, t = tess(poly.simplify(.012), h); return [(put(v, z), t, col, False)]
def pane(x, y, w, h, uneven=.07, arch=0.):     # an opening: true verticals, but no two quite the same
    q = rng.uniform(-uneven, uneven, 8)*min(w, h)*1.4
    if arch: a = np.linspace(0, np.pi, 9); return Polygon([(x-w+q[0], y-h), (x+w+q[1], y-h)]+[(x+(w+q[2])*np.cos(t), y+h-arch+(arch+q[3])*np.sin(t)) for t in a])
    p = Polygon([(x-w+q[0], y-h+q[1]), (x+w+q[2], y-h+q[3]), (x+w+q[4], y+h+q[5]), (x-w+q[6], y+h+q[7])]); r = min(w, h)*rng.uniform(.12, .55); return p.buffer(-r, quad_segs=3).buffer(r, quad_segs=3)
def window(put, x, y, w, h, on=.8, arch=0., nx=None, ny=None, frame=None, blink=True):
    A = pane(x, y, w, h, arch=arch); fr = frame or rng.choice(['#33343D', '#33343D', '#2F6480', '#8C3B3A', '#3E7563', '#C98A2B']); o = draw(A.buffer(.13, quad_segs=2), .012, '#F2EAD8', put)+draw(A.buffer(.035, quad_segs=2), .026, INK, put)+draw(A, .036, fr, put); g = A.buffer(-.07, quad_segs=2); o += draw(g, .048, NIGHT, put); lit = rng.uniform() < on
    gl = draw(g, .058, '#F2A33A', put)+draw(g.intersection(AF.translate(g, .0, -h*.34)), .066, '#FFC861', put); x0, y0, x1, y1 = g.bounds; nx = nx or max(1, int(round((x1-x0)/.42))); ny = ny or max(1, int(round((y1-y0)/.46)))
    if lit: (LEDS['abc'[rng.integers(3)]] if blink and rng.uniform() < .14 else GLOW).append(gl)
    else: o += draw(g.intersection(Polygon([(x0, y1), (x0+(x1-x0)*.75, y1), (x0+(x1-x0)*.2, y0), (x0, y0)])), .056, '#4A5663', put)
    m = [rect(x0+(x1-x0)*k/nx-.022, y0-.05, x0+(x1-x0)*k/nx+.022, y1+.05) for k in range(1, nx)]+[rect(x0-.05, y0+(y1-y0)*k/ny-.022, x1+.05, y0+(y1-y0)*k/ny+.022) for k in range(1, ny)]
    return o+(draw(unary_union(m).intersection(g.buffer(.02)), .078, INK, put) if m else [])
def tiles(put, x0, y0, x1, y1, cols, c=.235, z=.008, fill=.55):             # glazed tiles that gather and thin out across a wall
    o = {}; ph = rng.uniform(0, 6, 3); nx, ny = int((x1-x0)/c), int((y1-y0)/c)
    for i in range(nx):
        for j in range(ny):
            x, y = x0+i*c, y0+j*c; f = np.sin(x*1.3+ph[0])+np.sin(y*1.7+x*.6+ph[1])+.5*np.sin(x*3.1-y*2.3+ph[2])
            if f < 1.1-1.6*fill+rng.uniform(-.25, .25): continue
            e = .018; q = np.array([(x+e, y+e), (x+c-e, y+e), (x+c-e, y+c-e), (x+e, y+c-e)]); col = cols[(i+j) % 2] if rng.uniform() < .9 else '#C98A2B'; o.setdefault(col, []).append(put(q, z))
    return [(np.vstack(q), np.vstack([np.array([(0, 1, 2), (0, 2, 3)])+4*k for k in range(len(q))]), col, False) for col, q in o.items()]
def rail(pts, h=.62, col=STEEL2, step=.95, r=.024):                          # a handrail along a path
    p = [np.array(q, float) for q in pts]; o = []
    for a, b in zip(p[:-1], p[1:]):
        n = max(1, int(round(np.linalg.norm(b-a)/step)))
        for k in range(n+1): c = a+(b-a)*k/n; o += rod(c, c+V(0, h, 0), r, col, 3)
        for e in (h, h*.52): o += rod(a+V(0, e, 0), b+V(0, e, 0), r, col, 3)
    return o
def ladder(p, h, R, r=.026):
    o = []; f = lambda x, y, z: R.apply([x, y, z])+V(*p)
    for x in (-.2, .2): o += rod(f(x, 0, 0), f(x, h, 0), r, STEEL2, 3)
    for y in np.arange(.2, h, .34): o += rod(f(-.2, y, 0), f(.2, y, 0), r*.8, STEEL2, 3)
    return o
def pipe(path, r, col, w=.035, M=8, flange=None, band=None):                 # straight runs, mitred bends
    p = np.array(path, float); q = np.gradient(p, axis=0); q /= np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9); a = np.cross(q, np.where(abs(q[:, [1]]) > .9, [[1., 0, 0]], [[0., 1, 0]])); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(q, a); th = np.arange(M)*2*np.pi/M; d = a[:, None]*np.cos(th)[None, :, None]+b[:, None]*np.sin(th)[None, :, None]; n = len(p)
    i = np.arange((n-1)*M).reshape(n-1, M); j = np.roll(i, -1, 1); t = np.vstack([np.stack([i, i+M, j+M], -1).reshape(-1, 3), np.stack([i, j+M, j], -1).reshape(-1, 3)]); mk = lambda rr: (p[:, None]+d*rr).reshape(-1, 3); v = mk(r); f = np.cross(v[t[:, 1]]-v[t[:, 0]], v[t[:, 2]]-v[t[:, 0]]); t = t if (f*(v-np.repeat(p, M, 0))[t[:, 0]]).sum() > 0 else t[:, ::-1]
    o = [(v, t, col, False), (mk(r+w), t[:, ::-1], INK, True)]
    for k in flange or []: k = min(max(k, 0), n-1); o += rod(p[k]-q[k]*.05, p[k]+q[k]*.05, r*1.42, STEEL, 8)
    for k, c in band or []: k = min(max(k, 0), n-2); o += rod(p[k], p[k]+q[k]*.22, r*1.06, c, 8)
    return o
def bend(pts, r=.35, k=4):                     # round the corners of a polyline
    p = [np.array(q, float) for q in pts]; o = [p[0]]
    for a, b, c in zip(p[:-2], p[1:-1], p[2:]):
        u, v = unit(a-b), unit(c-b); e = min(r, np.linalg.norm(a-b)*.45, np.linalg.norm(c-b)*.45)
        for t in np.linspace(0, 1, k+1): o.append(b+u*e*(1-t)**2+v*e*t**2)
    return np.array(o+[p[-1]])
def wheel(p, R, r=.17, col='#8C3B3A'):         # a valve wheel
    a = np.linspace(0, 2*np.pi, 13)[:-1]; q = np.c_[np.cos(a)*r, np.sin(a)*r, 0*a+.12]; o = [(R.apply(v)+V(*p), t, col, False) for v, _, t, _, _ in ink(q, .028, True)]
    for k in (0, 4, 8): o += rod(R.apply([0, 0, .12])+V(*p), R.apply(q[k])+V(*p), .02, col, 3)
    return o+rod(V(*p), R.apply([0, 0, .13])+V(*p), .03, STEEL, 5)
def fan_box(R, p, r, col=GALV):                # an axial fan in its housing; the blades turn
    put = lambda v, z: R.apply(np.c_[v, np.full(len(v), z)])+V(*p); e = r*1.22; sq = rect(-e, -e, e, e); ring = Point(0, 0).buffer(r, quad_segs=6); o = [(R.apply(CUBE*V(e, e, .13)+V(0, 0, .13))+V(*p), np.array([t for t in CT if not (CUBE[t][:, 2] > 0).all()]), col, False), (R.apply(CUBE*V(e+.035, e+.035, .15)+V(0, 0, .13))+V(*p), CT[:, ::-1], INK, True)]
    o += flat(sq.difference(ring), .26, col, R, p)+flat(ring.buffer(.03).difference(ring), .266, INK, R, p)+draw(ring, .264, NIGHT, put, 9); FANS.append((R, V(*p)+R.apply([0, 0, .275]), r*.92))
    m = unary_union([Point(0, 0).buffer(r*k+.014, quad_segs=5).difference(Point(0, 0).buffer(r*k-.014, quad_segs=5)) for k in (.38, .72)]+[AF.rotate(rect(-r, -.014, r, .014), q, origin=(0, 0)) for q in (0, 60, 120)]); return o+flat(m, .315, STEEL2, R, p)
def steam(p, s, n=4, rise=5., drift=3.): STACKS.append((V(*p), s, n, rise, drift))
def leaves(put, pts, cols=('#4C6A35', '#64803E', '#3B5632')):
    o = []; L = Polygon([(-.15, 0), (-.05, .075), (.08, .06), (.18, 0), (.08, -.06), (-.05, -.075)])
    for x, y, s in pts: o += draw(AF.translate(AF.scale(AF.rotate(L, rng.uniform(-60, 240), origin=(0, 0)), s, s, origin=(0, 0)), x, y), .09+rng.uniform(0, .05), cols[rng.integers(3)], put, 9)
    return o
def warp(seed):                                # walls that breathe a little; the floors stay level
    q = np.random.default_rng(seed); a = q.uniform(0, 6.3, 4)
    def f(p): x, y, z = p.T; up = np.clip(y/1.4, 0, 1); s = 1+.028*np.sin(y*1.05+a[0])*up; return np.c_[x*s+.035*np.sin(y*.8+a[1])*up, y+.035*np.sin(x*1.1+a[2])*up, z*(1+.026*np.sin(y*.95+a[3])*up)]
    return f
def grass_on(f, n, R, h=.38, bloom=.3):
    o = []
    for _ in range(n):
        a, r = rng.uniform(0, 6.3), R*np.sqrt(rng.uniform()); x, z = r*np.cos(a), r*np.sin(a)*.9; y = f(x, z)-.03
        for k in range(3): b = rng.uniform(0, 6.3); d = V(np.cos(b), 0, np.sin(b)); w = V(-d[2], 0, d[0])*.045; o.append((np.array([V(x, y, z)-w, V(x, y, z)+w, V(x, y, z)+d*.13+V(0, h*rng.uniform(.6, 1.2), 0)]), np.array([(0, 1, 2), (0, 2, 1)]), ('#5C7736', '#829A4A', '#9DAE5C')[k], False))
        if rng.uniform() < bloom: t = V(x+.05, y+rng.uniform(.3, .6), z); o += rod((x, y, z), t, .014, '#4C6A35', 3)+rod(t, t+V(0, .10, .03), .075, FL[rng.integers(len(FL))][0], 5)
    return o
def sapling(x, y, z, s, seed=0):
    q = np.random.default_rng(int(abs(x*31+z*17+s*100))+seed); b = [(V(x, y+1.75*s, z), .52*s)]+[(V(x, y+1.6*s, z)+unit(q.normal(size=3)*[1, .7, 1])*s*q.uniform(.30, .50), s*q.uniform(.24, .36)) for _ in range(8)]; o = []
    for m in (-1, 0, 1): o += rod((x+.03*m*s, y-.1, z), (x+.34*m*s, y+1.5*s, z+.1*m*s), .045*s, '#5B4636', 5)
    return o+shape(lambda p: _union(p, b)+.05*s*np.sin(p[..., 0]*7/s)*np.sin(p[..., 1]*8/s)*np.sin(p[..., 2]*7/s), (x-1.3*s, y+.6*s, z-1.3*s), (x+1.3*s, y+2.7*s, z+1.3*s), .16*s+.03, ('#64803E', '#7C9448')[int(abs(x*10)) % 2], LEAF, .035, .3)
def plate(kind, y, put, s=1.):                 # an enamel sign
    n = kind; g = text(n, .32); x0, _, x1, _ = g.bounds; w = (x1-x0)/2+.17; q = rect(-w, y-.21, w, y+.21, .05); return draw(q.buffer(.035), .10, INK, put)+draw(q, .112, '#2B3440', put)+draw(q.buffer(-.035).difference(q.buffer(-.055)), .12, '#E6DCC6', put, 9)+draw(AF.translate(g, 0, y), .124, '#F2EAD8', put)
def hazard(x0, x1, y, h, put, z): return draw(rect(x0, y-h, x1, y+h), z, '#C98A2B', put)+draw(unary_union([Polygon([(x, y-h), (x+.16, y-h), (x+.30, y+h), (x+.14, y+h)]) for x in np.arange(x0, x1-.3, .32)]), z+.01, '#33343D', put, 9)

# ---------- a beehive that is a server: boxes stacked on a stand, a landing board, a tin lid, and the plant that keeps it running ----------
def pitched(w, d, y, hr, cols, wall, lit=True):          # a steep tiled roof with its gables
    P = []; m = 7
    for sg in (-1, 1):
        for q in range(m):
            t0, t1 = q/m, (q+1)/m; x0, x1 = w*(1-t0), w*(1-t1); zs = np.linspace(-d, d, 9); sag = .10*np.cos(zs/d*1.4); v = np.array([(sg*x0, y+hr*t0+.05-g*t0, zz) for zz, g in zip(zs, sag)]+[(sg*(x1-.04), y+hr*t1+.01-g*t1, zz) for zz, g in zip(zs, sag)])
            for c in range(8): t = np.array([(c, c+1, c+10), (c, c+10, c+9)]); t = t if sg < 0 else t[:, ::-1]; P.append((v[np.r_[c, c+1, c+9, c+10]], np.array([(0, 1, 3), (0, 3, 2)]) if sg < 0 else np.array([(0, 3, 1), (0, 2, 3)]), cols[rng.integers(len(cols))], False))
            P += [(a, t, INK, False) for a, _, t, _, _ in ink(v[:9]+[0, .015, 0], .020)]
        P += rod((sg*w, y+.02, -d), (sg*w, y+.02, d), .07, STEEL2, 5)
    P.append((np.array([(sg*w, y-.02, zz) for sg in (-1, 1) for zz in (-d, d)]), np.array([(0, 2, 3), (0, 3, 1), (0, 3, 2), (0, 1, 3)]), shade(PLAST2), False))
    tri = Polygon([(-w+.18, y-.05), (w-.18, y-.05), (0, y+hr-.12)])
    for sg in (0, 180):
        Rr = eu(y=sg); pz = lambda v, zz, Rr=Rr: Rr.apply(np.c_[v, np.full(len(v), d-.24+zz)]); P += draw(tri, 0, wall, pz); P += [(a, t, '#5B4636', False) for e in ([(-w, y, d), (0, y+hr, d)], [(w, y, d), (0, y+hr, d)]) for a, _, t, _, _ in ink(Rr.apply(np.linspace(e[0], e[1], 5)), .075)]; P += draw(stroke([(-w*.55, y+hr*.36), (w*.55, y+hr*.36)], .10), .02, '#5B4636', pz, 9)
        if lit: P += window(pz, 0, y+hr*.40, .26, .30, 1., blink=False)
    return P+rod((0, y+hr-.02, -d-.05), (0, y+hr-.02, d+.05), .085, '#5B4636', 6)
TILE_R = [('#A5502F', '#B4623C', '#94452B', '#BE7446'), ('#4C5560', '#58616A', '#434B55', '#667079'), ('#8C4A34', '#A5502F', '#7A3F30', '#B06A48')]
def timber(put, ww, hk):                       # beams in the plaster
    w = [rect(-ww+.06, hk-.16, ww-.06, hk-.02), rect(-ww+.06, -hk+.06, ww-.06, -hk+.20)]+[rect(x-.055, -hk+.1, x+.055, hk-.1) for x in (-ww+.14, -ww*.32, ww*.32, ww-.14)]+[stroke([(-ww+.14, -hk+.2), (-ww*.32, hk-.2)], .10), stroke([(ww-.14, -hk+.2), (ww*.32, hk-.2)], .10)]
    return draw(unary_union(w), .010, '#5B4636', put, 9)
# ---------- the hives: one building each. No logos, nobody's artwork: a hive is told by its colours and by one idea about its name ----------
PALS = dict(                                   # the project's own colours, wall first
    charly=['#FDB515', '#2A2627', '#F9EBD7'], verify=['#F4F0E6', '#482D5A', '#6D4B88', '#D1CBEB'], platform=['#936EDB', '#B693F5', '#6A48AD', '#F7E9D5'], deploy=['#FCFBF6', '#7D549E', '#432A56', '#FDB515'],
    services=['#D6D9DF', '#4B3A4D', '#A9AFB9', '#F7EAD7'], desktop=['#9F8FB4', '#EEECF2', '#5E4F74', '#2A2627'], ai=['#9C6AD6', '#412758', '#E3CDF7', '#C79BEF'], devtools=['#CED2D8', '#402756', '#8E97A3', '#FDB515'],
    fedora=['#C8231F', '#7E1416', '#E8584A', '#F7F1EA'], rhel=['#EE0000', '#1F1A1A', '#A30000', '#F5F1EA'], centos=['#F5F1EA', '#932279', '#EFA724', '#9CCD2A', '#262577'], rocky=['#10B981', '#F4F8F5', '#0B6B4C', '#26433A'], almalinux=['#F7F4EC', '#0068D8', '#22C1FF', '#85D82E', '#FFC911', '#FF4546'],
    debian=['#F6EEEE', '#A80030', '#D8547A', '#5E0A22'], ubuntu=['#E95420', '#F7F1EC', '#772953', '#F2A07E'], arch=['#1793D1', '#F2F7FA', '#4C4C4C', '#0C5F8C'], archarm=['#3A3F47', '#1793D1', '#C9CDD2', '#F2F7FA'], manjaro=['#35BF5C', '#1E7F3C', '#F3F8F2', '#35BFA4'], endeavouros=['#7F7FFF', '#7F3FBF', '#F1ECFB', '#FF7F7F'], cachyos=['#00AA88', '#008066', '#00FFCC', '#101616'], omarchy=['#2B2F33', '#9ECE6A', '#6E757C', '#E9EDE6'],
    podman=['#892CA0', '#E7E8E9', '#3C6EB4', '#60605B'], docker=['#2396ED', '#F2F7FB', '#3A4D54', '#00ACD3'], containerd=['#575757', '#2B2B2B', '#8F8F8F', '#E8E8E6'], libvirt=['#FFE600', '#1C1C1C', '#7C858C', '#F6F4EA'], qemu=['#1E1E20', '#F6F3EE', '#FF6600', '#FF9A55'], krun=['#F6F7FA', '#0C54B4', '#15181C', '#5B96DC'],
    pod=['#6CCC54', '#549C3C', '#B7E59F', '#F3F8EE'], vm=['#0C6C54', '#BFE3D8', '#3C846C', '#F4F1E8'], kubernetes=['#326CE5', '#F5F8FF', '#1D3F8C', '#9DB9F5'], local=['#0C543C', '#EFE6CF', '#5B4636', '#3FA778'], kindcluster=['#E77817', '#75C5F0', '#8F5444', '#A4B7BE', '#F6F1EA'], kubevirt=['#00AAB2', '#00797F', '#3ACCC5', '#F3F8F8'], firecracker=['#F06030', '#D9D9D6', '#605050', '#FFC861'],
    yours=['#D9BE8F', '#B08A5C', '#8A6A4E', '#F2EAD8'])
AREA = ['charly', 'verify', 'platform', 'deploy', 'services', 'desktop', 'ai', 'devtools']
class Face:                                    # a flat (or curved) piece of wall to paint on: u runs right, v up
    def __init__(s, put, poly, curved=False): s.put, s.poly, s.curved = put, poly, curved
    @property
    def w(s): x0, _, x1, _ = s.poly.bounds; return (x1-x0)/2
    @property
    def y(s): _, y0, _, y1 = s.poly.bounds; return y0, y1
def tri2(put, p, z, curved=False):
    x0_, y0_, x1_, y1_ = p.bounds
    if curved: v, t = grid_tri(p, .34)
    elif max(x1_-x0_, y1_-y0_) > 1.: v, t = grid_tri(p, .8)          # long strips bend with the wall under them
    else:
        from mapbox_earcut import triangulate_float64
        p = C.ccw(p); r = [np.array(p.exterior.coords)[:-1]]+[np.array(i.coords)[:-1] for i in p.interiors]; v = np.vstack(r); t = triangulate_float64(v, np.cumsum([len(x) for x in r])).reshape(-1, 3).astype(int); a = v[t]; q = (a[:, 1, 0]-a[:, 0, 0])*(a[:, 2, 1]-a[:, 0, 1])-(a[:, 1, 1]-a[:, 0, 1])*(a[:, 2, 0]-a[:, 0, 0]); t = np.where(q[:, None] < 0, t[:, ::-1], t)
    return put(v, z), t
def cells(kind, x0, y0, x1, y1, cols, c, q):   # the pattern books: every hive has a page of its own
    n = len(cols); o = []; W_, H_ = x1-x0, y1-y0; I, J = int(W_/c)+2, int(H_/c)+2; e = .035*c
    if kind == 'check': o = [(rect(x0+i*c+e, y0+j*c+e, x0+(i+1)*c-e, y0+(j+1)*c-e), cols[(i+j) % n]) for i in range(I) for j in range(J)]
    elif kind == 'brick': o = [(rect(x0+(i-.5*(j % 2))*2*c+e, y0+j*c*.7+e, x0+(i+1-.5*(j % 2))*2*c-e, y0+(j+1)*c*.7-e), cols[(i*7+j*3+q.integers(2)) % n]) for i in range(I//2+2) for j in range(int(J/.7)+1)]
    elif kind == 'hex': o = [(hexagon(x0+i*c*.87, y0+(j+.5*(i % 2))*c, c*.54), cols[(i*2+j) % n]) for i in range(int(I/.87)+1) for j in range(J)]
    elif kind == 'tri':
        for i in range(-1, 2*I):
            for j in range(J): a = x0+i*c*.5; b_ = y0+j*c*.87; up = (i+j) % 2 == 0; o.append((Polygon([(a, b_), (a+c, b_), (a+c/2, b_+c*.87)] if up else [(a, b_+c*.87), (a+c/2, b_), (a+c, b_+c*.87)]).buffer(-e), cols[(i//2+j+(0 if up else 1)) % n]))
    elif kind == 'dia': o = [(Polygon([(x0+(i+.5*(j % 2)-.5)*c+e, y0+j*c), (x0+(i+.5*(j % 2))*c, y0+(j-1)*c+e*2), (x0+(i+.5*(j % 2)+.5)*c-e, y0+j*c), (x0+(i+.5*(j % 2))*c, y0+(j+1)*c-e*2)]), cols[(i+j//2) % n]) for i in range(I+1) for j in range(J+1)]
    elif kind == 'harl': o = [(Polygon([(x0+i*c, y0+j*c*1.8), (x0+(i+.5)*c, y0+(j+.5)*c*1.8), (x0+i*c, y0+(j+1)*c*1.8), (x0+(i-.5)*c, y0+(j+.5)*c*1.8)]).buffer(-e), cols[(i+j) % n]) for i in range(I+1) for j in range(-1, int(J/1.8)+1)]
    elif kind == 'hs': o = [(rect(x0, y0+j*c, x1, y0+(j+1)*c), cols[j % n]) for j in range(J)]
    elif kind == 'vs': o = [(rect(x0+i*c, y0, x0+(i+1)*c, y1), cols[i % n]) for i in range(I)]
    elif kind == 'dg': o = [(Polygon([(x0+i*c-H_, y0), (x0+(i+1)*c-H_, y0), (x0+(i+1)*c, y1), (x0+i*c, y1)]), cols[i % n]) for i in range(int((W_+H_)/c)+2)]
    elif kind == 'zz': o = [(Polygon([(x0+i*c, y0+j*c+(c*.5 if i % 2 else 0)) for i in range(I+1)]+[(x0+i*c, y0+(j+1)*c+(c*.5 if i % 2 else 0)) for i in range(I, -1, -1)]), cols[j % n]) for j in range(-1, J)]
    elif kind == 'wave': xs = np.linspace(x0, x1, 40); o = [(Polygon([(x, y0+j*c+.32*c*np.sin(x*3.2+j*.5)) for x in xs]+[(x, y0+(j+1)*c+.32*c*np.sin(x*3.2+(j+1)*.5)) for x in xs[::-1]]), cols[j % n]) for j in range(-1, J+1)]
    elif kind == 'dot': o = [(Point(x0+(i+.5*(j % 2))*c, y0+(j+.5)*c*.87).buffer(c*.34, quad_segs=4), cols[(i+2*j) % n]) for i in range(I) for j in range(int(J/.87)+1)]
    elif kind == 'cross': o = [(unary_union([rect(x-c*.32, y-c*.11, x+c*.32, y+c*.11), rect(x-c*.11, y-c*.32, x+c*.11, y+c*.32)]), cols[(i+j) % n]) for i in range(I) for j in range(J) for x, y in [(x0+(i+.5*(j % 2))*c, y0+(j+.5)*c)]]
    elif kind == 'rain': o = [(rect(x0+i*c+e, y0+j*c+e, x0+(i+1)*c-e, y0+(j+1)*c-e), cols[q.integers(n)]) for i in range(I) for j in range(J) if q.uniform() < 1.05-(j+.5)/J]
    elif kind == 'confetti': o = [(AF.rotate(rect(x-c*.3, y-c*.12, x+c*.3, y+c*.12), q.uniform(0, 180)), cols[q.integers(n)]) for i in range(I) for j in range(J) for x, y in [(x0+(i+q.uniform(.2, .8))*c, y0+(j+q.uniform(.2, .8))*c)]]
    elif kind == 'peaks': o = [(Polygon([(x0+(i-.5+.5*(j % 2))*c, y0+j*c*.75), (x0+(i+.5+.5*(j % 2))*c, y0+j*c*.75), (x0+(i+.5*(j % 2))*c, y0+(j+1)*c*.75-e)]), cols[j % n]) for j in range(int(J/.75)+1) for i in range(I+1)]
    elif kind == 'arcs': o = [(Point((x0+x1)/2, y0).buffer((k+1)*c, quad_segs=12).difference(Point((x0+x1)/2, y0).buffer(k*c+e, quad_segs=12)), cols[k % n]) for k in range(int(np.hypot(W_/2, H_)/c)+1)]
    elif kind == 'rays': R = np.hypot(W_, H_); m = int(np.pi/c*1.2); o = [(Polygon([((x0+x1)/2, y0)]+[((x0+x1)/2+R*np.cos(t), y0+R*np.sin(t)) for t in (np.pi*k/m, np.pi*(k+1)/m)]), cols[k % n]) for k in range(m)]
    elif kind == 'weave': o = [(rect(x0+i*c+(e if (i+j) % 2 else -.0), y0+j*c+c*(.12 if (i+j) % 2 else 0), x0+(i+1)*c, y0+(j+1)*c-c*(.12 if (i+j) % 2 else 0)) if (i+j) % 2 else rect(x0+i*c+c*.12, y0+j*c, x0+(i+1)*c-c*.12, y0+(j+1)*c), cols[(i+j) % 2 % n]) for i in range(I) for j in range(J)]
    elif kind == 'stairs': o = [(rect(x0+i*c+e, y0+j*c+e, x0+(i+1)*c-e, y0+(j+1)*c-e), cols[((i+j)//2) % n]) for i in range(I) for j in range(J)]
    elif kind == 'herring': o = [(AF.rotate(rect(x-c*.62, y-c*.2, x+c*.62, y+c*.2), 45 if (i % 2) else -45), cols[(i+j) % n]) for i in range(int(I/.8)+1) for j in range(int(J/.62)+1) for x, y in [(x0+i*c*.88, y0+j*c*.60)]]
    elif kind == 'scale': o = [(unary_union([Point(x, y).buffer(c*.5-e, quad_segs=5).intersection(rect(x-c, y-c, x+c, y)), rect(x-c*.5+e, y, x+c*.5-e, y+c*.25)]), cols[(i+3*j) % n]) for j in range(int(J/.62)+2) for i in range(I+1) for x, y in [(x0+(i+.5*(j % 2))*c, y0+j*c*.75)]]
    elif kind == 'terrazzo':
        from shapely.ops import voronoi_diagram; pt = MultiPoint([(x0+(i+q.uniform(0, 1))*c, y0+(j+q.uniform(0, 1))*c) for i in range(-1, I+1) for j in range(-1, J+1)]); o = [(g_.buffer(-e*1.4), cols[q.integers(n)]) for g_ in voronoi_diagram(pt).geoms]
    elif kind == 'blocks': 
        for i in range(I//2+1):
            for j in range(int(J/1.5)+1): x, y = x0+(i+.5*(j % 2))*c*1.74, y0+j*c*1.5; h_ = [np.array([np.cos(np.radians(a)), np.sin(np.radians(a))])*c+[x, y] for a in (30, 90, 150, 210, 270, 330)]; m = np.array([x, y]); o += [(Polygon([m, h_[0], h_[1], h_[2]]).buffer(-e), cols[0]), (Polygon([m, h_[2], h_[3], h_[4]]).buffer(-e), cols[1 % n]), (Polygon([m, h_[4], h_[5], h_[0]]).buffer(-e), cols[2 % n])]
    elif kind == 'targets': o = [(Point(x, y).buffer(c*r, quad_segs=6).difference(Point(x, y).buffer(c*(r-.17), quad_segs=6) if r > .2 else Polygon()), cols[k % n]) for i in range(I) for j in range(J) for x, y in [(x0+(i+.5)*c, y0+(j+.5)*c)] for k, r in enumerate((.48, .31, .14))]
    elif kind == 'plaid': o = [(rect(x0+i*c, y0, x0+(i+.42)*c, y1), cols[i % n]) for i in range(I)]+[(rect(x0, y0+j*c, x1, y0+(j+.18)*c), cols[(j+1) % n]) for j in range(J)]
    elif kind == 'circuit':
        for i in range(I):
            x = x0+(i+.5)*c; a = y0+q.uniform(0, .3)*H_; b_ = y1-q.uniform(0, .5)*H_; s_ = q.choice([-1, 1])*c*.5; o += [(stroke([(x, a), (x, (a+b_)/2), (x+s_, (a+b_)/2+c*.5), (x+s_, b_)], c*.14), cols[i % n]), (Point(x+s_, b_).buffer(c*.2, quad_segs=3), cols[i % n])]
    elif kind == 'bars': o = [(rect(x0+i*c+e*3, y0, x0+(i+1)*c-e*3, y0+H_*(.25+.7*abs(np.sin(i*1.7+1)))), cols[i % n]) for i in range(I)]
    return o
class House:
    def __init__(b, key): b.key, b.pal, b.P, b.q, b.front, b.lamps = key, PALS[key], [], np.random.default_rng(sum(map(ord, key))*7), 2.2, []
    # -- bodies --
    def box(b, x, y0, z, hw, h, hd, col, r=.10):       # soft-cornered box; returns front, right, back, left
        b.P += block((x, y0+h/2, z), (hw, h/2, hd), col, r); f = []
        for a, off, w_ in ((0, hd, hw), (90, hw, hd), (180, hd, hw), (270, hw, hd)): R = eu(y=a); f.append(Face(lambda v, zz, R=R, off=off: R.apply(np.c_[v, np.full(len(v), off+zz)])+V(x, 0, z), rect(-w_, y0, w_, y0+h)))
        return f
    def face(b, pts, col, away=None, line=True):       # any flat polygon in space, turned away from a point
        p = np.array(pts, float); c = p.mean(0); n = V(0, 0, 0)
        for i in range(len(p)): n = n+np.cross(p[i]-c, p[(i+1) % len(p)]-c)
        n = unit(n)
        if away is not None and (c-V(*away))@n < 0: p, n = p[::-1], -n
        rt = unit(np.cross([0, 1, 0], n)) if abs(n[1]) < .98 else V(1, 0, 0); up = np.cross(n, rt); o = V(c[0], 0, c[2]) if abs(n[1]) < 1e-3 else c
        put = lambda v, zz: o+v[:, :1]*rt+v[:, 1:2]*up+n*np.asarray(zz); pl = Polygon(np.c_[(p-o)@rt, (p-o)@up]).buffer(0); v, t = grid_tri(pl, .9); b.P.append((put(v, 0), t, col, False))
        if line: b.P += [q for i in range(len(p)) for q in rod(p[i], p[(i+1) % len(p)], .042, INK, 4)]
        return Face(put, pl)
    def loft(b, A, ya, Bq, yb, col, cap=None, line=True):       # between two plans with as many corners; a point makes a spire
        A = [V(x, ya, z) for x, z in A]; pt = len(Bq) == 1; Bq = [V(x, yb, z) for x, z in Bq]; c = (np.mean(A, 0)+np.mean(Bq, 0))/2; n = len(A); f = [b.face([A[i], A[(i+1) % n], Bq[0]] if pt else [A[i], A[(i+1) % n], Bq[(i+1) % n], Bq[i]], col, c, line) for i in range(n)]
        if cap and not pt: f.append(b.face(Bq, cap, c, False))
        return f
    def ngon(b, n, r, x=0, z=0, turn=None): t = np.pi/n if turn is None else turn; return [(x+r*np.sin(t+2*np.pi*i/n), z+r*np.cos(t+2*np.pi*i/n)) for i in range(n)]
    def drum(b, prof, col, k=32, x=0, z=0, w=.05): b.P += lathe(prof, col, w, k, (x, 0, z)); P_ = np.array(prof); return lambda c, hw, y0, y1: Face((lambda v, zz: (lambda rr, th: np.c_[x+(rr+zz)*np.sin(th), v[:, 1], z+(rr+zz)*np.cos(th)])(np.interp(v[:, 1], P_[:, 1], P_[:, 0]), np.radians(c)+v[:, 0]/max(float(np.interp((y0+y1)/2, P_[:, 1], P_[:, 0])), .3))), rect(-hw, y0, hw, y1), True)
    # -- skins --
    def pat(b, f, kind, cols, c=.3, m=.1, z=.008, region=None):
        reg = f.poly.buffer(-m, join_style=2) if m else f.poly; reg = reg.intersection(region) if region is not None else reg
        if reg.is_empty: return
        pr = prep(reg); G = {}
        for j, (p, col) in enumerate(cells(kind, *reg.bounds, [b.pal[k] if isinstance(k, int) else k for k in cols], c, b.q)):
            if not pr.intersects(p): continue
            p = p if pr.contains(p) else p.intersection(reg)
            for g_ in getattr(p, 'geoms', [p]):
                if g_.geom_type == 'Polygon' and g_.area > 2e-3: G.setdefault(col, []).append(tri2(f.put, g_, z, f.curved))
        for col, L in G.items(): off = np.cumsum([0]+[len(v) for v, _ in L[:-1]]); b.P.append((np.vstack([v for v, _ in L]), np.vstack([t+k for (_, t), k in zip(L, off)]), col, False))
    def fill(b, f, poly, col, z=.02): 
        for g_ in getattr(poly, 'geoms', [poly]):
            if g_.geom_type == 'Polygon' and g_.area > 1e-4: v, t = tri2(f.put, g_, z, f.curved); b.P.append((v, t, col, False))
    def win(b, f, x, y, w, h, shape='sq', frame='#33343D', rim='#F2EAD8', on=.88, nx=None, ny=None, blink=True):
        A = dict(sq=lambda: pane(x, y, w, h), arch=lambda: pane(x, y, w, h, arch=min(w, h)*.95), round=lambda: AF.scale(Point(x, y).buffer(1, quad_segs=6), w, h), hex=lambda: AF.scale(hexagon(x, y, 1), w, h), slit=lambda: rect(x-w, y-h, x+w, y+h, min(w, h)*.6), dia=lambda: Polygon([(x-w, y), (x, y-h), (x+w, y), (x, y+h)]), tri=lambda: Polygon([(x-w, y-h), (x+w, y-h), (x, y+h)]), gothic=lambda: Polygon([(x-w, y-h), (x+w, y-h), (x+w, y+h*.1), (x+w*.6, y+h*.65), (x, y+h), (x-w*.6, y+h*.65), (x-w, y+h*.1)]), lean=lambda: Polygon([(x-w*1.1, y-h), (x+w*.7, y-h), (x+w*1.1, y+h), (x-w*.7, y+h)]), oct=lambda: Polygon([(x+w*1.05*np.cos(a), y+h*1.05*np.sin(a)) for a in np.pi/8+np.arange(8)*np.pi/4]), eye=lambda: Point(x, y-h*.9).buffer(np.hypot(w, h*.9), quad_segs=10).intersection(Point(x, y+h*.9).buffer(np.hypot(w, h*.9), quad_segs=10)))[shape]()
        d = lambda p, z, col: b.fill(f, p, col, z)
        if rim: d(A.buffer(.12, quad_segs=2), .014, rim)
        d(A.buffer(.035, quad_segs=2), .026, INK); d(A, .036, frame); g_ = A.buffer(-.065, quad_segs=2); d(g_, .048, NIGHT); lit = b.q.uniform() < on; x0, y0, x1, y1 = g_.bounds; mk = lambda p, z, col: [(*tri2(f.put, k, z, f.curved), col, False) for k in getattr(p, 'geoms', [p]) if k.geom_type == 'Polygon' and k.area > 1e-4]
        if lit: (LEDS['abc'[b.q.integers(3)]] if blink and b.q.uniform() < .12 else GLOW).append(mk(g_, .058, '#F2A33A')+mk(g_.intersection(AF.translate(g_, 0, -h*.34)), .066, '#FFC861'))
        else: d(g_.intersection(Polygon([(x0, y1), (x0+(x1-x0)*.75, y1), (x0+(x1-x0)*.2, y0), (x0, y0)])), .056, '#4A5663')
        nx = nx or max(1, int(round((x1-x0)/.42))); ny = ny or max(1, int(round((y1-y0)/.46))); m = [rect(x0+(x1-x0)*k/nx-.02, y0-.05, x0+(x1-x0)*k/nx+.02, y1+.05) for k in range(1, nx)]+[rect(x0-.05, y0+(y1-y0)*k/ny-.02, x1+.05, y0+(y1-y0)*k/ny+.02) for k in range(1, ny)]
        if m: d(unary_union(m).intersection(g_.buffer(.02)), .078, INK)
    def wins(b, f, n, y, w, h, shape='sq', spread=.62, **k):
        for i in range(n): b.win(f, 0 if n == 1 else f.w*spread*(-1+2*i/(n-1)), y, w, h, shape, **k)
    # -- what every hive has: a stand, a landing board, an entrance, its name --
    def stand(b, kind='plinth', w=2.1, d=1.9, col=None, y=.85):
        col = col or CONC; b.y = y+.10
        if kind == 'plinth': b.P += block((0, y/2-.35, 0), (w, y/2+.35, d), col, .08)
        elif kind == 'legs': b.P += [q for sx in (-1, 1) for sz in (-1, 1) for q in block((sx*(w-.25), y/2-.3, sz*(d-.25)), (.20, y/2+.3, .20), col, .05)]
        elif kind == 'columns': b.P += [q for sx in (-1, 0, 1) for sz in (-1, 1) for q in lathe([(.13, -.6), (.26, 0), (.18, y*.4), (.27, y*.75), (.16, y)], b.pal[(sx+sz) % len(b.pal)], .035, 10, (sx*(w-.3), 0, sz*(d-.3)))]
        elif kind == 'stilts': b.P += [q for sx in (-1, 1) for sz in (-1, 1) for q in rod((sx*w, -.6, sz*d), (sx*(w-.35), y, sz*(d-.35)), .11, col, 6)]
        elif kind == 'stone': b.P += lathe([(max(w, d)+.15, -.8), (max(w, d)+.1, y*.6), (max(w, d), y)], col, .06, 24)
        if kind != 'stone': b.P += block((0, y+.02, 0), (w+.05, .08, d+.05), '#8A6A4E' if kind != 'plinth' else CONC, .04, .035)
    def dock(b, f, kind='arch', w=.62, h=.62, x=0, y=None, board='#8A6A4E', z=None, bw=1.15, stripe=False):
        y = b.y if y is None else y; c_ = f.put(np.array([[x, y]]), 0)[0]; b.front = max(b.front, c_[2]); yb_ = c_[1]; b.P += boxy((c_[0], yb_-.02, c_[2]+.42), (bw, .06, .44), board, w=.03, edge=.018)
        if stripe: b.P += hazard(c_[0]-bw, c_[0]+bw, yb_-.02, .05, lambda v, zz: np.c_[v[:, 0], v[:, 1], np.full(len(v), c_[2]+.86+zz)], .03)
        A = dict(arch=pane(x, y+h, w, h, arch=w*.95, uneven=0), sq=rect(x-w, y, x+w, y+2*h), round=Point(x, y+h).buffer(h, quad_segs=6).intersection(rect(-9, y, 9, 99)), hex=hexagon(x, y+h*.95, h*1.08).intersection(rect(-9, y, 9, 99)), tent=Polygon([(x-w, y), (x+w, y), (x, y+2.4*h)]), roller=rect(x-w, y, x+w, y+2*h), low=rect(x-w*1.3, y, x+w*1.3, y+h, .1), gothic=Polygon([(x-w, y), (x+w, y), (x+w, y+h), (x+w*.6, y+h*1.7), (x, y+h*2.2), (x-w*.6, y+h*1.7), (x-w, y+h)]))[kind]
        d = lambda p, z_, col: b.fill(f, p, col, z_); d(A.buffer(.10, quad_segs=2), .03, STEEL2); d(A, .05, NIGHT)
        if kind == 'roller': [d(rect(x-w+.04, yy, x+w-.04, yy+.09), .06, GALV) for yy in np.arange(y+h*.9, y+2*h-.05, .12)]
        else: d(A.intersection(rect(x-.05, y, x+w*2, y+3*h)).buffer(-.05), .06, b.pal[1] if b.pal[1] != '#2A2627' else b.pal[0])
        for q in range(5): b.lamps.append([(*tri2(f.put, rect(x-.42+q*.18, A.bounds[3]+.16, x-.31+q*.18, A.bounds[3]+.23), .05, f.curved), ('#5FD38A', '#F2A33A', '#5FD38A', '#7FD1C7', '#5FD38A')[q], False)])
        d(rect(x-.50, A.bounds[3]+.11, x+.50, A.bounds[3]+.28), .035, NIGHT)
    def sign(b, f, x, y, s=1., crest=True, cy=None):
        n = 'next' if b.key == 'yours' else b.key; g_ = text(n, .33*s); a, _, c, _ = g_.bounds; w = (c-a)/2+.16; y_ = y; d = lambda p, z, col: b.fill(f, p, col, z); q = rect(x-w, y_-.21*s, x+w, y_+.21*s, .05); d(q.buffer(.035), .10, INK); d(q, .112, '#2B3440'); d(q.buffer(-.035).difference(q.buffer(-.055)), .12, '#E6DCC6'); d(AF.translate(g_, x, y_), .126, '#F2EAD8')
        if crest:
            yc = y+.95*s if cy is None else cy; o = f.put(np.array([[x, yc]]), .10)[0]; e = f.put(np.array([[x+.1, yc], [x, yc+.1]]), .10); rt = unit(e[0]-o); up = unit(e[1]-o); M = Rot.from_matrix(np.c_[rt, up, np.cross(rt, up)])
            if b.key in AREA: b.P += [(M.apply(v*.64*s)+o, t, c, ol) for v, t, c, ol in badge(b.key)]         # OpenCharly's own emblems
            else:                              # everyone else: seven cells in the colours, set differently for each
                H_ = hexagon(x, yc, .64*s); d(H_.buffer(.05), .09, INK); d(H_, .10, '#F4EEDF'); k = b.q.permutation(7)
                for i_, (hx, hy) in enumerate([(0, 0)]+[(np.cos(np.radians(30+60*a))*.345, np.sin(np.radians(30+60*a))*.345) for a in range(6)]): d(hexagon(x+hx*s, yc+hy*s, .178*s), .11, b.pal[int(k[i_]) % len(b.pal)])
    # -- roofs and gear --
    def cone(b, r0, y0, y1, cols, x=0, z=0, r1=.06, n=28, m=12, fn=None, bulge=0., knob='#DDA02B'):
        T = {}; rr = lambda e: r0*(1-e)+r1*e+bulge*np.sin(np.pi*e); hy = lambda e: y0+(y1-y0)*e; fn = fn or (lambda i, j: i+j)
        for i in range(m):
            for j in range(n): a0, a1 = 2*np.pi*(j+.5*(i % 2))/n, 2*np.pi*(j+1+.5*(i % 2))/n; e0, e1 = i/m, (i+1)/m; k = cols[int(fn(i, j)) % len(cols)]; T.setdefault(b.pal[k] if isinstance(k, int) else k, []).append(np.array([(x+rr(e)*np.sin(t), hy(e), z+rr(e)*np.cos(t)) for e, t in ((e0, a0), (e0, a1), (e1, a1), (e1, a0))]))
        b.P += [(np.vstack(q), np.vstack([np.array([(0, 1, 2), (0, 2, 3)])+4*e for e in range(len(q))]), c, False) for c, q in T.items()]+[q for q in lathe([(rr(e), hy(e)) for e in np.linspace(0, 1, 9)], INK, .05, n, (x, 0, z)) if q[3]]
        if knob: b.P += rod((x, y1-.1, z), (x, y1+.7, z), .04, knob, 5)+lathe([(0, y1+.10), (.14, y1+.25), (0, y1+.42)], knob, .025, 10, (x, 0, z))
    def gable(b, w, d, y, h, cols, z=0, x=0, wall='#E6DCC6', kind='brick', c=.32, over=.28, side=False):       # ridge to the front, or along the street
        R = (lambda p: (x+p[2], p[1], z-p[0])) if side else (lambda p: (x+p[0], p[1], z+p[2])); f = [b.face([R(q) for q in ((s_*(w+over), y-over*h/w*.6, -d-over), (s_*(w+over), y-over*h/w*.6, d+over), (0, y+h, d+over), (0, y+h, -d-over))], b.pal[cols[0]] if isinstance(cols[0], int) else cols[0], (x, y-3, z)) for s_ in (-1, 1)]; [b.pat(q, kind, cols, c, .05) for q in f]; g_ = [b.face([R(q) for q in ((-w, y, s_*d), (w, y, s_*d), (0, y+h*.98, s_*d))], wall, (x, y, z)) for s_ in (1, -1)]; return f, g_
    def garden(b, w, d, y, n=26, trees=((.6, -.3, 1.0),), x=0, z=0): hg = lambda a, c: y-.05+.36*np.sqrt(max(0, 1-(a/w)**2-(c/d)**2)); b.P += place(shape(lambda p: np.maximum(ell(p, V(0, y-.05, 0), V(w, .36, d)), y-.10-p[..., 1]), (-w-.1, y-.2, -d-.1), (w+.1, y+.45, d+.1), .28, GRASS2, LEAF, .035, 0)+grass_on(hg, n, min(w, d)*.9), (x, 0, z)); b.P += [q for tx, tz, s in trees for q in sapling(x+tx, y+.2, z+tz, s)]
    def stack(b, x, z, y0, y1, r=.18, col=GALV, band=None, s=.42, cap=True): b.P += pipe(np.array([(x, e, z) for e in np.linspace(y0, y1, 7)]), r, col, flange=[2, 4], band=[(5, band)] if band else None); b.P += lathe([(r*1.05, y1-.05), (r*1.8, y1+.1), (r*1.8, y1+.28), (r*1.2, y1+.33)], STEEL2, .03, 12, (x, 0, z)) if cap else []; steam((x, y1+.4, z), s, 2, 3., 1.8)
    def fan(b, f, x, y, r): e = f.put(np.array([[x, y], [x+.1, y], [x, y+.1]]), .0); rt, up = unit(e[1]-e[0]), unit(e[2]-e[0]); b.P += fan_box(Rot.from_matrix(np.c_[rt, up, np.cross(rt, up)]), e[0], r)
    def lid(b, w, d, y, col=GALV, h=.24): b.P += block((0, y+h/2, 0), (w, h/2, d), col, .05, .045); return y+h
    def cog(b, f, x, y, r, col=None): e = f.put(np.array([[x, y], [x+.1, y], [x, y+.1]]), .10); rt, up = unit(e[1]-e[0]), unit(e[2]-e[0]); COGS.append((Rot.from_matrix(np.c_[rt, up, np.cross(rt, up)]), e[0], r, col or b.pal[1]))
    def balcony(b, f, x, y, w, d=.5, col=STEEL): p = f.put(np.array([[x-w, y], [x+w, y]]), 0.); n = f.put(np.array([[x-w, y]]), d)[0]-p[0]; m = (p[0]+p[1])/2+n/2; yaw = np.degrees(np.arctan2(n[0], n[2])); b.P += place(boxy((0, 0, 0), (w, .05, d/2), col, w=.03, edge=.015), m, yaw)+rail([p[0]+[0, .05, 0], p[0]+n+[0, .05, 0], p[1]+n+[0, .05, 0], p[1]+[0, .05, 0]], .5, step=.5)
COGS = []
# -- the square: the area hives --
def b_charly(b):                               # the town hall, in a bee's stripes, with a clock and its own little golden bonnet
    b.stand('columns', 2.1, 1.85); y = b.y; F = []
    for k, (w, h) in enumerate(((2.05, 1.9), (2.14, 1.75), (2.2, 1.75))): F.append(b.box(0, y, 0, w, h, w-.22, b.pal[0], .16)); [b.pat(f, 'hs', [0, 1], h/4.02, .0, .007) for f in F[-1]]; y += h
    b.dock(F[0][0], 'arch', .62, .62); [b.win(F[0][q], x, F[0][0].y[0]+.95, .32, .5, 'arch') for q in (0, 1, 2, 3) for x in (-1.45, 1.45)]
    [b.wins(F[k][q], 3, F[k][0].y[0]+.9, .30, .48, 'arch') for k in (1,) for q in (0, 1, 2, 3)]; [b.wins(F[2][q], 3, F[2][0].y[0]+.85, .30, .45, 'arch') for q in (1, 2, 3)]; b.balcony(F[2][0], 0, F[2][0].y[0]+.05, 1.6); b.sign(F[2][0], 0, F[2][0].y[0]+.42, .95)
    y = b.lid(2.35, 2.1, y, '#2A2627', .22); T = b.loft(b.ngon(8, 1.25), y, b.ngon(8, 1.15), y+1.9, b.pal[2], '#2A2627')
    for i in range(0, 8, 2): f = T[i-1]; cy_ = sum(f.y)/2; b.fill(f, Point(0, cy_).buffer(.42), INK, .02); b.fill(f, Point(0, cy_).buffer(.37), '#F9EBD7', .03); b.fill(f, stroke([(0, cy_), (0, cy_+.27)], .05), INK, .04); b.fill(f, stroke([(0, cy_), (.18, cy_+.08)], .05), INK, .04)
    b.drum([(1.35, y+1.9), (1.62, y+2.3), (1.68, y+2.8), (1.45, y+3.4), (.85, y+3.85), (.25, y+4.15), (.05, y+4.6)], '#DDA02B', 24); b.P += lathe([(1.45, y+1.88), (1.5, y+2.05)], '#2A2627', .03, 24)+rod((0, y+4.4, 0), (0, y+5.6, 0), .035, INK, 4)+[(np.array([(0, y+5.55, 0), (0, y+5.05, 0), (.9, y+5.2, 0)]), np.array([(0, 1, 2), (0, 2, 1)]), b.pal[0], False)]
def b_verify(b):                               # the test house: chequerboard inside and out, trees for tenants, battlements, and a great lens on the roof
    b.stand('plinth', 2.1, 1.95); y = b.y; F = []
    for k in range(4): F.append(b.box(0, y, 0, 2.1+.05*(k % 2), 1.85, 1.9, b.pal[0], .09)); [b.pat(f, 'check', [0, 1], .30, .08) for f in F[-1]]; y += 1.85
    b.dock(F[0][0], 'sq', .6, .6); [b.win(F[k][q], x, F[k][0].y[0]+.95, w, h, s, frame=fr) for k, q, x, w, h, s, fr in [(0, 0, -1.45, .3, .5, 'sq', '#6D4B88'), (0, 0, 1.4, .36, .36, 'round', '#6D4B88'), (1, 0, -1.2, .42, .55, 'arch', '#D1CBEB'), (1, 0, .1, .30, .30, 'sq', '#6D4B88'), (1, 0, 1.25, .40, .50, 'oct', '#C98A2B'), (2, 0, -1.4, .34, .5, 'lean', '#6D4B88'), (2, 0, 1.4, .34, .5, 'sq', '#D1CBEB')]+[(k, q, x, .33, .45+.05*((k+q) % 3), ('sq', 'arch', 'round', 'oct')[(k+q+(x > 0)) % 4], ('#6D4B88', '#C98A2B', '#D1CBEB')[(k+q) % 3]) for k in range(4) for q in (1, 2, 3) for x in (-1., .95)]]
    b.sign(F[3][0], 0, F[3][0].y[0]+.42, .95); [b.P.extend(block((x, F[k][0].y[0]+.32, 2.05), (.40, .12, .22), b.pal[1], .04, .03)+sapling(x, F[k][0].y[0]+.32, 2.12, .62, k)) for x, k in ((-1.25, 1), (1.4, 2), (-1.4, 3))]
    b.P += block((0, y+.06, 0), (2.25, .09, 2.05), b.pal[1], .05, .04); [b.P.extend(block((sx*2.05, y+.42, z), (.12, .30, .24), b.pal[(j % 2)], .04, .03)) for sx in (-1, 1) for j, z in enumerate(np.linspace(-1.75, 1.75, 5))]; [b.P.extend(block((x, y+.42, sz*1.85), (.24, .30, .12), b.pal[(j % 2)], .04, .03)) for sz in (-1, 1) for j, x in enumerate(np.linspace(-1.45, 1.45, 4))]
    b.P += rod((0, y, 0), (0, y+1.5, 0), .14, STEEL2, 8); R = eu(x=-28, y=18); b.P += [(R.apply(v)+V(0, y+2.2, 0), t, c, o) for v, t, c, o in place(lathe([(.95, -.10), (1.12, -.08), (1.12, .10), (.95, .12)], b.pal[2], .05, 24)+lathe([(.03, .04), (.95, .02)], '#BFEDE4', 0, 24)+lathe([(.95, -.02), (.03, -.04)], '#7FD1C7', 0, 24), R=eu(x=90))+rod((0, -1.1, 0), (0, -1.75, 0), .13, b.pal[1], 8)]; b.garden(.9, .8, y+.12, 10, (), -1.0, -.9)
def b_platform(b):                             # terraces, each one carrying the next, each one a field
    b.stand('plinth', 2.3, 2.05, '#6A48AD'); y = b.y
    for k, (w, d, h) in enumerate(((2.25, 2.0, 1.95), (1.85, 1.6, 1.75), (1.42, 1.2, 1.7), (.98, .8, 1.55))):
        z = -.02-.0*k; F = b.box(0, y, z-.12*k, w, h, d, b.pal[k % 3], .08); [b.pat(f, 'blocks', [k % 3, (k+1) % 3, (k+2) % 3], .26+.02*k, .12, region=rect(-9, y+h*.0, 9, y+h*.42)) for f in F]
        [b.wins(F[q], max(1, 4-k), y+h*.66, .24+.05*k, .28+.02*k, 'hex', .66) for q in (1, 2, 3)]
        if k == 0: b.dock(F[0], 'hex', .6, .62); [b.win(F[0], x, y+1.25, .34, .38, 'hex') for x in (-1.6, -1.05, 1.05, 1.6)]
        elif k == 1: b.sign(F[0], 0, y+.45, .9)
        else: b.wins(F[0], 4-k, y+h*.62, .28, .34, 'hex')
        y += h; b.P += block((0, y+.03, z-.12*k), (w+.12, .08, d+.12), b.pal[3], .05, .04)
        if k < 3: b.P += [q for e in range(16) for q in grass_on(lambda a, c, y=y: y+.08, 1, .01)] if 0 else []; nw = (1.85, 1.42, .98)[k]; [b.P.extend(place(grass_on(lambda a, c: 0, 7, .26), (sx*(w+nw)/2, y+.12, zz))) for sx in (-1, 1) for zz in np.linspace(-d*.7, d*.7, 4)]; b.P += rail([(-w, y+.1, d-.0-.12*k), (w, y+.1, d-.12*k)], .42, step=.6)
    b.P += [q for a in range(3) for q in rod((-.3+.3*a, y, -.4), (-.3+.3*a, y+1.4-.25*a, -.4), .035, INK, 4)]; b.garden(.7, .55, y+.05, 8, ((0, 0, .8),), 0, -.36)
def b_deploy(b):                               # a launch tower: slim, white, finned, always with steam at its feet
    b.stand('stone', 2.0, 2.0, '#8E8A84', .5); b.y = .55; y = .55; pr = [(1.55, y), (1.75, y+1.6), (1.80, y+4.2), (1.62, y+6.4), (1.18, y+7.9)]; C_ = b.drum(pr, b.pal[0], 32)
    for a in (45, 135, 225, 315):              # fins, the buttresses of this cathedral
        R = eu(y=a); Q = [R.apply(q) for q in ((0, y-.3, 1.5), (0, y-.3, 2.35), (0, y+1.0, 2.35), (0, y+2.9, 1.72))]; n = R.apply([.13, 0, 0]); [b.face([p+m*n for p in Q], b.pal[1], Q[0]*0+V(0, y+1, 0)-m*n*50) for m in (-1, 1)]; [b.face([Q[i]-n, Q[i]+n, Q[i+1]+n, Q[i+1]-n], b.pal[2], (0, y+1, 0)) for i in (1, 2)]
    for a in range(0, 360, 40): f = C_(a, .62, y+3.05, y+4.0); b.pat(f, 'zz', [1, 2], .24, 0)
    f = C_(0, 1.3, y, y+7.5); b.dock(f, 'arch', .55, .60); b.win(f, 0, y+5.75, .52, .52, 'round', frame='#432A56'); b.sign(f, 0, y+2.35, .8, True, y+4.55) if 0 else b.sign(f, 0, y+4.35-1.95, .72, False)
    [b.win(C_(a, .8, y, y+7.5), 0, yy, .24, .34, 'round') for a in (75, 180, 285) for yy in (y+2.2, y+5.0)]; o = V(0, y+4.75, 1.93); b.P += place(badge('deploy'), o, 0, .55)
    b.cone(1.24, y+7.85, y+10.9, [1, 1, 2], fn=lambda i, j: i % 3, bulge=.16, m=14); b.P += lathe([(1.24, y+7.7), (1.34, y+7.8), (1.24, y+7.95)], b.pal[3], .04, 28)
    for a in (20, 160, 200, 340): d = eu(y=a).apply([0, 0, 1.95]); steam((d[0], .5, d[2]), .5, 2, 1.0, 1.2)
    b.P += ladder((1.86, y+.2, -.2), 6.2, eu(y=90)); g_ = V(-2.35, 0, -.9); b.P += [q for sx in (-.28, .28) for sz in (-.28, .28) for q in rod(g_+[sx, -.6, sz], g_+[sx, y+7.6, sz], .05, '#FDB515', 4)]+[q for k in range(9) for q in rod(g_+[-.28, .5+k*.8, .28], g_+[.28, 1.3+k*.8, .28], .03, '#FDB515', 3)]+[q for yy in (y+3.4, y+6.4) for q in boxy(g_+V(.55, yy, .4), (.55, .06, .2), STEEL, w=.03, edge=.012)]
def b_services(b):                             # the mill: a grey drum whose wheels never stop
    b.stand('stone', 2.1, 2.1, CONC, .6); y = b.y = .62; C_ = b.drum([(2.0, y), (2.05, y+4.6)], b.pal[0], 36); n = 16
    for k in range(n): R = eu(y=360*k/n+11.25); b.P += [(R.apply(v+[0, 0, 2.08]), t, c, o) for v, t, c, o in block((0, y+4.95, 0), (.26, .42, .22), b.pal[1], .05, .04)]          # a toothed cornice
    b.P += lathe([(2.05, y+4.5), (2.15, y+4.55), (2.15, y+5.35), (1.9, y+5.4)], b.pal[2], .05, 36); [b.pat(C_(a, .80, y+.15, y+1.6), 'cross', [1, 2], .36, 0) for a in range(0, 360, 45)]
    f = C_(0, 1.9, y, y+4.5); b.dock(f, 'roller', .6, .58, stripe=True); b.cog(C_(-50, .5, y, y+4.5), 0, y+2.75, .85, '#8E97A3'); b.cog(C_(-19, .5, y, y+4.5), 0, y+3.70, .42, '#C98A2B'); b.sign(C_(17, 1.4, y, y+4.5), 0, y+2.0, .80)
    [b.win(C_(a, .8, y, y+4.5), 0, y+3.1, .34, .62, 'slit', frame='#4B3A4D') for a in (90, 120, 150, 180, 210, 240, 270, 295)]; b.cone(2.0, y+5.35, y+7.7, [1, 1, 2, 1], r1=.7, fn=lambda i, j: i//2+(j % 4 == 0), knob=None); b.P += lathe([(.7, y+7.6), (.7, y+8.3), (.95, y+8.35), (.95, y+8.55), (.1, y+9.1)], b.pal[2], .04, 14); steam((0, y+9.0, 0), .5, 2, 3, 1.8)
def b_desktop(b):                              # one enormous screen for a front, and a lid half open above it
    b.stand('legs', 2.3, 1.75, b.pal[2]); y = b.y; F = b.box(0, y, 0, 2.3, 1.75, 1.75, b.pal[2], .10); [b.pat(f, 'rain', [0, 1], .19, .12, region=rect(-9, y+.75, 9, y+1.7)) for f in F]; b.dock(F[0], 'low', .62, .72); [b.win(F[q], x, y+.75, .3, .34, 'sq') for q in (0, 1, 3) for x in ((-1.65, 1.65) if q == 0 else (-.9, .9))]
    A = [(-2.3, 1.45), (2.3, 1.45), (2.3, -1.7), (-2.3, -1.7)]; G = b.loft(A, y+1.8, [(-2.3, .55), (2.3, .55), (2.3, -1.7), (-2.3, -1.7)], y+5.6, b.pal[0], b.pal[1]); f = G[0]; y0, y1 = f.y; R_ = rect(-2.05, y0+.25, 2.05, y1-.25, .15); b.fill(f, R_.buffer(.09), INK, .015); b.fill(f, R_, '#15313A', .03)
    gl = lambda p, c: [(*tri2(f.put, p, .05), c, False)]; q = b.q
    for j in range(7): x = -1.85+.25*(j % 3); L = q.uniform(.5, 1.5); GLOW.append(gl(rect(x, y1-.62-j*.24, x+L, y1-.53-j*.24), ('#7FD1C7', '#F2A33A', '#5FD38A', '#BFEDE4')[j % 4]))
    for j in range(8): LEDS['abc'[j % 3]].append(gl(rect(.35+j*.2, y0+.45, .48+j*.2, y0+.6+q.uniform(.2, 1.5)), '#5FD38A'))
    b.fill(f, rect(-2.05, y1-.45, 2.05, y1-.25, .05), b.pal[1], .045); [b.fill(f, Point(-1.9+.17*k, y1-.35).buffer(.05), c, .06) for k, c in enumerate(('#E4553B', '#F2A33A', '#5FD38A'))]; b.sign(F[0], 0, y+1.92, .62, False); b.P += place(badge('desktop'), f.put(np.array([[1.55, y1-1.05]]), .10)[0], 0, .42, eu(x=-13))
    [b.pat(G[k], 'vs', [0, 2], .3, .12) for k in (1, 3)]; [b.wins(G[k], 2, (G[k].y[0]+G[k].y[1])/2, .3, .8, 'sq', .45) for k in (1, 2, 3)]
    yt = y+5.62; b.face([(-2.45, yt, -1.75), (2.45, yt, -1.75), (2.45, yt+1.5, 1.5), (-2.45, yt+1.5, 1.5)], b.pal[1], (0, yt+9, 0)); f2 = b.face([(-2.45, yt+.14, -1.8), (2.45, yt+.14, -1.8), (2.45, yt+1.66, 1.5), (-2.45, yt+1.66, 1.5)], b.pal[0], (0, yt-9, 0)); b.pat(f2, 'vs', [0, 2], .42, .1); [b.P.extend(rod((sx*2.2, yt-.1, .5), (sx*2.2, yt+1.05, .55), .06, STEEL, 5)) for sx in (-1, 1)]
def b_ai(b):                                   # a palm house for thoughts: a faceted dome in four violets, some panes awake, a net of bars that joins them
    b.stand('stone', 2.1, 2.0, b.pal[1], .7); y = b.y = .75; C_ = b.drum([(1.95, y), (2.0, y+2.3), (2.12, y+2.5)], b.pal[2], 32); [b.pat(C_(a, .76, y+.1, y+2.2), 'circuit', [0, 1], .30, 0) for a in range(45, 340, 45)]; f = C_(0, 1.6, y, y+2.3); b.dock(f, 'round', .62, .66); [b.pat(C_(0, .76, y+.1, y+2.2), 'circuit', [0, 1], .30, 0, region=r_) for r_ in (rect(.78, 0, 3, 9), rect(-3, 0, -.78, 9))]
    ph = (1+5**.5)/2; ico = np.array([(-1, ph, 0), (1, ph, 0), (-1, -ph, 0), (1, -ph, 0), (0, -1, ph), (0, 1, ph), (0, -1, -ph), (0, 1, -ph), (ph, 0, -1), (ph, 0, 1), (-ph, 0, -1), (-ph, 0, 1)])/np.hypot(1, ph); T = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]; c = V(0, y+3.05, 0); r = np.random.default_rng(8); seen = set()
    for t in T:
        A_, B_, D_ = ico[list(t)]; m = lambda p, q: unit(p+q); ab, bd, da = m(A_, B_), m(B_, D_), m(D_, A_)
        for tri in ((A_, ab, da), (ab, B_, bd), (da, bd, D_), (ab, bd, da)):
            q = np.array(tri)
            if q[:, 1].mean() < -.22: continue
            P3 = q*V(2.12, 2.25, 2.0)+c; f = b.face(P3, b.pal[int(r.choice([0, 0, 3, 2, 0]))], c, False)
            if r.uniform() < .34: g_ = f.poly.buffer(-.10); (GLOW if r.uniform() < .8 else LEDS['abc'[r.integers(3)]]).append([(*tri2(f.put, g_, .02), '#F2A33A', False), (*tri2(f.put, g_.buffer(-.13), .03), '#FFC861', False)]) if not g_.buffer(-.13).is_empty else None
            for i in range(3):
                e = tuple(sorted((tuple(np.round(P3[i], 2)), tuple(np.round(P3[(i+1) % 3], 2)))))
                if e not in seen: seen.add(e); b.P += rod(P3[i], P3[(i+1) % 3], .05, b.pal[1], 5)
            for p in P3:
                if tuple(np.round(p, 2)) not in seen: seen.add(tuple(np.round(p, 2))); b.P += lathe([(0, -.11), (.11, 0), (0, .11)], '#F9EBD7', .02, 8, p)
    b.P += rod((0, y+5.2, 0), (0, y+6.3, 0), .05, b.pal[1], 5); b.sign(Face(lambda v, zz: np.c_[v[:, 0], v[:, 1], np.full(len(v), 2.18+zz)], rect(-2, 0, 2, 9)), 0, y+2.08, .74, False); b.P += place(badge('ai'), (0, y+3.05, 2.16), 0, .52)
def b_devtools(b):                             # the workshop: saw-tooth roof, a hook on a beam, every tool on the wall
    b.stand('plinth', 2.35, 1.95, '#6B6660'); y = b.y; F = b.box(0, y, 0, 2.35, 3.4, 1.95, b.pal[0], .07); [b.pat(f, 'vs', [0, 2], .16, .06, region=rect(-9, y+1.9, 9, 99)) for f in F]; [b.pat(f, 'brick', ['#A5583A', '#8E4630', '#B0654A'], .24, .06, region=rect(-9, 0, 9, y+.85)) for f in F]
    b.dock(F[0], 'roller', .95, .78, -.75, stripe=True, bw=1.3); b.win(F[0], 1.3, y+1.35, .62, .62, 'sq', frame=b.pal[1]); T = lambda p, x, yy, r=0, c=1: b.fill(F[0], AF.translate(AF.rotate(p, r, origin=(0, 0)), x, yy), b.pal[c], .03); wr = unary_union([rect(-.05, -.42, .05, .42), Point(0, .46).buffer(.15).difference(rect(-.06, .46, .06, .9)), Point(0, -.46).buffer(.13).difference(Point(0, -.46).buffer(.06))])
    [T(p, x, y+2.72, r_, c) for p, x, r_, c in ((wr, -1.95, 12, 1), (unary_union([rect(-.05, -.5, .05, .35), rect(-.28, .28, .28, .5)]), -1.4, -10, 1), (unary_union([rect(-.03, -.1, .03, .5), rect(-.09, -.5, .09, -.08)]), 1.45, 8, 3), (unary_union([rect(-.05, -.5, .05, .1), Polygon([(-.05, .1), (.3, .2), (.3, .42), (-.05, .5)])]), 1.95, -6, 1))]; b.sign(F[0], .42, y+2.05, .74)
    [b.wins(F[q], 3, y+1.4, .36, .42, 'sq', frame=b.pal[1]) for q in (1, 2, 3)]; yt = y+3.4
    for k in range(3): x0, x1 = -2.45+k*1.633, -2.45+(k+1)*1.633; b.face([(x0, yt, -2.05), (x0, yt, 2.05), (x1, yt+1.2, 2.05), (x1, yt+1.2, -2.05)], b.pal[1], (x1, yt-3, 0)); f = b.face([(x1, yt, -2.05), (x1, yt, 2.05), (x1, yt+1.2, 2.05), (x1, yt+1.2, -2.05)], b.pal[2], (x0, yt, 0)); b.win(f, 0, yt+.6, 1.75, .40, 'sq', nx=8, ny=1); [b.face([(x0, yt, s*2.05), (x1, yt, s*2.05), (x1, yt+1.2, s*2.05)], b.pal[0], (0, yt, 0)) for s in (-1, 1)]
    b.P += rod((-.75, yt+.35, 1.5), (-.75, yt+.35, 3.1), .10, b.pal[3], 5)+rod((-.75, yt+.3, 2.9), (-.75, y+2.15, 2.9), .02, INK, 3)+boxy((-.75, y+1.85, 2.9), (.32, .26, .28), '#8A6A4E', w=.03, edge=.015); b.stack(1.75, -1.3, yt, yt+2.4, .16)
# -- the Linux quarter --
def b_fedora(b):                               # a red house that wears its hat a little to one side
    b.stand('columns', 1.75, 1.65); y = b.y; C_ = b.drum([(1.72, y), (1.80, y+1.4), (1.76, y+3.9)], b.pal[0], 32); [b.pat(C_(a, .68, y+.1, y+1.15), 'scale', [1, 2], .34, 0) for a in range(45, 340, 45)]; f = C_(0, 1.5, y, y+3.9); b.dock(f, 'arch', .55, .58); [b.win(C_(a, .7, y, y+3.9), 0, y+2.35, .34, .62, 'arch', frame=b.pal[1]) for a in range(45, 340, 45)]; b.sign(f, 0, y+2.0, .74, True, y+2.95)
    yt = y+3.85; n = 48; a = np.arange(n)*2*np.pi/n; R = eu(z=-7, x=3)       # brim: dips in front and behind, curls at the sides
    ring = lambda rx, rz, h, cu, dent=0: np.c_[rx*np.sin(a), h+cu*np.sin(a)**2-.10*np.cos(a)**2-dent*np.exp(-(np.sin(a)/.35)**2), rz*np.cos(a)]; L = [ring(1.55, 1.45, 0, .0), ring(2.42, 2.25, -.06, .42), ring(2.50, 2.32, .02, .50), ring(1.62, 1.50, .16, .05), ring(1.58, 1.46, .20, 0), ring(1.60, 1.48, .72, 0), ring(1.60, 1.48, .74, 0), ring(1.52, 1.38, 1.5, 0), ring(1.36, 1.18, 2.05, 0, .28), ring(.85, .72, 2.12, 0, .42), ring(.02, .02, 1.78, 0)]; cols = [b.pal[1], b.pal[0], b.pal[0], b.pal[3], b.pal[3], b.pal[3], b.pal[0], b.pal[0], b.pal[0], b.pal[0]]
    V_ = np.array(L); V_ = (R.apply(V_.reshape(-1, 3))+[0, yt+.05, 0]).reshape(V_.shape); c0 = V_.reshape(-1, 3).mean(0); hv, ht = [], []
    for k in range(len(L)-1): i = np.arange(n); j = (i+1) % n; v = np.vstack([V_[k], V_[k+1]]); t = np.vstack([np.c_[i, j, j+n], np.c_[i, j+n, i+n]]); t = t if k else t; f_ = np.cross(v[t[:, 1]]-v[t[:, 0]], v[t[:, 2]]-v[t[:, 0]]).sum(0); b.P.append((v, t, cols[k], False)); hv.append(v); ht.append(t+2*n*k)
    hv, ht = np.vstack(hv), np.vstack(ht); u, inv = np.unique(np.round(hv, 4), axis=0, return_inverse=True); tt = inv.ravel()[ht]; N = np.zeros_like(u); fn = np.cross(u[tt[:, 1]]-u[tt[:, 0]], u[tt[:, 2]]-u[tt[:, 0]]); [np.add.at(N, tt[:, k], fn) for k in range(3)]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); b.P.append((u+N*.05, tt[:, ::-1], INK, True)); b.P += [(R.apply(v)+V(1.2, yt+.9, .95), t, c, o) for v, t, c, o in place([(q[0], q[2], b.pal[2], False) for q in ink([(0, -.2, 0), (.15, .4, .05), (.42, 1.1, .02)], .09)], (0, 0, 0))]
def b_rhel(b):                                 # the red counting house: tall, exact, brass and black, a porter's canopy in front
    b.stand('plinth', 2.05, 1.85, '#1F1A1A', .7); y = b.y; F = []
    for k, h in enumerate((2.1, 1.55, 1.55, 1.55)): F.append(b.box(0, y, 0, 2.0, h, 1.8, b.pal[0], .05)); b.P += block((0, y+h, 0), (2.08, .06, 1.88), b.pal[3], .04, .03); y += h+.05
    for k, G in enumerate(F): [b.fill(f, rect(x-.09, f.y[0]+.05, x+.09, f.y[1]-.05), b.pal[2], .01) for f in G for x in np.linspace(-f.w+.18, f.w-.18, 5)]; [b.win(f, x, (f.y[0]+f.y[1])/2, .24, .52, 'sq', frame='#1F1A1A', rim='#F5F1EA') for q, f in enumerate(G) for x in (np.linspace(-f.w+.18, f.w-.18, 5)[:-1]+np.diff(np.linspace(-f.w+.18, f.w-.18, 5))/2) if not (q == 0 and (k == 0 and abs(x) < .8 or k == 2 and abs(x) < 9 and False))]
    b.dock(F[0][0], 'sq', .6, .7, board='#1F1A1A'); b.P += block((0, F[0][0].y[0]+1.85, 2.3), (1.0, .10, .5), '#1F1A1A', .05, .04)+rod((-.85, F[0][0].y[0], 2.65), (-.85, F[0][0].y[0]+1.8, 2.65), .05, '#DDA02B', 6)+rod((.85, F[0][0].y[0], 2.65), (.85, F[0][0].y[0]+1.8, 2.65), .05, '#DDA02B', 6); b.sign(F[1][0], 0, F[1][0].y[0]+.25, .85, False)
    M = b.loft([(-2.1, 1.9), (2.1, 1.9), (2.1, -1.9), (-2.1, -1.9)], y, [(-1.55, 1.35), (1.55, 1.35), (1.55, -1.35), (-1.55, -1.35)], y+1.8, b.pal[1], b.pal[2]); [b.pat(f, 'hs', [1, '#3A3333'], .16, .03) for f in M]; o = V(0, y+.85, 1.95); b.P += block((0, y+.75, 1.65), (.62, .72, .35), b.pal[3], .05, .04); f = Face(lambda v, zz: np.c_[v[:, 0], v[:, 1], np.full(len(v), 2.0+zz)], rect(-1, 0, 1, 99)); b.sign(f, 0, y-.9+.05, .8, True, y+.78) if 0 else None; b.win(f, 0, y+.78, .34, .34, 'round', frame='#1F1A1A')
    b.P += rail([(-1.5, y+1.8, 1.3), (1.5, y+1.8, 1.3), (1.5, y+1.8, -1.3), (-1.5, y+1.8, -1.3), (-1.5, y+1.8, 1.3)], .4, '#DDA02B', .5); [b.stack(x, -.8, y+1.8, y+3.0+.3*(x > 0), .16, b.pal[2]) for x in (-1., 1.)]
def b_centos(b):                               # the commons: four doors, four colours, one pinwheel roof
    b.stand('stone', 2.15, 2.0, '#9A9489', .6); y = b.y = .62; o8 = b.ngon(8, 2.15); F = b.loft(o8, y, o8, y+3.6, b.pal[0], None)
    for i, f in enumerate(F): c = 1+i//2 % 4; b.pat(f, 'tri', [c, c, 0], .32, .10, region=rect(-9, y+.05, 9, y+1.35)); b.fill(f, rect(-9, y+3.15, 9, y+3.45).intersection(f.poly.buffer(-.02)), b.pal[c], .01)
    fr = F[7]; b.dock(fr, 'arch', .5, .6); [b.win(f, 0, y+2.35, .46, .62, 'oct', frame=b.pal[1+i//2 % 4]) for i, f in enumerate(F) if i != 7]; b.sign(fr, 0, y+1.95, .72, True, y+2.72)
    A, B_ = b.ngon(8, 2.45), b.ngon(8, .75); G = b.loft(A, y+3.55, B_, y+5.6, b.pal[0], b.pal[0]); [b.pat(f, 'peaks', [1+i % 4, 1+i % 4, 0], .34, .03) for i, f in enumerate(G)]; L = b.loft(b.ngon(8, .7), y+5.6, b.ngon(8, .7), y+6.5, NIGHT, None); [b.win(f, 0, y+6.05, .17, .30, 'sq', rim=None, on=1, frame=b.pal[1+i % 4]) for i, f in enumerate(L)]
    T = b.loft(b.ngon(8, .95), y+6.5, [(0, 0)], y+7.8, b.pal[4]); [b.fill(f, f.poly.buffer(-.04), b.pal[1+i % 4], .01) for i, f in enumerate(T)]; b.P += rod((0, y+7.7, 0), (0, y+8.6, 0), .04, '#DDA02B', 5)
def b_rocky(b):                                # an alpine hut: all roof, green to the shoulders, snow on top
    b.stand('stone', 2.1, 1.95, '#8E8A84', .75); y = b.y = .78; W_, D_, H_ = 2.35, 1.9, 7.2; f0 = b.face([(-W_, y, D_-.25), (W_, y, D_-.25), (0, y+H_-.2, D_-.25)], '#B58B5E', (0, y, 0)); b.pat(f0, 'vs', ['#B58B5E', '#A57B50'], .24, .05); fb = b.face([(-W_, y, .1-D_), (W_, y, .1-D_), (0, y+H_-.2, .1-D_)], '#A57B50', (0, y, 0)); b.pat(fb, 'vs', ['#B58B5E', '#A57B50'], .24, .05)
    for s in (-1, 1):
        for a, e, kind, cs in ((0, .68, 'scale', [0, 0, 2]), (.68, 1., 'peaks', [1, 1])): p = lambda t, z: (s*(W_+.18)*(1-t), y-.1+(H_+.3)*t, z); f = b.face([p(a, D_+.15), p(e, D_+.15), p(e, -D_-.05), p(a, -D_-.05)], b.pal[0] if a == 0 else b.pal[1], (0, y, 0)); b.pat(f, kind, cs, .36 if a == 0 else .5, .03); 
        b.P += [(q[0], q[2], '#F4F8F5' if 0 else '#5B4636', False) for q in ink(np.linspace((s*(W_+.18), y-.1, D_+.17), (0, y+H_+.2, D_+.17), 6), .10)]
    [b.fill(f0, Polygon([(x-.18, y+4.95), (x+.18, y+4.95), (x, y+4.95-l)]), b.pal[1], .03) for x, l in ((-.5, .5), (-.15, .8), (.2, .45), (.5, .7))]
    b.dock(f0, 'sq', .5, .62); [b.win(f0, x, y+.95, .32, .42, 'sq', frame=b.pal[2]) for x in (-1.25, 1.25)]; [b.fill(f0, rect(x+s*.5-.13, y+.5, x+s*.5+.13, y+1.4), b.pal[0], .03) for x in (-1.25, 1.25) for s in (-1, 1) if abs(x+s*.5) < 1.7]; b.balcony(f0, 0, y+2.45, 1.15, .45, '#5B4636'); b.win(f0, 0, y+3.35, .55, .5, 'arch', frame=b.pal[2]); b.sign(f0, 0, y+2.15, .72, False); b.sign(f0, 0, y+3.7, .001, False) if 0 else None; b.win(f0, 0, y+4.6, .22, .22, 'round', frame=b.pal[2])
    b.P += block((1.15, y+4.3, -.7), (.24, 1.2, .24), '#8E8A84', .06, .04); steam((1.15, y+5.6, -.7), .45, 2, 2.6, 1.5); [b.P.extend(boxy((-1.75+.0*k, y+.12+.17*k, 2.05), (.55, .075, .16), '#A57B50', w=.02, edge=.01)) for k in range(4)]
def b_almalinux(b):                            # five houses in five colours holding hands round a court
    b.stand('stone', 2.2, 2.05, '#9A9489', .6); y = b.y = .62; b.drum([(1.35, y), (1.35, y+3.3)], b.pal[0], 24)
    for k in range(5):
        a = np.radians(36+72*k); x, z = 1.28*np.sin(a), 1.18*np.cos(a); h = (4.6, 3.6, 5.4, 4.2, 3.9)[k]; C_ = b.drum([(.88, y), (.92, y+h)], b.pal[1+k], 22, x, z); [b.pat(C_(c, .46, y+.2, y+h-.2), 'dot', ['#F7F4EC'], .30, 0) for c in range(0, 360, 60)]; [b.win(C_(np.degrees(a)+c, .7, y, y+h), 0, y+h-1.0, .20, .40, 'arch', frame='#33343D') for c in (-60, 0, 60)]; b.cone(1.08, y+h, y+h+1.55, [1+k, '#F7F4EC', 1+k, 1+k], x, z, fn=lambda i, j: i, m=9, n=22, bulge=.10, knob='#DDA02B')
    f = Face(lambda v, zz: np.c_[v[:, 0], v[:, 1], np.full(len(v), 2.10+zz)], rect(-.8, y, .8, y+3)); b.P += block((0, y+1.4, 1.62), (.78, 1.4, .46), b.pal[0], .06); b.dock(f, 'round', .4, .5); b.sign(f, 0, y+1.58, .56, True, y+2.18); b.cone(1.3, y+3.3, y+4.2, [0, 0], m=6, knob=None)
def b_debian(b):                               # a round tower with one ramp that winds from the door to the lantern
    b.stand('stone', 2.05, 2.05, '#8E8A84', .6); y = b.y = .62; H_ = 7.2; r = lambda t: 1.72-.50*t; C_ = b.drum([(r(t), y+H_*t) for t in np.linspace(0, 1, 12)], b.pal[0], 32); N = 120; T, S = [], []
    for k in range(N): t0, t1 = k/N*.94, (k+1)/N*.94; a0, a1 = (2*np.pi*3.25*q+.5 for q in (t0, t1)); P4 = lambda ex, dy: [np.array([(r(t)+ex)*np.sin(a), y+.15+H_*t+dy, (r(t)+ex)*np.cos(a)]) for t, a in ((t0, a0), (t1, a1))]; i0, i1 = P4(0, 0); o0, o1 = P4(.40, 0); u0, u1 = P4(.40, .52); T.append((o0, o1, i1, i0)); S.append((o0, o1, u1, u0)); 
    q = lambda L, c, both=False: b.P.append((np.array(L).reshape(-1, 3), np.vstack([np.array([(0, 1, 2), (0, 2, 3)]+([(0, 2, 1), (0, 3, 2)] if both else []))+4*k for k in range(len(L))]), c, False)); q(T, '#C9BEBE', True); q(S, b.pal[1], True); b.P += [(v, t, INK, False) for v, _, t, _, _ in ink(np.array([s[3] for s in S]), .035)]+[(v, t, INK, False) for v, _, t, _, _ in ink(np.array([s[0] for s in S]), .03)]
    f = C_(0, 1.3, y, y+3); b.dock(f, 'arch', .48, .56); [b.win(C_(a, .5, y, y+H_), 0, y+yy, .20, .34, 'arch', frame=b.pal[3]) for a, yy in ((70, 2.75), (130, 1.1), (190, 3.4), (250, 2.0), (300, 4.3), (30, 4.15), (100, 5.2), (170, 5.6), (240, 6.3), (330, 6.35))]; ff = Face(lambda v, zz: np.c_[v[:, 0], v[:, 1], np.full(len(v), 2.12+zz)], rect(-2, 0, 2, 9)); b.sign(ff, 0, y+2.05, .74, True, y+2.95)
    yt = y+H_; b.P += lathe([(1.2, yt), (1.62, yt+.12), (1.62, yt+.26), (1.1, yt+.28)], b.pal[1], .04, 28)+rail([(1.52*np.sin(e), yt+.26, 1.52*np.cos(e)) for e in np.linspace(0, 2*np.pi, 15)], .45, b.pal[3]); G = b.drum([(.85, yt+.2), (.85, yt+1.5)], NIGHT, 20); [b.win(G(c, .4, yt, yt+1.5), 0, yt+.85, .25, .48, 'arch', rim=None, on=1, frame=b.pal[1]) for c in range(0, 360, 45)]; b.cone(1.15, yt+1.45, yt+3.6, [1, 1, 2], fn=lambda i, j: (i+j)//2, bulge=-.12)
def b_ubuntu(b):                               # a round common house; three smaller rounds lean in so that nobody sits alone
    b.stand('columns', 1.7, 1.7, y=.75); y = b.y; C_ = b.drum([(1.62, y), (1.70, y+4.4)], b.pal[0], 32); f = C_(0, 1.4, y, y+4.4); b.dock(f, 'round', .55, .60); [b.pat(C_(a, .66, y+.15, y+4.3), 'arcs', [0, 3, 1], .27, 0, region=rect(-9, y, 9, y+1.75)) for a in (60, 120, 180, 240, 300)]
    for k, a in enumerate((60, 180, 300)): x, z = 1.75*np.sin(np.radians(a)), 1.55*np.cos(np.radians(a)); yy = y+(2.35, 3.0, 2.0)[k]; G = b.drum([(.05, yy-1.0), (.55, yy-.5), (.80, yy), (.80, yy+1.5)], b.pal[2 if k == 1 else 1], 22, x, z); [b.win(G(a+c, .6, yy, yy+1.5), 0, yy+.75, .30, .40, 'round', frame=b.pal[0]) for c in (-55, 0, 55)]; b.cone(.98, yy+1.5, yy+2.5, [2, 2, 0], x, z, fn=lambda i, j: i, m=7, n=20, bulge=.12)
    [b.win(C_(a, .5, y, y+4.4), 0, y+3.55, .26, .36, 'round', frame=b.pal[2]) for a in (-28, 28, 120, 240)]; b.sign(f, 0, y+1.95, .72, True, y+2.9); b.cone(2.0, y+4.35, y+6.6, [0, 0, 2, 1], fn=lambda i, j: i, bulge=.30, m=12); 
def b_arch(b):                                 # simply an arch: two piers, one span, and people living in the curve
    b.stand('plinth', 2.25, 1.35, '#4C4C4C', .55); b.y = y = .60; n = 26; out, inn = [], []
    for k in range(n+1): t = np.pi*k/n; out.append((-2.35*np.cos(t), y+3.4+4.3*abs(np.sin(t))**.92)); inn.append((-1.02*np.cos(t), y+2.55+2.3*np.sin(t)))
    pl = Polygon([(-2.35, y)]+out+[(2.35, y), (1.02, y)]+inn[::-1]+[(-1.02, y)]).buffer(0); D_ = 1.25
    for sg in (1, -1): R = eu(y=0 if sg > 0 else 180); f = Face(lambda v, zz, R=R: R.apply(np.c_[v, np.full(len(v), D_+zz)]), pl); v, t = grid_tri(pl, .8); b.P.append((f.put(v, 0), t, b.pal[0], False)); b.pat(f, 'rays', [0, 0, 3], .16, .16); [b.win(f, -1.68*np.cos(np.pi*k/8), y+3.25+3.35*np.sin(np.pi*k/8), .24, .32, 'sq', frame=b.pal[2]) for k in range(9)]; [b.win(f, s*1.68, y+yy, .28, .42, 'sq', frame=b.pal[2]) for s in (-1, 1) for yy in ((1.9,) if sg > 0 and s < 0 else (.9, 1.95))]; fr = f if sg > 0 else fr
    ring = lambda P, col, flip: [b.P.append((np.array([(P[k][0], P[k][1], D_), (P[k+1][0], P[k+1][1], D_), (P[k+1][0], P[k+1][1], -D_), (P[k][0], P[k][1], -D_)]), np.array([(0, 1, 2), (0, 2, 3)]) if flip else np.array([(0, 2, 1), (0, 3, 2)]), col[k % len(col)], False)) for k in range(len(P)-1)]
    ring([(-2.35, y)]+out+[(2.35, y)], [b.pal[1], b.pal[0]], True); ring([(-1.02, y)]+inn+[(1.02, y)], [b.pal[3]], False); [b.P.extend([(v, t, INK, False) for v, _, t, _, _ in ink([(x, yy, z) for x, yy in P], .045)]) for P in ([(-2.35, y)]+out+[(2.35, y)], [(-1.02, y)]+inn+[(1.02, y)]) for z in (D_, -D_)]
    b.dock(fr, 'sq', .36, .52, -1.68, bw=.55); b.sign(Face(lambda v, zz: np.c_[v[:, 0], v[:, 1], np.full(len(v), .6+zz)], rect(-1, 0, 1, 9)), 0, y+3.05, .72); b.P += rod((-1.0, y+2.95, .55), (1.0, y+2.95, .55), .05, STEEL2, 5)+rod((-1, y+2.95, -.5), (1, y+2.95, -.5), .05, STEEL2, 5)+boxy((0, y+2.84, 0), (.98, .05, .62), '#8A6A4E', w=.03, edge=.015); b.P += rod((0, y+7.7, 0), (0, y+9.2, 0), .04, INK, 4)+rail([(-.7, y+7.6, .8), (.7, y+7.6, .8)], .4)
def b_archarm(b):                              # a small black cube on metal feet, cooled by fins, with two jib arms
    b.stand('legs', 1.55, 1.55, '#C9CDD2', 1.15); y = b.y; [b.P.extend(rod((sx*(1.1 if k else 1.72), y+.25, t if k else t), (sx*2.35, y+.25, t), .055, '#C9CDD2', 4)+rod((sx*2.35, y+.25, t), (sx*2.35, -.4, t), .055, '#C9CDD2', 4)) for sx in (-1, 1) for t in np.linspace(-1.2, 1.2, 6) for k in (0,)]
    F = b.box(0, y, 0, 1.72, 3.2, 1.72, b.pal[0], .07); [b.pat(f, 'targets', [1, 2, 0], .52, .16) for f in F[1:]]; b.pat(F[0], 'targets', [1, 2, 0], .52, .16, region=rect(-9, y+2.35, 9, 99)); b.dock(F[0], 'sq', .5, .56); [b.win(F[q], x, y+1.55, .30, .42, 'sq', frame=b.pal[1]) for q in range(4) for x in (-1.12, 1.12)]; b.sign(F[0], 0, y+1.72, .70, False); yt = y+3.2
    for k in range(8): x = -1.4+k*.4; b.P += block((x, yt+.65, 0), (.07, .65, 1.5), b.pal[1] if k % 2 else b.pal[2], .04, .03)
    b.sign(Face(lambda v, zz: np.c_[v[:, 0], v[:, 1], np.full(len(v), 1.75+zz)], rect(-2, 0, 2, 99)), 0, y+1.72-0, .001, True, y+2.72) if 0 else None
    for sx in (-1, 1): b.P += lathe([(.28, yt), (.28, yt+1.75), (.2, yt+1.8)], b.pal[2], .04, 12, (sx*1.35, 0, -1.1) if 0 else (sx*1.45, 0, 1.2))+rod((sx*1.45, yt+1.65, 1.2), (sx*.85, yt+3.1, 1.5), .13, b.pal[1], 6)+rod((sx*.85, yt+3.1, 1.5), (sx*.55, yt+2.0, 2.4), .10, b.pal[1], 6)+rod((sx*.55, yt+2.0, 2.4), (sx*.55, yt+1.1, 2.4), .02, INK, 3); [b.P.extend(lathe([(0, q[1]-.17), (.17, q[1]), (0, q[1]+.17)], b.pal[2], .03, 10, (q[0], 0, q[2]))) for q in ((sx*1.45, yt+1.65, 1.2), (sx*.85, yt+3.1, 1.5), (sx*.55, yt+2.0, 2.4))]
    b.P += boxy((0, yt+.85, 2.4), (.62, .24, .26), '#8A6A4E', w=.03, edge=.015)
def b_manjaro(b):                              # the green mountain: a flat-topped cone, farmed in rings, white at the rim
    b.stand('stone', 2.2, 2.05, '#6E6A62', .55); y = b.y = .58; pr = [(2.18, y), (1.98, y+1.5), (1.62, y+3.2), (1.22, y+4.9), (.98, y+6.0)]; C_ = b.drum(pr, b.pal[0], 36)
    for k, (yy, r) in enumerate(((y+1.55, 2.02), (y+3.2, 1.68), (y+4.75, 1.30))): b.P += lathe([(r-.1, yy-.1), (r+.30, yy-.02), (r+.30, yy+.10), (r-.12, yy+.10)], b.pal[1], .04, 36); [b.P.extend(place(grass_on(lambda a, c: 0, 3, .12, .34), ((r+.14)*np.sin(e), yy+.12, (r+.14)*np.cos(e)))) for e in np.linspace(0, 2*np.pi, 26)[:-1]]
    [b.pat(C_(a, .72-.0*k, yy+.15, yy+1.2), 'zz', [0, 1, 3], .24, 0) for k, yy in enumerate((y+3.3,)) for a in range(0, 360, 50)]; b.P += lathe([(1.22, y+5.0), (1.02, y+5.95), (1.12, y+6.1), (.75, y+6.12), (.62, y+5.7), (.02, y+5.65)], b.pal[2], .05, 36); [b.fill(C_(a, .3, y+4.2, y+5.1), Polygon([(-.24, y+5.06), (.24, y+5.06), (0, y+5.06-l)]), b.pal[2], .02) for a, l in zip(range(0, 360, 24), (.5, .8, .4, .7, .55)*3)]
    f = C_(0, 1.6, y, y+1.5); b.dock(f, 'arch', .55, .55); [b.win(C_(a, .5, y, y+6), 0, yy, .28, .34, 'arch', frame=b.pal[1]) for a, yy in [(e, y+.85) for e in (45, 90, 135, 180, 225, 270, 315)]+[(e, y+2.4) for e in (60, 100, 140, 180, 220, 260, 300)]+[(e, y+4.05) for e in (0, 72, 144, 216, 288)]]; b.sign(Face(lambda v, zz: np.c_[v[:, 0], v[:, 1], np.full(len(v), 2.05+zz)], rect(-2, 0, 2, 99)), 0, y+2.05, .72, True, y+2.85); steam((0, y+5.9, 0), .55, 3, 3, 1.6)
def b_endeavouros(b):                          # a house under sail: three sheets, three colours, a mast, a crow's nest
    b.stand('stilts', 2.1, 1.6, '#5B4636', .95); y = b.y; hull = [(-1.75, y), (1.75, y)]; K_ = lambda z, t: [(-2.3+.2*abs(z)*t, 0), (2.3-.2*abs(z)*t, 0)]
    A = [(-1.75, 1.2), (1.75, 1.2), (1.75, -1.2), (-1.75, -1.2)]; Bq = [(-2.35, 1.55), (2.35, 1.55), (2.35, -1.55), (-2.35, -1.55)]; F = b.loft(A, y, Bq, y+1.7, '#7A5A44', '#B08A5C'); [b.pat(f, 'hs', ['#7A5A44', '#8A6A4E'], .22, .03) for f in F]; 
    f = F[0]; b.dock(f, 'arch', .48, .5, 0, f.y[0]); [b.win(f, x, sum(f.y)/2+.05, .26, .26, 'round', frame='#DDA02B') for x in (-1.5, -.95, .95, 1.5)]; [b.wins(F[q], 2, sum(F[q].y)/2, .26, .26, 'round', .45, frame='#DDA02B') for q in (1, 2, 3)]; yd = y+1.75
    G = b.box(-.2, yd, -.35, 1.25, 1.5, .95, b.pal[2], .07); [b.wins(G[q], 3 if q % 2 == 0 else 2, yd+.8, .22, .4, 'arch', frame=b.pal[1]) for q in range(4)]; b.P += rail([(-2.2, yd, 1.4), (2.2, yd, 1.4), (2.2, yd, -1.4), (-2.2, yd, -1.4), (-2.2, yd, 1.4)], .42, '#7A5A44', .7)+rod((0, yd, .15), (0, y+9.4, .15), .10, '#5B4636', 8)+rod((-2.2, yd+1.75, .15), (2.2, yd+1.75, .15), .06, '#5B4636', 6)
    for col, k, P3 in ((0, .10, [(-2.1, yd+1.85), (-.12, yd+1.85), (-.12, y+8.7)]), (1, .20, [(.12, yd+1.85), (2.1, yd+1.85), (.12, y+7.8)]), (3, .42, [(.35, yd+1.55), (2.35, yd+.6), (.10, y+5.9)])):       # the sheets belly in the wind
        p = Polygon(P3).buffer(-.02); v, t = grid_tri(p, .3); cx, cy = p.centroid.coords[0]; bz = lambda v, off: np.c_[v, .15+k*.6+.55*np.exp(-(((v[:, 0]-cx)/1.0)**2+((v[:, 1]-cy)/1.9)**2))+off]; b.P += [(bz(v, .012), t, b.pal[col], False), (bz(v, -.012), t[:, ::-1], shade(b.pal[col]), False)]; fs = Face(lambda q, zz, bz=bz: bz(q, .015+np.asarray(zz)), p, True); b.pat(fs, 'dg', [col, 2], .42, .10); e = np.array(p.exterior.segmentize(.3).coords); b.P += [(w, t_, INK, False) for w, _, t_, _, _ in ink(bz(e[:-1], .0), .035, True)]
    b.P += lathe([(.12, y+8.3), (.42, y+8.45), (.46, y+8.85), (.36, y+8.85), (.34, y+8.5)], '#7A5A44', .03, 14, (0, 0, .15))+[(np.array([(0, y+9.4, .15), (0, y+9.0, .15), (1.0, y+9.3, .15)]), np.array([(0, 1, 2), (0, 2, 1)]), b.pal[3], False)]; b.sign(Face(lambda v, zz: np.c_[v[:, 0], v[:, 1], np.full(len(v), 1.62+zz)], rect(-2, 0, 2, 99)), 0, yd+.24, .66, False)
def b_cachyos(b):                              # built for speed: a teal streamliner stood by the kerb, fins, long glass, no corners to the wind
    b.stand('plinth', 2.15, 1.6, b.pal[3], .55); y = b.y = .62; pl = unary_union([Point(-.85, 0).buffer(1.45, quad_segs=10), Point(.95, 0).buffer(1.45, quad_segs=10), rect(-.85, -1.45, .95, 1.45)]); R_ = np.array(pl.exterior.segmentize(.45).coords)[:-1]; 
    for k, (h, sc, col) in enumerate(((1.9, 1., 0), (1.6, .93, 0), (1.4, .84, 1))):
        q = R_*sc; n = len(q); v = np.vstack([np.c_[q[:, 0], np.full(n, y), q[:, 1]], np.c_[q[:, 0], np.full(n, y+h), q[:, 1]]]); i = np.arange(n); j = (i+1) % n; t = np.vstack([np.c_[i, j, j+n], np.c_[i, j+n, i+n]]); fnn = np.cross(v[t[0][1]]-v[t[0][0]], v[t[0][2]]-v[t[0][0]]); t = t if fnn@V(q[0][0], 0, q[0][1]) > 0 else t[:, ::-1]; b.P += [(v, t, b.pal[col], False)]+[(w, t_, INK, False) for yy in (y, y+h) for w, _, t_, _, _ in ink(np.c_[q[:, 0], np.full(n, yy), q[:, 1]], .045, True)]
        L_r = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([q, q[:1]]), axis=0), axis=1))]; qq = np.vstack([q, q[:1]]); s0 = L_r[np.argmax(q[:, 1]-abs(q[:, 0]-.05)*.2)]; sg = 1 if np.cross([*(qq[1]-qq[0]), 0], [*(qq[2]-qq[1]), 0])[2] < 0 else -1
        def put(v_, zz, L_r=L_r, qq=qq, s0=s0, sg=sg): s = (s0+sg*v_[:, 0]) % L_r[-1]; p = np.c_[np.interp(s, L_r, qq[:, 0]), np.interp(s, L_r, qq[:, 1])]; nn = np.c_[p[:, 0]-np.clip(p[:, 0], -.85*sc, .95*sc), p[:, 1]]; nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9); p = p+nn*np.asarray(zz); return np.c_[p[:, 0], v_[:, 1], p[:, 1]]
        hw = L_r[-1]/2-.02; f = Face(put, rect(-hw, y, hw, y+h), True); b.pat(f, 'hs', [1, 0, 2] if k == 0 else [0, 3, 0, 2], .11, 0, .008, rect(-hw, y+h*.02, hw, y+h*.30)); [b.fill(f, rect(-hw, y+h*.46, hw, y+h*.92).intersection(rect(-hw, y+h*.46, hw, y+h*.92)), INK, .02)]
        for e in np.arange(-hw+.3, hw-.2, .62):
            if not (k == 0 and abs(e) < .85): g_ = rect(e-.26, y+h*.50, e+.26, y+h*.88, .06); GLOW.append([(*tri2(f.put, g_, .035, True), '#F2A33A', False), (*tri2(f.put, rect(e-.26, y+h*.50, e+.26, y+h*.70, .04), .045, True), '#FFC861', False)])
        if k == 0: b.dock(f, 'round', .5, .62); b.fill(f, rect(-.85, y+1.3, .85, y+1.86), b.pal[0], .03); fr = f
        if k == 1: b.sign(Face(lambda v_, zz: np.c_[v_[:, 0], v_[:, 1], np.full(len(v_), 1.42+zz)], rect(-2, 0, 2, 99)), 0, y+.27, .72, False)
        b.P.append((np.c_[q[:, 0], np.full(n, y+h), q[:, 1]], np.array([(0, a_+1, a_) if sg < 0 else (0, a_, a_+1) for a_ in range(1, n-1)]), b.pal[3], False)); y += h
    for x in (-.9, 0, .9): Q = [(x-.55, y), (x+.75, y), (x+.75, y+1.9-.25*abs(x)), (x+.35, y+1.95-.25*abs(x))]; [b.face([(a, c, s*.06) for a, c in Q], b.pal[2 if x == 0 else 0], (x, y+.5, -s*9)) for s in (-1, 1)]
def b_omarchy(b):                              # a dark tea house: low eaves in two tiers, sliding screens, green lanterns
    b.stand('columns', 2.15, 1.8, y=.8); y = b.y; F = b.box(0, y, 0, 2.05, 1.9, 1.7, b.pal[0], .05)
    for q, f in enumerate(F):
        n = 5 if q % 2 == 0 else 4; w = 2*f.w/n
        for k in range(n):
            x = -f.w+w*(k+.5)
            if q == 0 and k == 2: continue
            b.win(f, x, y+1.0, w/2-.10, .70, 'sq', frame=b.pal[0], rim=None, nx=3, ny=4, on=.9)
    b.dock(F[0], 'sq', .36, .68, board='#6E757C', bw=.8); f = F[0]; [b.fill(f, rect(-.40+k*.27, y+.95, -.17+k*.27, y+1.48), b.pal[1], .09) for k in range(3)]
    sq = lambda a, c: [(-a, c), (a, c), (a, -c), (-a, -c)]; E = b.loft(sq(2.5, 2.15), y+1.85, sq(1.5, 1.2), y+2.75, b.pal[2]); [b.pat(q, 'dia', [0, 2, 0], .22, .04) for q in E]; G = b.box(0, y+2.7, 0, 1.42, 1.5, 1.12, b.pal[3], .05); [b.pat(q, 'plaid', [0, 1], .52, .05) for q in G]; b.wins(G[1], 1, y+3.5, .42, .42, 'round', frame=b.pal[0]); b.wins(G[3], 1, y+3.5, .42, .42, 'round', frame=b.pal[0]); b.sign(G[0], 0, y+3.0, .74, True, y+3.75) 
    E = b.loft(sq(2.05, 1.75), y+4.15, sq(.9, .28), y+5.25, b.pal[2]); [b.pat(q, 'dia', [0, 2, 0], .22, .04) for q in E]; b.gable(.9, .3, y+5.2, .55, [0], kind='hs', c=.2, wall=b.pal[1]) if 0 else None; b.P += block((0, y+5.32, 0), (1.05, .13, .20), b.pal[0], .05, .04)+[q for s in (-1, 1) for q in rod((s*.9, y+5.4, 0), (s*1.3, y+5.95, 0), .07, b.pal[1], 5)]
    for x in (-1.95, 1.95): b.P += rod((x, y+1.8, 1.95), (x, y+1.55, 1.95), .02, INK, 3); GLOW.append(lathe([(.10, y+1.02), (.24, y+1.15), (.26, y+1.3), (.22, y+1.46), (.10, y+1.55)], '#9ECE6A', 0, 10, (x, 0, 1.95))); EMIT.add('#9ECE6A') if 0 else None; b.P += [q for q in lathe([(.10, y+1.02), (.26, y+1.15), (.28, y+1.3), (.24, y+1.46), (.10, y+1.55)], INK, .03, 10, (x, 0, 1.95)) if q[3]]
# -- the harbour side: backends --
def b_podman(b):                               # a pod of round huts on the slipway, sleek as seals, nose to the water
    b.stand('stone', 2.25, 2.0, '#60605B', .5); y = b.y = .55
    for k, (x, z, r, h, c) in enumerate(((-.95, .25, 1.35, 3.1, 0), (1.05, -.25, 1.25, 4.4, 2), (.15, -1.05, 1.05, 5.8, 0))):
        pr = [(r, y), (r*1.06, y+h*.35), (r*.95, y+h*.70), (r*.62, y+h*.92), (r*.2, y+h), (.03, y+h*1.01)]; C_ = b.drum(pr, b.pal[c], 28, x, z); [b.pat(C_(a, r*.5, y+.15, y+h*.62), 'wave', [c, 1 if k != 1 else 0, c], .30, 0) for a in range(0, 360, 60)]
        [b.win(C_(a, .5, y, y+h), 0, y+h*q, .24, .24, 'round', frame='#60605B') for a, q in ((-50, .5), (35, .62), (110, .45), (-110, .6), (180, .5))]; b.P += rod((x, y+h, z), (x, y+h+.8, z), .03, INK, 4)
        if k == 0: b.dock(C_(0, .9, y, y+h), 'round', .48, .54); b.sign(Face(lambda v, zz: np.c_[v[:, 0]-.95, v[:, 1], np.full(len(v), 1.68+zz)], rect(-1, 0, 1, 9)), 0, y+1.55, .66, False)
        if k == 1: f = C_(0, .8, y, y+h); b.sign(f, 0, y+1.4, .001, False) if 0 else None; H_ = Face(lambda v, zz: np.c_[v[:, 0]+1.05, v[:, 1], np.full(len(v), 1.08+zz)], rect(-1, 0, 1, 9)); [b.fill(H_, hexagon(hx, y+1.7+hy, .19), b.pal[(j*3+1) % 4], .06) for j, (hx, hy) in enumerate([(0, 0)]+[(np.cos(np.radians(30+60*a))*.36, np.sin(np.radians(30+60*a))*.36) for a in range(6)])]; b.fill(H_, hexagon(0, y+1.7, .66), '#F4EEDF', .045); b.fill(H_, hexagon(0, y+1.7, .71), INK, .035)
    b.P += [q for a in range(4) for q in boxy((-1.6+a*.5, y-.22-.02*a, 2.35), (.22, .05, .55), '#8A6A4E', w=.025, edge=.012)]
def b_docker(b):                               # the quay store: boxes of every blue, stacked by the crane above
    b.stand('plinth', 2.35, 1.85, '#3A4D54', .8); y = b.y; L = [(-1.18, 0, 0), (1.18, 0, 3), (-1.18, 1, 1), (1.18, 1, 0), (-1.0, 2, 3), (1.15, 2, 2), (-.2, 3, 0)]; h = 1.42
    for k, (x, j, c) in enumerate(L):
        F = b.box(x+(.12*((k*5) % 3-1) if j else 0), y+j*(h+.05), .08*((k*7) % 3-1), 1.13, h, 1.75, b.pal[c], .03); [b.pat(f, 'vs', [c, mixc(b.pal[c], '#1D2A30', .16)], .13, .10) for f in F]; [b.fill(f, f.poly.difference(f.poly.buffer(-.07)), mixc(b.pal[c], '#1D2A30', .35), .012) for f in F]; yy = y+j*(h+.05)
        if k == 0: b.win(F[0], 0, yy+.8, .55, .34, 'sq', frame='#3A4D54')
        elif k == 1: b.dock(F[0], 'roller', .62, .56, stripe=True, bw=1.05)
        elif k == 3: b.win(F[0], 0, yy+.78, .72, .24, 'sq', frame='#3A4D54', nx=6)
        elif k == 6: b.sign(F[0], 0, yy+.28, .60, True, yy+.88)
        else: b.wins(F[0], 2, yy+.75, .30, .32, 'sq', .48, frame='#3A4D54')
        [b.wins(F[q], 2, yy+.75, .32, .32, 'sq', .5, frame='#3A4D54') for q in ((3,) if x < 0 else (1,))+((1, 3) if j == 3 else ())]
    yt = y+3*(h+.05)+h; g_ = '#F2A33A'; g_ = '#C98A2B'; [b.P.extend(rod((sx*2.25, y-.1, sz*1.6) if 0 else (sx*2.38, -.5, sz*1.5), (sx*2.38, yt+1.6, sz*1.5), .10, g_, 5)) for sx in (-1, 1) for sz in (-1, 1)]; b.P += [q for sz in (-1, 1) for q in rod((-2.38, yt+1.6, sz*1.5), (2.38, yt+1.6, sz*1.5), .11, g_, 5)]+[q for sx in (-1, 1) for q in rod((sx*2.38, yt+1.6, -1.5), (sx*2.38, yt+1.6, 1.5), .09, g_, 5)]+boxy((.9, yt+1.62, 0), (.45, .16, 1.55), '#3A4D54', w=.03, edge=.015)+rod((.9, yt+1.4, 0), (.9, yt+.55, 0), .025, INK, 3)+boxy((.9, yt+.35, 0) if 0 else (1.35, yt+.38, 0), (.5, .22, .45), '#8A6A4E', w=.03, edge=.015); b.P += rod((1.35, yt+1.4, 0), (1.35, yt+.6, 0), .025, INK, 3)
def b_containerd(b):                           # raw concrete, no ornament, one cut of light: it holds, and that is all it says
    b.stand('plinth', 1.6, 1.4, '#2B2B2B', .5); y = b.y = .55; F = b.box(0, y, 0, 1.55, 2.2, 1.45, b.pal[0], .03); G = b.box(.25, y+2.2, .1, 2.1, 2.7, 1.75, b.pal[2], .03); H_ = b.box(-.45, y+4.9, -.25, 1.25, 2.6, 1.15, b.pal[0], .03)
    for g_ in (F, G, H_):
        for f in g_: y0, y1 = f.y; [b.fill(f, rect(-f.w, yy, f.w, yy+.018), b.pal[1], .008) for yy in np.arange(y0+.55, y1, .55)]; [b.fill(f, rect(x-.009, y0, x+.009, y1), b.pal[1], .008) for x in np.arange(-f.w+.9, f.w, .9)]; [b.fill(f, Point(x, yy).buffer(.035, quad_segs=2), b.pal[1], .01) for x in np.arange(-f.w+.45, f.w, .9) for yy in np.arange(y0+.27, y1, .55)]
    b.dock(F[0], 'sq', .5, .7, board='#8F8F8F'); b.win(G[0], .55, y+3.95, 1.25, .13, 'sq', frame='#2B2B2B', rim=None, nx=9, ny=1, on=1); b.sign(G[0], -.75, y+2.75, .72, True, y+3.4) if 0 else b.sign(G[0], -1.05, y+2.62, .62, False); [b.win(G[q], 0, y+3.6, .12, .95, 'sq', frame='#2B2B2B', rim=None, nx=1, ny=5, on=1) for q in (1, 3)]; b.win(H_[0], .45, y+6.2, .12, .95, 'sq', frame='#2B2B2B', rim=None, nx=1, ny=5, on=1); b.win(H_[3], 0, y+6.2, .12, .95, 'sq', frame='#2B2B2B', rim=None, nx=1, ny=5, on=1)
    f = G[0]; [b.fill(f, hexagon(1.35+hx, y+3.05+hy, .16), (b.pal*2)[j], .02) for j, (hx, hy) in enumerate([(0, 0)]+[(np.cos(np.radians(30+60*a))*.30, np.sin(np.radians(30+60*a))*.30) for a in range(6)])]; b.P += sapling(1.3, y+4.9, .5, .95)+rail([(.95, y+4.9, 1.7), (2.2, y+4.9, 1.7), (2.2, y+4.9, -1.5)], .4)
def b_libvirt(b):                              # the signal box: levers inside, glass all round, it sets the points for everyone
    b.stand('plinth', 1.35, 1.2, '#7C858C', .7); y = b.y; F = b.box(0, y, 0, 1.3, 3.0, 1.15, b.pal[0], .05); [b.pat(f, 'dg', [0, 1], .34, .10, region=rect(-9, y+.05, 9, y+.75)) for f in F[1:]]; [b.pat(f, 'dg', [0, 1], .34, .10, region=rect(-9, y+2.35, 9, y+2.95)) for f in F]; b.dock(F[0], 'sq', .42, .58, bw=.9); [b.win(F[q], 0, y+1.55, .30, .42, 'sq', frame='#1C1C1C') for q in (1, 2, 3)]; b.sign(F[0], 0, y+1.95, .62, False)
    sq = lambda a, c: [(-a, c), (a, c), (a, -c), (-a, -c)]; b.loft(sq(1.3, 1.15), y+2.95, sq(2.2, 1.75), y+3.6, b.pal[2]); G = b.box(0, y+3.6, 0, 2.2, 2.2, 1.75, b.pal[0], .05); [b.win(f, 0, y+4.95, f.w-.22, .60, 'sq', frame='#1C1C1C', rim=None, nx=6 if q % 2 == 0 else 5, ny=2, on=1, blink=False) for q, f in enumerate(G)]; [b.fill(f, rect(-f.w, y+3.65, f.w, y+4.1), b.pal[1], .01) for f in G]; [b.fill(G[0], rect(x, y+3.78, x+.18, y+3.96), b.pal[0], .02) for x in np.arange(-2.0, 2.0, .37)]
    E = b.loft(sq(2.5, 2.05), y+5.78, sq(1.6, .1), y+6.75, b.pal[1]); [b.pat(f, 'hs', [1, 2], .20, .03) for f in E]; b.P += [q for k in range(9) for q in rod((-1.6+k*.4, y+4.2, 1.2), (-1.6+k*.4+(.12 if k % 3 else -.12), y+4.85, 1.3), .025, ('#E4553B', '#F6F4EA', '#7C858C')[k % 3], 4)]
    for x, u in ((-2.35, 1), (2.35, 0)): b.P += rod((x, -.5, 1.0), (x, y+2.6, 1.0), .06, '#F6F4EA', 6); A = eu(z=35*u) if x < 0 else eu(z=0); d = A.apply([1 if x < 0 else -1, 0, 0])*.0; e = V(x, y+2.45, 1.05); t = V(-.75 if x > 0 else .75, .40 if u else 0, 0); b.P += rod(e, e+t, .09, '#E4553B', 4)
    b.P += rod((0, y+6.7, 0), (0, y+8.2, 0), .035, INK, 4)+[q for k in range(3) for q in rod((-.5+.12*k, y+7.2+.35*k, 0), (.5-.12*k, y+7.2+.35*k, 0), .025, INK, 3)]; steam((1.2, y+6.6, -.6), .35, 2, 2.4, 1.4)
def b_qemu(b):                                 # a tall, watchful house: two long legs, an egg of a hall, a stair tower for a neck, and a lookout with an orange oriel
    y = b.y = 2.9; Lz = [(-.75, .75), (.75, .75), (.75, -.75), (-.75, -.75)]
    for sx in (-1, 1): b.P += block((sx*.95, -.1, .1), (.62, .28, .95), CONC, .06)+[q for dz in (-.45, .45) for q in rod((sx*1.05, .1, .1+dz), (sx*.8, y+.3, dz*.7), .11, b.pal[2], 6)]+[q for k in range(5) for q in rod((sx*(1.05-.05*k), .15+.62*k, .1-.45*(-1)**k*(1-.06*k)), (sx*(1.0-.05*k), .77+.62*k, .1+.45*(-1)**k*(1-.06*k)), .05, b.pal[2], 4)]
    b.P += shape(lambda p: ell(p, V(0, y+1.5, -.25), V(2.1, 1.65, 1.85)), (-2.3, y-.4, -2.3), (2.3, y+3.3, 1.8), .24, b.pal[0], INK, .05, 0)
    def onb(a, hw, h0, h1):
        def put(v, zz): th = np.radians(a)+v[:, 0]/1.95; d = np.c_[np.sin(th), 0*th, np.cos(th)]; yv = np.clip((v[:, 1]-y-1.5)/1.65, -.98, .98); k = np.sqrt(1-yv**2); return np.c_[d[:, 0]*(2.1*k+zz), v[:, 1], -.25+d[:, 2]*(1.85*k+zz)]
        return Face(put, rect(-hw, h0, hw, h1), True)
    for a in range(0, 360, 45): f = onb(a, .78, y+.35, y+2.65); b.pat(f, 'scale', [0, 0, 1] if a % 90 else [0, 1, 0], .42, 0, .012); b.win(f, 0, y+1.55, .26, .42, 'arch', frame=b.pal[2]) if a else None
    b.P += block((0, y+1.5, 1.45), (.95, .85, .28), b.pal[1], .06, .045); f = Face(lambda v, zz: np.c_[v[:, 0], v[:, 1], np.full(len(v), 1.73+zz)], rect(-1, y, 1, y+3)); b.dock(f, 'arch', .42, .5, 0, y+.72, b.pal[2], bw=.8); b.sign(f, 0, y+2.12, .62, False); b.P += ladder((.62, .1, 2.3), y+.6, eu(y=0))
    N_ = b.drum([(.62, y+2.75), (.56, y+4.4), (.56, y+6.4)], b.pal[1], 18, 0, -.1); [b.P.extend(lathe([(.60, yy), (.60, yy+.26)], b.pal[0], 0, 18, (0, 0, -.1))) for yy in (y+3.7, y+4.7, y+5.7)]; [b.win(N_(a, .4, y+3, y+6.4), 0, yy, .15, .26, 'slit', frame=b.pal[2]) for a, yy in ((0, y+4.32), (90, y+3.35), (180, y+5.3), (270, y+4.35), (20, y+5.35))]
    yh = y+6.4; H_ = b.drum([(.60, yh), (1.15, yh+.45), (1.15, yh+1.5)], b.pal[0], 24, 0, -.1); [b.win(H_(a, .42, yh+.4, yh+1.5), 0, yh+.98, .34, .30, 'sq', frame=b.pal[2], rim=b.pal[1], on=1) for a in range(45, 340, 45)]; b.cone(1.38, yh+1.48, yh+2.2, [0, 0, 1], 0, -.1, fn=lambda i, j: i, m=6, n=24, knob=None); b.P += rod((0, yh+2.1, -.1), (0, yh+3.1, -.1), .035, INK, 4)
    O_ = b.loft([(-.55, .85), (.55, .85), (.55, .60), (-.55, .60)][::1], yh+.42, [(-.62, .95), (.62, .95), (.62, .6), (-.62, .6)], yh+.62, b.pal[3]); T_ = [(-.60, yh+.62, .8), (.60, yh+.62, .8), (.34, yh+.86, 2.05), (-.34, yh+.86, 2.05)]; U_ = [(-.60, yh+1.36, .8), (.60, yh+1.36, .8), (.34, yh+1.16, 2.05), (-.34, yh+1.16, 2.05)]; m_ = V(0, yh+1.0, 1.3); b.face(T_, b.pal[3], m_); b.face(U_, b.pal[2], m_)
    for i, j in ((1, 2), (2, 3), (3, 0)): f = b.face([T_[i], T_[j], U_[j], U_[i]], b.pal[2], m_); b.win(f, 0, sum(f.y)/2, f.w*.55, .13, 'slit', frame=b.pal[0], rim=None, on=1, ny=1)
def b_krun(b):                                 # the smallest, thinnest house in town, and the first one up in the morning
    b.stand('legs', 1.05, 1.5, b.pal[2], .7); y = b.y; F = []
    for k in range(4): F.append(b.box(.10*(-1)**k, y, 0, 1.02, 1.55, 1.5, b.pal[0], .05)); y += 1.55
    for k, G in enumerate(F):
        y0 = G[0].y[0]
        for q, f in enumerate(G): s = 1 if (k+q) % 2 else -1; p = Polygon([(s*-f.w, y0), (s*(-f.w+.55), y0), (s*f.w, y0+1.55), (s*(f.w-.55), y0+1.55)]).buffer(0).intersection(f.poly.buffer(-.02)); b.fill(f, p, b.pal[1], .012); b.fill(f, AF.translate(p, s*.30, 0).intersection(f.poly.buffer(-.02)).difference(p), b.pal[3], .011)
        [b.win(G[q], .5*(1 if (k+q) % 2 else -1)*-1, y0+.95, .26, .36, 'lean', frame=b.pal[2]) for q in range(4) if not (q == 0 and k in (0, 2))]
    b.dock(F[0][0], 'tent', .42, .52, board=b.pal[2], bw=.85); b.sign(F[2][0], 0, F[2][0].y[0]+.38, .62); R = b.face([(-1.25, y-.05, 1.65), (1.3, y+1.5, 1.65), (1.3, y+1.5, -1.65), (-1.25, y-.05, -1.65)], b.pal[1], (0, y-5, 0)); b.pat(R, 'zz', [1, 1, 3], .34, .05); [b.face([(-1.0, y, s*1.5), (1.1, y, s*1.5), (1.1, y+1.35, s*1.5)], b.pal[0], (0, y, 0)) for s in (-1, 1)]; b.face([(1.1, y, 1.5), (1.1, y, -1.5), (1.1, y+1.35, -1.5), (1.1, y+1.35, 1.5)], b.pal[0], (0, y, 0)); b.stack(.6, -.9, y+.9, y+2.8, .13, b.pal[2])
# -- the upper right: substrates --
def b_pod(b):                                  # green capsules on one stem, ripe at different heights
    b.stand('stone', 1.3, 1.3, '#6E6A62', .5); y = b.y = .55; b.drum([(.62, y), (.52, y+8.2), (.05, y+8.6)], '#5B7A3A', 16); L = [(0, .35, 1.12, 0), (150, 1.15, 1.05, 1), (255, 2.2, 1.08, 2), (30, 3.0, 1.0, 1), (130, 3.85, 1.0, 0), (285, 4.75, .95, 2), (20, 5.7, .92, 0), (170, 6.4, .85, 1)]
    for k, (a, h, r, c) in enumerate(L):
        R = eu(y=a); o = R.apply([0, 0, 1.05])+V(0, y+h+r, 0); x, z = o[0], o[2]; yy = o[1]; C_ = b.drum([(r*np.cos(q)**.75, yy+r*1.02*np.sin(q)) for q in np.linspace(-1.5, 1.5, 13)], b.pal[c], 24, x, z)
        b.P += lathe([(r*.99, yy-.10), (r*1.06, yy-.06), (r*1.06, yy+.06), (r*.99, yy+.10)], b.pal[3], .03, 24, (x, 0, z)); [b.pat(C_(q, r*.48, yy-.62*r, yy-.18*r), 'dot', [3, (c+1) % 3], .24, 0) for q in range(0, 360, 60)]; [b.win(C_(a+q, r*.6, yy, yy+r), 0, yy+.36*r, .30, .24, 'round', frame='#33343D', nx=3, ny=1) for q in (0, 118, 242)]
        if k == 0: b.P += block((0, y+.72, 2.05), (.55, .72, .28), b.pal[3], .06, .04); f = Face(lambda v, zz: np.c_[v[:, 0], v[:, 1], np.full(len(v), 2.33+zz)], rect(-.6, 0, .6, 9)); b.dock(f, 'round', .38, .46, 0, y+.05, bw=.8)
    b.P += [q for a, h in ((60, 7.6), (200, 8.0), (320, 7.2)) for q in [(v, t, c, False) for d in [eu(y=a)] for v, t, c in [(np.array([d.apply(p)+V(0, y+h, 0) for p in ((0, 0, .3), (.55, .45, 1.1), (0, .55, 2.0), (-.55, .45, 1.1))]), np.array([(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)]), '#549C3C')]]]; b.sign(Face(lambda v, zz: np.c_[v[:, 0], v[:, 1], np.full(len(v), 2.36+zz)], rect(-2, 0, 2, 99)), 0, y+1.72, .70, True, y+2.5) if 0 else b.sign(Face(lambda v, zz: np.c_[v[:, 0], v[:, 1], np.full(len(v), 2.36+zz)], rect(-2, 0, 2, 99)), 0, y+1.62, .68, False)
def b_vm(b):                                   # a whole cottage, garden and all, living inside a glass house
    b.stand('plinth', 2.3, 1.95, b.pal[0], .75); y = b.y; X, Z, H_ = 2.25, 1.9, 4.4
    G = b.box(-.35, y+.02, -.35, 1.1, 1.75, .85, b.pal[3], .05); [b.pat(f, 'brick', [3, '#E3DAC4'], .17, .06) for f in G]; b.wins(G[0], 2, y+1.05, .24, .32, 'sq', .55, frame=b.pal[0]); b.wins(G[3], 1, y+1.0, .26, .32, 'sq', frame=b.pal[0]); b.wins(G[1], 1, y+1.0, .26, .32, 'sq', frame=b.pal[0]); g1, _ = b.gable(1.1, .85, y+1.77, 1.15, ['#A5502F', '#94452B', '#B4623C'], -.35, -.35, b.pal[3], 'scale', .26, .18); b.P += sapling(1.45, y, .55, 1.05)+block((.35, y+2.75, -.7), (.13, .45, .13), '#A5583A', .04, .03)
    fr = lambda p, q, r=.055, c=0: b.P.extend(rod(p, q, r, b.pal[c], 5)); xs, zs = np.linspace(-X, X, 6), np.linspace(-Z, Z, 5); r_ = lambda x: y+H_+1.45*(1-abs(x)/X)       # frames only: the panes are air, with a few painted glints
    for s in (-1, 1):
        [fr((x, y, s*Z), (x, r_(x), s*Z), .055 if abs(x) < X-.01 else .10) for x in xs]; [fr((-X, y+h, s*Z), (X, y+h, s*Z), .045 if h < H_ else .08) for h in (1.47, 2.93, H_)]; [fr((s*X, y, z), (s*X, y+H_, z), .055) for z in zs]; [fr((s*X, y+h, -Z), (s*X, y+h, Z), .045) for h in (1.47, 2.93, H_)]; [fr((s*X, y+H_, z), (0, y+H_+1.45, z), .055) for z in zs]; [fr((s*X*k, r_(X*k), -Z), (s*X*k, r_(X*k), Z), .04) for k in (.33, .67)]
    fr((0, y+H_+1.45, -Z-.1), (0, y+H_+1.45, Z+.1), .09, 1); ff = Face(lambda v, zz: np.c_[v[:, 0], v[:, 1], np.full(len(v), Z+.03+zz)], rect(-X, y, X, y+H_)); fs = [Face(lambda v, zz, s=s: np.c_[np.full(len(v), s*(X+.03+0)), v[:, 1], -s*v[:, 0]], rect(-Z, y, Z, y+H_)) for s in (-1, 1)]
    for f, L in ((ff, [(-1.9, 3.15, .8), (.6, 3.2, .9), (1.45, 1.7, .55)]), (fs[0], [(-1.4, 1.8, .8), (.3, 3.2, .8)]), (fs[1], [(-1.2, 3.1, .9), (.6, 1.7, .7)])): [b.fill(f, Polygon([(x, y+h), (x+.13, y+h), (x+.13+l*.7, y+h+l), (x+l*.7, y+h+l)]), '#E6F4EF', .0) for x, h, l in L]
    b.P += block((1.35, y+.72, Z+.02), (.62, .72, .08), b.pal[0], .04, .03); f = Face(lambda v, zz: np.c_[v[:, 0], v[:, 1], np.full(len(v), Z+.10+zz)], rect(-2, 0, 2, 9)); b.dock(f, 'sq', .42, .54, 1.35, bw=.8); b.P += block((0, y+4.05, Z+.02), (1.05, .62, .07), b.pal[0], .05, .04); b.sign(f, 0, y+3.62, .70, True, y+4.22) if 0 else b.sign(f, 0, y+3.68, .62, True, y+4.25)
def b_kubernetes(b):                           # the pilots' house: seven sides, a light on top, and the great helm on the gallery
    b.stand('stone', 2.05, 2.05, '#8E8A84', .65); y = b.y = .68; n = 7; tn = np.pi/7; A = b.ngon(n, 2.0, turn=tn); B_ = b.ngon(n, 1.55, turn=tn); F = b.loft(A, y, B_, y+4.6, b.pal[1], None); fr = F[6]
    [b.pat(f, 'hs', [0, 1], .575, .0) for f in F]; b.dock(fr, 'sq', .5, .62, 0, fr.y[0]+.02); [b.win(f, 0, 0 if abs(f.y[0]) < 3 and f.y[0] < 0 else y+yy, .26, .40, 'sq', frame=b.pal[2]) for f in F[:6] for yy in (1.2, 3.1)] if F[0].y[0] > 0 else [b.win(f, 0, yy, .26, .40, 'sq', frame=b.pal[2]) for f in F[:6] for yy in (-1.1, .9)]
    yt = y+4.6; b.P += lathe([(1.5, yt-.1), (2.15, yt+.05), (2.15, yt+.2), (1.4, yt+.2)], b.pal[2], .05, 7); b.P += rail([(p[0]*1.02, yt+.2, p[1]*1.02) for p in b.ngon(7, 2.05, turn=tn)+b.ngon(7, 2.05, turn=tn)[:1]], .5, b.pal[2], .5); G = b.loft(b.ngon(7, 1.25, turn=tn), yt+.2, b.ngon(7, 1.35, turn=tn), yt+2.1, b.pal[0]); [b.win(f, 0, sum(f.y)/2, .42, .55, 'sq', frame=b.pal[2], rim=None, on=1, nx=2, ny=2) for f in G]
    E = b.loft(b.ngon(7, 1.75, turn=tn), yt+2.05, b.ngon(7, .5, turn=tn), yt+3.1, b.pal[2]); [b.pat(f, 'stairs', [0, 2, 3], .22, .03) for f in E]; L = b.drum([(.45, yt+3.1), (.45, yt+3.9)], NIGHT, 14); GLOW.append(lathe([(.40, yt+3.2), (.47, yt+3.3), (.47, yt+3.75), (.40, yt+3.82)], '#FFE0A0', 0, 14)); b.cone(.62, yt+3.88, yt+4.6, [0, 1], fn=lambda i, j: j//2, m=5, n=14)
    o = V(0, yt+.95, 2.22); R = Rot.identity(); wz = [(v+o, t, '#8A6A4E', False) for v, _, t, _, _ in ink(np.array([(.62*np.cos(a), .62*np.sin(a), 0) for a in np.linspace(0, 2*np.pi, 33)[:-1]]), .07, True)]+[q for k in range(6) for q in rod(o, o+V(.86*np.cos(k*np.pi/3+.2), .86*np.sin(k*np.pi/3+.2), 0), .045, '#DDA02B', 5)]; b.P += wz+rod(o-[0, 0, .3], o+[0, 0, .1], .14, '#DDA02B', 8); b.sign(Face(lambda v, zz: np.c_[v[:, 0], v[:, 1], np.full(len(v), 2.02+zz)], rect(-2, 0, 2, 99)), 0, yt-.62, .66, False); b.P += rod((-.9, yt-.62, 1.5), (-.9, yt-.62, 2.03), .04, STEEL2, 4)+rod((.9, yt-.62, 1.5), (.9, yt-.62, 2.03), .04, STEEL2, 4)
def b_local(b):                                # home: low, timbered, a thick thatch, beans by the door, the lamp always on
    b.stand('stone', 2.2, 1.95, '#8E8A84', .55); y = b.y = .60; F = b.box(0, y, 0, 2.15, 2.1, 1.75, b.pal[1], .06); [b.P.extend([(q[0], q[1], q[2], q[3]) for q in timber(lambda v, zz, f=f: f.put(v+[0, y+1.05], zz), f.w, 1.05)]) for f in F]; b.dock(F[0], 'arch', .46, .55, -.55); b.win(F[0], 1.05, y+1.05, .52, .40, 'sq', frame=b.pal[0]); b.win(F[0], -1.6, y+1.1, .24, .32, 'sq', frame=b.pal[0]); [b.fill(F[0], rect(1.05+s*.70-.13, y+.62, 1.05+s*.70+.13, y+1.48), b.pal[3], .03) for s in (-1, 1)]; [b.wins(F[q], 2, y+1.1, .34, .38, 'sq', .5, frame=b.pal[0]) for q in (1, 2, 3)]
    yt = y+1.95; prof = [(2.62, 0), (2.70, .22), (1.9, 1.55), (.95, 2.6), (0, 3.0)]
    for s in (-1, 1):
        for k in range(4): (z0, h0), (z1, h1) = prof[k], prof[k+1]; e0, e1 = 2.55-.10*k, 2.55-.10*(k+1); z0, z1 = z0*.86, z1*.86; f = b.face([(-e0, yt+h0, s*z0), (e0, yt+h0, s*z0), (e1, yt+h1, s*z1), (-e1, yt+h1, s*z1)], '#B89A5A', (0, yt-.5, 0), k == 0); b.pat(f, 'herring', ['#B89A5A', '#A6894C', '#C9AC6C'], .30, .02) if k else None
    [b.face([(s*(2.55-.10*k), yt+h, z*.86*q) for q in (1, -1) for k, (z, h) in (list(enumerate(prof)) if q > 0 else list(enumerate(prof))[::-1][1:])], '#D8C79A', (0, yt+1, 0)) for s in (-1, 1)]; b.P += [(v, t, '#8A7038', False) for v, _, t, _, _ in ink(np.array([(x, yt+3.02+.06*np.sin(x*3), 0) for x in np.linspace(-2.2, 2.2, 12)]), .16)]
    for x in (.35,): b.P += block((x, yt+.95, 1.35), (.42, .42, .5), b.pal[1], .05, .04); f = Face(lambda v, zz, x=x: np.c_[v[:, 0]+x, v[:, 1], np.full(len(v), 1.86+zz)], rect(-1, 0, 1, 99)); b.win(f, 0, yt+.95, .26, .26, 'sq', frame=b.pal[0]); b.P += shape(lambda p, x=x: np.maximum(ell(p, V(x, yt+1.35, 1.3), V(.66, .42, .72)), yt+1.33-p[..., 1]), (x-.7, yt+1.3, .5), (x+.7, yt+1.8, 2.1), .14, '#B89A5A', INK, .04, 0)
    b.P += block((1.55, yt+2.7, -.35), (.26, 1.2, .30), '#A5583A', .06, .045); steam((1.55, yt+4.0, -.35), .5, 3, 3, 1.7); b.sign(Face(lambda v, zz: np.c_[v[:, 0], v[:, 1], np.full(len(v), 2.28+zz)], rect(-2, 0, 2, 9)), .25, yt+.02, .62, False); b.P += [q for x in (-1.9, -1.45, .5, 1.9) for q in place(grass_on(lambda a, c: 0, 5, .22, .5, .8), (x, .5, 2.15))]
def b_kindcluster(b):                          # little houses that moved in on top of each other and share one stair
    b.stand('plinth', 2.3, 1.9, '#8F5444', .55); y = b.y = .62; L = [(-1.35, 0, .35, 0, .95, 1.5), (.25, 0, .55, 3, .85, 1.45), (1.55, 0, -.1, 1, .78, 1.9), (-.4, 0, -1.05, 2, 1.0, 1.7), (-1.0, 1.55, -.2, 1, .85, 1.5), (.55, 1.55, -.05, 4, .92, 1.6), (-.25, 3.15, -.3, 0, .88, 1.5), (.75, 3.2, -.75, 3, .62, 2.3)]
    for k, (x, dy, z, c, w, h) in enumerate(L):
        F = b.box(x, y+dy, z, w, h, w*.92, b.pal[c], .05); c2 = (c+1+k % 2) % 5; [b.pat(f, ('check', 'dia', 'hs', 'dot', 'tri', 'zz', 'cross', 'vs')[k], [c2, c] if k not in (3, 6) else [c2], .24, .08, region=rect(-9, y+dy+.05, 9, y+dy+h*.36)) for f in F]
        if k == 1: b.dock(F[0], 'arch', .38, .5, bw=.7)
        else: b.win(F[0], 0, y+dy+h*.62, .30, .30, ('sq', 'sq', 'round', 'arch', 'hex', 'arch', 'oct', 'slit')[k], frame=b.pal[(c+2) % 5])
        [b.win(F[q], 0, y+dy+h*.62, .26, .28, 'sq', frame=b.pal[(c+2) % 5]) for q in (1, 2, 3)]
        if k in (2, 4, 5, 6, 7) or k == 0: b.gable(w, w*.92, y+dy+h, w*.95, [(c+3) % 5, (c+1) % 5], z, x, b.pal[c], ('brick', 'scale', 'hs')[k % 3], .22, .10, side=k % 2 == 1) if k != 0 else None
    b.sign(Face(lambda v, zz: np.c_[v[:, 0]+.55, v[:, 1], np.full(len(v), .82+zz)], rect(-2, 0, 2, 99)), 0, y+1.78, .60, False); b.P += [q for k in range(8) for q in boxy((-1.95+.0*k+.24*k, y+.18+.19*k, 1.55), (.13, .04, .26), '#8A6A4E', w=.02, edge=.01)]
def b_kubevirt(b):                             # two houses in one frame: the old one below, a newer one hung above it, a bridge between
    b.stand('columns', 2.2, 1.75, y=.75); y = b.y; F = b.box(-.35, y, -.1, 1.75, 2.6, 1.6, b.pal[1], .07); [b.pat(f, 'weave', [1, 0], .30, .10, region=rect(-9, y+1.75, 9, 99)) for f in F]; b.dock(F[0], 'arch', .5, .58, -.4); b.win(F[0], .85, y+.95, .38, .5, 'arch', frame=b.pal[2]); [b.wins(F[q], 2, y+.95, .32, .45, 'arch', .5, frame=b.pal[2]) for q in (1, 2, 3)]; b.sign(F[0], .1, y+1.95, .62, False)
    [b.P.extend(rod((sx*2.25, -.5, sz*1.65), (sx*2.25, y+7.6, sz*1.65), .10, b.pal[3], 6)) for sx in (-1, 1) for sz in (-1, 1)]; [b.P.extend(rod((-2.25, y+h, sz*1.65), (2.25, y+h, sz*1.65), .09, b.pal[3], 6)+rod((sz*2.25, y+h, -1.65), (sz*2.25, y+h, 1.65), .09, b.pal[3], 6)) for h in (3.7, 7.6) for sz in (-1, 1)]; [b.P.extend(rod((sx*1.5, y+7.6, sz*1.1), (sx*1.35, y+6.9, sz*1.0), .035, INK, 4)) for sx in (-1, 1) for sz in (-1, 1)]
    G = b.box(.2, y+4.15, .05, 1.75, 2.7, 1.35, b.pal[0], .28); [b.pat(f, 'hex', [2, 0, 3], .36, .30, region=rect(-9, y+4.4, 9, y+5.2)) for f in G]; [b.win(f, 0, y+5.95, f.w-.55, .42, 'slit', frame=b.pal[1], nx=5) for f in G[1:]]; b.win(G[0], .75, y+5.95, .62, .42, 'slit', frame=b.pal[1]); f = G[0]; H_ = (-.85, y+5.75); b.fill(f, hexagon(*H_, .60), INK, .03); b.fill(f, hexagon(*H_, .56), '#F4EEDF', .04); [b.fill(f, hexagon(H_[0]+hx, H_[1]+hy, .16), b.pal[(j*3) % 4], .05) for j, (hx, hy) in enumerate([(0, 0)]+[(np.cos(np.radians(30+60*a))*.31, np.sin(np.radians(30+60*a))*.31) for a in range(6)])]
    b.garden(1.5, 1.3, y+2.65, 14, ((-1.0, -.6, .7),), -.35, -.1); b.P += ladder((1.75, y+2.6, 1.2), 1.7, eu(y=0))+lathe([(.30, y+7.6), (.30, y+8.2), (1.05, y+8.6), (.95, y+8.62), (.2, y+8.32)], b.pal[3], .04, 18, (.9, 0, -.4))+rod((.9, y+8.3, -.4), (.9, y+9.1, -.4), .03, INK, 4)
def b_firecracker(b):                          # the forge: three bottle kilns round one fire, mouths glowing, tiles that lick upwards like flames
    b.stand('stone', 2.2, 2.05, b.pal[2], .55); y = b.y = .60
    for k, (x, z, r, h) in enumerate(((-1.05, .35, 1.12, 4.9), (1.0, .1, 1.18, 6.6), (-.15, -1.0, 1.05, 7.9))):
        pr = [(r, y), (r*1.05, y+h*.26), (r*.96, y+h*.40), (r*.62, y+h*.62), (r*.40, y+h*.80), (r*.36, y+h*.95), (r*.44, y+h*.97), (r*.44, y+h), (r*.30, y+h), (r*.28, y+h*.9)]; C_ = b.drum(pr, b.pal[1] if k == 1 else '#B0563A', 28, x, z)
        for a in range(0, 360, 40):            # flames, laid in tile
            f = C_(a, r*.36, y+h*.02, y+h*.62); q = lambda s, h_: Polygon([(-.34*s*r, y+h*.05), (.34*s*r, y+h*.05), (.24*s*r, y+h*(.05+h_*.5)), (.05*s*r, y+h*(.05+h_)), (-.05*s*r, y+h*(.05+h_*.62)), (-.22*s*r, y+h*(.05+h_*.8))]); j = (a//40+k) % 3; b.fill(f, q(1, (.42, .30, .36)[j]), b.pal[0], .015); b.fill(f, q(.62, (.28, .20, .24)[j]), '#F59A3C', .025)
        for yy in (.44, .60, .78): b.P += lathe([(np.interp(y+h*yy, [p[1] for p in pr[:6]], [p[0] for p in pr[:6]])+.02, y+h*yy), (np.interp(y+h*yy, [p[1] for p in pr[:6]], [p[0] for p in pr[:6]])+.05, y+h*yy+.07), (np.interp(y+h*yy, [p[1] for p in pr[:6]], [p[0] for p in pr[:6]])+.01, y+h*yy+.14)], b.pal[2], .02, 28, (x, 0, z))
        for a in ((-35,) if k == 0 else (28,) if k == 1 else (150, 215)): f = C_(a, .8, y, y+h*.5); m_ = pane(0, y+.62, .36, .50, arch=.34, uneven=0); b.fill(f, m_.buffer(.13), '#8E8A84', .035); b.fill(f, m_.buffer(.03), INK, .045); GLOW.append([(*tri2(f.put, m_, .055, True), '#E4553B', False), (*tri2(f.put, m_.buffer(-.09), .065, True), '#F2A33A', False), (*tri2(f.put, AF.translate(m_.buffer(-.18), 0, -.05), .075, True), '#FFE0A0', False)])
        [b.win(C_(a, .5, y, y+h), 0, y+h*.52, .14, .24, 'arch', frame=b.pal[2]) for a in (-50, 40, 130, 220)]; steam((x, y+h, z), .45, 2, 3, 1.8)
    b.P += block((0, y+.85, 1.55), (.72, .85, .42), b.pal[1], .07, .045); f = Face(lambda v, zz: np.c_[v[:, 0], v[:, 1], np.full(len(v), 1.97+zz)], rect(-.8, y, .8, y+3)); b.dock(f, 'arch', .42, .50, stripe=True, bw=1.); b.sign(Face(lambda v, zz: np.c_[v[:, 0], v[:, 1], np.full(len(v), 2.0+zz)], rect(-2, 0, 2, 99)), 0, y+2.0, .64, True, y+2.75)
def b_yours(b):                                # the plot next door is still a building site: this one is for whoever comes next
    b.stand('plinth', 2.1, 1.9, CONC); y = b.y; F = []
    for k in range(2): F.append(b.box(0, y, 0, 2.1, 1.95, 1.9, b.pal[0], .08)); [b.pat(f, 'hs', [0, 1], .325, .04) for f in F[-1]]; y += 1.95
    b.dock(F[0][0], 'sq', .6, .62); [b.fill(f, rect(x-.36, f.y[0]+.6, x+.36, f.y[0]+1.5), INK, .02) or b.fill(f, rect(x-.30, f.y[0]+.66, x+.30, f.y[0]+1.44), NIGHT, .03) for G in F for q, f in enumerate(G) for x in (-1.35, 0, 1.35) if not (q == 0 and G is F[0] and x == 0) and not (q == 0 and G is F[1] and x == 0) and abs(x) < f.w-.4]; b.sign(F[1][0], 0, F[1][0].y[0]+.95, .8, False); b.P += block((0, y-.02, 0), (1.94, .04, 1.74), NIGHT, .02, .02)+[q for e in np.linspace(-1.5, 1.5, 5) for q in boxy((0, y+.06, e), (2.05, .07, .08), b.pal[1], w=.025, edge=.012)]; ht_ = y+2.1; gx, gz = 2.38, 2.2
    for sx, sz in ((-1, 1), (-.33, 1), (.33, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, .3)): b.P += rod((sx*gx, -.6, sz*gz), (sx*gx, ht_, sz*gz), .05, b.pal[1], 5)
    for e in (2.75, 4.7, ht_-.25):
        c_ = [(-gx, e, gz), (gx, e, gz), (gx, e, -gz), (-gx, e, -gz), (-gx, e, gz)]; b.P += [q for a_, b_ in zip(c_[:-1], c_[1:]) for q in rod(a_, b_, .038, b.pal[1], 4)]
        if e < ht_-.3: b.P += boxy((0, e, gz-.02), (gx, .045, .24), '#C9A878', w=.025, edge=.012)+boxy((gx-.02, e, 0), (.22, .045, gz), '#C9A878', w=.025, edge=.012)
BUILDS = {k[2:]: f for k, f in list(globals().items()) if k.startswith('b_') and callable(f)}
def grade(c):                                  # the project's hue, seen in this evening's light: strong colours lose a little of their edge
    if c in EMIT: return c
    h = _hex(c); sat = (h.max()-h.min())/max(h.max(), 1); return mixc(c, '#8C7A62', .20*max(0, sat-.35)/.65) if sat > .35 else c
def hive(i, x, z, yaw, key, s):
    y = float(land(x, z)); f = warp(i*7+3); g0, l0, fn0, st0, c0 = len(GLOW), {k: len(v) for k, v in LEDS.items()}, len(FANS), len(STACKS), len(COGS); b = House(key); BUILDS[key](b)
    b.P = [(v, t, grade(c), o) for v, t, c, o in b.P]
    fin = lambda q: [(f(v)*s, t, c, o) for v, t, c, o in q]; Rw = eu(y=yaw); w = lambda p: V(x, y, z)+Rw.apply(f(np.array([p], float))[0]*s); Q = fin(b.P); add(f'Hive{i+1:02d}-{key}', Q, (x, y, z), yaw)
    for S, k0 in [(GLOW, g0)]+[(LEDS[k], l0[k]) for k in 'abc']: S[k0:] = [place(fin(q), (x, y, z), yaw) for q in S[k0:]]
    for q, l in enumerate(b.lamps): LAMPS['abc'[(q+i) % 3]].append(place(fin(l), (x, y, z), yaw))
    FANS[fn0:] = [(Rw*R, w(p), r*s) for R, p, r in FANS[fn0:]]; COGS[c0:] = [(Rw*R, w(p), r*s, c) for R, p, r, c in COGS[c0:]]; STACKS[st0:] = [(w(p), q*s, m, r, d) for p, q, m, r, d in STACKS[st0:]]; A = np.vstack([v for v, *_ in Q]); cast(A@np.array(Rw.as_matrix()).T+[x, y, z], y); return dict(entrance=w([0, b.y+.55, b.front+1.0]), top=y+float(A[:, 1].max())+.7, x=x, z=z, back=w([0, 0, -2.6])*[1, 0, 1], s=s, yaw=yaw)

# ---------- halls that lie under the meadow: the turf climbs one flank, runs over the roof and comes down behind ----------
def hall_f(h): x, z, yaw, L, hh, Dp = h; a = np.radians(yaw); return a, float(land(x, z))
def halltop(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float); y = np.full(np.broadcast(x, z).shape, -99.)
    for h in HALLS: a, y0 = hall_f(h); dx, dz = x-h[0], z-h[1]; u, w = (dx*np.cos(a)-dz*np.sin(a))/h[3], -(dx*np.sin(a)+dz*np.cos(a))/h[5]; k = (abs(u) < 1)&(w > -.04)&(w < 1); y = np.where(k, y0+hprof(u, h[4])*(1-np.clip(w, 0, 1)**2.2)-.4*np.clip(w, 0, 1), y)
    return y
hprof = lambda u, hh: hh*np.maximum(1-abs(np.clip(u, -1, 1))**2.3, 0)**.8*(1+.10*np.sin(u*5+1))
def surf(x, z): return np.maximum(land(x, z), halltop(x, z))
def hall(i, h):
    x, z, yaw, L, hh, Dp = h; Rw = eu(y=yaw); a, y0 = hall_f(h); P = []; g0, st0 = len(GLOW), len(STACKS); l0 = {k: len(v) for k, v in LEDS.items()}
    U, Wd = np.meshgrid(np.linspace(-1, 1, 49), np.r_[-.04, np.linspace(0, 1, 13)], indexing='ij'); top = hprof(U, hh)*(1-np.clip(Wd, 0, 1)**2.2)-.4*np.clip(Wd, 0, 1); v = np.stack([U*L, top, -Wd*Dp], -1).reshape(-1, 3); m = U.shape[1]; k = np.arange(U.size).reshape(U.shape); t = np.vstack([np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:]], -1).reshape(-1, 3), np.stack([k[:-1, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 3)]); fz = np.cross(v[t[:, 1]]-v[t[:, 0]], v[t[:, 2]]-v[t[:, 0]]); t = np.where(fz[:, 1:2] < 0, t[:, ::-1], t); P.append((v, t, GRASS2, False))
    us = np.linspace(-.985, .985, 61); hx = hprof(us, hh); front = V(0, 0, .04*Dp); eave = np.c_[us*L, hx, 0*us+.04*Dp]; j = np.arange(60); f2 = np.vstack([np.c_[j, j+1, j+62], np.c_[j, j+62, j+61]]); P.append((np.vstack([eave-[0, .42, 0], eave+[0, .02, 0]]), f2, '#E6DCC6', False)); P.append((np.vstack([eave-[0, .42, 0], eave-[0, .42, .04*Dp+.6]]), np.vstack([f2, f2[:, ::-1]]), shade(PLAST2), False)); [P.extend([(q[0], q[2], INK, False) for q in ink(eave+[0, e, .01], .05)]) for e in (.02, -.42)]
    put = lambda v, zz: np.c_[v, np.full(len(v), -.45+zz)]; under = Polygon(np.r_[np.c_[us*L, np.maximum(hx-.36, -.35)], [(L*.985, -.6), (-L*.985, -.6)]]).buffer(0); P += draw(under, 0, PLASTER, put, .9); drop = under.difference(AF.translate(under, .7, -.95)); P += draw(drop.buffer(0), .008, shade(PLASTER), put, .9) if drop.geom_type == 'Polygon' else [q for g in drop.geoms if g.area > .05 for q in draw(g, .008, shade(PLASTER), put, .9)]
    acc = [('#2F6480', '#33343D'), ('#B4502E', '#33343D'), ('#3E7563', '#C98A2B')][i % 3]; n = int(2*L/3.4); xs = np.linspace(-L*.80, L*.80, n+1); T = tiles(put, -L*.9, .3, L*.9, hh, acc, .30, .014, .55); keep = prep(under.buffer(-.25))
    for v_, t_, c_, o_ in T: q = v_.reshape(-1, 4, 3); q = q[[keep.contains(Polygon(w[:, :2])) for w in q]]; P += [(q.reshape(-1, 3), np.vstack([np.array([(0, 1, 2), (0, 2, 3)])+4*e for e in range(len(q))]), c_, False)] if len(q) else []
    for q, xx in enumerate((xs[:-1]+xs[1:])/2):
        room_ = float(hprof(xx/L, hh))-.75
        if room_ < 1.6: continue
        w = (xs[1]-xs[0])*.36; hb = min(room_*.62, 3.4)/2
        if q == n//2:                          # the gate, open for the next load
            A = rect(xx-w, -.1, xx+w, 2*hb+.3); P += draw(A.buffer(.16), .02, STEEL2, put)+draw(A, .035, NIGHT, put); [P.extend(draw(rect(xx-w+.05, yy, xx+w-.05, yy+.13), .055, GALV, put, 9)) for yy in np.arange(2*hb*.62, 2*hb+.2, .16)]; P += hazard(xx-w+.05, xx+w-.05, 2*hb*.60, .07, put, .06); GLOW.append(draw(rect(xx-w+.1, .0, xx+w-.1, 2*hb*.40), .045, '#F2A33A', put)); P += [(v+[xx-.5, .05, .15], t, c, o) for v, t, c, o in boxy((0, .35, 0), (.42, .40, .3), COPPER, w=.03, edge=.02)]
        else:
            P += window(put, xx, hb+.35, w, hb, 1., arch=min(w, hb)*.8, frame='#33343D', blink=False)
            if q in (n//2-1, n//2+1): ROTORS.append((Rw, V(x, y0, z)+Rw.apply([xx, hb+.15, -.45+.072]), min(w, hb)*.78))
        if room_ > 3.9: P += window(put, xx-.5, room_-.35, .34, .42)+window(put, xx+.55, room_-.45, .38, .34)
    for q, xx in enumerate(xs):                # ceramic columns under the eave
        hc = float(hprof(xx/L, hh))-.42
        if hc < 1.0: continue
        yy = -.4; e = 0
        while yy < hc-.05: ye = min(yy+(.95, .55, 1.25, .45)[(e+q) % 4], hc); r = (.20, .31, .22, .34)[(e+q) % 4]; P += lathe([(r*.7, yy), (r, yy+(ye-yy)*.3), (r, yy+(ye-yy)*.7), (r*.7, ye)], PAL[(e*3+q*2) % len(PAL)], .04, 12, (xx, 0, .04*Dp-.32)); yy = ye; e += 1
    rt = lambda xx, w: float(hprof(xx/L, hh)*(1-w**2.2)-.4*w)
    for xx, w, s in ((-L*.42, .30, 1.), (L*.30, .22, 1.25)): yy = rt(xx, w); P += lathe([(.62*s, yy-.5), (.62*s, yy+1.1*s), (.80*s, yy+1.15*s), (.80*s, yy+1.4*s), (.2*s, yy+1.75*s)], GALV, .045, 16, (xx, 0, -w*Dp)); steam((xx, yy+1.8*s, -w*Dp), .75*s, 4, 5, 2.6)
    for xx, w in ((-L*.12, .25), (L*.08, .25)): yy = rt(xx, w); P += block((xx, yy+.25, -w*Dp), (.95, .55, .7), STEEL, .05); q = (lambda v, zz, xx=xx, yy=yy, w=w: np.c_[v[:, 0]+xx, v[:, 1]+yy+.30, np.full(len(v), -w*Dp+.7+zz)]); P += window(q, 0, 0, .75, .32, 1., nx=4, ny=1, blink=False)
    for xx, w, s in ((-L*.62, .3, 2.0), (L*.55, .42, 1.7), (-L*.25, .62, 1.5)): P += sapling(xx, rt(xx, w)-.1, -w*Dp, s)
    for S, k0 in [(GLOW, g0)]+[(LEDS[k], l0[k]) for k in 'abc']: S[k0:] = [place(q, (x, y0, z), yaw) for q in S[k0:]]
    STACKS[st0:] = [(V(x, y0, z)+Rw.apply(p), *r) for p, *r in STACKS[st0:]]; add(f'Hall{i+1}', P, (x, y0, z), yaw); cast(place([(v[v[:, 1] > .3], t, 0, 0)], (x, y0, z), yaw)[0][0], y0)

# ---------- landmarks: brick, the way Vienna built its gasworks and water towers ----------
BRICK, BRICK2, BUFF, VERD = '#A5583A', '#8E4630', '#CFA566', '#5E8A78'
def turret(x, y, z, r, h, wall=BUFF, cap=VERD): return lathe([(r, y), (r, y+h), (r*1.25, y+h+.05), (r*1.25, y+h+.18), (.03, y+h+.18+r*3.2)], wall, .04, 8, (x, 0, z))+lathe([(r*1.28, y+h+.17), (r*.7, y+h+.17+r*1.35), (.05, y+h+.2+r*3.3)], cap, .035, 8, (x, 0, z))+rod((x, y+h+r*3.3, z), (x, y+h+r*3.3+.45, z), .05, '#DDA02B', 4)
def gasometer(name, x, z, k, sign=None):       # a drum for honey: buttressed brick, blind arcades, a ribbed dome with its lantern, turf between the ribs
    y = float(land(x, z)); g0 = len(GLOW); P = lathe([(8.6, -2.5), (8.6, .7), (8.1, .75)], CONC, .08, 40)+lathe([(8.1, .7), (8.1, 12.6)], BRICK, .08, 40)+lathe([(8.1, 12.5), (8.75, 12.75), (8.75, 13.3), (8.1, 13.4)], BUFF, .07, 40); P += lathe([(8.1*np.cos(q), 13.35+3.6*np.sin(q)) for q in np.linspace(.0, 1.40, 12)], GRASS2, .07, 40)
    for yy in (1.6, 3.4, 7.6, 11.2): P += lathe([(8.14, yy), (8.16, yy+.24)], BUFF, 0, 40)
    cur = lambda c: (lambda v, zz: (lambda th: np.c_[(8.1+zz)*np.sin(th), v[:, 1], (8.1+zz)*np.cos(th)])(np.radians(c)+v[:, 0]/8.1))
    for q, c in enumerate(range(0, 360, 20)):
        R = eu(y=c+10); P += [(R.apply(v+[0, 0, 8.2]), t, col, o) for v, t, col, o in block((0, 6.2, 0), (.36, 6.2, .36), BRICK2, .06, .045)+turret(0, 12.6, .15, .40, 1.2)]
        P += window(cur(c), 0, 9.5, .60, 1.35, .9, arch=.6, frame='#33343D', blink=False)+window(cur(c), 0, 5.5, .60, 1.45, .9, arch=.6, frame='#33343D', blink=False)+[w for e in (-.72, 0, .72) for w in draw(pane(e, 11.95, .24, .30, arch=.24, uneven=0), .06, BRICK2, cur(c), 9)]+draw(Point(0, 2.55).buffer(.42, quad_segs=5), .05, '#F2EAD8', cur(c), 9)+draw(Point(0, 2.55).buffer(.30, quad_segs=5), .06, NIGHT, cur(c), 9)
        a = np.radians(c+10); P += [(v, t, STEEL, False) for v, _, t, _, _ in ink(np.array([(8.15*np.cos(e)*np.sin(a), 13.42+3.62*np.sin(e), 8.15*np.cos(e)*np.cos(a)) for e in np.linspace(.0, 1.38, 9)]), .10)]
    P += lathe([(1.7, 16.6), (1.7, 18.7), (2.2, 18.8), (2.2, 19.05)], BUFF, .06, 12)+lathe([(2.25, 19.0), (1.6, 19.9), (.5, 20.6), (.5, 21.2), (.75, 21.25), (.75, 21.6), (.1, 21.7)], VERD, .06, 12)
    for c in range(0, 360, 60): R = eu(y=c+15); GLOW.append(draw(pane(0, 17.8, .30, .55, arch=.3, uneven=0), .03, '#FFC861', lambda v, zz, R=R: R.apply(np.c_[v, np.full(len(v), 1.68+zz)]), 9))
    if sign: R = eu(y=np.degrees(np.arctan2(0-x, 45-z))); put = lambda v, zz: R.apply(np.c_[v, np.full(len(v), 8.75+zz)]); K[0] = 1.; g_ = text(sign, .95); hw = (g_.bounds[2]-g_.bounds[0])/2+.35; P += [(R.apply(v), t, c, o) for v, t, c, o in block((0, 7.65, 8.55), (hw, .72, .16), '#2B3440', .05, .045)]+draw(rect(-hw+.15, 7.07, hw-.15, 8.23, .05).difference(rect(-hw+.23, 7.15, hw-.23, 8.15, .05)), .0, '#E6DCC6', put, 9)+draw(AF.translate(g_, 0, 7.65), .01, '#F2EAD8', put, 9)
    GLOW[g0:] = [place(q, (x, y, z), 0, k) for q in GLOW[g0:]]; P = place(P, (0, 0, 0), 0, k); add(name, P, (x, y, z)); steam((x, y+21.4*k, z), 1.2*k, 4, 8, 6); cast(np.vstack([v for v, *_ in P])+[x, y, z], y)
def watertower():                              # striped brick, a flared tank storey, a steep helmet of glazed tiles
    x, z = WT; k = .80; y = float(land(x, z)); g0 = len(GLOW); P = lathe([(5.0, -3), (5.0, .6), (4.6, .7)], CONC, .08, 32); ys = np.arange(.7, 15.0, .62); r = lambda q: float(np.interp(q, [0, 13, 15], [4.5, 3.95, 4.05]))
    for j, q in enumerate(ys): P += lathe([(r(q), q), (r(q+.62), q+.62)], (BUFF, BUFF, BRICK)[j % 3], 0, 32)
    P += [q for q in lathe([(r(q), q) for q in np.linspace(.6, 15.3, 14)], INK, .08, 32) if q[3]]+lathe([(4.0, 15.0), (4.95, 16.0), (5.05, 16.3), (5.05, 21.2)], BUFF, .08, 32)+lathe([(5.0, 21.1), (5.5, 21.4), (5.5, 21.9), (5.0, 22)], BRICK, .06, 32)
    cur = lambda c, r_: (lambda v, zz: (lambda th: np.c_[(r_+zz)*np.sin(th), v[:, 1], (r_+zz)*np.cos(th)])(np.radians(c)+v[:, 0]/r_))
    for q, c in enumerate(range(0, 360, 45)):
        R = eu(y=c+22.5); P += [(R.apply(v), t, col, o) for v, t, col, o in block((0, 6.6, 4.35), (.42, 6.6, .45), BRICK, .07, .045)+block((0, 18.4, 5.0), (.26, 2.9, .22), BRICK, .05, .04)+turret(0, 21.6, 4.9, .50, 1.3)]; P += window(cur(c, 4.42), 0, 4.4, .34, .85, .8, arch=.34, frame='#33343D', blink=False)+window(cur(c, 4.22), 0, 9.4, .34, .85, .8, arch=.34, frame='#33343D', blink=False)+window(cur(c, 5.05), 0, 18.6, 1.05, 1.55, 1., arch=1.0, frame='#33343D', blink=False)
        for e in (-1, 1): P += [w for g_ in range(3) for w in draw(Polygon([(e*1.52-.2, 17+g_*1.3), (e*1.52, 16.6+g_*1.3), (e*1.52+.2, 17+g_*1.3), (e*1.52, 17.4+g_*1.3)]), .02, BRICK, cur(c, 5.05), 9)]
    n, m = 40, 22; T = {}; rr = lambda e: 5.35*(1-e)**1.08+.75*e; hy = lambda e: 21.95+9.2*e
    for i in range(m):
        for j in range(n): a0, a1 = 2*np.pi*(j+.5*(i % 2))/n, 2*np.pi*(j+1+.5*(i % 2))/n; e0, e1 = i/m, (i+1)/m; u, w = (j+i//2+i % 2) % 8, (j-i//2) % 8; col = '#E6DCC6' if u == 0 or w == 0 else '#C98A2B' if (u, w) == (4, 4) else '#3E7563' if (u+w) % 5 else '#2F6480'; T.setdefault(col, []).append(np.array([(rr(e)*np.sin(t), hy(e), rr(e)*np.cos(t)) for e, t in ((e0, a0), (e0, a1), (e1, a1), (e1, a0))]))
    P += [(np.vstack(q), np.vstack([np.array([(0, 1, 2), (0, 2, 3)])+4*e for e in range(len(q))]), c, False) for c, q in T.items()]+[q for q in lathe([(rr(e), hy(e)) for e in np.linspace(0, 1, 9)], INK, .09, 32) if q[3]]
    P += lathe([(.75, 31.0), (1.35, 31.1), (1.35, 31.25), (.7, 31.3), (.7, 32.6), (1.0, 32.7), (.05, 34.4)], VERD, .05, 12)+rail([(1.28*np.sin(q), 31.25, 1.28*np.cos(q)) for q in np.linspace(0, 2*np.pi, 9)], .6)+rod((0, 34.3, 0), (0, 35.6, 0), .06, '#DDA02B', 5)+lathe([(.0, 34.9), (.22, 35.1), (0, 35.3)], '#DDA02B', .03, 10)
    GLOW[g0:] = [place(q, (x, y, z), 0, k) for q in GLOW[g0:]]; P = place(P, (0, 0, 0), 0, k); add('Watertower', P, (x, y, z)); cast(np.vstack([v for v, *_ in P])+[x, y, z], y)
BRICKS = ['#C4322B', '#E3B02C', '#2E63A6', '#3E8A4C', '#E9E4D6']
def monument():                                # where it all began: a server cased in toy blocks, ten disks inside; here larger than life. Plain studded blocks, nobody's brand
    q = np.random.default_rng(41); P = []; u = .30; hh = .26; nx, nz, ny = 10, 6, 8; c = V(0, 1.62, 0); S = {}           # u: one stud; hh: one block high
    def brick(i, k, j, w, d, col):             # w by d studs, with its studs where they can be seen
        x, z = (i+w/2-nx/2)*u, (k+d/2-nz/2)*u; b = V(w*u/2-.012, hh/2-.008, d*u/2-.012); o = V(x, (j+.5)*hh, z)+c; P.append((CUBE*b+o, CT, col, False)); [P.extend(rod(CUBE[a]*b+o, CUBE[e]*b+o, .011, INK, 3)) for a in range(8) for e in range(a+1, 8) if abs(CUBE[a]-CUBE[e]).sum() == 2]
        if j == ny-1: [P.extend(lathe([(.088, 0), (.088, .062), (0, .062)], col, .016, 8, (x+(m-(w-1)/2)*u, (j+1)*hh+c[1]-.004, z+(n-(d-1)/2)*u))) for m in range(w) for n in range(d)]
    def run(n, off):                           # a course of blocks with staggered joints
        o = [off] if off else []; [o.append(min(int(q.choice([2, 3, 4])), n-sum(o))) for _ in iter(lambda: sum(o) < n, False)]; return o
    last = None
    def pick():
        nonlocal last; last = q.choice([k for k in BRICKS if k != last]); return str(last)
    for j in range(ny):
        if j in (0, ny-1):                     # floor and lid are closed
            for k in range(0, nz, 2):
                i = 0
                for w in run(nx, (j+k//2) % 2+1): brick(i, k, j, w, 2, pick()); i += w
            continue
        k = 0
        for w in run(nz, j % 2+1): brick(0, k, j, 1, w, pick()); brick(nx-1, k, j, 1, w, pick()); k += w
        i = 1
        for w in run(nx-2, j % 2): brick(i, 0, j, w, 1, pick()); i += w
        if j == 4: brick(1, 1, j, 4, 5, '#E9E4D6'); brick(5, 1, j, 4, 5, '#E9E4D6')
    w_ = (nx-2)*u/5
    for r in (0, 1):                           # ten disks, five and five, each with its light
        y0 = c[1]+hh*(1 if r == 0 else 5)+.03; h_ = hh*(3 if r == 0 else 2)-.07
        for k in range(5):
            x = (k-2)*w_; P += block((x, y0+h_/2, .12), (w_*.36, h_/2, .62), ('#A7AEAF', '#8F979A')[(k+r) % 2], .02, .02, line=INK); f = lambda v, zz: np.c_[v[:, 0], v[:, 1], np.full(len(v), .74+zz)]; P += draw(rect(x-w_*.27, y0+h_*.30, x+w_*.27, y0+h_*.86), .012, PAPER_, f, 9)+draw(rect(x-w_*.20, y0+h_*.62, x+w_*.20, y0+h_*.70), .02, INK, f, 9)
            wl = WELL; yl = float(land(*wl)); LEDS['abc'[(k*2+r) % 3]].append(place(draw(Point(x, y0+h_*.15).buffer(.045, quad_segs=3), .02, ('#5FD38A', '#F2A33A')[(k+r) % 3 == 0], f, 9), (wl[0], yl, wl[1])))
    P += [t for e in (-1, 1) for t in pipe(bend([V(e*1.1, 2.4, -.93), V(e*1.1, 2.4, -1.2), V(e*.5, 1.9, -1.2), V(0, 2.1, -.93)], .2, 3), .045, INK, 0, 6)]
    # a hexagon of pale stone rising out of a ring of water, and a plate with the figures
    P += lathe([(1.95, .3), (1.95, .85), (1.8, .92), (1.8, 1.42), (2.12, 1.48), (2.12, 1.62), (0, 1.62)], '#DCD2BC', .05, 6)+lathe([(2.72, -.5), (2.72, .46), (2.84, .50), (2.84, .64), (2.42, .64), (2.42, .30), (0, .30)], '#C9BC9C', .05, 24)
    water = Point(0, 0).buffer(2.43, quad_segs=6).difference(hexagon(0, 0, 1.93)); fl = lambda v, zz: np.c_[v[:, 0], np.full(len(v), zz), -v[:, 1]]; P += draw(water, .44, '#4E8FA3', fl, 9)+[t for a in np.arange(12)*np.pi/6+.2 for t in draw(stroke([(2.2*np.cos(e), 2.2*np.sin(e)) for e in np.linspace(a, a+.28, 5)], .05), .452, '#BFDDE0', fl, 9)]
    for a in np.arange(6)*np.pi/3+np.pi/6: P += [(v, t, '#D5EAEA', False) for v, _, t, _, _ in ink(np.array([(np.sin(a)*(1.90+.36*e), 1.16+.30*e-1.02*e*e, np.cos(a)*(1.90+.36*e)) for e in np.linspace(0, 1, 8)]), .032)]+rod((np.sin(a)*1.72, 1.14, np.cos(a)*1.72), (np.sin(a)*1.95, 1.17, np.cos(a)*1.95), .06, '#C98A2B', 6)
    fp = lambda v, zz: np.c_[v[:, 0], v[:, 1], np.full(len(v), 1.62+zz)]; pl = rect(-.92, .84, .92, 1.38, .04)
    return P+draw(pl.buffer(.03), .02, INK, fp, 9)+draw(pl, .03, '#C98A2B', fp, 9)+draw(AF.translate(text('1O disks', .21), 0, 1.23), .04, '#33230F', fp, 9)+draw(AF.translate(text('4O GB', .21), 0, .98), .04, '#33230F', fp, 9)
PAPER_ = '#F2EAD8'
def square():                                  # the place under the tree: the monument, a mosaic round it, two lindens on the left, benches, flower beds, lamps along the lanes
    x, z = WELL; y = float(land(x, z)); add('Statue', monument(), (x, y, z)); cast(np.array([(sx*1.5, h_, sz*.9) for sx in (-1, 1) for sz in (-1, 1) for h_ in (1.6, 3.75)]+[(1.95*np.cos(a), 1.6, 1.95*np.sin(a)) for a in np.arange(6)*np.pi/3])+[x, y, z], y)
    q = np.random.default_rng(12); T = {}; col = ['#8C3B3A', '#C98A2B', '#2F6480', '#3E7563', '#E6DCC6', '#33343D']
    for r0, dr, n in ((3.15, .34, 58), (3.55, .16, 62), (5.35, .30, 96)):          # glazed pieces set into the paving, no two alike
        for k in range(n):
            a0, a1 = 2*np.pi*(k+.07+q.uniform(0, .10))/n, 2*np.pi*(k+.93-q.uniform(0, .10))/n; r1 = r0+dr*q.uniform(.82, 1.); pts = [(r*np.cos(a), r*np.sin(a)) for r, a in ((r0, a0), (r1, a0), (r1, a1), (r0, a1))]
            c = '#E6DCC6' if dr == .16 else col[(k//2+int(q.integers(2))) % 6]; T.setdefault(c, []).append(np.array([(x+u_, float(land(x+u_, z+v_))+.165, z+v_) for u_, v_ in pts]))
    add('Mosaic', [(np.vstack(L), np.vstack([np.array([(0, 2, 1), (0, 3, 2)])+4*k for k in range(len(L))]), c, False) for c, L in T.items()])
    for k, (x, z) in enumerate(LINDENS): add(f'Linden{k+1}', sapling(0, 0, 0, 2.1, 5+k)+lathe([(1.25, -.3), (1.25, .44), (.95, .47), (.95, .36), (0, .36)], '#C9BC9C', .04, 6)+place(grass_on(lambda u_, v_: 0, 16, .8, .3, .7), (0, .36, 0)), (x, float(land(x, z)), z)); cast(V(x, 0, z)+np.array([(1.5*np.cos(a), 3.9+1.2*np.sin(b), 1.5*np.sin(a)) for a in np.arange(8)*np.pi/4 for b in (-1, 0, 1)]), float(land(x, z)))
    for k, (x, z, a) in enumerate(((-4.75, 14.7, 62), (4.75, 14.7, -62), (-4.6, 20.4, 126))):          # benches that look at it
        O = [t for m in range(3) for t in boxy((0, .50, -.16+.17*m), (.95, .035, .07), '#B08A5C', w=.025, edge=.012)]+[t for m in range(2) for t in boxy((0, .78+.20*m, -.33-.03*m), (.95, .075, .03), '#B08A5C', w=.025, edge=.012)]+[t for e in (-.72, .72) for t in rod((e, -.1, .16), (e, .48, .16), .045, STEEL2, 5)+rod((e, -.1, -.22), (e, 1.06, -.36), .045, STEEL2, 5)+rod((e, .47, -.24), (e, .47, .2), .04, STEEL2, 4)]; add(f'Bench{k+1}', O, (x, float(land(x, z))+.1, z), a)
    for k, (x, z) in enumerate(((-3.6, 10.9), (3.6, 10.9))):       # low round beds in glazed rims, on either side of the way in
        g_ = lathe([(1.12, -.4), (1.12, .42), (1.18, .46), (1.18, .56), (.96, .56), (.96, .44), (0, .44)], ('#2F6480', '#8C3B3A')[k], .04, 18)+lathe([(.94, .43), (.5, .60), (0, .66)], '#5C7736', 0, 14); g_ += place(grass_on(lambda u_, v_: .16-.2*np.hypot(u_, v_)**2, 26, .86, .30, .95), (0, .46, 0))
        for n in range(16): a, r = q.uniform(0, 6.3), .86*np.sqrt(q.uniform()); kind = (1, 3, 2, 0)[(n+k) % 4]; g_ += [(v, t, c, o) for v, t, c, o in place(flower(kind, 0, 0, .34+.2*q.uniform(), 1.0, True, False), (r*np.cos(a), .52, r*np.sin(a)))]
        add(f'Flowerbed{k+1}', g_, (x, float(land(x, z)), z))
    P = []; have = []
    for c, w in LANES[:1]:
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
        for k, e in enumerate(np.arange(4, d[-1], 8.5)):
            p = np.array([np.interp(e, d, c[:, j]) for j in (0, 1)]); g_ = np.array([np.interp(e+.5, d, c[:, j])-np.interp(e-.5, d, c[:, j]) for j in (0, 1)]); g_ /= max(np.linalg.norm(g_), 1e-6); p = p+np.array([-g_[1], g_[0]])*(w+.05)*(1 if k % 2 else -1)
            if p[1] > 80 or 21 < p[1] < 32 and p[0] > 0 or BUILTP.contains(Point(*p)) or any(np.hypot(*(p-q)) < 5 for q in have) or any(np.hypot(p[0]-a, p[1]-b) < 3.5 for a, b, _ in SPOTS.values()): continue
            have.append(p); y = float(land(*p)); O = V(p[0], y, p[1]); P += rod(O-[0, .2, 0], O+[0, 2.9, 0], .05, STEEL2, 5)+rod(O, O+[0, .35, 0], .11, STEEL2, 6)+place(lathe([(.24, 3.32), (.30, 3.35), (.05, 3.62)], STEEL2, .025, 6), O); GLOW.append(place(lathe([(.12, 2.9), (.22, 3.3)], '#FFC861', 0, 6), O))
    add('Streetlamps', P)
def pipes(info):                               # one main behind every row of houses, down into the ground where a street or a wall is in the way
    P = []; nogo = None
    for i, row in enumerate(ROWS):
        p = []
        for k in row: h = HIVES[k]; a = np.radians(h[2]); b = 2.2*h[6]+.55; p.append(V(h[0]-np.sin(a)*b, 0, h[1]-np.cos(a)*b))
        e0, e1 = unit(p[0]-p[1])*3., unit(p[-1]-p[-2])*3.; raw = bend([p[0]+e0]+p+[p[-1]+e1], 1.6, 5); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(raw, axis=0), axis=1))]; n = max(6, int(d[-1]/.7)); Q = np.c_[[np.interp(np.linspace(0, d[-1], n), d, raw[:, e]) for e in range(3)]].T; under = np.array([nogo.contains(Point(q[0], q[2])) for q in Q]); under[[0, 1, -1, -2]] = True; dep = np.where(under, -.75, .46); Q[:, 1] = land(Q[:, 0], Q[:, 2])+dep
        s = np.gradient(Q, axis=0); s /= np.maximum(np.linalg.norm(s, axis=1, keepdims=True), .1); side = np.c_[-s[:, 2], 0*s[:, 0], s[:, 0]]; col = ACC[KINDS[i % 8]][0]
        if (~under).sum() < 4: continue
        P += pipe(Q+side*.17, .17, PLASTER, .035, 8, flange=range(3, n-1, 5), band=[(e, col) for e in range(4, n-1, 5)])+pipe(Q-side*.20-[0, .03, 0], .11, COPPER, .03, 6, flange=range(2, n-1, 6))
        for e in range(1, n-1, 3):
            if not under[e]: P += rod(Q[e]+side[e]*.42-[0, .24, 0], Q[e]-side[e]*.42-[0, .24, 0], .06, STEEL2, 4)+rod(Q[e]+[0, -.24, 0], Q[e]-[0, .95, 0], .09, CONC, 5)
        for c in np.linspace(1, n-1.01, n*4):
            m = int(c)
            if under[m] or np.sin(c*.55+i) < .1: continue
            q = Q[m]+(Q[m+1]-Q[m])*(c-m)+side[m]*rng.uniform(-.4, .4)+V(0, rng.uniform(.02, .24), 0); aa = rng.uniform(0, 6.3); dd = V(np.cos(aa), .25, np.sin(aa))*rng.uniform(.2, .36); w = V(-dd[2], 0, dd[0])*.42; tt = np.array([(0, 1, 2), (0, 2, 3)]); P.append((np.array([q, q+dd*.5+w, q+dd, q+dd*.5-w]), np.vstack([tt, tt[:, ::-1]]), ('#4C6A35', '#64803E', '#7C9448')[m % 3], False))
    # the flue: from the boiler hall to the stack
    h = HALLS[0]; a = np.radians(h[2]); u, w = .50, .30; p = V(h[0]+u*h[3]*np.cos(a)-w*h[5]*np.sin(a), 0, h[1]-u*h[3]*np.sin(a)-w*h[5]*np.cos(a)); y0 = float(halltop(p[0], p[2])); yc = float(land(*CHIM)); yy = max(y0+1.7, yc+4.5); q = bend([p+[0, y0-.4, 0], p+[0, yy, 0], V(CHIM[0], yy, CHIM[1])], 1.4, 7); P += pipe(q, .75, GALV, .06, 14, flange=[1, 9, 10], band=[(8, '#B4502E')])
    for e in (.35, .7): c = p*(1-e)+V(CHIM[0], 0, CHIM[1])*e; g_ = float(surf(c[0], c[2])); P += [r for m in (-.6, .6) for r in rod((c[0]+m, g_-.3, c[2]), (c[0]+m*.7, yy-.6, c[2]), .10, STEEL, 5)]
    add('Pipes', P)
def ropeway():
    """The harvest line. In the flower fields the workers fill the tubs; they ride up over the lower town and tip their
    nectar into the hopper at the repository; the empty tubs come back down the other side."""
    A, B = V(STA_LOW[0], 0, STA_LOW[1]), V(STA_TOP[0], 0, STA_TOP[1]); u = ROPE_D; sd = V(-u[2], 0, u[0]); Ls = float(np.linalg.norm(B-A)); rw = 1.25; yaw = float(np.degrees(np.arctan2(u[0], u[2]))); gl, gt = float(land(*STA_LOW)), float(land(*STA_TOP)); sup = [(0., gl+5.3)]+[(t, float(land(*(A+u*Ls*t)[[0, 2]]))+15.) for t in PYLONS]+[(1., gt+12.2)]
    ts, hs = np.array([q[0] for q in sup]), np.array([q[1] for q in sup]); base_y = lambda t: float(np.interp(t, ts, hs)-(lambda k: 9.*(t-ts[k])*(ts[k+1]-t)*(ts[k+1]-ts[k])*2.2)(min(max(int(np.searchsorted(ts, t, 'right'))-1, 0), len(ts)-2)))
    half = np.pi*rw; tot = 2*Ls+2*half
    def at(f):                                 # place and heading along the endless cable; the way up is on the +sd side
        s = (f % 1)*tot
        if s < Ls: t = s/Ls; p = A+u*s+sd*rw; return V(p[0], base_y(t), p[2]), yaw
        s -= Ls
        if s < half: a = s/rw; p = B+sd*rw*np.cos(a)+u*rw*np.sin(a); return V(p[0], hs[-1], p[2]), yaw+np.degrees(a)*TURN
        s -= half
        if s < Ls: t = 1-s/Ls; p = B-u*s-sd*rw; return V(p[0], base_y(t), p[2]), yaw+180*TURN
        s -= Ls; a = s/rw; p = A-sd*rw*np.cos(a)-u*rw*np.sin(a); return V(p[0], hs[0], p[2]), yaw+(180+np.degrees(a))*TURN
    TURN = 1 if np.cross(V(u[0], 0, u[2]), -sd)[1] > 0 else -1; P = []
    for t, yt in sup[1:-1]:                    # pylons
        p = A+u*Ls*t; g = float(surf(p[0], p[2])); O = []; h = yt-g
        for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)): O += rod((sx*.85, -.5, sz*.85), (sx*.24, h, sz*.24), .08, STEEL, 4)
        for k in range(7):
            ya, yb = h*k/7, h*(k+1)/7; ra, rb = .85-.61*k/7, .85-.61*(k+1)/7; m = (-1)**k
            for (x0, z0), (x1, z1) in (((-m, 1), (m, 1)), ((m, -1), (-m, -1)), ((1, m), (1, -m)), ((-1, -m), (-1, m))): O += rod((x0*ra, ya, z0*ra), (x1*rb, yb, z1*rb), .04, STEEL, 3)
        O += block((0, .05, 0), (1.15, .35, 1.15), CONC, .06)+block((0, h+.05, 0), (1.6, .13, .22), STEEL2, .05)+[q for m in (-rw, rw) for q in lathe([(.0, h-.22), (.28, h-.22), (.28, h-.08), (0, h-.08)], '#C98A2B', .03, 12, (m, 0, 0))]; O = place(O, (p[0], g, p[2]), yaw); P += O; cast(O[0][0], g)
    for a, b in ((0, Ls/tot), (.5, .5+Ls/tot)): P += [(v, t, INK, False) for v, _, t, _, _ in ink(np.array([at(f)[0] for f in np.linspace(a+1e-6, b-1e-6, 70)]), .035)]
    add('Ropeway', P); g0 = len(GLOW)
    def shelter(yl):                           # bullwheel, beam and roof, shared by both ends; local z points up the line
        O = [q for sx in (-2.7, 2.7) for sz in (-2.6, 2.6) for q in rod((sx, -.6 if yl < 7 else yl-3.6, sz), (sx, yl+1.5, sz), .13, '#5B4636', 6)]+[q for sz in (-2.6, 0, 2.6) for q in rod((-2.7, yl+1.35, sz), (2.7, yl+1.35, sz), .11, '#5B4636', 5)]+[q for sx in (-2.7, 2.7) for q in rod((sx, yl+1.4, -2.6), (sx, yl+1.4, 2.6), .11, '#5B4636', 5)]
        O += [(v, t, STEEL2, False) for v, _, t, _, _ in ink(np.array([(rw*np.cos(a), yl+.02, rw*np.sin(a)) for a in np.linspace(0, 2*np.pi, 28, endpoint=False)]), .10, True)]+[q for a in np.arange(3)*np.pi/3 for q in rod((-rw*np.cos(a), yl+.02, -rw*np.sin(a)), (rw*np.cos(a), yl+.02, rw*np.sin(a)), .05, STEEL2, 4)]+rod((0, yl-.15, 0), (0, yl+1.35, 0), .12, STEEL, 8); return O+pitched(3.2, 3.2, yl+1.5, 1.9, TILE_R[1] if yl < 7 else TILE_R[0], PLASTER, False)
    # below: the loading dock among the flowers
    yl = hs[0]-gl; dk = yl-2.62; O = shelter(yl)+block((0, dk/2-.3, -.2), (2.45, dk/2+.3, 2.2), PLASTER, .08, .05)+block((0, dk-.03, -.2), (3.3, .11, 2.9), '#8A6A4E', .04, .04)+block((0, 1.5, -4.6), (2.9, 2.4, 1.5), PLASTER, .1, .06)+place(pitched(3.2, 1.8, 3.9, 1.5, TILE_R[1], PLASTER, False), (0, 0, -4.6)); fr = lambda sg, zz0: (lambda v, zz: eu(y=sg).apply(np.c_[v, np.full(len(v), zz0+zz)])); O += tiles(fr(0, 2.0), -2.3, .1, 2.3, dk-.2, ('#C98A2B', '#33343D'), .27, .01, .7)
    bk = lambda v, zz: eu(y=180).apply(np.c_[v, np.full(len(v), 6.1+zz)]); O += tiles(bk, -2.7, -.4, 2.7, 1.0, ('#3E7563', '#33343D'), .27, .01, .7)+[w for e in (-1.7, 0, 1.7) for w in window(bk, e, 2.3, .52, .75, 1., arch=.4, blink=False)]
    for sg, m in ((90, 1), (270, -1)): sp = lambda v, zz, sg=sg: eu(y=sg).apply(np.c_[v, np.full(len(v), 2.9+zz)]); O += [w for e in (4.0*m, 5.2*m) for w in window(sp, e, 1.9, .36, .6, 1., blink=False)]
    for q, (xx, zz) in enumerate(((2.75, .9), (2.8, -.1), (2.75, 1.8), (-2.75, .4), (-2.8, 1.5), (-2.75, -1.0))): O += boxy((xx, dk+.40, zz), (.34, .30, .40), COPPER, w=.03, edge=.02)+draw(rect(-.26, -.32, .26, .32), .36, '#F2B53A', lambda v, z_, xx=xx, zz=zz, dk=dk: np.c_[v[:, 0]+xx, np.full(len(v), dk+.40+z_), zz-v[:, 1]], 9)
    for k in range(5): O += boxy((3.3+k*.42+.2, dk-.25-k*.46, 1.6), (.24, .06, .8), '#8A6A4E', w=.025, edge=.012)
    O += label('harvest', yl+.95, fr(0, 2.78), 1.0); O = place(O, (0, 0, 0)); add('Stationlow', O, (A[0], gl, A[2]), yaw); GLOW[g0:] = [place(q, (A[0], gl, A[2]), yaw) for q in GLOW[g0:]]; cast(np.vstack([v for v, *_ in place(O, (A[0], gl, A[2]), yaw)]), gl); g0 = len(GLOW)
    # above: the head house at the repository, a hopper under the turning tubs, and a chute through the wall
    yl = hs[-1]-gt; dk = yl-3.5; O = shelter(yl)+block((0, dk, -.4), (3.1, .12, 2.6), '#7D868B', .04, .045)+rail([(-3.0, dk+.1, -2.9), (-3.0, dk+.1, 2.1)], .8)+rail([(3.0, dk+.1, -2.9), (3.0, dk+.1, 2.1)], .8)
    for sx in (-2.5, 2.5):
        for sz in (-2.4, 2.0): O += rod((sx, -.8, sz), (sx, dk, sz), .16, STEEL, 6)
    for k in range(4):
        ya, yb, m = dk*k/4, dk*(k+1)/4, (-1)**k
        for a_, b_ in (((-2.5*m, ya, -2.4), (2.5*m, yb, -2.4)), ((-2.5*m, ya, 2.0), (2.5*m, yb, 2.0)), ((-2.5, ya, -2.4*m), (-2.5, yb, 2.0*m)), ((2.5, ya, -2.4*m), (2.5, yb, 2.0*m))): O += rod(a_, b_, .06, STEEL, 4)
        O += [q for a_, b_ in (((-2.5, yb, -2.4), (2.5, yb, -2.4)), ((-2.5, yb, -2.4), (-2.5, yb, 2.0)), ((2.5, yb, -2.4), (2.5, yb, 2.0))) for q in rod(a_, b_, .06, STEEL, 4)]
    O += lathe([(.35, dk-1.7), (1.05, dk-.2), (1.15, dk+.55), (1.22, dk+.6), (1.05, dk+.6), (.95, dk+.2)], COPPER, .05, 16, (0, 0, 1.35))+draw(Point(0, 0).buffer(1.0, quad_segs=6), dk+.32, '#F2B53A', lambda v, zz: np.c_[v[:, 0], np.full(len(v), zz), 1.35-v[:, 1]], 9)
    S_ = eu(y=-yaw).apply(V(COOL[0], 0, COOL[1])-V(B[0], 0, B[2])); q = bend([V(0, dk-1.5, 1.35), V(0, dk-2.6, 1.35), S_*.72+V(0, dk-4.4, 0)], .8, 5); O += pipe(q, .42, COPPER, .05, 12, flange=[1, 7], band=[(6, '#C98A2B')])+ladder((-2.75, .1, -.6), dk, eu(y=-90))
    add('Stationtop', O, (B[0], gt, B[2]), yaw); GLOW[g0:] = [place(w, (B[0], gt, B[2]), yaw) for w in GLOW[g0:]]; cast(np.vstack([v for v, *_ in place(O, (B[0], gt, B[2]), yaw)]), gt)
    K[0] = 1.; tub = rod((0, 0, 0), (0, -1.0, 0), .04, STEEL2, 4)+rod((0, -1.0, -.6), (0, -1.0, .6), .045, STEEL2, 4)+rod((0, -1, -.6), (0, -1.7, -.6), .035, STEEL2, 4)+rod((0, -1, .6), (0, -1.7, .6), .035, STEEL2, 4)+block((0, -1.85, 0), (.50, .42, .72), COPPER, .08, .04)+block((0, -1.44, 0), (.55, .05, .77), STEEL2, .04, .03)+draw(rect(-.42, -.64, .42, .64), -1.385, NIGHT, lambda v, zz: np.c_[v[:, 0], np.full(len(v), zz), -v[:, 1]], 9)+draw(hexagon(0, 0, .27), .02, '#C98A2B', lambda v, zz: np.c_[np.full(len(v), .50+zz), v[:, 1]-1.85, -v[:, 0]])+draw(hexagon(0, 0, .27), .02, '#C98A2B', lambda v, zz: np.c_[np.full(len(v), -.50-zz), v[:, 1]-1.85, v[:, 0]])
    EMIT.update(('#E8A52C', '#F6CB5E')); load = lathe([(.02, .30), (.22, .24), (.38, .08), (.44, -.08)], '#E8A52C', .035, 12)+lathe([(.02, .315), (.16, .27)], '#F6CB5E', 0, 12); load = [(v*[1, 1, 1.5]+[0, -1.38, 0], t, c, o) for v, t, c, o in load]; N = 12; step = 2/N
    for k in range(N):
        f = lambda t, k=k: k/N+step*t; full = lambda t, f=f: (Ls+half*.5)/tot > (f(t) % 1) or (f(t) % 1) > 1-half*.5/tot
        add(f'Tub{k+1:02d}', tub, at(f(0))[0], path=lambda t, f=f: at(f(t))[0], turn=lambda t, f=f, k=k: eu(y=at(f(t))[1])*eu(x=2.5*np.sin(2*np.pi*(2*t+k*.3)))); add(f'Tubload{k+1:02d}', load, (0, 0, 0), parent=f'Tub{k+1:02d}', show=full)
def label(txt, y, put, s=1.):                  # an enamel sign with any word on it
    g = text(txt, .62*s); x0, _, x1, _ = g.bounds; w = (x1-x0)/2+.26; q = rect(-w, y-.40*s, w, y+.40*s, .07); return draw(q.buffer(.045), .0, INK, put, 9)+draw(q, .014, '#2B3440', put, 9)+draw(q.buffer(-.05).difference(q.buffer(-.075)), .022, '#E6DCC6', put, 9)+draw(AF.translate(g, 0, y), .028, '#F2EAD8', put, 9)

# ---------- the big plant behind the tree ----------
def works():
    x, z = CHIM; y = float(land(x, z)); P = []; hh = 39.
    prof = [(2.7, -2), (2.5, 1.5), (2.05, 6), (1.75, 14), (1.55, 22), (1.45, hh-7)]; P += lathe([(np.interp(q, [p[1] for p in prof], [p[0] for p in prof]), q) for q in np.linspace(-2, hh-1.5, 26)], PLASTER, .09, 24); rr = lambda q: float(np.interp(q, [p[1] for p in prof], [p[0] for p in prof])); g0 = len(GLOW)
    T = {}                                     # a ribbon of glazed tiles climbs the shaft
    for k in range(230):
        yy = 1.5+k*.135; r = rr(yy)
        for e in range(-3, 4):
            th = k*.13+e*.19; q = np.array([((r+.05)*np.sin(th+u), yy+w+e*.12, (r+.05)*np.cos(th+u)) for u, w in ((0, 0), (.165, 0), (.165, .42), (0, .42))])
            if (k % 3 == 0) and not (abs(e) == 3 and rng.uniform() < .5): T.setdefault(['#2F6480', '#33343D', '#C98A2B', '#B4502E'][(k//3+e) % 4 if abs(e) < 3 else 1], []).append(q)
    P += [(np.vstack(q), np.vstack([np.array([(0, 1, 2), (0, 2, 3)])+4*k for k in range(len(q))]), c, False) for c, q in T.items()]
    for yy, out in ((13, 1.1), (24, 1.0)): r = rr(yy); P += lathe([(r, yy-.1), (r+out, yy-.02), (r+out, yy+.1), (r, yy+.1)], STEEL, .04, 24); P += rail([((r+out-.08)*np.sin(q), yy+.1, (r+out-.08)*np.cos(q)) for q in np.linspace(0, 2*np.pi, 17)], .8)
    gy = hh-10.6; P += lathe([(1.5, gy-1.3), (2.9, gy-.35), (3.05, gy-.2), (3.05, gy+.05), (1.5, gy+.05)], STEEL2, .07, 24); P += rail([(2.92*np.sin(q), gy+.05, 2.92*np.cos(q)) for q in np.linspace(0, 2*np.pi, 21)], .75)         # gallery
    P += lathe([(2.15, gy), (2.15, gy+1.5)], '#33343D', .06, 24)
    for k in range(12): Rr = eu(y=30*k); put = lambda v, zz, Rr=Rr: Rr.apply(np.c_[v[:, 0], v[:, 1]+gy+.78, np.full(len(v), 2.15*np.cos(np.pi/24)+zz)]); P += draw(hexagon(0, 0, .44), .03, INK, put, 9); GLOW.append(draw(hexagon(0, 0, .37), .045, '#FFC861', put, 9))
    # the Goldhaube: a stiff brocade band, a full gathered bonnet, a collar and the knob, all in gold leaf
    G1, G2, G3 = '#DDA02B', '#F3C552', '#B87A1E'; b0 = gy+1.5; ribs = 16; ka = 96; EMIT.update((G1, G2, G3)); prof = [(2.30, 0), (2.62, .10), (2.66, .62), (2.46, .78), (2.95, 1.25), (3.42, 2.05), (3.55, 2.95), (3.30, 3.85), (2.70, 4.65), (2.05, 5.15), (1.78, 5.45), (1.95, 5.62), (1.95, 5.85), (1.70, 5.98)]
    pr = np.array([[np.interp(e, np.linspace(0, 1, len(prof)), [p[k] for p in prof]) for k in (0, 1)] for e in np.linspace(0, 1, 40)]); a_ = np.arange(ka)*2*np.pi/ka; fold = .5+.5*np.cos(a_*ribs); amp = np.array([.20*np.clip((h_-.9)/.6, 0, 1)*np.clip((5.2-h_)/.9, 0, 1) for _, h_ in pr]); rad_ = pr[:, :1]*(1-amp[:, None]*.55*(1-fold)**1.5); vb = np.stack([rad_*np.sin(a_), np.repeat(pr[:, 1:]+b0, ka, 1), rad_*np.cos(a_)], -1); nm = V(np.sin(0), 0, 1); sun_ = np.degrees(np.arctan2(L_[0], L_[2])); G = {}
    for i_ in range(39):
        for j_ in range(ka):
            q_ = [vb[i_, j_], vb[i_, (j_+1) % ka], vb[i_+1, (j_+1) % ka], vb[i_+1, j_]]; f_ = np.cross(q_[1]-q_[0], q_[3]-q_[0]); f_ = f_/max(np.linalg.norm(f_), 1e-9); d_ = f_@L_; tone = G2 if d_ > .80 else G1 if d_ > .12 else G3; G.setdefault(tone, []).append(q_)
    P += [(np.array(q).reshape(-1, 3), np.vstack([np.array([(0, 1, 2), (0, 2, 3)])+4*k for k in range(len(q))]), c, False) for c, q in G.items()]; hull = lathe([(p+.0, q+b0) for p, q in prof], INK, .085, 48); P += [q for q in hull if q[3]]
    for k in range(ribs): t_ = (k+.5)*2*np.pi/ribs; m_ = [(rad_[i_].min()*np.sin(t_)*1.012, pr[i_, 1]+b0, rad_[i_].min()*np.cos(t_)*1.012) for i_ in range(12, 34)]; P += [(v_, t, '#6B4212', False) for v_, _, t, _, _ in ink(m_, .035)]          # the gathers
    for k in range(20): Rr = eu(y=18*k); put = lambda v, zz, Rr=Rr: Rr.apply(np.c_[v[:, 0], v[:, 1]+b0+.36, np.full(len(v), 2.63+zz)]); P += draw(hexagon(0, 0, .22), .03, '#6B4212', put, 9)+draw(hexagon(0, 0, .15), .045, G2, put, 9)               # brocade: a row of cells
    hh = b0+8.1
    P += lathe([(1.45, hh-2.3), (1.45, hh-.6), (1.75, hh-.45), (1.75, hh), (1.3, hh), (1.3, hh-1)], STEEL2, .08, 24); P += ladder((0, 2, 2.35), 11, eu(x=-4)); GLOW[g0:] = [place(q, (x, y, z)) for q in GLOW[g0:]]; add('Chimney', P, (x, y, z)); steam((x, y+hh, z), 1.9, 9, 13, 14); lamp = draw(Point(0, 0).buffer(.3), 0, '#E4553B', lambda v, zz: np.c_[v, 0*v[:, 0]+1.8]); LAMPS['a'].append(place(lamp, (x, y+hh-.9, z))); cast(np.vstack([v for v, *_ in P])+[x, y, z], y)
    gasometer('Repository', *COOL, 1., 'repository')
def drawn_steam():                             # puffs, cut out and two-toned like the clouds
    def puff(n, h, seed):
        r = np.random.default_rng(seed); B = [(V(0, 0, 0), .52)]+[(unit(r.normal(size=3)*[1.2, .8, 1])*r.uniform(.40, .62), r.uniform(.20, .38)) for _ in range(n)]
        def f(p):
            d = None
            for c, q in B: e = np.linalg.norm(p-c, axis=-1)-q; d = e if d is None else su(d, e, .05)
            return d
        return shape(f, (-1.1, -1.1, -1.1), (1.1, 1.1, 1.1), h, '#F1EADB', '#9CA3A8', .022, 0)
    small, big, k = [lighten(puff(8, .19, e), .35) for e in (1, 2)], [lighten(puff(17, .12, e), .5) for e in (3, 4)], 0
    for p, s, n, rise, drift in STACKS:
        for j in range(n):
            k += 1; ph = j/n+k*.037; u = lambda t, ph=ph: (t+ph) % 1; n_ = 1 if s > 1 else 2; q = lambda t, u=u, n_=n_: (u(t)*n_) % 1 if n_ > 1 else u(t)
            add(f'Steam{k:03d}', (big if s > 1 else small)[k % 2], p, 0, path=lambda t, q=q, p=p, rise=rise, drift=drift, k=k: p+V(drift*q(t)**1.5+.12*np.sin(k), rise*q(t)**.85, .15*np.cos(k*2)-drift*.15*q(t)), size=lambda t, q=q, s=s: float(s*(.45+1.5*q(t))*min(1, (1-q(t))*3.2)*min(1, q(t)*14+.15)))
PARTC = dict(near='#C98A2B', west='#2F6480', east='#A8653B')
def farm():
    info = [hive(i, h[0], h[1], h[2], h[4], h[6]) for i, h in enumerate(HIVES)]; [hall(i, h) for i, h in enumerate(HALLS)]; works(); watertower(); square(); pipes(info); ropeway(); add('Glow', [q for g in GLOW for q in g])
    for k, on in (('a', lambda t: int(t*96)//12 % 8 < 6), ('b', lambda t: int(t*96)//16 % 6 not in (2, 3)), ('c', lambda t: int(t*96)//24 % 4 != 1)): add('Windows-'+k, [q for g in LEDS[k] for q in g], show=on)
    for k, on in (('a', lambda t: int(t*96)//4 % 6 < 4), ('b', lambda t: int(t*96)//3 % 8 not in (2, 5)), ('c', lambda t: int(t*96)//6 % 4 != 1)): add('Lamps-'+k, [q for g in LAMPS[k] for q in g], show=on)
    bl = Polygon([(.10, .06), (.30, .22), (.95, .30), (1., .02), (.55, -.10), (.15, -.08)]); blades = unary_union([AF.rotate(bl, 72*k, origin=(0, 0)) for k in range(5)]+[Point(0, 0).buffer(.2, quad_segs=4)]).simplify(.01); F = flat(blades.buffer(.035), 0, INK)+flat(blades, .02, '#C6CBC9')
    for k, (R, p, r) in enumerate(FANS): add(f'Fan{k+1:02d}', place(F, s=r), p, frame=R, turn=lambda t, k=k: eu(z=-360*(4+k % 3)*t))
    gw = C.gearshape(1., .0, 16).difference(Point(0, 0).buffer(.62)).union(unary_union([AF.rotate(rect(-.07, 0, .07, .7), 72*k, origin=(0, 0)) for k in range(5)]+[Point(0, 0).buffer(.2)]))
    for k, (R, p, r, col) in enumerate(COGS): add(f'Cog{k+1}', place(flat(gw.buffer(.03), 0, INK)+flat(gw.buffer(-.012), .02, col), s=r), p, frame=R, turn=lambda t, k=k: eu(z=360*(1 if k % 2 == 0 else -2)*t))
    gz = unary_union([C.gearshape(1., .0, 14)]).difference(Point(0, 0).buffer(.70)).union(unary_union([AF.rotate(rect(-.05, 0, .05, .75), 60*k, origin=(0, 0)) for k in range(6)]+[Point(0, 0).buffer(.2)])); G = flat(gz.buffer(.02), 0, INK)+flat(gz.buffer(-.012), .003, '#8E5A35')
    for k, (R, p, r) in enumerate(ROTORS): add(f'Rotor{k+1}', place(G, s=r), p, frame=R, turn=lambda t, k=k: eu(z=-360*(2 if k % 2 else -1)*t))
    drawn_steam(); return info

# ---------- the tree, with the home inside ----------
TX, TZ = 0., -4.
def trunk(p):
    x, y, z = p[..., 0]-TX, p[..., 1], p[..., 2]-TZ; a = np.arctan2(z, x); yy = np.maximum(y, -.5)
    r = np.interp(yy, [0, 3, 7, 11, 15, 20], [6.9, 6.5, 6.0, 4.6, 3.6, 2.2])+np.exp(-yy/1.35)*(1.5+1.25*np.cos(5*a+1.2))+.16*np.sin(9*a+yy*.5)
    d = (np.hypot(x, z)-r)*.78; d = np.maximum(d, np.maximum(y-20, -1.6-y))
    for pts, ra in ((((0, 11.5, -4), (-6, 14.4, -2.6), (-12.5, 15.2, -.4), (-17.5, 16.2, .8)), (2.2, 1.5, 1.05, .6)), (((0, 12.5, -4), (6, 17, -4.5), (11, 20, -5)), (2.2, 1.5, .8)), (((0, 15, -4), (-4, 20, -6), (-7, 24, -7)), (2.2, 1.4, .8)), (((0, 15, -4), (3, 21, -3), (4, 25, -3)), (2, 1.4, .7))):
        d = su(d, C.tube(p, [V(*q) for q in pts], ra, .6), 1.1)
    return d
def room(p):
    q = abs(p-V(0, 3.05, -4.1))-(V(4.75, 3.35, 3.75)-1.5); return np.linalg.norm(np.maximum(q, 0), axis=-1)+np.minimum(q.max(-1), 0)-1.5
def doorway(p):                                # an arch through the front of the trunk
    x, y = p[..., 0]+.10*np.sin(p[..., 1]*1.3), p[..., 1]; d = np.where(y > 2.5, np.hypot(x/1.0, y-2.5)-2.75, np.maximum(abs(x)-2.75, .0-y)); return np.maximum(d, -2.5-p[..., 2])
hollow = lambda p: su(room(p), doorway(p), .35)
def tree():
    f = lambda p: -su(-trunk(p), hollow(p), .22); v, n, t = mesh(f, V(-20, -1.6, -14), V(13.5, 26, 6.5), .31)
    out = trunk(v); g = np.where(v[:, 1] < 9, out+.17, 9); v2, n2, IN, OUTER = split(v, n, t, g); rim = np.where(v2[:, 1] < 9, abs(trunk(v2)+.10)-.42, 9)
    v2, n2, RIM, IN2 = split(v2, n2, IN, np.where(v2[:, 2] > .4, rim, 9)); use = lambda t: (lambda u, k: (v2[u], k.reshape(-1, 3)))(*np.unique(t, return_inverse=True))
    k = np.clip(f(v+n*1.2)/1.2*1.1, .25, 1)[:, None]
    parts = [(*use(OUTER), '#8C6B4E', False), (*use(IN2), '#54392B', False), (*use(RIM), '#C4A277', False), (v+n*.07*(1+.18*noise(v))[:, None]*k, t[:, ::-1], BARK, True)]
    def bark(a, y0, y1, w, wob):               # a drawn line in the bark
        ys = np.linspace(y0, y1, 14); q = []
        for y in ys:
            aa = a+wob*np.sin(y*1.1+a*5); d = V(np.cos(aa), 0, np.sin(aa)); s = np.linspace(1.5, 12, 500)[:, None]; P = V(TX, y, TZ)+d*s; i = np.nonzero(trunk(P) > 0)[0]; q.append(P[i[0]] if len(i) else P[-1])
        q = np.array(q); return [] if (doorway(q) < .9).any() else [(a_, t_, BARK, False) for a_, _, t_, _, _ in ink(q, w)]
    for a in np.linspace(0, 2*np.pi, 40, endpoint=False):
        y0 = rng.uniform(.8, 7); parts += bark(a+rng.uniform(-.1, .1), y0, y0+rng.uniform(1.4, 4.2), .04, .07)
        if rng.uniform() < .6: y0 = rng.uniform(7.5, 9.5); parts += bark(a+.1, y0, y0+rng.uniform(1, 2.8), .035, .05)
    def on_trunk(a0, y0):                      # drawings follow the bark
        def put(v, z):
            th = np.radians(a0)+v[:, 0]/6.; d = np.c_[np.sin(th), 0*th, np.cos(th)]; s = np.linspace(2.5, 11, 420); o = np.c_[np.full(len(v), TX), y0+v[:, 1], np.full(len(v), TZ)]; P = o[:, None]+d[:, None]*s[None, :, None]; k = (trunk(P.reshape(-1, 3)).reshape(len(v), -1) > 0).argmax(1); return o+d*(s[k]+.12+z)[:, None]
        return put
    for a0, y0, w, h in ((-33, 8.0, .55, .8), (43, 5.4, .5, .75), (-3, 10.6, .5, .7), (-62, 5.0, .6, .9), (60, 4.7, .7, .8), (74, 10.6, .5, .6), (-86, 10.8, .55, .7), (30, 11., .5, .7), (150, 5, .7, .8), (205, 7, .6, .6)): parts += window(on_trunk(a0, y0), 0, 0, w, h, 1., blink=False)
    pts = [(-2.75, y) for y in np.arange(.5, 2.5, .36)]+[(-2.75*np.cos(q), 2.5+2.75*np.sin(q)) for q in np.linspace(0, np.pi, 25)]+[(2.75, y) for y in np.arange(2.3, .4, -.36)]
    def front(x, y): s = np.linspace(1.2, 6.5, 500); P = np.c_[np.full(500, x), np.full(500, y), s]; return s[(trunk(P) > 0).argmax()]+.10
    for i, (x, y) in enumerate(pts):           # broken tiles set round the door, no two alike
        c = V(0, min(y, 2.5), 0); d = unit(V(x, y, 0)-c); e = V(-d[1], d[0], 0); m = V(x, y, 0)+d*(.62+.12*np.sin(i*1.7)); a, b = rng.uniform(.12, .165), rng.uniform(.13, .23); q = [m+e*a*sx*rng.uniform(.85, 1.1)+d*b*sy*rng.uniform(.8, 1.1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for g_, z_, col in ((1.28, 0, INK), (1., .03, PAL[(i*3+i//4) % len(PAL)])): v = np.array([V(*(m+(k-m)*g_)[:2], 0) for k in q]); v[:, 2] = [front(*k[:2])+z_ for k in v]; t = np.array([(0, 1, 2), (0, 2, 3)]); n_ = np.cross(v[1]-v[0], v[2]-v[0]); parts.append((v, t if n_[2] > 0 else t[:, ::-1], col, False))
    # a steel gallery round the trunk, and the mains that go in at the roots
    ang = np.radians(np.linspace(-118, 118, 34)); rin, rout = 5.75, 7.6; cen = V(TX, 8.55, TZ); ringp = lambda r_, y_: np.c_[np.sin(ang)*r_, 0*ang+y_, np.cos(ang)*r_]+cen; A_, B_ = ringp(rin, 0), ringp(rout, 0); k = np.arange(33); f = np.vstack([np.c_[k, k+34, k+35], np.c_[k, k+35, k+1]])
    parts += [(np.vstack([A_, B_]), f, '#7D868B', False), (np.vstack([A_, B_])-[0, .16, 0], f[:, ::-1], shade('#7D868B'), False), (np.vstack([B_, B_-[0, .16, 0]]), np.vstack([f, f[:, ::-1]]), '#C98A2B', False)]; parts += [(q[0], q[2], INK, False) for e in (0, -.16) for q in ink(B_+[0, e, 0], .035)]+rail(ringp(rout-.1, 0)[::2], .8, STEEL2, .9)
    for q in range(1, 33, 4): d = V(np.sin(ang[q]), 0, np.cos(ang[q])); parts += rod(cen+d*(rout-.2)-[0, .1, 0], cen+d*5.3-[0, 1.7, 0], .08, STEEL2, 4)
    for m, col in ((-1, '#2F6480'), (1, '#8C3B3A')):
        for e, r_ in ((0, .42), (1.05, .28)): q = bend([(m*(4.4+e*1.2), 8.1-e*2.2, -3.0+e), (m*(8.6+e*.3), 7.4-e*2.2, -2.4+e), (m*(8.6+e*.3), 1.0, -2.4+e), (m*(9.4+e*.3), .55, -1.2+e), (m*15.5, .25, 1.4+e), (m*16.6, -1.6, 1.8+e)], .8, 5); parts += pipe(q, r_, PLASTER if e == 0 else COPPER, .045, 10, flange=[2, 9, len(q)-9], band=[(7, col), (len(q)-12, col)])
        parts += wheel((m*8.6, 3.2, -1.96), eu(), .34, col)
    add('Tree', parts); cast(np.array([(sx*5.5, y_, -4+sz*5.5) for sx in (-1, 1) for sz in (-1, 1) for y_ in (0, 14)], float), 0)
    def crown(name, balls, col, bumps, seed, dabs):
        r = np.random.default_rng(seed); q = [(V(*c), s) for c, s in balls]
        for c, s in list(q):
            for _ in range(bumps): d = unit(r.normal(size=3)*[1, .75, 1]); q.append((c+d*s*.84, s*r.uniform(.22, .40)))
        f = lambda p: _union(p, q)+.20*np.sin(p[..., 0]*1.9+1)*np.sin(p[..., 1]*2.1)*np.sin(p[..., 2]*1.8+2)+.10*np.sin(p[..., 0]*4.1)*np.sin(p[..., 1]*4.4+1)*np.sin(p[..., 2]*3.9); lo = np.min([c-s*1.3 for c, s in q], 0); hi = np.max([c+s*1.3 for c, s in q], 0); parts = shape(f, lo, hi, .56, col, LEAF, .085, 1.4)
        v, n = parts[0][0], None; ix = r.choice(len(v), dabs, replace=False); n = C.grad(f, v[ix]); star = Polygon([(-.55, .02), (-.30, .20), (-.05, .12), (.10, .34), (.34, .26), (.30, .05), (.58, -.06), (.36, -.24), (.12, -.14), (-.06, -.32), (-.30, -.20)]); sv, st, *_ = flat(star, 0, col)[0]; G = {}
        for p, m in zip(v[ix], n):             # leaves, painted in clumps: light on light, dark in the shade
            g_ = m@L_; tone = mixc(col, '#D9C46A', .30) if g_ > .55 else mixc(col, '#2A3A28', .28) if g_ > .10 else shade(mixc(col, '#A9BE72', .35)) if g_ > -.35 else shade(mixc(col, '#1F2A22', .3)); e = r.uniform(.45, 1.15); R = C.align(V(0, 0, 1), m)*eu(z=r.uniform(0, 360)); G.setdefault(tone, []).append((R.apply(sv*e)+p+m*.10, st))
        LEAFS.extend((np.vstack([a for a, _ in w]), np.vstack([b+k*len(sv) for k, (_, b) in enumerate(w)]), c, False) for c, w in G.items()); add(name, parts)
        for c, s in balls: a = np.arange(16)*np.pi/8; p = V(*c); g0 = float(land(p[0]+8, p[2]-10)); o = p[[0, 2]]-L_[[0, 2]]*(p[1]-g0)/L_[1]; SHADOWS.append(Polygon([o+s*1.06*(V(np.cos(t), np.sin(t))+.35*np.sin(5*t)*.3*V(np.cos(t), np.sin(t))) for t in a]))
    crown('CrownBack', [((-3, 24, -10), 6.6), ((6, 23, -10), 6.0), ((-11, 20, -8), 5.0), ((12, 19.5, -8), 4.7), ((0, 30, -8), 5.2)], '#566F3A', 13, 1, 900)
    crown('CrownMid', [((-9.5, 21, -3.5), 5.0), ((8.8, 20.5, -3), 5.2), ((0, 26.5, -4), 6.2), ((-16.5, 17.6, -.8), 3.2), ((14.5, 18.6, -3), 3.4)], '#6B8440', 15, 2, 1500)
    crown('CrownFront', [((-4.6, 20.4, 1.6), 3.3), ((3.4, 21.6, 2.2), 3.7), ((-.8, 25.4, 1.8), 3.2), ((9.6, 23.4, 1.4), 2.6), ((-10.4, 23.8, .6), 2.5)], '#7F974A', 13, 3, 1000); add('Leaves', LEAFS)
LEAFS = []
def _union(p, q):
    d = None
    for c, s in q: e = np.linalg.norm(p-c, axis=-1)-s; d = e if d is None else su(d, e, .35)
    return d
def disc_floor():                              # planks that end at the wall
    f = np.linspace(0, 2*np.pi, 90, endpoint=False); ring = []
    for a in f: d = V(np.cos(a), 0, np.sin(a)); s = np.linspace(0, 9, 700)[:, None]; P = V(0, .35, -4.1)+d*s; k = np.nonzero(room(P) > .12)[0]; ring.append(P[k[0]][[0, 2]])
    p = Polygon(ring).buffer(0); return p.union(Polygon([(-2.3, -1.6), (2.3, -1.6), (2.3, 2.55), (1, 2.75), (-1, 2.7), (-2.3, 2.5)]))    # and out through the door
def home():
    P = []; floor = disc_floor(); down = Rot.from_euler('x', 90, degrees=True)           # shapes drawn in x/z, laid on the floor
    lay = lambda g, y, col: [(np.c_[v[:, 0], np.full(len(v), y), v[:, 1]], t[:, ::-1], c, o) for v, t, c, o in flat(g, 0, col)]
    P += lay(floor, .10, '#7E5E44')
    for i, x in enumerate(np.arange(-4.5, 5, 1.0)): g = floor.intersection(stroke([(x+.13*np.sin(q*1.1+i*1.9), q) for q in np.linspace(-9, 4, 24)], .05)); P += lay(g, .108, BARK) if not g.is_empty else []
    for q_, (r0, col) in enumerate(((2.35, INK), (2.27, '#33343D'), (1.98, '#C98A2B'), (1.86, '#33343D'), (1.10, '#C98A2B'), (1.0, '#5A4436'))): P += lay(hexagon(0, -2.9, r0), .112+.005*q_, col)           # a comb set into the boards
    # the comb: Charly's hive, built on the back wall
    r = .60; cells = [(c*r*1.5, 3.25+(k+.5*(c % 2))*r*np.sqrt(3)) for c in range(-5, 6) for k in range(-4, 4)]; cells = [(x, y) for x, y in cells if ((x/4.0)**2+((y-3.2)/2.75)**2) < 1.0]
    comb = unary_union([hexagon(x, y, r+.02) for x, y in cells]).buffer(.10, quad_segs=3); K[0] = 1.; zb = -7.62; SCR = {'a': [], 'b': []}
    P += place(paint(slab(comb, 0, .55, '#8E5A2A', h=.7), INK), (0, 0, zb)); fills = ['#4A2A1B', '#4A2A1B', '#5E3820', '#A8621C', '#D8912E', '#F2A33A']
    for x, y in cells: c = fills[rng.integers(len(fills))]; P += flat(hexagon(x, y, r*.86), zb+.565, INK)+flat(hexagon(x, y, r*.76), zb+.575, c)
    for x, y in cells[::4]: P += flat(stroke([(x-.22, y+.16), (x-.10, y+.26)], .045), zb+.585, '#E9C98A')
    drip = lambda x, y, l: place(paint(solid(lambda p: cap(p, V(0, 0, 0), V(0, -l, 0), .10, .15), (-.18, -l-.18, -.18), (.18, .12, .18), '#FFB92E', .05), INK, .05), (x, y, zb+.5))
    P += drip(-2.1, 1.02, .30)+drip(1.35, .98, .22)
    # shelf with honey, the desk, a lantern, a picture
    P += boxy((-3.55, 2.55, -4.7), (.42, .07, 1.35), '#C98F55')+rod((-4.0, 1.9, -5.6), (-3.3, 2.5, -5.6), .06, BARK)+rod((-4.0, 1.9, -3.8), (-3.3, 2.5, -3.8), .06, BARK)
    jar = paint(PROP['Jar'][2]); [P.extend(place(jar, (-3.5, 2.88, z), 90, 1.1)) for z in (-5.5, -4.7, -3.9)]
    for q_, xx in enumerate((-2.75, -.95, .95, 2.75)):       # the wall of screens over the console
        R = eu(y=-9*np.sign(xx)*(2 if abs(xx) > 2 else 1)); zc = -6.55+.25*(abs(xx) > 2); put = lambda v, zz, R=R, xx=xx, zc=zc: R.apply(np.c_[v[:, 0], v[:, 1], np.full(len(v), zz)])+V(xx, 2.42, zc); P += place(block((0, 0, 0), (.84, .56, .07), STEEL2, .05, .035), (xx, 2.42, zc), 0, 1., R)+draw(rect(-.76, -.48, .76, .48, .04), .078, '#15313A', put, 9)
        for k_ in 'ab':
            rr = np.random.default_rng(q_*2+(k_ == 'b')); S_ = SCR[k_]
            if q_ in (0, 3): xs_ = np.linspace(-.66, .66, 12); S_ += draw(stroke(np.c_[xs_, np.cumsum(rr.uniform(-.09, .11, 12))*.8-.05], .035), .09, '#5FD38A', put, 9)+draw(unary_union([rect(-.68, e, .68, e+.008) for e in (-.3, -.1, .1, .3)]), .085, '#2E5A62', put, 9)+draw(rect(-.68, .36, -.68+rr.uniform(.4, 1.2), .42), .09, '#F2A33A', put, 9)
            elif q_ == 1: S_ += [w for e in range(9) for w in draw(rect(-.66+e*.15, -.38, -.56+e*.15, -.36+rr.uniform(.15, .7)), .09, '#F2A33A' if e % 4 == 2 else '#7FD1C7', put, 9)]
            else: S_ += [w for e in range(5) for g_ in range(3) for w in draw(hexagon(-.52+e*.26, -.27+g_*.28+(e % 2)*.09, .125, 0), .09, ('#5FD38A', '#5FD38A', '#5FD38A', '#F2A33A', '#2E5A62')[rr.integers(5)], put, 9)]
    P += block((0, .52, -6.35), (3.35, .42, .42), '#33343D', .07, .045)+block((0, .98, -6.22), (3.45, .06, .62), STEEL, .05, .04); deck = lambda v, zz: np.c_[v[:, 0], np.full(len(v), 1.045+zz), -v[:, 1]-6.2]
    for xx in np.arange(-3.1, 3.2, .2): P += draw(rect(xx, -.12, xx+.11, -.02), .01, ('#F2A33A', '#5FD38A', '#E4553B', '#E6DCC6', '#7FD1C7')[rng.integers(5)], deck, 9)+(draw(Point(xx+.05, -.30).buffer(.055, quad_segs=3), .01, '#E6DCC6', deck, 9) if rng.uniform() < .6 else [])
    for xx in (-1.6, -1.3, 1.9, 2.2): P += rod((xx, 1.0, -5.95), (xx, 1.32, -5.85), .025, GALV, 5)+rod((xx, 1.30, -5.86), (xx, 1.40, -5.83), .055, '#8C3B3A', 6)
    P += place(paint(PROP['Mug'][2]), (2.75, 1.22, -5.98), 200, .7)
    for sx in (-1, 1):                         # mains and gauges up the side walls
        for e, (r_, col) in enumerate(((.17, PLASTER), (.11, COPPER), (.11, STEEL))): xx = sx*(4.02-.05*e); zz = -5.9+e*.42 if sx > 0 else -2.6+e*.42; q = bend([(xx, .1, zz), (xx, 5.0-.3*e, zz), (xx-sx*1.6, 6.0-.3*e, zz)], .5); P += pipe(q, r_, col, .03, 8, flange=[1, 4])
        for e in range(2): R = eu(y=-90*sx); p_ = V(sx*3.80, 2.0+e*.85, -4.75 if sx > 0 else -1.6); put = lambda v, zz, R=R, p_=p_: R.apply(np.c_[v, np.full(len(v), zz)])+p_; P += draw(Point(0, 0).buffer(.34, quad_segs=6), 0, INK, put, 9)+draw(Point(0, 0).buffer(.30, quad_segs=6), .012, '#E6DCC6', put, 9)+draw(stroke([(.24*np.cos(q), .24*np.sin(q)) for q in np.linspace(-.5, 1.2, 8)], .05), .02, '#E4553B', put, 9)+draw(stroke([(0, 0), (-.14+.3*e, .19)], .03), .03, INK, put, 9)
    for k_, on in (('a', lambda t: int(t*96)//12 % 2 == 0), ('b', lambda t: int(t*96)//12 % 2 == 1)): add('Screens-'+k_, SCR[k_], show=on)
    P += rod((-1.9, 6.35, -3.2), (-1.9, 5.25, -3.2), .035, INK)+place(paint(solid(lambda p: np.maximum(ell(p, V(0, 0, 0), V(.34, .42, .34)), abs(p[..., 1])-.34), (-.36, -.36, -.36), (.36, .36, .36), '#FFC861', .05), INK, .05), (-1.9, 4.85, -3.2))+boxy((-1.9, 5.24, -3.2), (.2, .06, .2), DARK, edge=0)+boxy((-1.9, 4.47, -3.2), (.2, .05, .2), DARK, edge=0)
    add('Home', P)
    # doorstep and sign
    Q = []
    for i, (x, z, rx, rz) in enumerate(((0, 4.6, 1.75, .85), (.25, 6.35, 1.35, .62))): Q += place(shape(lambda p: ell(p, V(0, 0, 0), V(rx, .20, rz)), (-rx, -.22, -rz), (rx, .22, rz), .11, '#A9A294', INK, .04, 0), (x, float(land(x, z))+.02, z))
    zf = 3.42; R = eu(x=-7); put = lambda v, zz: R.apply(np.c_[v, np.full(len(v), zz)])+V(0, 6.72, zf); bd = rect(-2.15, -.55, 2.15, .55, .12); K[0] = 1.; Q += [(R.apply(v)+V(0, 6.72, zf), t, c, o) for v, t, c, o in paint(slab(bd, -.10, .02, '#2B3440', h=.8), INK, .04)]+draw(bd.buffer(-.09).difference(bd.buffer(-.135)), .03, '#E6DCC6', put, 9)+draw(text('charly', 1.02), .04, '#F2EAD8', put, 9)
    for x in (-1.98, 1.98): Q += draw(Point(x, 0).buffer(.06, quad_segs=3), .04, '#C98A2B', put, 9)
    add('Sign', Q)
    S = []                                     # the swing hangs from the long branch and turns about its ropes
    for x in (-.85, .85): S += rod((x, 0, 0), (x, -13.6, 0), .05, '#8A6A3F')
    S += boxy((0, -13.65, 0), (1.15, .07, .42), '#8A6A4E', w=.04)
    sx, sz = -15.3, .35; add('Swing', S, (sx, 14.75, sz), 25, turn=lambda t: eu(x=9*np.sin(2*np.pi*t*2)))

# ---------- a beehive that is a server ----------
def emblem(kind):
    K[0] = 1.; b = paint(slab(hexagon(0, 0, .98, 0), -.05, .05, CREAM, h=.8), INK)
    if kind == 'charly':
        head = unary_union([AF.scale(Point(0, 1.55).buffer(1, quad_segs=12), .425, .40), AF.scale(Point(0, 1.35).buffer(1, quad_segs=12), .55, .27)]).buffer(.05).buffer(-.05); q = AF.translate(head, 0, -1.50); ico = flat(q.buffer(.045), .06, INK, s=1.25)+flat(q, .07, HONEY, s=1.25)
        for i, (v, n, t, col, M) in enumerate(C.face()):
            if i < 11: w = np.c_[v[:, 0]*1.25, (v[:, 1]-1.50)*1.25, np.full(len(v), .08+.006*(1 if col == WHITE else 2 if i in (3, 6) else 3))]; ico.append((w, t, col, False))
        return b+ico
    name, s, R, off = dict(ai=('Brain', 2.6, I0, 0), deploy=('RocketViolet', 1.55, eu(z=-32), 0), desktop=('LaptopHive', 1.75, eu(x=14), -.30), devtools=('WrenchHive', 1.55, eu(z=-40), -.05), platform=('Layers', 2.1, eu(x=28), 0), services=('GearDark', 2.7, I0, 0), verify=('Shield', 2.5, I0, 0))[kind]
    q = [(R.apply(v), t, c, o) for v, t, c, o in paint(PROP[name][2], INK)]; ext = max(np.abs(v[:, :2]).max() for v, *_ in q); s = .66/ext if kind not in ('devtools',) else .78/ext; zmin = min(v[:, 2].min() for v, _, _, o in q if not o)
    return b+[(np.c_[v[:, 0]*s, v[:, 1]*s+off*.4, (v[:, 2]-zmin)*s*.55+.07], t, c, o) for v, t, c, o in q]
I0 = Rot.identity()

# ---------- what grows ----------
def lobes(n, r, dip, pts): a = np.linspace(0, 2*np.pi, n*pts, endpoint=False); return np.c_[np.cos(a), np.sin(a)]*(r*(1-dip*(.5-.5*np.cos(a*n))))[:, None]
FL = [('#EFE6D0', '#C98A2B', 9, .24, .4), ('#C24A30', '#2A2627', 5, .25, .22), ('#5268A6', '#33406E', 8, .20, .45), ('#D9A92F', '#9A6A1E', 6, .19, .3), ('#B98793', '#E6DCC6', 6, .20, .35), ('#8A74A6', '#E6DCC6', 7, .18, .4)]
def flower(kind, x, z, h, s, fine, dark):
    col, mid, n, r, dip = FL[kind]; tone = shade if dark else (lambda c: c); y = float(surf(x, z)); lean = V(rng.uniform(-.16, .16), 1, rng.uniform(-.1, .22)); top = V(x, y, z)+unit(lean)*h; N = unit(V(lean[0]+rng.uniform(-.4, .4), 1., .55+rng.uniform(-.3, .4))); R = C.align(V(0, 0, 1), N); o = []
    def fan(q, z_, c, back=False): v = np.vstack([[0, 0], q]); k = len(q); i = np.arange(k); t = np.c_[0*i, i+1, (i+1) % k+1]; o.append((R.apply(np.c_[v, np.full(k+1, z_)])+top, t[:, ::-1] if back else t, c, False))
    q = lobes(n, r*s, dip, 4 if fine else 2)
    if fine: Q = q*(1+.022/np.maximum(np.linalg.norm(q, axis=1), .05))[:, None]; fan(Q, 0, INK); fan(Q, 0, INK, True)
    fan(q, .012, tone(col)); fan(q, -.012, shade(col), True); fan(lobes(1, r*s*.34, 0, 6), .03, tone(mid)); o += rod((x, y-.1, z), top-N*.02, .017, tone('#5C7736'), 3)
    if fine:
        for m in (-1, 1): b = V(x, y, z)+unit(lean)*h*(.3+.12*m); e = b+V(m*.22*s, .16, .05); w = V(0, .045*s, .02); c_ = (b+e)/2; tt = np.array([(0, 1, 2), (0, 2, 3)]); o.append((np.array([b, c_-w, e, c_+w]), np.vstack([tt, tt[:, ::-1]]), tone('#64803E'), False))
    return o
def tuft(x, z, s, col):
    y = float(surf(x, z)); v, t = [], []
    for k in range(5): a = rng.uniform(0, 6.3); d = V(np.cos(a), 0, np.sin(a)); b = V(x, y-.06, z)+d*.12*s; w = V(-d[2], 0, d[0])*.030*s; h = rng.uniform(.45, 1.)*s; j = len(v); v += [b-w, b+w, b+d*.13*s+V(0, h*.6, 0)+w*.6, b+d*.36*s+V(0, h, 0)]; t += [(j, j+1, j+2), (j, j+2, j+3), (j, j+2, j+1), (j, j+3, j+2)]
    return [(np.array(v), np.array(t), col, False)]
def growth(pd):
    groups = {}
    def put(parts, x, z): groups.setdefault((int((x+100)//40), int((z+100)//40)), []).extend(parts)
    n = 0; patch = lambda x, z: np.sin(x*.21+1)*np.cos(z*.17)+.6*np.sin(x*.09-z*.13); near = lambda x, z: min(np.hypot(x-a, (z-b-3)*.8) for a, b, _ in SPOTS.values()) < 8 or min(np.hypot(x-a, (z-b-2)*.8) for a, b, _ in HSPOTS.values()) < 5
    while n < 7600:
        r = 118*rng.uniform()**.60; a = rng.uniform(0, 2*np.pi); x, z = r*np.cos(a), r*np.sin(a)
        if z < -20 and rng.uniform() < .6 or not clear(x, z) or patch(x, z)+rng.uniform(-.9, .9) < -.25: continue
        k = int((patch(x*1.7+9, z*1.3)*2.1+rng.uniform(0, 2.2)) % len(FL)); s = rng.uniform(.8, 1.3); put(flower(k, x, z, rng.uniform(.45, 1.25), s, near(x, z), pd.contains(Point(x, z))), x, z); n += 1
    m = 0
    while m < 7600:
        r = 122*rng.uniform()**.56; a = rng.uniform(0, 2*np.pi); x, z = r*np.cos(a), r*np.sin(a)
        if not clear(x, z, -.7): continue
        c = ('#5C7736', '#829A4A', '#A3B062', '#B9B46C')[rng.integers(4)]; put(tuft(x, z, rng.uniform(.7, 1.6), shade(c) if pd.contains(Point(x, z)) else c), x, z); m += 1
    for (i, j), p in sorted(groups.items()): add(f'Flowers-{i}{j}', p)
    for k, (x, z, w_) in enumerate(ORCHARD): add(f'Fruittree{k+1:02d}', sapling(0, 0, 0, w_, k), (x, float(land(x, z))-.05, z))
    for k in range(38):                        # woods where the meadow ends
        a = k*2*np.pi/38+rng.uniform(-.1, .1); r = rng.uniform(111, 125); x, z = r*np.cos(a), r*np.sin(a)
        if abs(x) < 16 and z > 0 or any(np.hypot(x-a_, z-b_) < 17 for a_, b_ in (STA_LOW, WT, (-45, 62), (40, 63))): continue
        add(f'Roundtree{k+1}', sapling(0, 0, 0, rng.uniform(3.2, 5.2), k), (x, float(land(x, z))-.6, z))

# ---------- who flies ----------
def way_clear(p, info, m=.3):
    if (p[:, 1] < surf(p[:, 0], p[:, 2])+.6).any() or (trunk(p) < .4).any() or ((p[:, 1] > 15.5)&(np.hypot(p[:, 0], p[:, 2]) < 21)).any(): return False
    for (a, b), q, top in [(CHIM, 4, 99), (COOL, 9.3, 24), (WT, 5, 30), (STA_LOW, 4.4, 8.6), (STA_TOP, 4.4, 16), (WELL, 2.6, 6)]+[(q_, 2.2, 6) for q_ in LINDENS]+[((STA_LOW[0]+(STA_TOP[0]-STA_LOW[0])*t, STA_LOW[1]+(STA_TOP[1]-STA_LOW[1])*t), 1.6, 16) for t in PYLONS]:
        if ((np.hypot(p[:, 0]-a, p[:, 2]-b) < q)&(p[:, 1] < float(land(a, b))+top)).any(): return False
    for h, i in zip(HIVES, info):
        a = np.radians(h[2]); dx, dz = p[:, 0]-h[0], p[:, 2]-h[1]; u, v = dx*np.cos(a)-dz*np.sin(a), dx*np.sin(a)+dz*np.cos(a)
        if ((abs(u) < 2.7*h[6]+m)&(v > -2.3*h[6]-m)&(v < 2.4*h[6])&(p[:, 1] < i['top']+.1)).any(): return False
    return True
DOORS = set()                                  # one regular per door, so nobody collides on the landing board
def fliers(info):
    f = lambda p: su(ell(p, V(0, 0, -.12), V(.25, .24, .36)), ell(p, V(0, .05, .30), V(.21, .20, .20)), .04); v, n, t = mesh(f, V(-.3, -.3, -.55), V(.3, .3, .55), .045)
    v2, n2, st, rest = split(v, n, t, np.minimum(abs(v[:, 2]+.02)-.055, abs(v[:, 2]+.26)-.055)); bee = [(v2, rest, HONEY, False), (v2, st, DARK, False), (v+n*.034*(1+.2*noise(v*3))[:, None], t[:, ::-1], INK, True)]
    for m in (-1, 1): bee += place(flat(AF.scale(Point(0, 0).buffer(1, quad_segs=5), .045, .065), 0, INK), (m*.085, .09, .50), m*14)+[(a, t_, INK, False) for a, _, t_, _, _ in ink([V(m*.07, .20, .34), V(m*.12, .34, .40), V(m*.17, .40, .48)], .018)]
    bee += boxy((0, -.42, -.02), (.17, .13, .21), '#A8653B', w=.025, edge=.014)+rod((-.10, -.12, 0), (-.10, -.30, 0), .012, INK)+rod((.10, -.12, 0), (.10, -.30, 0), .012, INK)           # the packet it carries
    bee = lighten(bee, .30)
    w = Polygon([(0, .08), (0, -.08), (.20, -.20), (.42, -.12), (.46, .06), (.24, .21)]).buffer(-.03).buffer(.03, quad_segs=2)
    wing = lambda m: [(v*[m, 1, 1], t_[:, ::-1] if m < 0 else t_, c, o) for v, t_, c, o in [(q[0][:, [0, 2, 1]]*[1, 1, 1], q[1], q[2], q[3]) for q in flat(w.buffer(.03), .0, INK, both=True)+flat(w, .012, CREAM, both=True)+flat(w, -.012, CREAM, both=True)]]
    door = V(0, 10.4, 4.4); r = np.random.default_rng(3)
    for k in range(9):                         # harvesters: from the flower heads to the loading dock and back
        sd = V(-ROPE_D[2], 0, ROPE_D[0])*(1 if k % 2 else -1); O = V(STA_LOW[0], float(land(*STA_LOW)), STA_LOW[1]); from scipy.interpolate import CubicSpline
        for tr in range(80):
            a = O+sd*4.9+ROPE_D*r.uniform(-1.2, 1.4)+V(0, 3.9, 0); an = r.uniform(0, 2*np.pi); f_ = O+V(np.cos(an), 0, np.sin(an))*r.uniform(8, 15); f_[1] = float(land(f_[0], f_[2]))+1.15; md = (a+f_)/2; P = [a, a+sd*1.4+V(0, 1.2, 0), md+V(0, r.uniform(2, 4), 0), f_+V(0, 1.1, 0), f_, f_+V(.8, .5, .7), md+V(1.2, r.uniform(3, 5), 1), a+sd*1.8+V(0, 1.7, 0)]; cs = CubicSpline(np.arange(len(P)+1)/len(P), np.array(P+[P[0]]), bc_type='periodic'); q_ = cs(np.linspace(0, 1, 385))
            if not STREETP.contains(Point(f_[0], f_[2])) and not any(np.hypot(f_[0]-w[0], f_[2]-w[1]) < 3 for w in SPOTS.values()) and way_clear(q_, info) and way_clear(q_-[0, .15, 0], info): break
        else: print('no way for harvester', k+1)
        ph = k*.29 % 1; go = lambda t, cs=cs, ph=ph, k=k: cs((t+ph) % 1)+V(0, .08*np.sin(t*2*np.pi*12+k), 0); look = lambda t, cs=cs, ph=ph: (lambda d: eu(y=np.degrees(np.arctan2(d[0], d[2])), x=float(np.clip(-np.degrees(np.arctan2(d[1], np.hypot(d[0], d[2]))), -35, 35))))(cs((t+ph) % 1, 1))
        add(f'Beeharvest{k+1}', bee, go(0), path=go, turn=look)
        for m, s in ((-1, 'R'), (1, 'L')): add(f'BeeWingharvest{k+1}{s}', wing(m), (m*.10, .19, -.02), parent=f'Beeharvest{k+1}', turn=lambda t, m=m, k=k: eu(z=m*(50 if (int(t*96+.5)+k) % 2 else 8)))
    for k in range(22):
        for tr in range(200):                  # a way that goes round every building
            h = info[(k*5+1+tr) % len(info)]
            if h['x'] in DOORS and tr < 120: continue
            a = h['entrance']; home = k % 3 == 0; o_ = info[(k*7+4+tr*3) % len(info)]; b = door+V(r.uniform(-3.4, 3.4), r.uniform(-.3, .8), 0) if home else V(o_['x'], o_['top']+r.uniform(1.4, 2.4), o_['z']); peak = max(h['top'], b[1])+r.uniform(1.5, 6); ph = k*.37 % 1; out = eu(y=h['yaw']).apply([0, 0, 1.9]); mid = lambda e: a*(1-e)+(b+V(0, 0, 6))*e
            P = [a, a+out*.55+V(0, .3, 0), a+out+V(0, 3, 0), V(mid(.38)[0], peak, mid(.38)[2]), b+V(0, 1.6, 6), b+V(0, .6, 2), b, b+V(1.4, .8, 1.6), b+V(3, 2.6, 6), V(mid(.5)[0]+3, peak+1.5, mid(.5)[2]), a+out*1.2+V(1.6, 3.4, 0), a+out*.6+V(.9, .5, 0)]
            from scipy.interpolate import CubicSpline; cs = CubicSpline(np.arange(len(P)+1)/len(P), np.array(P+[P[0]]), bc_type='periodic')
            if way_clear(cs(np.linspace(0, 1, 385)), info) and way_clear(cs(np.linspace(0, 1, 385))-[0, .15, 0], info): DOORS.add(h['x']); break
        else: continue
        def go(t, cs=cs, ph=ph, k=k): return cs((t+ph) % 1)+V(0, .10*np.sin(t*2*np.pi*12+k), 0)
        def look(t, cs=cs, ph=ph): d = cs((t+ph) % 1, 1); return eu(y=np.degrees(np.arctan2(d[0], d[2])), x=float(np.clip(-np.degrees(np.arctan2(d[1], np.hypot(d[0], d[2]))), -35, 35)))
        add(f'Bee{k+1:02d}', bee, go(0), path=go, turn=look)
        for m, s in ((-1, 'R'), (1, 'L')): add(f'BeeWing{k+1:02d}{s}', wing(m), (m*.10, .19, -.02), parent=f'Bee{k+1:02d}', turn=lambda t, m=m, k=k: eu(z=m*(50 if (int(t*96+.5)+k) % 2 else 8)))
    for k in range(7):                         # butterflies over the flowers
        c = [(-11, 72), (9, 74), (-24, 74), (50, 46), (-17, 7), (56, 48), (62, 30)][k]; col = ['#EFE6D0', '#5268A6', '#EFE6D0', '#C98A2B', '#8A74A6', '#D9A92F', '#EFE6D0'][k]; y0 = float(land(*c)); ph = k*.37
        go = lambda t, c=c, ph=ph, y0=y0: V(c[0]+2.2*np.sin(2*np.pi*(t+ph)), y0+2.5+.6*np.sin(2*np.pi*(3*t+ph)), c[1]+1.6*np.sin(2*np.pi*(2*t+ph)))
        add(f'Butterfly{k+1}', rod((0, 0, -.22), (0, 0, .24), .045, INK, 5), go(0), path=go, turn=lambda t, ph=ph: eu(y=np.degrees(2*np.pi*(t+ph))+40, x=-15))
        half = unary_union([AF.scale(Point(.26, .16).buffer(1, quad_segs=5), .25, .22), AF.scale(Point(.20, -.15).buffer(1, quad_segs=5), .18, .17)])
        for m, s in ((-1, 'R'), (1, 'L')): q = [(v[:, [0, 2, 1]]*[m, 1, 1], t_, cc, o) for v, t_, cc, o in flat(half.buffer(.035), 0, INK, both=True)+flat(half, .012, col, both=True)+flat(half, -.012, col, both=True)]; add(f'ButterflyWing{k+1}{s}', q, (0, 0, 0), parent=f'Butterfly{k+1}', turn=lambda t, m=m, k=k: eu(z=m*(62 if (int(t*96+.5)//2+k) % 2 else 12)))

sky(); tree(); home(); INFO = farm(); [cast(V(x, float(land(x, z)), z)+np.array([(.95*w_*np.cos(a), w_*(1.75+.55*np.sin(b_)), .95*w_*np.sin(a)) for a in np.arange(8)*np.pi/4 for b_ in (-1, 0, 1)]), float(land(x, z))) for x, z, w_ in ORCHARD]; PD = ground(); growth(PD); fliers(INFO)
SEENP = {}                                     # the light goes on last
for n in NODES:
    if not n['name'].startswith(('Sky', 'Sun', 'Cloud', 'Hills', 'Ground', 'Flowers', 'Glow', 'Windows', 'Lamps', 'Screens', 'Leaves', 'BeeW', 'ButterflyW', 'Sign')):
        k = id(n['parts'])
        if k not in SEENP:
            f = n.get('frame') or eu(y=n['yaw']); inv = f.inv(); SEENP[k] = [(inv.apply(v), t, c, o) for v, t, c, o in relight([(f.apply(v), t, c, o) for v, t, c, o in n['parts']])]
        n['src'] = k; n['parts'] = SEENP[k]

# ---------- glTF ----------
g = dict(asset=dict(version='2.0', generator='build_meadow.py'), scene=0, scenes=[dict(name='Meadow', nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[], animations=[], cameras=[], extensionsUsed=['KHR_materials_unlit'])
buf = bytearray(); SEEN = {}; CTY = {'f4': 5126, 'u2': 5123, 'u4': 5125, 'i2': 5122}
def acc(a, kind, dt='f4', target=None, mm=False, norm=False):
    a = np.ascontiguousarray(a, '<'+dt); key = (a.tobytes(), kind, dt, target)
    if key in SEEN: return SEEN[key]
    while len(buf) % 4: buf.append(0)
    bv = dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes); bv.update(dict(target=target) if target else {}); buf.extend(a.tobytes()); g['bufferViews'].append(bv); d = dict(bufferView=len(g['bufferViews'])-1, componentType=CTY[dt], count=len(a), type=kind)
    if norm: d['normalized'] = True
    if mm: q = a.reshape(len(a), -1); d.update(min=q.min(0).tolist(), max=q.max(0).tolist())
    g['accessors'].append(d); SEEN[key] = len(g['accessors'])-1; return SEEN[key]
MAT = {}
def mat(col, ol):
    if (col, ol) not in MAT:
        c = [(lambda s: ((s+.055)/1.055)**2.4 if s > .04045 else s/12.92)(int(col[i:i+2], 16)/255) for i in (1, 3, 5)]; MAT[(col, ol)] = len(g['materials'])
        g['materials'].append(dict(name=('Outline ' if ol else 'Paint ')+col[1:], pbrMetallicRoughness=dict(baseColorFactor=c+[1], metallicFactor=0, roughnessFactor=1), extensions={'KHR_materials_unlit': {}}))
    return MAT[(col, ol)]
MESH = {}; IDX = {}; TRI = 0
for n in NODES:
    key = n.get('src', n['name'])
    if key not in MESH:
        G = {}
        for v, t, c, o in n['parts']: G.setdefault((c, bool(o)), []).append((v, t))
        pr = []
        for (c, o), L in G.items():
            off = np.cumsum([0]+[len(v) for v, _ in L[:-1]]); v = np.vstack([v for v, _ in L]); t = np.vstack([t+k for (_, t), k in zip(L, off)]); u, inv = np.unique(np.round(v, 4), axis=0, return_inverse=True); t = inv.ravel()[t]; t = t[(t[:, 0] != t[:, 1])&(t[:, 1] != t[:, 2])&(t[:, 0] != t[:, 2])]; TRI += len(t)
            pr.append(dict(attributes=dict(POSITION=acc(u, 'VEC3', target=34962, mm=True)), indices=acc(t.reshape(-1), 'SCALAR', 'u2' if len(u) < 65535 else 'u4', 34963), material=mat(c, o)))
        MESH[key] = len(g['meshes']); g['meshes'].append(dict(name=n['name'], primitives=pr))
    IDX[n['name']] = len(g['nodes']); g['nodes'].append(dict(name=n['name'], mesh=MESH[key], translation=n['pos'].tolist(), rotation=(n.get('frame') or eu(y=n['yaw'])).as_quat().tolist()))
    (g['nodes'][IDX[n['parent']]].setdefault('children', []) if 'parent' in n else g['scenes'][0]['nodes']).append(IDX[n['name']])
for h in HIVES+FREE: g['scenes'][0]['nodes'].append(len(g['nodes'])); g['nodes'].append(dict(name=f'Place-{h[3]:02d}', translation=[h[0], float(land(h[0], h[1])), h[1]], rotation=eu(y=h[2]).as_quat().tolist(), scale=[h[6]]*3))      # drop a hive from charly-hives.glb on one of these
for k, (x, z, a) in {**SPOTS, **HSPOTS}.items(): y = .15 if k == 'home' else float(land(x, z))+(.13 if STREETP.contains(Point(x, z)) else .08); g['scenes'][0]['nodes'].append(len(g['nodes'])); g['nodes'].append(dict(name='Spot-'+k, translation=[x, y, z], rotation=eu(y=a).as_quat().tolist()))
KEYS, DUR = 96, 8.; T = np.arange(KEYS+1)/KEYS; ti = acc(T*DUR, 'SCALAR', mm=True); A = dict(name='world', samplers=[], channels=[])
def track(n, path, a, kind, rot=False): A['samplers'].append(dict(input=ti, output=acc(np.round(a*32767), kind, 'i2', norm=True) if rot else acc(a, kind), interpolation='STEP')); A['channels'].append(dict(sampler=len(A['samplers'])-1, target=dict(node=n, path=path)))
for n in NODES:
    i = IDX[n['name']]
    if 'path' in n: track(i, 'translation', np.array([n['path'](t % 1) for t in T]), 'VEC3')
    if 'move' in n: track(i, 'translation', np.array([n['pos']+n['move'](t % 1) for t in T]), 'VEC3')
    if 'turn' in n: b = n.get('frame') or eu(y=n['yaw']); track(i, 'rotation', np.array([(b*n['turn'](t % 1)).as_quat() for t in T]), 'VEC4', True)
    if 'size' in n: track(i, 'scale', np.array([[max(n['size'](t % 1), 0.)]*3 for t in T]), 'VEC3')
    if 'show' in n: track(i, 'scale', np.array([[1. if n['show']((t+1e-6) % 1) else 0.]*3 for t in T]), 'VEC3')
g['animations'].append(A); del g['cameras']
if not A['channels']: del g['animations']
g['buffers'] = [dict(byteLength=len(buf))]; js = json.dumps(g, separators=(',', ':')).encode(); js += b' '*(-len(js) % 4); buf += b'\0'*(-len(buf) % 4)
OUT.write_bytes(struct.pack('<4sII', b'glTF', 2, 28+len(js)+len(buf))+struct.pack('<I4s', len(js), b'JSON')+js+struct.pack('<I4s', len(buf), b'BIN\0')+buf)
print(OUT.name, f'{OUT.stat().st_size/1e6:.1f} MB', TRI, 'triangles', len(NODES), 'objects', len(HIVES), 'hives')
