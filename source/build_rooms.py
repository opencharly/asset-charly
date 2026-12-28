#!/usr/bin/env python3
"""The insides of the hives: charly-rooms.glb, one film set per hive on the meadow, and rooms.json with marks and shots.
Every room is 'charly explains it here': one exhibit that shows what the hive is about, in the colours of the house, with free
floor for Charly at the right and a board with one real line of charly on it. The board is its own object (SignBoard-<hive>),
so a video can hide it or write something else. Rooms are open at the front, 13 units wide, 9 deep; Charly is 2.4 tall.
    python3 build_rooms.py path/to/build-charly-3d.py [out.glb] [only this hive]"""
import sys, json, contextlib
src, out = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else 'charly-rooms.glb'); ONLY = sys.argv[3:]
GEN = open('build_meadow.py').read(); CUT = GEN.index('sky(); tree(); home(); INFO'), GEN.index('SEENP = {}'); sys.argv = ['x', src, out]
exec(compile(GEN[:CUT[0]], 'build_meadow.py', 'exec'))
LIGHT = '#FFE0A0'; EMIT.update((LIGHT, '#FFC861')); WOOD, WOOD2, WOOD3 = '#8A6A4E', '#B08A5C', '#5B4636'; BOX = '#E3A52B'; PAPER = '#F2EAD8'; ORG = {}; SHOTS = []; MARKS = {}
Q_ = lambda k: PALS[k][0]
def pipe(path, r, col, w=.03, M=10, **k):       # as in the meadow, but the frame is carried along the bends, so nothing twists
    p = np.array(path, float); p = p[np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-6]]; q = np.gradient(p, axis=0); q /= np.linalg.norm(q, axis=1, keepdims=True); a = unit(np.cross(q[0], [.31, .2, .93])); A_ = [a]
    for d in q[1:]: a = unit(a-d*(a@d)); A_.append(a)
    A_ = np.array(A_); b = np.cross(q, A_); th = np.arange(M)*2*np.pi/M; d = A_[:, None]*np.cos(th)[None, :, None]+b[:, None]*np.sin(th)[None, :, None]; n = len(p); i = np.arange((n-1)*M).reshape(n-1, M); j = np.roll(i, -1, 1); t = np.vstack([np.stack([i, j+M, i+M], -1).reshape(-1, 3), np.stack([i, j, j+M], -1).reshape(-1, 3)]); mk = lambda rr: (p[:, None]+d*rr).reshape(-1, 3); v = mk(r); f = np.cross(v[t[:, 1]]-v[t[:, 0]], v[t[:, 2]]-v[t[:, 0]]); t = t if (f*(v-np.repeat(p, M, 0))[t[:, 0]]).sum() > 0 else t[:, ::-1]
    return [(v, t, col, False), (mk(r+w), t[:, ::-1], INK, True)]
class Room(House):
    def __init__(b, key, O): super().__init__(key); b.E, b.O, b.sh, b.anims, b.floorc = [], V(*O), [], 0, '#A9A294'
    # -- the shell --
    def shell(b, plan, H, wall, floor, roof=None, top=None, s=1., line=True, skirt=None, out_=None, front=True):
        c = V(np.mean([p[0] for p in plan]), 0, np.mean([p[1] for p in plan])); b.H, b.plan, b.floorc = H, plan, floor; b.fl = Polygon([(x, -z) for x, z in plan]).buffer(0); F = []
        b.floor = Face(lambda v, zz: np.c_[v[:, 0], np.broadcast_to(np.asarray(zz, float), len(v)), -v[:, 1]], b.fl); b.pat_flat(b.floor, floor)
        for (x0, z0), (x1, z1) in zip(plan[:-1], plan[1:]):
            m = V((x0+x1)/2, H/2, (z0+z1)/2); n = V(-(z1-z0), 0, x1-x0); n = unit(n); n = n if n@(c-m*[1, 0, 1]) > 0 else -n; f = b.face([(x0, 0, z0), (x1, 0, z1), (x1, H, z1), (x0, H, z0)], wall, m-n*3, False); F.append(f); o = n*-.28
            b.face([V(x0, -.3, z0)+o, V(x1, -.3, z1)+o, V(x1, H, z1)+o, V(x0, H, z0)+o], out_ or mixc(wall, '#3A3640', .45), m+n*3, False); b.face([V(x0, H, z0), V(x1, H, z1), V(x1, H, z1)+o, V(x0, H, z0)+o], INK, V(0, -9, 0), False)
            b.P += rod((x0, .02, z0), (x1, .02, z1), .03, INK)+rod((x0, H, z0), (x1, H, z1), .03, INK)
            if line: b.P += rod((x0, 0, z0), (x0, H, z0), .022, INK, 3)
            if skirt: b.fill(f, rect(-f.w, 0, f.w, .22), skirt, .02)
        L, R = plan[0], plan[-1]
        for x, z_ in (L, R): b.P += rod((x, -.3, z_), (x, H, z_), .07, INK)
        b.P += block((0, -.36, c[2]), (max(abs(L[0]), abs(R[0]))+.3, .3, (max(p[1] for p in plan)-min(p[1] for p in plan))/2+.25), '#5A5550', .05, .05) if front else []
        if roof:
            t = [((x-c[0])*s+c[0], (z_-c[2])*s+c[2]) for x, z_ in plan]; T_ = top or H
            for k in range(len(plan)-1): A, B, C_, D_ = (*plan[k],), (*plan[k+1],), t[k+1], t[k]; b.face([V(A[0], H, A[1]), V(B[0], H, B[1]), V(C_[0], T_, C_[1]), V(D_[0], T_, D_[1])], roof, V((A[0]+B[0])/2*1.2, T_+6, (A[1]+B[1])/2*1.2), True) if s < .999 else None
            b.fill(Face(lambda v, zz: np.c_[v[:, 0], T_-np.broadcast_to(np.asarray(zz, float), len(v)), v[:, 1]], None), Polygon(t).buffer(0), roof if s > .999 else LIGHT, 0)
        return F
    def pat_flat(b, f, col, z=0.): v, t = grid_tri(f.poly, .9); b.P.append((f.put(v, z), t, col, False))
    @contextlib.contextmanager
    def at(b, x, y, z, yaw=0, s=1., shadow=True):      # everything made inside stands here
        n, e = len(b.P), len(b.E); yield b; R = eu(y=yaw); T_ = lambda L: [(R.apply(v*s)+V(x, y, z), t, c, o) for v, t, c, o in L]; b.P[n:] = T_(b.P[n:]); b.E[e:] = T_(b.E[e:])
        if shadow and len(b.P) > n:
            w = np.vstack([v for v, _, c, o in b.P[n:] if not o]+[np.zeros((0, 3))]); 
            if len(w) > 2: q = w[:, [0, 2]]-L_[[0, 2]]*np.minimum(w[:, 1:2], 2.2)*.42; b.sh.append(MultiPoint(np.vstack([q, w[w[:, 1] < y+.4][:, [0, 2]]])).convex_hull)
    # -- things --
    def B(b, x, y, z, w, h, d, col, r=.05, ln=.035): b.P += block((x, y+h/2, z), (w/2, h/2, d/2), col, min(r, w/3, h/3, d/3), ln)          # a block standing on y; full sizes
    def L(b, prof, col, x=0, y=0, z=0, k=16, w=.035): b.P += lathe(prof, col, w, k, (x, y, z))
    def rods(b, pts, r, col, n=5): b.P += [q for p, q_ in zip(pts[:-1], pts[1:]) for q in rod(p, q_, r, col, n)]
    def tube(b, pts, r, col, rad=.3): b.P += pipe(bend(pts, rad, 4) if len(pts) > 2 else np.array(pts, float), r, col, .03, 8)
    def fac(b, x, y, z, yaw=0): R = eu(y=yaw); return lambda v, zz: R.apply(np.c_[v[:, 0], v[:, 1], np.broadcast_to(np.asarray(zz, float), len(v))])+V(x, y, z)          # a place to paint on
    def pt(b, poly, col, put, z=.01, glow=False): (b.E if glow else b.P).extend(draw(poly, z, col, put, 9))
    def tag(b, txt, x, y, z, s=.5, yaw=0):             # an enamel sign on its own board
        g_ = text(txt, .62*s); w = (g_.bounds[2]-g_.bounds[0])+.72*s; R = eu(y=yaw); b.P += [(R.apply(v)+V(x, y, z), t, c, o) for v, t, c, o in block((0, 0, -.05), (w/2, .46*s, .045), '#2B3440', .03, .03)]; b.P += label(txt, 0, b.fac(x, y, z+.0, yaw), s)
    def cbox(b, x, y, z, s=1., col=BOX, yaw=0):        # the box: one description of what should run, the same thing in every room
        with b.at(x, y, z, yaw, s, False): b.box_parts(col)
    def box_parts(b, col=BOX): b.B(0, 0, 0, .9, .78, .9, col, .06); b.B(0, .74, 0, .98, .12, .98, mixc(col, '#3A2A1A', .28), .04); [b.pt(hexagon(0, .38, .25), DARK, b.fac(*(eu(y=q).apply([0, 0, .45])), q), .012) or b.pt(hexagon(0, .38, .17), CREAM, b.fac(*(eu(y=q).apply([0, 0, .45])), q), .02) for q in (0, 90, 180, 270)]
    def table(b, w, d, h, col, legs=WOOD3): b.B(0, h-.12, 0, w, .12, d, col, .03); [b.B(sx*(w/2-.14), 0, sz*(d/2-.14), .13, h-.12, .13, legs, .02, .025) for sx in (-1, 1) for sz in (-1, 1)]
    def stool(b, x, z, col, h=.55): b.L([(.26, h-.08), (.30, h-.02), (.30, h+.06), (.0, h+.08)], col, x, 0, z, 12, .03); [b.P.extend(rod((x+.20*np.cos(q), 0, z+.20*np.sin(q)), (x+.10*np.cos(q), h, z+.10*np.sin(q)), .035, INK, 4)) for q in (.5, 2.6, 4.7)]
    def shelf(b, w, h, d, n, col, back=None):          # returns the heights of the boards
        b.B(-w/2, 0, 0, .1, h, d, col, .02, .03); b.B(w/2, 0, 0, .1, h, d, col, .02, .03); y = np.linspace(.12, h-.08, n+1); [b.B(0, q-.04, 0, w, .08, d, col, .02, .025) for q in y]
        if back: b.B(0, 0, -d/2, w, h, .05, back, .01, .02)
        return y[:-1]+.045
    def drawers(b, w, h, d, nx, ny, col, front, tag=None):
        b.B(0, 0, 0, w, h, d, col, .04); f = b.fac(0, 0, d/2)
        for i in range(nx):
            for j in range(ny): x0 = -w/2+w*(i+.5)/nx; y0 = h*(j+.5)/ny; e = rect(x0-w/nx/2+.05, y0-h/ny/2+.05, x0+w/nx/2-.05, y0+h/ny/2-.05, .02); b.pt(e.buffer(.02), INK, f, .01); b.pt(e, front if isinstance(front, str) else front[(i*3+j*5) % len(front)], f, .02); b.pt(Point(x0, y0).buffer(.045, quad_segs=3), INK, f, .03)
    def lamp(b, x, z, y, col, r=.5, drop=None): top = drop or getattr(b, 'H', 5.6); b.P += rod((x, y+.3, z), (x, top, z), .022, INK, 4)+lathe([(r, y), (r*.85, y+.12), (.12, y+.42), (.08, y+.5)], col, .03, 14, (x, 0, z)); b.E += lathe([(.0, y-.10), (r*.45, y-.02), (r*.5, y+.04), (r*.9, y+.03)], LIGHT, 0, 14, (x, 0, z))
    def screen(b, x, y, z, w, h, kind='term', yaw=0, frame='#2B3440', ink_='#7FD1C7', stand=0.):
        R = eu(y=yaw); q = b.q; f = b.fac(x, y, z, yaw); b.P += [(R.apply(v)+V(x, y, z), t, c, o) for v, t, c, o in block((0, 0, -.06), (w/2+.08, h/2+.08, .06), frame, .04, .03)+(block((0, -h/2-stand/2, -.08), (.08, stand/2, .05), frame, .02, .02)+block((0, -h/2-stand, -.02), (.38, .04, .24), frame, .02, .02) if stand else [])]; d = lambda p, c, k: b.pt(p, c, f, k, True); d(rect(-w/2, -h/2, w/2, h/2), '#173038', .015)
        if kind == 'term': [d(rect(-w/2+.12+.12*(j % 3 == 1), y_-.035, -w/2+.12+(w-.3)*q.uniform(.25, .95), y_+.035), ('#7FD1C7', '#F2A33A', '#BFEDE4')[int(q.integers(3))], .025) for j, y_ in enumerate(np.arange(h/2-.18, -h/2+.1, -.17))]
        elif kind == 'split': [b.pt(rect(-w/2+.05+i*w/2, -h/2+.05+j*h/2, -w/2+i*w/2+w/2-.05, -h/2+j*h/2+h/2-.05), ('#1F4048', '#23384A', '#2B3440', '#1F4048')[i+2*j], f, .02, True) or [d(rect(-w/2+.13+i*w/2, y_, -w/2+.13+i*w/2+w/2*q.uniform(.2, .75), y_+.05), ('#7FD1C7', '#F2A33A')[int(q.integers(2))], .03) for y_ in np.arange(-h/2+.14+j*h/2, -h/2+j*h/2+h/2-.12, .13)] for i in (0, 1) for j in (0, 1)]
        elif kind == 'chart': [d(rect(-w/2+.15+(w-.3)*i/7, -h/2+.12, -w/2+.15+(w-.3)*(i+.7)/7, -h/2+.12+(h-.3)*(.25+.7*abs(np.sin(i*1.3+1)))), '#7FD1C7' if i % 3 else '#F2A33A', .025) for i in range(7)]
        elif kind == 'desk':
            d(rect(-w/2, -h/2, w/2, h/2), SKYS[4], .02); d(Polygon([(-w/2, -h/2), (w/2, -h/2), (w/2, -h*.12), (w*.2, -h*.02), (-w*.1, -h*.16), (-w/2, -h*.04)]), '#64865F', .025); d(rect(-w/2, -h/2, w/2, -h/2+h*.08), '#2B3440', .03)
            for px_, py, ww, hh, c, e_ in ((-.18, .12, .44, .50, '#F2EAD8', 0), (.20, -.04, .40, .46, '#2B3440', .04)): r_ = rect((px_-ww/2)*w, (py-hh/2)*h, (px_+ww/2)*w, (py+hh/2)*h); d(r_.buffer(.02*w), INK, .04+e_); d(r_, c, .05+e_); x0, y0, x1, y1 = r_.bounds; d(rect(x0, y1-h*.07, x1, y1), b.pal[0], .06+e_); [d(rect(x0+.05*w, y1-h*(.13+.07*k), x0+(x1-x0)*q.uniform(.4, .9), y1-h*(.105+.07*k)), '#A7AEAF' if c == '#F2EAD8' else '#7FD1C7', .06+e_) for k in range(4)]
        elif kind == 'tick': [d(rect(-w/2+.42, y_-.04, w/2-.15-.3*q.uniform(), y_+.04), '#BFEDE4', .025) or d(stroke([(-w/2+.13, y_), (-w/2+.2, y_-.07), (-w/2+.32, y_+.08)], .045), '#5FD38A', .03) for y_ in np.arange(h/2-.2, -h/2+.1, -.23)]
    def view(b, f, x, y, w, h, shape='sq', frame='#33343D', nx=2, ny=2, sun=True):       # a window with the meadow in it
        A = dict(sq=rect(x-w, y-h, x+w, y+h, min(w, h)*.12), round=AF.scale(Point(x, y).buffer(1, quad_segs=10), w, h), arch=unary_union([rect(x-w, y-h, x+w, y+h-w), Point(x, y+h-w).buffer(w, quad_segs=8)]), hex=AF.scale(hexagon(x, y, 1), w, h))[shape]; mk = lambda p, z, c: [b.E.append((*tri2(f.put, g_, z, f.curved), c, False)) for g_ in getattr(p, 'geoms', [p]) if g_.geom_type == 'Polygon' and g_.area > 1e-4]
        b.fill(f, A.buffer(.17), INK, .012); b.fill(f, A.buffer(.14), frame, .02); b.fill(f, A.buffer(.03), INK, .03); g0 = y-h; y1 = y+h
        for k, c in enumerate((SKYS[1], SKYS[2], SKYS[3], SKYS[4])): mk(A.intersection(rect(x-w, g0+2*h*(.32+.17*k), x+w, y1+1 if k == 3 else g0+2*h*(.32+.17*(k+1)))), .04, c)
        xs = np.linspace(x-w, x+w, 12); mk(A.intersection(Polygon([(x-w, g0), *[(u, g0+2*h*(.38+.05*np.sin(u*1.7+x))) for u in xs], (x+w, g0)])), .045, HILL2); mk(A.intersection(Polygon([(x-w, g0), *[(u, g0+2*h*(.27+.03*np.sin(u*2.3+x*2))) for u in xs], (x+w, g0)])), .05, GRASS2)
        [mk(A.intersection(Point(b.q.uniform(x-w, x+w), g0+2*h*b.q.uniform(.03, .22)).buffer(.045, quad_segs=2)), .055, ('#F7EBD0', '#E4553B', '#F2A33A')[int(b.q.integers(3))]) for _ in range(int(9*w))]
        m = [rect(x-w+2*w*k/nx-.03, y-h-.1, x-w+2*w*k/nx+.03, y+h+.1) for k in range(1, nx)]+[rect(x-w-.1, y-h+2*h*k/ny-.03, x+w+.1, y-h+2*h*k/ny+.03) for k in range(1, ny)]
        if m: b.fill(f, unary_union(m).intersection(A.buffer(.05)), frame, .07)
        if sun:                                # where its light falls on the floor
            v = f.put(np.array(A.simplify(.03).exterior.coords), 0); n = f.put(np.array([[x, y]]), 1.)[0]-f.put(np.array([[x, y]]), 0.)[0]
            if n@L_ < -.2: p = v-L_*(v[:, 1:2]/L_[1]); P_ = Polygon(np.c_[p[:, 0], -p[:, 2]]).buffer(0).intersection(b.fl.buffer(-.1)); b.fill(b.floor, P_, mixc(b.floorc, '#FFE9B8', .5), .016)
    def gear(b, x, y, z, r, col, speed=1, yaw=0, teeth=16, hub=True):
        gw = C.gearshape(1., .0, teeth).difference(Point(0, 0).buffer(.66)).union(unary_union([AF.rotate(rect(-.08, 0, .08, .72), 72*m, origin=(0, 0)) for m in range(5)]+[Point(0, 0).buffer(.22)])); b.move('Gear', place(flat(gw.buffer(.03), -.03, INK, both=True)+flat(gw, .03, col)+flat(gw.buffer(-.10).buffer(.02), .05, mixc(col, '#FFFFFF', .16)), s=r), (x, y, z), yaw, turn=lambda t: eu(z=360*speed*t))
    def move(b, name, parts, pos, yaw=0, **kw):        # a thing with a life of its own; its path is told in room coordinates
        b.anims += 1; kw = {k: ((lambda t, f=f: b.O+f(t)) if k == 'path' else f) for k, f in kw.items()}; add(f'{name}{b.anims}-{b.key}', [(v, t, grade(c), o) for v, t, c, o in parts], tuple(b.O+V(*pos)), yaw, **kw)
    def part(b, fn): n, e = len(b.P), len(b.E); fn(); p = b.P[n:]+b.E[e:]; del b.P[n:]; del b.E[e:]; return p          # build something without leaving it in the room
    def blink(b, parts, on): b.move('Glow', parts, (0, 0, 0), show=on)
    def bulb(b, x, y, z, r, on, col='#5FD38A'): b.L([(r*1.35, y-.02), (r*1.35, y), (0, y+.01)], INK, x, 0, z, 10, 0); b.blink(lathe([(0, y-r), (r*.8, y-r*.6), (r, y), (r*.8, y+r*.6), (0, y+r)], col, 0, 10, (x, 0, z)), on)
    def plant(b, x, z, s=1., pot='#A8653B', y=0):
        b.L([(.26*s, 0), (.36*s, .5*s), (.40*s, .52*s), (.40*s, .6*s), (.3*s, .6*s)], pot, x, y, z, 12, .03)
        for k in range(9): q = k*2.4; l = s*b.q.uniform(.7, 1.15); d = V(np.cos(q), 0, np.sin(q)); w = V(-d[2], 0, d[0])*.13*s; o = V(x, y+.55*s, z); v = np.array([o, o+d*l*.35+w+V(0, l*.6, 0), o+d*l*.35-w+V(0, l*.6, 0), o+d*l*.8+V(0, l*.72, 0)]); t = np.array([(0, 1, 2), (1, 3, 2)]); b.P.append((v, np.vstack([t, t[:, ::-1]]), ('#4C6A35', '#64803E', '#3B5632')[k % 3], False))
    def board(b, lines, x=4.7, y=3.7, z=-1.5, yaw=-30, s=.21, post=True):          # one real line of charly
        s = min(s, 2.75/(max(map(len, lines))*.6)); ps = [text(l, s) for l in lines]; w = max(p.bounds[2]-p.bounds[0] for p in ps)+.55; h = .46*len(lines)*s/.24+.36; R = eu(y=yaw); f = lambda v, zz: R.apply(np.c_[v, np.broadcast_to(np.asarray(zz, float), len(v))])+V(x, y, z); parts = [(R.apply(v)+V(x, y, z), t, c, o) for v, t, c, o in block((0, 0, -.07), (w/2+.10, h/2+.10, .06), WOOD3, .04, .035)]+draw(rect(-w/2, -h/2, w/2, h/2), .0, '#26302C', f, 9)
        for k, (l, p) in enumerate(zip(lines, ps)): x0 = p.bounds[0]-(len(l)-len(l.lstrip()))*.6*s; yy = h/2-.18-(k+.5)*(h-.36)/len(lines); parts += draw(AF.translate(p, -w/2+.27-x0, yy), .014, '#F4EEDF' if not l.startswith('#') else '#F2A33A', f, 9)
        b.move('SignBoard', parts, (0, 0, 0)) if False else add(f'SignBoard-{b.key}', parts, tuple(b.O))
        if post: b.P += [q for m in (-1, 1) for q in rod(R.apply([m*w*.36, -y, -.12])+V(x, y, z), R.apply([m*w*.36, 0, -.12])+V(x, y, z), .05, WOOD3, 5)]
    def done(b):
        if b.sh:
            u = AF.scale(unary_union(b.sh), 1, -1, origin=(0, 0)).intersection(b.fl.buffer(-.02)).buffer(.03).simplify(.02); b.fill(b.floor, u, mixc(b.floorc, '#2A2430', .42), .020)
        x, y, z = b.O; add(f'Room-{b.key}', [(v, t, grade(c), o) for v, t, c, o in b.P], tuple(b.O)); b.E and add(f'Screens-{b.key}', b.E, tuple(b.O))
RECT = lambda w=6.4, f=4.6, k=4.6: [(-w, f), (-w, -k), (w, -k), (w, f)]
CHAM = lambda w=6.4, f=4.6, k=4.8, c=2.2: [(-w, f), (-w, -k+c), (-w+c, -k), (w-c, -k), (w, -k+c), (w, f)]
ROUND = lambda r=6.4, f=4.6, n=12, k=.86: [(-r, f)]+[(-r*np.cos(t), -r*k*np.sin(t)+.4) for t in np.linspace(0, np.pi, n)]+[(r, f)]
exec(compile(open('rooms.py').read(), 'rooms.py', 'exec'))
KEYS_ = [h[4] for h in HIVES]; HIVES, FREE = [], []; SPOTS.clear(); HSPOTS.clear(); land = lambda x, z: np.zeros(np.broadcast(np.asarray(x, float), np.asarray(z, float)).shape)
assert set(KEYS_) == set(ROOMS), set(KEYS_) ^ set(ROOMS)
for i, k in enumerate(sorted(KEYS_)):
    if ONLY and k not in ONLY: continue
    O = ((i % 6)*44., 0, (i//6)*44.); rng = np.random.default_rng(i+50); b = Room(k, O); r = dict(clip='present', mark=(3.3, 1.2), cam=((.5, 2.75, 8.7), (.1, 2.6, 7.7)), look=((.2, 2.15, -1.6), (.1, 2.15, -1.6)), fov=42); r.update(ROOMS[k][0](b) or {}); b.board(ROOMS[k][1], **r.get('board', {})); b.done(); x, _, z_ = O; at_ = [r['mark'][0]+x, 0., r['mark'][1]+z_]; SPOTS['in-'+k] = (at_[0], at_[2], 0)
    w = lambda p: [p[0]+x, p[1], p[2]+z_]; cam = [w(q) for q in r['cam']]; turn = float(np.degrees(np.arctan2(cam[1][0]-at_[0], cam[1][2]-at_[2]))); SHOTS.append(dict(id='in-'+k, room=k, label=k, spot='in-'+k, clip=r['clip'], yaw=round(turn+4, 1), sec=6, fov=r['fov'], cam=cam, look=[w(q) for q in r['look']], at=[at_, at_])); MARKS['in-'+k] = dict(yaw=round(turn, 1), cam=[cam[1][0]-at_[0], cam[1][1], cam[1][2]-at_[2]], look=[r['look'][1][0]+x-at_[0], r['look'][1][1], r['look'][1][2]+z_-at_[2]], fov=r['fov'])
REST = GEN[CUT[1]:].replace("float(land(x, z))+(.13 if STREETP.contains(Point(x, z)) else .08)", "0.").replace("name='world'", "name='rooms'").replace("name='Meadow'", "name='Rooms'")
exec(compile(REST, 'build_meadow.py', 'exec'))
json.dump(dict(spots={k: [v[0], 0., v[1]] for k, v in SPOTS.items()}, views=MARKS, shots=SHOTS), open('rooms.json', 'w'), indent=1); print(len(SHOTS), 'rooms')
