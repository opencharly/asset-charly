#!/usr/bin/env python3
"""Lays out the meadow: 80 building sites with the same amount of ground each, and the hives that exist today spread evenly
over them, so that no part of the meadow is fuller than another. Distributions stand in the west, OpenCharly's own hives in
the middle, backends and substrates in the east. Writes plots.json. Run it only to start over: it moves everything.
    python3 layout.py path/to/build-charly-3d.py"""
import sys, json, numpy as np
from scipy.optimize import linear_sum_assignment
from shapely.geometry import Point, Polygon
from shapely.prepared import prep
src = open('build_meadow.py').read(); sys.argv = ['x', sys.argv[1]]; g = {'__name__': 'x', '__file__': 'build_meadow.py'}; exec(src[:src.index('# Who lives where')], g)
q = np.random.default_rng(5); a = np.linspace(0, 2*np.pi, 90, endpoint=False); e = .72
rim = Polygon([(94*np.sign(np.cos(t))*abs(np.cos(t))**e, 31+63*np.sign(np.sin(t))*abs(np.sin(t))**e) for t in a]); ok = prep(rim.difference(g['FIXED'].buffer(3.6)))
X, Z = np.meshgrid(np.arange(-95, 95.1, .9), np.arange(-34, 96, .9)); R = np.c_[X.ravel(), Z.ravel()]; IN = np.array([ok.contains(Point(p)) for p in R]); G = R[IN]; ALL = R[[prep(rim).contains(Point(p)) for p in R]]
def relax(P, it):                              # every site takes the middle of the ground that is nearest to it
    for _ in range(it):
        n = np.argmin(((G[:, None]-P[None])**2).sum(-1), 1); C = np.array([G[n == k].mean(0) if (n == k).any() else G[q.integers(len(G))] for k in range(len(P))]); P = G[np.argmin(((G[:, None]-C[None])**2).sum(-1), 0)]
    return P
def gap(P): d = np.hypot(*(P[:, None]-P[None]).transpose(2, 0, 1)); return np.sort(d+np.eye(len(P))*1e3, 1)[:, 0]
best = max((relax(G[q.choice(len(G), 80, False)], 60) for _ in range(8)), key=lambda P: gap(P).min()+.5*np.percentile(gap(P), 10)); P = best; print('sites: nearest neighbour', gap(P).min().round(1), 'to', gap(P).max().round(1))
D2 = ((ALL[:, None]-P[None])**2).sum(-1); cost = lambda S: D2[:, S].min(1).mean()-1.2*gap(P[S]).min()
top = None; DD = np.hypot(*(P[:, None]-P[None]).transpose(2, 0, 1))+np.eye(80)*1e3; D2 = D2[::3]; HID = (P[:, 1] < -11)&(abs(P[:, 0]+2) < 17)          # nobody lives where the tree hides the house
for _ in range(10):                            # which sites carry today's hives: the choice that leaves no big empty patch
    S = q.choice(np.flatnonzero(~HID), 24, False); c = np.inf
    while True:
        b = None
        for i in range(24):                    # move one hive to the best other site
            K = np.delete(S, i); m = D2[:, K].min(1); d = np.minimum(m[:, None], D2).mean(0)-1.2*np.minimum(DD[K][:, K].min(), DD[K].min(0)); d[K] = np.inf; d[HID] = np.inf; j = int(np.argmin(d))
            if b is None or d[j] < b[0]: b = (d[j], i, j)
        if b[0] >= c-1e-9: break
        c = b[0]; S = S.copy(); S[b[1]] = b[2]
    if top is None or c < top[0]: top = (c, S)
S = np.array(top[1]); print('hives: nearest neighbour', gap(P[S]).min().round(1), 'to', gap(P[S]).max().round(1))
near, west = 'deploy devtools ai desktop verify platform services'.split(), 'fedora debian arch ubuntu cachyos'.split(); east = 'vm qemu libvirt krun docker podman containerd pod kubernetes kindcluster kubevirt local'.split(); H = near+west+east
part = lambda k: 'near' if k in near else 'west' if k in west else 'east'; xs = P[S][:, 0]; W = np.array([{'near': 1.1*abs(xs+6)+.3*abs(P[S][:, 1]-25), 'west': xs*1.6, 'east': -xs*1.6}[part(k)] for k in H]); r, c = linear_sum_assignment(W); at = {H[i]: int(S[j]) for i, j in zip(r, c)}
kin = [('docker', 'podman'), ('podman', 'containerd'), ('docker', 'containerd'), ('containerd', 'krun'), ('vm', 'qemu'), ('vm', 'libvirt'), ('qemu', 'libvirt'), ('krun', 'vm'), ('pod', 'podman'), ('pod', 'kubernetes'), ('kubernetes', 'kindcluster'), ('kubernetes', 'kubevirt'), ('kubevirt', 'vm'), ('debian', 'ubuntu'), ('arch', 'cachyos'), ('platform', 'verify'), ('deploy', 'verify'), ('devtools', 'platform'), ('ai', 'desktop'), ('services', 'deploy')]
low = dict(local=1, devtools=1, vm=1, cachyos=1, podman=1); score = lambda A: sum(np.hypot(*(P[A[a]]-P[A[b]])) for a, b in kin)-.35*sum(P[A[k]][1] for k in low)
cur = score(at)
for _ in range(20000):                         # related hives become neighbours, low houses stand in front of tall ones
    a_, b_ = q.choice(H, 2, False)
    if part(a_) != part(b_): continue
    at[a_], at[b_] = at[b_], at[a_]; s = score(at)
    if s <= cur: cur = s
    else: at[a_], at[b_] = at[b_], at[a_]
tw = g['WT']; dark = (abs(P[:, 0]-tw[0]) < 7)&(P[:, 1] < tw[1])&(P[:, 1] > tw[1]-26)     # not behind the water tower either
for k in H:
    if dark[at[k]]: free = [i for i in range(80) if i not in at.values() and not dark[i] and not HID[i]]; at[k] = max(free, key=lambda i: min(np.hypot(*(P[i]-P[at[o]])) for o in H if o != k)-.8*np.hypot(*(P[i]-P[at[k]]))); print(k, 'moved out from behind the water tower')
own = {v: k for k, v in at.items()}; cut = sorted(P[S][:, 0]); xw = max(P[at[k]][0] for k in west); xe = min(P[at[k]][0] for k in east)
order = sorted(range(80), key=lambda i: np.hypot(P[i][0], P[i][1]+4)); O = []
for no, i in enumerate(order, 1):
    x, z = P[i]; k = own.get(i); turn = float(np.clip(-x*.62, -44, 44)+q.uniform(-9, 9)); w = min(at, key=lambda n: np.hypot(*(P[at[n]]-P[i]))); O.append(dict(no=no, x=round(float(x), 2), z=round(float(z), 2), turn=round(turn, 1), part=part(k or w), hive=k, size={'krun': .98}.get(k, 1.04)))
json.dump(dict(about="Every building site on Charly's meadow; the Charly hive itself is the tree and needs none. A site without a hive is plain meadow, marked only on the map. To build one, write its name (a key of BUILDS in build_meadow.py) into 'hive'; nothing else moves. part: near = OpenCharly's own, west = Linux distributions, east = backends and substrates.", plots=O), open('plots.json', 'w'), indent=1)
