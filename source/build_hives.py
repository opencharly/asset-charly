#!/usr/bin/env python3
"""Every hive as an asset of its own: charly-hives.glb, 35 objects named hive-<name>, each with its lights and wheels.
    python3 build_hives.py path/to/build-charly-3d.py [out.glb]"""
import sys
src, out = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else 'charly-hives.glb'); s = open('build_meadow.py').read(); a = s.index('sky(); tree(); home(); INFO'); z = s.index('SEENP = {}'); sys.argv = ['x', src, out]
s = s[:a]+'''
land = lambda x, z: np.zeros(np.broadcast(np.asarray(x, float), np.asarray(z, float)).shape); surf = land; gw = C.gearshape(1., .0, 16).difference(Point(0, 0).buffer(.62)).union(unary_union([AF.rotate(rect(-.07, 0, .07, .7), 72*m, origin=(0, 0)) for m in range(5)]+[Point(0, 0).buffer(.2)]))
for i, k in enumerate(BUILDS):
    x, z = (i % 7)*12., (i//7)*14.; hive(i, x, z, 0, k, 1.); n = NODES[-1]; L = (GLOW, *LEDS.values(), *LAMPS.values()); ex = [q for S in L for g_ in S for q in g_]
    for R, p, r, c in COGS: ex += place(flat(gw.buffer(.03), 0, INK)+flat(gw.buffer(-.012), .02, c), p, s=r, R=R)
    [S.clear() for S in (*L, COGS)]; n['parts'] = n['parts']+[(v-[x, 0, z], t, c, o) for v, t, c, o in ex]; n['name'] = 'hive-'+k
SPOTS.clear(); HSPOTS.clear(); HIVES.clear(); FREE.clear()
'''+s[z:]
exec(compile(s, 'build_meadow.py', 'exec'), {'__name__': 'x', '__file__': 'build_meadow.py'})
