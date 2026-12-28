#!/usr/bin/env python3
"""The film's shot list. Writes shots.json, which the viewer page and the Blender file both use, and checks that no
camera stands in a building or looks at Charly through one.
    python3 shots.py path/to/build-charly-3d.py"""
import json, struct, sys, numpy as np
from shapely.prepared import prep
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
b = open('meadow.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; spots = {x['name'][5:]: x['translation'] for x in json.loads(b[20:20+n])['nodes'] if x['name'].startswith('Spot-')}
src = open('build_meadow.py').read(); sys.argv = ['x', sys.argv[1]]; g = {'__name__': 'x', '__file__': 'build_meadow.py'}; exec(src[:src.index('NODES = []')], g)
HV = {h[4]: h for h in g['HIVES']}; TOP = {}
walls = unary_union([g['BUILT'], Point(*g['COOL']).buffer(8.8), Point(*g['WT']).buffer(4.2), Point(*g['WELL']).buffer(2.85), Point(0, -4).buffer(7.5), Point(*g['STA_LOW']).buffer(3.4)]+[Point(x, z).buffer(1.1*w) for x, z, w in g['ORCHARD']]+[g['obox'](h[0], h[1], h[2], -h[3]*.9, -h[5]*.8, h[3]*.9, .3) for h in g['HALLS']])
def free(p, a, far, own=None):                 # how far one can step back from a point in a direction before something stands there
    l = LineString([(p[0], p[1]), (p[0]+far*np.sin(a), p[1]+far*np.cos(a))]).buffer(.6); w = walls if own is None else walls.difference(own); q = l.intersection(w); return far if q.is_empty else q.distance(Point(p[0], p[1]))
def view(p, turn, far, target, own=None, near=8.5, prefer=-20, high=1.9, spread=64):       # the clearest place to look at Charly and what is behind him
    y = lambda x, z: float(g['land'](x, z)); w = walls if own is None else walls.difference(own); W = prep(w.buffer(1.3)); best = None
    for d in np.arange(near, far+.1, .75):
        for o in np.arange(-spread, spread+1, 4.):
            a = np.radians(turn+o); m = (p[0]*.6+target[0]*.4, p[2]*.6+target[2]*.4); x, z = m[0]+d*np.sin(a), m[1]+d*np.cos(a)
            if W.contains(Point(x, z)) or np.hypot(x, z) > 124: continue
            block = LineString([(x, z), (p[0], p[2])]).buffer(1.).intersection(w).area+.6*LineString([(x, z), (target[0], target[2])]).buffer(1.6).intersection(w).area; cy = max(p[1]+high, y(x, z)+1.4); t = np.linspace(.08, .97, 9); hill = max(0., float(np.max(g['land'](x+(p[0]-x)*t, z+(p[2]-z)*t)-(cy+(p[1]+.35-cy)*t)))); dg = lambda q: np.degrees(np.arctan2(q[0]-x, q[1]-z)); apart = abs((dg((p[0], p[2]))-dg((target[0]*1.61-p[0]*.61, target[2]*1.61-p[2]*.61))+180) % 360-180); sc = -block*6+.55*d-.035*abs(o-prefer)-14*hill+4.5*min(apart/13, 1.)
            if best is None or sc > best[0]: best = (sc, d, o, m)
    _, d, o, m = best; P = []
    for e, u in ((d, o), (d-1.1, o+3)): a = np.radians(turn+u); x, z = m[0]+e*np.sin(a), m[1]+e*np.cos(a); P.append((x, max(p[1]+high, y(x, z)+1.4), z))
    return P[0], P[1], tuple(target), tuple(target)
def portrait(key, far=16., prefer=-20): h = HV[key]; c = spots['hive-'+key]; return view(c, h[2], far, (h[0]*.62+c[0]*.38, c[1]+3.6, h[1]*.62+c[2]*.38), g['FOOT'](h).buffer(.3), prefer=prefer, spread=64 if prefer < 0 else 40)
FLY = [(-26, 9.2, 52), (16, 9.6, 48)]          # Charly's own way in the flight shot; the camera looks at him
#  id, label, mark, animation, Charly's turn away from the camera, seconds, lens, camera from, to, looks at from, to (None: at Charly)
S = [('meadow', 'The meadow', 'flowers', 'wave', 8, 6, 44, (-10.5, -5.6, 86), (-8.6, -6.3, 83.5), (1, 1.5, 20), (1, 1.0, 20)),
     ('flight', 'Over the hives', 'path', 'fly', None, 7, 42, (-22, 11.5, 80), (8, 11.5, 76), None, None),
     ('square', 'Under the tree', 'path', 'point', -6, 6, 50, (7.4, 1.5, 32.5), (6.2, 1.1, 29.5), (.2, 3.6, 10), (.4, 3.2, 10)),
     ('monument', 'Where it began', 'path', 'point', 0, 5, 44, (1.9, 4.4, 29.4), (1.6, 3.9, 27.9), (1.2, 1.6, 17), (1.2, 1.6, 17)),
     ('fedora', 'At fedora', 'hive-fedora', 'cool', 0, 5, 42)+portrait('fedora', 13., 5), ('arch', 'At arch', 'hive-arch', 'point', 0, 5, 46)+portrait('arch'), ('docker', 'At docker', 'hive-docker', 'boxes', 0, 5, 44)+portrait('docker'), ('kubernetes', 'At kubernetes', 'hive-kubernetes', 'search', 0, 5, 46)+portrait('kubernetes'), 
     ('station', 'Harvest station', 'station', 'boxes', 10, 6, 46)+tuple(None for _ in range(4)),
     ('store', 'Repository', 'door', 'idle', 0, 6, 46, (47, 15, 17), (43, 13.5, 10), (27, 7, -16), (27, 7, -16)),
     ('tree', 'Charly, the tree', 'door', 'binoculars', 0, 5, 60, (5.9, 2.7, 21.8), (4.6, 2.3, 17.6), (.4, 7.6, -6), (.2, 6.8, -6)),
     ('door', 'Looking in', 'home', 'confident', 0, 5, 36, (0, 3.0, 14), (0, 2.4, 8), (0, 2.8, -3), (0, 2.3, -3)),
     ('control', 'Control room', 'home', 'coffee', 0, 5, 48, (1.7, 2.0, 2.0), (1.0, 1.9, 1.5), (-.2, 2.0, -5), (0, 1.9, -5)),
     ('above', 'From above', 'path', 'cheer', 0, 7, 46, (-58, 74, 132), (-36, 70, 138), (0, -10, 30), (0, -10, 30))]
o = []; yaw = lambda at, cam: float(np.degrees(np.arctan2(cam[0]-at[0], cam[2]-at[2])))
for i, l, m, c, tw, s, f, p0, p1, l0, l1 in S:
    at = FLY if i == 'flight' else [spots[m]]*2
    if i == 'station': q = spots['station']; t = g['STA_LOW']; p0, p1, l0, l1 = view(q, -70, 15, (t[0]*.6+q[0]*.4, q[1]+2.6, t[1]*.6+q[2]*.4), Point(*t).buffer(6), 9, 0, 1.7, 60)
    if i == 'flight': l0, l1 = [(x*.9, h+.2, z) for x, h, z in FLY]; turn = float(np.degrees(np.arctan2(FLY[1][0]-FLY[0][0], FLY[1][2]-FLY[0][2])))-24
    else: turn = yaw(at[0], p1)+tw
    o.append(dict(id=i, label=l, spot=m, clip=c, yaw=round(turn, 1), sec=s, fov=f, cam=[[round(float(v), 3) for v in q] for q in (p0, p1)], look=[[round(float(v), 3) for v in q] for q in (l0, l1)], at=[[round(float(v), 3) for v in q] for q in at]))
views = {}                                     # where the page puts the camera when you stand Charly on a mark yourself
for k, p in spots.items():
    if k == 'home': views[k] = dict(yaw=12, cam=[1.4, 2.1, 5.2], fov=46); continue
    h = HV.get(k[5:]) if k.startswith('hive-') else None
    if h: a, b, lk, _ = portrait(k[5:], 15.); views[k] = dict(yaw=yaw(p, a), cam=[float(a[j]-p[j]) for j in range(3)], look=[float(lk[j]-p[j]) for j in range(3)], fov=46); continue
    best = max(((min(free((p[0], p[2]), a, 22), 11)+1.5*np.cos(a), a) for a in np.radians(np.arange(-180, 180, 7.5)))); d = min(best[0]-1.5*np.cos(best[1])-1.2, 9); a = best[1]; views[k] = dict(yaw=float(np.degrees(a)), cam=[float(d*np.sin(a)), 2.1, float(d*np.cos(a))], fov=40)
json.dump(dict(spots=spots, views=views, shots=o), open('shots.json', 'w'), indent=1); bad = 0
for q in o:
    own_ = walls.difference(g['FOOT'](HV[q['spot'][5:]]).buffer(.3)) if q['spot'].startswith('hive-') else walls
    if q['id'] in ('door', 'control', 'store', 'above', 'flight', 'meadow'): continue
    for u in np.linspace(0, 1, 9):
        p = np.array(q['cam'][0])*(1-u)+np.array(q['cam'][1])*u; c = q['at'][0]
        if LineString([(p[0], p[2]), (c[0], c[2])]).buffer(.35).intersects(own_): bad += 1; print('BLOCKED', q['id'], round(float(u), 2))
print(len(o), 'shots', sum(q['sec'] for q in o), 's', bad, 'blocked', len(views), 'marks, nearest camera', round(min(float(np.hypot(v['cam'][0], v['cam'][2])) for v in views.values()), 1))
