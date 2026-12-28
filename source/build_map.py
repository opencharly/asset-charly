#!/usr/bin/env python3
"""The map of Charly's meadow as a picture: map.png. Built hives stand where they stand in the set, free
plots carry their number. Everything comes from plots.json and build_meadow.py, so the map cannot disagree with the set.
    node sprites.mjs sp.json ; python3 build_map.py path/to/build-charly-3d.py [out.png]"""
import sys, json, numpy as np, matplotlib, matplotlib.patheffects; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties; from matplotlib.path import Path as MP; from matplotlib.patches import PathPatch
from PIL import Image
out = sys.argv[2] if len(sys.argv) > 2 else 'charly-meadow-map.png'; src = open('build_meadow.py').read(); sys.argv = ['x', sys.argv[1]]; g = {'__name__': 'x', '__file__': 'build_meadow.py'}; exec(src[:src.index('NODES = []')], g); ns = {}; exec(src[src.index('PALS = dict('):src.index('AREA = [')], ns); PALS = ns['PALS']
P = json.load(open('plots.json'))['plots']; meta = json.load(open('sp/meta.json')); S = 18; X0, X1, Z0, Z1 = -111, 111, -47, 107; HD, FT = 330, 1050; Wp, Hp = int((X1-X0)*S), int((Z1-Z0)*S)+HD+FT; INK, CREAM, DARK, GOLD = '#1D1A1E', '#F9EBD7', '#2A2627', '#FDB515'
PART = dict(near=('#C98A2B', "OpenCharly's own"), west=('#2F6480', 'Linux distributions'), east=('#A8653B', 'Backends and substrates'))
fig = plt.figure(figsize=(Wp/100, Hp/100), dpi=100); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, Wp); ax.set_ylim(Hp, 0); ax.axis('off'); fig.patch.set_facecolor(CREAM); px = lambda x, z: ((np.asarray(x)-X0)*S, (np.asarray(z)-Z0)*S+HD); F = lambda s: FontProperties(fname='JetBrainsMono-ExtraBold.ttf', size=s*.72)
def poly(p, col, lw=0, ec=INK, z=1, **k):
    for q in getattr(p, 'geoms', [p]):
        if q.is_empty or q.geom_type != 'Polygon': continue
        v, c = [], []
        for r in [q.exterior, *q.interiors]: a = np.c_[px(*np.array(r.coords).T)]; v += list(a); c += [MP.MOVETO]+[MP.LINETO]*(len(a)-2)+[MP.CLOSEPOLY]
        ax.add_patch(PathPatch(MP(v, c), fc=col, ec=ec, lw=lw, zorder=z, joinstyle='round', **k))
def words(x, y, t, s, col=DARK, ha='center', va='center', z=60, **k): return ax.text(x, y, t, fontproperties=F(s), color=col, ha=ha, va=va, zorder=z, **k)
def tag(x, y, t, s, fc='#2B3440', col='#F2EAD8', z=58, ec=INK): w, h = len(t)*s*.60+s*.95, s*1.55; ax.add_patch(plt.matplotlib.patches.FancyBboxPatch((x-w/2, y-h/2), w, h, boxstyle=f'round,pad=0,rounding_size={s*.28}', fc=fc, ec=ec, lw=2.4, zorder=z)); words(x, y+s*.04, t, s, col, z=z+1)
def sprite(k, x, y, sc=1., z=None): i = Image.open(f'sp/{k}.png').convert('RGBA'); f = sc; i = i.resize((max(1, int(i.width*f)), max(1, int(i.height*f))), Image.LANCZOS); a, b = meta[k][0]*f, meta[k][1]*f; ax.imshow(np.asarray(i), extent=(x-a, x-a+i.width, y-b+i.height, y-b), zorder=z or 10+y/1000, interpolation='nearest'); return y-b
Pt, box = g['Point'], g['obox']; from shapely.geometry import box as R_; from shapely import affinity as AF; from shapely.ops import unary_union
frame = R_(X0+1.2, Z0+1.2, X1-1.2, Z1-1.2).buffer(-2).buffer(2); poly(frame, '#94A655', 5, z=0); rng = np.random.default_rng(3)
for col, n, lo, hi in (('#879B4C', 60, 5, 12), ('#9FB05E', 60, 4, 10)):       # the meadow in two or three greens, cut out like the set
    for _ in range(n): x, z = rng.uniform(X0, X1), rng.uniform(Z0, Z1); a = np.linspace(0, 2*np.pi, 24); r = rng.uniform(lo, hi)*(1+.22*np.sin(3*a+x)+.14*np.sin(5*a+z)); poly(g['Polygon'](np.c_[x+r*np.cos(a), z+.6*r*np.sin(a)]).buffer(0).intersection(frame), col, z=.5)
W, V = g['WORN'].intersection(frame), g['PAVED'].intersection(frame); poly(W.buffer(.10), '#8C7F4E', z=1); poly(W, '#C6B981', z=1.1); poly(V.buffer(.16), INK, z=1.2); poly(V, '#D3C8AC', z=1.3)
for x, z in rng.uniform([X0+4, Z0+4], [X1-4, Z1-4], (1500, 2)):
    if not g['STREETP'].contains(Pt(x, z)) and all(np.hypot(x-p['x'], z-p['z']) > 5.5 for p in P): a, b = px(x, z); ax.add_patch(plt.Circle((a, b), rng.uniform(2.6, 5), fc=['#EFE6D0', '#C24A30', '#5268A6', '#D9A92F', '#B98793'][rng.integers(5)], ec='none', zorder=1.5))
tree_ = lambda x, z, w: [poly(Pt(x+.5*w, z-.05*w).buffer(.95*w), '#5E7A3C', z=2), poly(AF.scale(Pt(x, z-.7*w).buffer(1.*w), 1, .92), '#64803E', 3, z=10+(px(x, z)[1])/1000), poly(AF.scale(Pt(x-.22*w, z-.95*w).buffer(.62*w), 1, .85), '#82994A', z=10.0001+(px(x, z)[1])/1000)]
[tree_(x, z, w) for x, z, w in g['ORCHARD'] if frame.buffer(-4).contains(Pt(x, z))]
a, b = [px(*q) for q in (g['STA_LOW'], g['STA_TOP'])]                       # the ropeway, drawn over everything it passes
at = {k: px(*q) for k, q in dict(stack=g['CHIM'], repository=g['COOL'], water=g['WT'], stalow=g['STA_LOW'], statop=g['STA_TOP'], tree=(0, -4), statue=g['WELL'], **{f'hall{i+1}': h[:2] for i, h in enumerate(g['HALLS'])}).items()}; k0 = S/30
for k, q in at.items(): sprite(k, *q, k0*(.86 if k in ('stack', 'tree') else 1.), z=9.5+q[1]/1000 if k.startswith('hall') else None)
y1, y2 = a[1]-4.6*S, b[1]-10.2*S; [ax.plot((a[0]+o, b[0]+o), (y1, y2), color=INK, lw=2.6, zorder=45) for o in (-9, 9)]
for t in np.linspace(.1, .9, 7): x, y = a[0]+(b[0]-a[0])*t, y1+(y2-y1)*t; ax.add_patch(plt.Rectangle((x-13, y+10), 26, 19, fc='#A8653B', ec=INK, lw=2.4, zorder=46)); ax.plot((x, x), (y, y+10), color=INK, lw=2, zorder=46)
def mini(x, y, no, col, s=1., z=20):          # a future building site: a mark on the map, nothing on the meadow
    a = np.radians(30+60*np.arange(7)); X_, Y_ = x+58*s*np.sin(a), y+.86*58*s*np.cos(a); ax.fill(X_, Y_, color='#F9EBD7', alpha=.55, zorder=z, lw=0); ax.plot(X_, Y_, color=col, lw=5*s, ls=(0, (2.4, 1.3)), zorder=z+.01, solid_capstyle='butt'); words(x, y+2*s, str(no), 38*s, col=DARK, z=z+.02)
for p in P:
    x, y = px(p['x'], p['z']); z = 10+y/1000
    if not p['hive']: mini(x, y, p['no'], PART[p['part']][0], 1., 55); continue
    poly(Pt(p['x']+.9, p['z']).buffer(3.6).intersection(frame), '#5E7A3C', z=2.2); sprite('h_'+p['hive'], x, y, (S*1.22)/60)
for p in P:
    if p['hive']:
        x, y = px(p['x'], p['z']); n = p['hive']; tag(x+17, y+60, n, 23); w = len(n)*23*.60/2+13; ax.add_patch(plt.Circle((x-w-9, y+60), 22, fc=CREAM, ec=PART[p['part']][0], lw=5, zorder=70)); words(x-w-9, y+61, str(p['no']), 21, z=71)
q = at['tree']; tag(q[0], q[1]+96, 'charly', 40, GOLD, DARK, z=72)
for k, t, dx, dy in (('stack', 'Chimney', 0, 44), ('repository', 'Repository', 0, 172), ('water', 'Water tower', -30, 92), ('stalow', 'Harvest station', 40, 104), ('hall1', 'Boiler hall', -120, 60), ('hall2', 'Machine hall', 150, 100), ('hall3', 'Machine hall', -40, 118), ('hall4', 'Machine hall', 60, 118)): x, y = at[k]; e = words(x+dx, y+dy, t, 23, '#33401F', z=57); e.set_path_effects([matplotlib.patheffects.withStroke(linewidth=6, foreground='#D8E0A8')]) if hasattr(matplotlib, 'patheffects') else None
# heading and key
built = [p for p in P if p['hive'] and p['hive'] != 'yours']; free = [p for p in P if not p['hive']]; words(70, 125, "Charly's meadow", 118, ha='left'); words(74, 242, f"Charly lives in the tree. {len(built)} hives stand on the meadow, {len(free)} sites are kept free for the next ones.", 40, '#5B4636', ha='left')
y0 = Hp-FT+55; cw = (Wp-140)/4; words(70, y0+20, 'Built', 52, ha='left')
for c, part in enumerate(('near', 'west', 'east')):
    col, name = PART[part]; x = 70+cw*(c if c < 2 else 2); L = sorted((p for p in built if p['part'] == part), key=lambda p: p['no']); ax.add_patch(plt.Rectangle((x, y0+70), cw*(2 if c == 2 else 1)-60, 9, fc=col, ec='none', zorder=60)); words(x, y0+118, name, 38, col, ha='left')
    L = ([dict(no='', hive='charly', part='near')] if part == 'near' else [])+L; rows = 8
    for i, p in enumerate(L):
        xx, yy = x+(i//rows)*cw, y0+186+(i % rows)*56; ax.add_patch(plt.Circle((xx+24, yy), 22, fc=GOLD if p['no'] == '' else CREAM, ec=col, lw=4.5, zorder=60)); words(xx+24, yy+1, str(p['no']), 20, z=61); words(xx+62, yy, p['hive']+('  (the tree)' if p['no'] == '' else ''), 33, ha='left')
        [ax.add_patch(plt.Rectangle((xx+62+(len(p['hive'])+1)*21+j*28+(260 if p['no'] == '' else 0), yy-13), 26, 26, fc=c_, ec=INK, lw=1.8, zorder=60)) for j, c_ in enumerate(PALS[p['hive']][:4])]
yy = y0+700; words(70, yy, 'Future building sites (meadow for now)', 52, ha='left'); mini(110, yy+105, 'n', '#5B4636', .72, 60)
rng_ = lambda L: ', '.join(str(p['no']) for p in sorted(L, key=lambda p: p['no'])); import textwrap
for i, (part, t) in enumerate((('near', 'middle'), ('west', 'west'), ('east', 'east'))):
    L = [p for p in free if p['part'] == part]; words(185, yy+82+i*72 if i < 2 else yy+82+i*72, f"{len(L)} {t}: ", 29, PART[part][0], ha='left'); words(185+len(f"{len(L)} {t}: ")*17.6, yy+82+i*72, rng_(L), 26 if len(L) < 33 else 25, ha='left')
KEEP = [k for k in PALS if k not in {p['hive'] for p in P}]; words(1700, yy, 'Designed, waiting for a plot', 52, ha='left') if 0 else None
words(Wp-70, 110, 'Designed, not on the map:', 28, '#5B4636', ha='right'); [words(Wp-70, 152+i*38, ', '.join(l), 27, ha='right') for i, l in enumerate((lambda K: (K[:5], K[5:]))([k for k in KEEP if k not in ('charly', 'yours')]))]
fig.savefig(out, dpi=100, facecolor=CREAM); print(out, Image.open(out).size, len(built), 'built', len(free), 'free')
