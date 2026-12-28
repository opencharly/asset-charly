# does anything that moves run into a building? bees, ropeway tubs, Charly in flight
import sys, json, numpy as np
s = open('build_meadow.py').read(); cut = s.index('SEENP = {}'); sys.argv = ['x', sys.argv[1]]; g = {'__name__': 'x', '__file__': 'build_meadow.py'}; exec(s[:cut], g)
info = g['INFO']; N = {n['name']: n for n in g['NODES']}; T = np.linspace(0, 1, 193); bad = 0
def low(name, p, r, drop):
    global bad
    for i, (h, q) in enumerate(zip(g['HIVES'], info)):
        a = np.radians(h[2]); dx, dz = p[:, 0]-h[0], p[:, 2]-h[1]; u, v = dx*np.cos(a)-dz*np.sin(a), dx*np.sin(a)+dz*np.cos(a); m = (abs(u) < 2.75*h[6]+r)&(abs(v) < 2.6*h[6]+r)&(p[:, 1]-drop < q['top']-.3)
        if m.any(): bad += 1; print(name, 'meets hive', i+1, 'gap', round(float((p[m, 1]-drop-q['top']).min()), 2))
    m = p[:, 1]-drop < g['surf'](p[:, 0], p[:, 2])+.5
    if m.any(): bad += 1; print(name, 'too low')
tubs = [np.array([n['path'](t % 1) for t in T]) for k, n in N.items() if k.startswith('Tub') and 'path' in n]; [low('tub', p, .8, 2.35) for p in tubs]
for nm, c, r, top in (('repository', g['COOL'], 8.7, 21.7), ('water tower', g['WT'], 4.4, 28.5)):
    for p in tubs: m = (np.hypot(p[:, 0]-c[0], p[:, 2]-c[1]) < r+.7)&(p[:, 1]-2.3 < float(g['land'](*c))+top); bad += bool(m.any()); m.any() and print('something meets', nm)
F = [g['Polygon'](h_) for h_ in [list(g['FOOT'](h).exterior.coords) for h in g['HIVES']]]; ov = [(a+1, b+1) for a in range(len(F)) for b in range(a) if F[a].intersection(F[b]).area > .6]; st = [a+1 for a, h in enumerate(g['HIVES']) if g['obox'](h[0], h[1], h[2], -2.2*h[6], -2.2*h[6], 2.2*h[6], 1.7*h[6]).intersection(g['STREETS']).area > .2]; print('houses overlapping', ov, 'houses standing in the street', st); bad += len(ov)+len(st)
B = [np.array([n['path'](t % 1) for t in T]) for k, n in N.items() if k.startswith('Bee') and 'Wing' not in k]; bad += sum(not g['way_clear'](p[:-1], info, .2) for p in B)
f = next(q for q in json.load(open('shots.json'))['shots'] if q['id'] == 'flight'); p = np.linspace(*map(np.array, f['at']), 193); low('Charly', p, 1.2, 0); print(len(B), 'bees,', len(tubs), 'tubs,', bad, 'collisions')
# the real shapes, in slices of height: no wall, roof or sail may run into a neighbour
P_ = g['MultiPoint']; H = [n for n in g['NODES'] if n['name'].startswith('Hive')]; W = [np.vstack([g['eu'](y=n['yaw']).apply(v)+n['pos'] for v, t, c, o in n['parts']]) for n in H]; hit = {}
for a in range(len(H)):
    for b in range(a):
        if np.hypot(*(H[a]['pos']-H[b]['pos'])[[0, 2]]) > 8: continue
        for y in np.arange(min(W[a][:, 1].min(), W[b][:, 1].min())+1.4, 14, .5):
            q = [P_(w[abs(w[:, 1]-y) < .3][:, [0, 2]]).convex_hull for w in (W[a], W[b])]; s_ = q[0].intersection(q[1]).area
            if s_ > .12: hit.setdefault((H[a]['name'], H[b]['name']), []).append((round(float(y), 1), round(s_, 2)))
print('buildings touching:', {k: max(v, key=lambda t: t[1]) for k, v in hit.items()})

F_ = [Point(h[0], h[1]).buffer(3.2) for h in g['FREE']] if 'Point' in globals() else [g['Point'](h[0], h[1]).buffer(3.2) for h in g['FREE']]; al = g['HIVES']+g['FREE']
big = g['unary_union']([g['obox'](h[0], h[1], h[2], -h[3]*.95, -h[5]*.9, h[3]*.95, 1) for h in g['HALLS']]+[g['Point'](*c).buffer(r) for c, r in ((g['CHIM'], 2.8), (g['COOL'], 8.8), (g['WT'], 4.4), (g['STA_LOW'], 4), (g['STA_TOP'], 3), )]+[g['Point'](x, z).buffer(.6) for x, z, w in g['ORCHARD']]+[g['PAVED'], g['WORN']])
print(len(al), 'places,', len(F_), 'free; sites touching each other, a hive, a path or a building:', [(g['FREE'][a][3]) for a in range(len(F_)) if any(F_[a].intersects(F_[b]) for b in range(a)) or any(F_[a].intersects(g['FOOT'](h)) for h in g['HIVES']) or F_[a].intersects(big)])
# would the biggest house fit on every free place without touching a neighbour's plot?
T_ = [g['obox'](h[0], h[1], h[2], -2.95*h[6], -2.5*h[6], 2.95*h[6], 3.3*h[6]) for h in al]; print('plots too tight for a full-size hive:', [(al[a][3], al[b][3]) for a in range(80) for b in range(a) if T_[a].intersects(T_[b])], [al[a][3] for a in range(80) if T_[a].intersects(big)])
