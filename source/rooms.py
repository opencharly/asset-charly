# The rooms. One function per hive; what they show is taken from the charly documentation. Loaded by build_rooms.py.
U = lambda t, n: (int(t*n) % n, (t*n) % 1.)                                    # which of n turns we are in, and how far
ez = lambda u, a, b: float(ss(a, b, np.asarray(u, float)))

# ==================== OpenCharly's own ====================
def r_deploy(b):                               # one box, six places it can go: the same description lands on every one of them
    F = b.shell([(-7.8, 4.6), (-7.8, -3.2), (-6.2, -5.0), (5.6, -5.0), (6.8, -3.6), (6.8, 4.6)], 5.4, '#E9E4EC', '#B9AFC4', roof='#D8CFE2', top=7.4, s=.5, skirt=b.pal[1]); b.pat(b.floor, 'arcs', ['#B9AFC4', '#C6BDD0'], .75, .05, .006)
    G = [('local', -6.55, -3.2, 42), ('vm', -4.55, -4.55, 0), ('pod', -2.5, -4.55, 0), ('kubernetes', -.4, -4.55, 0), ('kindcluster', 1.75, -4.55, 0), ('kubevirt', 3.85, -4.55, 0)]; c = V(-1.3, 0, -.9)
    for k, x, z, yaw in G:
        col = Q_(k); f = b.fac(x, 0, z, yaw); d = eu(y=yaw).apply([0, 0, 1.]); p = V(x, 0, z)+d*.35; q = c+unit(p-c)*1.35
        with b.at(x, 0, z, yaw, 1., False): [b.B(m*.86, 0, .12, .26, 2.2, .36, col) for m in (-1, 1)]; b.B(0, 2.15, .12, 1.98, .3, .4, col); b.pt(rect(-.74, 0, .74, 2.16), NIGHT, b.fac(0, 0, 0), .02); b.pt(rect(-.74, 0, .74, .8), mixc(col, NIGHT, .55), b.fac(0, 0, 0), .03); b.tag(k, 0, 2.80, .2, .38)
        for m in (-.22, .22): s_ = np.cross(unit(p-c), [0, 1, 0])*m; b.P += rod(q+s_+V(0, .05, 0), p+s_+V(0, .05, 0), .035, STEEL2, 4)
    with b.at(*c): b.L([(1.35, 0), (1.35, .16), (1.25, .2), (0, .2)], b.pal[1], k=28); b.L([(.95, .2), (.95, .28), (0, .28)], b.pal[3], k=24)
    par = b.part(b.box_parts); W_ = [V(x, 0, z)+eu(y=yaw).apply([0, 0, .3]) for _, x, z, yaw in G]
    def go(t): k, u = U(t, 6); e = ez(u, .12, .45)-ez(u, .62, .95); return c+(W_[k]-c)*e+V(0, .28-.18*min(e*5, 1), 0)
    b.move('Box', par, go(0), path=go, turn=lambda t: eu(y=360*t)); b.lamp(-3.6, -1.2, 4.5, b.pal[1], .55); b.lamp(1.2, -1.2, 4.5, b.pal[1], .55); return dict(clip='point')
def r_verify(b):                               # the proving line: a box goes through every station and is taken down at the end
    F = b.shell(RECT(6.8, 4.6, 4.4), 5.2, '#E8E3D6', '#CFC8D8', roof='#C9BEDA', skirt=b.pal[1]); b.pat(b.floor, 'check', ['#CFC8D8', '#8F7BA6'], .92, .02, .006); b.pat(F[1], 'check', ['#E8E3D6', b.pal[3]], .5, .05, .008, rect(-9, 3.9, 9, 5.2)); b.view(F[0], .6, 2.9, 1.1, 1.0); b.view(F[2], -.2, 2.9, 1.1, 1.0)
    S_ = ['build', 'check', 'deploy', 'live', 'update', 'remove']; X = np.linspace(-5.7, 2.9, 6)
    with b.at(0, 0, -2.9): b.B(0, 0, 0, 13.0, .95, 1.25, b.pal[1]); b.B(0, .95, 0, 13.0, .08, 1.05, STEEL2); [b.B(x, 1.03, 0, .10, .03, 1.0, GALV, .01, .0) for x in np.arange(-6.3, 6.4, .42)]
    for k, (t_, x) in enumerate(zip(S_, X)):
        with b.at(x, .95, -2.9, 0, 1., False): [b.B(m*.68, 0, 0, .18, 1.75, .5, (b.pal[2], b.pal[0])[k % 2]) for m in (-1, 1)]; b.B(0, 1.7, 0, 1.56, .34, .6, (b.pal[2], b.pal[0])[k % 2]); b.tag(t_, 0, 2.42, .1, .42)
        b.bulb(x, 2.83, -2.56, .11, lambda t, k=k: t*7.4 > k+.62)
    par = b.part(b.box_parts); par = [(v*.82, t, c, o) for v, t, c, o in par]
    def go(t): u = min(t*7.4, 6.6); k = int(min(u, 5)); e = ez(u-k, .72, 1.) if k < 5 else 0; return V(X[k]+(X[1]-X[0])*e, 1.04, -2.9)
    b.move('Box', par, go(0), path=go, show=lambda t: t*7.4 < 5.75)
    with b.at(-4.0, 0, 1.0, 22, .62): b.L([(.7, 0), (.7, .1), (.12, .22), (.10, 1.2), (.14, 1.25)], STEEL2); b.P += [(eu(x=-12).apply(v)+V(0, 2.05, 0), t, c, o) for v, t, c, o in [(v_, t_, b.pal[1], False) for v_, _, t_, _, _ in ink(np.c_[.85*np.cos(np.linspace(0, 6.28, 33)[:-1]), .85*np.sin(np.linspace(0, 6.28, 33)[:-1]), np.zeros(32)], .10, True)]]; b.pt(Point(0, 2.05).buffer(.78), '#D5E6E6', b.fac(0, 0, -.02), .0); b.pt(stroke([(-.45, 2.3), (-.1, 2.6)], .10), CREAM, b.fac(0, 0, -.02), .012)
    b.screen(-6.0, 2.0, -.6, 1.5, 1.2, 'tick', 72, stand=1.2); b.lamp(-1, .2, 4.2, b.pal[1]); return dict(clip='search')
def r_platform(b):                             # base plates on terraces, a press that sets a box on a plate, toolchains at the side
    F = b.shell(CHAM(6.6, 4.6, 5.0, 1.6), 5.6, '#CDBFE0', '#A79BB4', roof='#8E79B8', top=7.0, s=.62, skirt=b.pal[2]); b.pat(b.floor, 'hex', ['#A79BB4', '#B5AAC2', '#9A8DA9'], .8, .02, .006)
    for k in range(3): b.B(-.2, 0, -4.35+.62*k*1.35, 12.0-1.4*k, 3.0-1.0*k, 1.0, (b.pal[2], b.pal[0], b.pal[1])[k], .05); None
    for k, n in enumerate(('debian', 'ubuntu', 'fedora', 'arch', 'cachyos')):
        x = -4.95+1.88*k
        with b.at(x, 3.0, -4.2, 0, 1., False): b.B(0, 0, 0, 1.62, .30, .85, Q_(n) if n != 'debian' else PALS[n][1], .05); b.pt(hexagon(0, .15, .10), CREAM, b.fac(0, 0, .425), .02); b.B(0, .3, 0, 1.2, .22, .6, mixc(Q_(n) if n != 'debian' else PALS[n][1], '#FFFFFF', .35), .04); b.tag(n, 0, 1.0, .0, .40)
    with b.at(-1.4, 0, -.2): b.B(0, 0, 0, 2.6, .55, 1.9, STEEL); [b.B(m*1.15, .55, -.2, .22, 2.0, .3, STEEL2) for m in (-1, 1)]; b.B(0, 2.45, -.2, 2.7, .42, .8, b.pal[0]); b.P += hazard(-1.2, 1.2, .40, .08, b.fac(0, 0, .95), .01); b.B(0, .55, 0, 1.6, .12, 1.3, Q_('fedora'), .04)
    dn = lambda t: ez((t*4) % 1, .1, .32)-ez((t*4) % 1, .42, .75); hd = b.part(lambda: (b.B(0, 0, 0, 1.3, .28, 1.1, GALV), b.B(0, .25, 0, .36, .75, .36, STEEL2))); b.move('Press', hd, (-1.4, 2.0, -.2), move=lambda t: V(0, -.60*dn(t), 0)); b.cbox(-1.4, .67, -.2, .80)
    for k, (n, c) in enumerate((('go', '#5CA7BF'), ('rust', '#A8653B'), ('python', '#3F6D96'), ('node', '#5E8A4A'))):
        with b.at(-5.25+(k % 2)*1.02, .96*(k//2), -1.45-(k % 2)*.42, 22, .94, k < 2): b.B(0, 0, 0, 1.1, 1.0, .9, c); b.pt(Point(0, .62).buffer(.28), CREAM, b.fac(0, 0, .45), .01); b.pt(C.gearshape(.24, .08, 9).buffer(0) if 0 else hexagon(0, .62, .18), c, b.fac(0, 0, .45), .02); b.tag(n, 0, .14, .47, .34)
    b.view(F[3], 0, 3.6, .5, .8, 'hex', nx=1, ny=1); b.lamp(1.4, .4, 4.7, b.pal[2]); return dict(clip='hardhat')
def r_services(b):                             # the engine room of the mill: data, secrets, connections, all turned by one shaft
    F = b.shell(ROUND(6.6, 4.6, 14, .82), 5.8, '#C9CDD4', '#8D8791', roof='#6E5C70', top=7.6, s=.25, skirt=b.pal[1], line=False); [b.pat(f, 'brick', ['#C9CDD4', '#BEC3CB', '#D3D7DC'], .34, .02) for f in F]; b.pat(b.floor, 'dg', ['#8D8791', '#99939D'], .7, .02, .006)
    b.P += rod((0, 4.5, -4.2), (0, 4.5, -1.2), .11, STEEL2, 8)
    b.gear(0, 3.75, -4.05, 1.55, b.pal[1], 1, 0, 18); b.gear(-2.42, 4.25, -3.9, 1.0, COPPER, -2, 0, 14); b.gear(2.3, 4.5, -3.9, .85, '#C98A2B', -2, 0, 12); b.gear(-3.75, 3.35, -3.1, .65, STEEL, 3, 22, 10)
    for k, c in enumerate(('#7F8FA6', '#94A3B8', '#7F8FA6')):
        with b.at(-4.6+1.3*k, 0, -2.0-.5*k): b.L([(.55, 0), (.6, .1), (.6, 1.9), (.42, 2.2), (.0, 2.28)], c, k=18); [b.L([(.62, y), (.62, y+.09)], STEEL2, k=18, w=0) for y in (.5, 1.2, 1.7)]; b.pt(rect(-.07, .55, .07, 1.6), NIGHT, b.fac(0, 0, .60), .02); b.pt(rect(-.05, .57, .05, 1.0+.2*k), '#7FD1C7', b.fac(0, 0, .60), .03, True)
    b.tag('data', -4.3, 2.75, -1.6, .55, 14)
    with b.at(.2, 0, -3.7): b.B(0, 0, 0, 2.3, 2.5, .8, b.pal[1]); f = b.fac(0, 1.3, .4); b.pt(Point(0, 0).buffer(.88), INK, f, .01); b.pt(Point(0, 0).buffer(.82), GALV, f, .02); b.pt(Point(0, 0).buffer(.60).difference(Point(0, 0).buffer(.53)), STEEL2, f, .03); b.tag('secrets', 0, 2.85, .3, .5)
    wh = b.part(lambda: b.P.extend(wheel((0, 0, 0), eu(), .42, '#C98A2B'))); b.move('Wheel', wh, (.2, 1.3, -3.27), turn=lambda t: eu(z=-90*(ez(t, .1, .3)-ez(t, .6, .8))))
    with b.at(2.75, 0, -3.1, -26): b.B(0, 0, 0, 2.2, 2.2, .6, '#A9AFB9'); f = b.fac(0, 0, .3); [b.pt(rect(x-.16, y-.12, x+.16, y+.12), INK, f, .01) for x in (-.75, -.25, .25, .75) for y in (.5, 1.0, 1.5)]; b.tag('network', 0, 2.55, .2, .5)
    f = b.fac(2.75, 0, -3.1, -26); [b.blink(draw(Point(x, y).buffer(.07, quad_segs=3), .33, c, f, 9), lambda t, k=k: int(t*24+k*5) % 5 < 3) for k, (x, y, c) in enumerate(((-.75, .5, '#5FD38A'), (.25, 1., '#F2A33A'), (-.25, 1.5, '#5FD38A'), (.75, 1., '#7FD1C7'), (.75, 1.5, '#5FD38A')))]
    b.tube([(-3.3, 2.25, -2.6), (-3.3, 2.95, -2.6), (-1.25, 2.95, -3.5), (-1.25, .1, -3.5)], .10, COPPER); b.lamp(-1.7, .4, 4.0, b.pal[1]); return dict(clip='gear')
def r_desktop(b):                              # a small cinema: the desktop runs in the box, the picture goes to whatever you hold
    F = b.shell(CHAM(6.6, 4.6, 5.0, 1.4), 5.6, '#7A6C90', '#5E5470', roof='#4B4260', skirt=b.pal[3]); b.pat(b.floor, 'herring', ['#5E5470', '#6A5F7E'], .6, .02, .006)
    b.screen(-1.5, 3.05, -4.75, 6.2, 3.7, 'desk', frame=b.pal[3]); [b.L([(.62, 0), (.56, 1.4), (.6, 2.8), (.54, 4.2), (.62, 5.5)], '#8C3B4F', m*4.0-1.5, 0, -4.5, 9) for m in (-1, 1)]; b.B(-1.5, 0, -4.2, 7.0, .5, 1.2, b.pal[2])
    b.cbox(-3.1, .5, -4.0, .9)
    with b.at(-1.7, 0, -.6): b.table(3.6, 1.5, .95, b.pal[0]); b.screen(-.95, 1.62, -.1, 1.35, .85, 'desk', 8); b.B(-.95, .95, .30, 1.4, .06, .8, '#A7AEAF', .03); b.screen(.55, 1.45, -.1, .72, .95, 'desk', -6, stand=.06); b.screen(1.35, 1.28, .15, .34, .62, 'desk', -14, stand=.05)
    b.tube([(-3.1, .55, -3.4), (-3.1, .06, -3.1), (-2.6, .06, -1.6), (-2.6, .9, -.9)], .05, INK, .2)
    for k, (n, x, yaw) in enumerate((('sway', -5.5, 58), ('kde', 3.35, -24))): b.screen(x, 2.3, (-2.4, -3.2)[k], 1.7, 1.15, ('split', 'desk')[k], yaw, stand=1.7); b.tag(n, x*.97, 3.25, (-2.35, -3.15)[k], .45, yaw)
    for k in range(3):                         # frames on their way from the box to the hand
        w = lambda t, k=k: (t*3+k/3) % 1; b.move('Frame', flat(rect(-.17, -.11, .17, .11).buffer(.03), 0, INK, both=True)+flat(rect(-.17, -.11, .17, .11), .012, '#7FD1C7'), (0, 0, 0), path=lambda t, w=w: V(-3.1+w(t)*1.2, 1.5+1.5*np.sin(np.pi*w(t)), -3.9+3.1*w(t)), show=lambda t, w=w: .04 < w(t) < .96)
    b.lamp(1.9, .0, 4.5, b.pal[2], .42); [b.stool(x, 1.5+.2*abs(x+2), b.pal[0]) for x in (-3.0, -1.2)]; return dict(clip='point')
def r_ai(b):                                   # the palm house: a thinking core under glass, cards that drive it, agents that ask it
    F = b.shell(ROUND(6.5, 4.6, 10, .86), 4.3, '#B79FD6', '#8876A3', roof='#D9C9EF', top=7.4, s=.28, skirt=b.pal[1]); b.pat(b.floor, 'tri', ['#8876A3', '#9583B0', '#7C6A97'], 1.1, .02, .006)
    for i, f in enumerate(F[1:-1]): b.view(f, 0, 2.3, f.w*.72, 1.25, 'sq', b.pal[1], 2, 2, False)
    c = V(-1.2, 0, -1.7)
    with b.at(*c): b.L([(1.75, 0), (1.75, .35), (1.55, .45), (0, .45)], b.pal[1], k=26); b.L([(.5, .45), (.36, .7), (.36, .95), (.7, 1.05), (.7, 1.15), (0, 1.15)], STEEL2)
    pts = [[V(-1.05+.0*j, 1.55+.55*j, 0) for j in range(4)], [V(-.35, 1.28+.55*j, .0) for j in range(5)], [V(.35, 1.28+.55*j, 0) for j in range(5)], [V(1.05, 1.82+.55*j, 0) for j in range(3)]]
    b.P += [q for A, B_ in zip(pts[:-1], pts[1:]) for p in A for q_ in B_ for q in rod(c+p, c+q_, .014, b.pal[1], 3)]
    for i, A in enumerate(pts):
        for p in A: b.L([(0, -.15), (.13, -.08), (.16, 0), (.13, .08), (0, .15)], b.pal[3], *(c+p), 10, .03)
        b.blink([q for p in A for q in lathe([(0, -.17), (.15, -.09), (.18, 0), (.15, .09), (0, .17)], '#FFC861', 0, 10, tuple(c+p+V(0, 0, .02)))], lambda t, i=i: int(t*32) % 8 in (i, i+1))
    b.P += [(v, t, '#F7F1EA', False) for q in np.arange(5)*np.pi/5 for v, _, t, _, _ in ink(np.array([(c[0]+1.7*np.cos(e)*np.cos(q), .45+3.6*np.sin(e), c[2]+1.55*np.cos(e)*np.sin(q)) for e in np.linspace(0, np.pi, 17)]), .035)]
    with b.at(-5.0, 0, -.6, 62): b.B(0, 0, 0, 2.0, 2.7, .9, '#33343D'); [b.B(0, .25+.8*k, .48, 1.75, .66, .12, b.pal[0], .03) for k in range(3)]; b.tag('gpu', 0, 3.1, .3, .55)
    R = eu(y=62); FB = flat(unary_union([AF.rotate(Polygon([(.05, .03), (.24, .12), (.27, 0), (.1, -.05)]), 60*m, origin=(0, 0)) for m in range(6)]), 0, NIGHT)
    for k in range(3):
        for m in (-.45, .45): p = R.apply([m, .58+.8*k, .55])+V(-5.0, 0, -.6); b.P += [(R.apply(np.c_[v, np.full(len(v), 0)])+p, t, '#E3CDF7', False) for v, t in [tess(Point(0, 0).buffer(.28), .4)]]; b.move('Fan', FB, p+R.apply([0, 0, .01]), 62, turn=lambda t, k=k: eu(z=-360*(6+k)*t))
    with b.at(3.3, 0, -3.0, -28): y = b.shelf(2.3, 2.3, .6, 3, b.pal[1]); [b.L([(.2, 0), (.24, .1), (.24, .4), (.16, .5), (0, .52)], (b.pal[0], '#C98A2B', '#7FA6A0', b.pal[3])[(i+j) % 4], -.75+.5*i, y[j], 0, 10, .03) for i in range(4) for j in range(3)]; b.tag('models', 0, 2.65, .2, .5)
    for x, z_, s_ in ((-3.3, .9, 1.3), (5.7, .6, 1.5), (-3.6, -3.9, 1.8), (1.7, -4.4, 1.7)): b.plant(x, z_, s_, b.pal[2])
    b.screen(1.1, 1.75, -3.3, 1.25, .95, 'term', -12, stand=1.3); b.tag('agents', 1.1, 2.62, -3.25, .45, -12); return dict(clip='think')
def r_devtools(b):                             # the workshop: every tool on the wall, a bench, terminals that never close
    F = b.shell(RECT(6.6, 4.6, 4.4), 4.4, '#C7CBD1', '#8E8378', skirt=b.pal[1]); b.pat(b.floor, 'hs', ['#8E8378', '#988D81'], .5, .02, .006)
    for k in range(4): x0 = -6.6+3.3*k; b.face([(x0, 4.4, 4.6), (x0+3.3, 6.3, 4.6), (x0+3.3, 6.3, -4.4), (x0, 4.4, -4.4)], b.pal[1], (x0, 9, 0)); b.face([(x0+3.3, 4.4, 4.6), (x0+3.3, 6.3, 4.6), (x0+3.3, 6.3, -4.4), (x0+3.3, 4.4, -4.4)], SKYS[1], (x0+9, 5, 0)); b.face([(x0, 4.4, -4.4), (x0+3.3, 4.4, -4.4), (x0+3.3, 6.3, -4.4)], '#C7CBD1', (x0+1.6, 5, -9))
    f = F[1]; b.fill(f, rect(-4.2, 1.7, 2.6, 4.1), INK, .02); b.fill(f, rect(-4.14, 1.76, 2.54, 4.04), '#B08A5C', .03); [b.fill(f, Point(x, y).buffer(.025, quad_segs=2), WOOD3, .035) for x in np.arange(-4, 2.5, .32) for y in np.arange(1.9, 4, .32)]
    T_ = lambda g_, c, x, y: (b.fill(f, AF.translate(g_, x+1, y).buffer(.04), INK, .05), b.fill(f, AF.translate(g_, x+1, y), c, .06))
    T_(rect(-.07, -.75, .07, .5), WOOD, -4.6, 2.9); T_(rect(-.36, .32, .36, .62), STEEL, -4.6, 2.9); T_(unary_union([rect(-.08, -.6, .08, .45), Point(0, .55).buffer(.24).difference(rect(-.09, .55, .09, 1))]), GALV, -3.7, 2.8); T_(rect(-.045, -.1, .045, .7), GALV, -3.0, 2.8); T_(rect(-.12, -.6, .12, -.06, .05), '#C24A30', -3.0, 2.8)
    T_(Polygon([(-.8, -.2), (.7, .0), (.7, .12), (-.8, .22)]), GALV, -1.7, 3.5); T_(rect(.62, -.18, 1.0, .3, .08), WOOD, -1.7, 3.5); T_(Point(0, 0).buffer(.42).difference(Point(0, 0).buffer(.30)), '#C98A2B', -2.1, 2.5); T_(Polygon([(-.5, -.35), (.5, -.35), (-.5, .55)]).difference(Polygon([(-.35, -.2), (.1, -.2), (-.35, .2)])), '#C98A2B', -.9, 2.5); T_(C.gearshape(.4, .14, 10), STEEL2, .3, 3.3); T_(stroke([(0, .5), (0, -.3), (.3, -.5), (.45, -.2)], .12), STEEL2, .9, 2.8)
    with b.at(-.9, 0, -3.3): b.table(6.6, 1.5, 1.05, WOOD2); b.B(-2.5, 1.05, .2, .7, .45, .5, STEEL); b.B(-2.5, 1.3, .52, .8, .3, .14, STEEL2); [b.B(2.0+.0*k, 1.05+.12*k, .1, .9-.12*k, .12, .6, (b.pal[3], b.pal[1], '#E8E3D6')[k]) for k in range(3)]; b.cbox(.2, 1.05, .1, .75)
    for k, (n, kind) in enumerate((('tmux', 'split'), ('gh', 'tick'), ('ripgrep', 'term'))): b.screen(-5.4, 3.3-1.3*k, -4.2, 1.75, .78, kind); b.tag(n, -5.4, 3.84-1.3*k, -4.1, .36)
    hk = b.part(lambda: (b.rods([(0, 0, 0), (0, -1.5, 0)], .03, INK), b.rods([(0, -1.5, 0), (.0, -1.8, 0), (.22, -1.95, 0), (.34, -1.72, 0)], .06, b.pal[3]))); b.B(1.9, 4.25, -.8, .3, .3, 5.0, b.pal[3]); b.move('Hook', hk, (1.9, 4.3, -1.6), move=lambda t: V(0, .25*np.sin(2*np.pi*t), 1.2*np.sin(2*np.pi*t)), turn=lambda t: eu(z=5*np.sin(4*np.pi*t)))
    b.stool(-3.4, -.2, b.pal[3], .7); b.stool(-.6, -1.6, WOOD, .7); return dict(clip='code')

# ==================== the distributions: what a box can be built on ====================
def hat(b, x, y, z, s, col, band): b.L([(1.0, .02), (1.02, .06), (.95, .10), (.60, .08), (.58, .30), (.50, .62), (.40, .70), (.18, .62), (.0, .60)], col, x, y, z, 22, .04) if s == 1 else b.P.extend([(v*s+V(x, y, z), t, c, o) for v, t, c, o in lathe([(1.0, .02), (1.02, .06), (.95, .10), (.60, .08), (.58, .30), (.50, .62), (.40, .70), (.18, .62), (.0, .60)], col, .05, 22)+lathe([(.605, .10), (.595, .26)], band, 0, 22)])
def slab(b, x, z, base, col, kind, y=0, yaw=0, s=1.):      # the base plate every box of this distribution stands on
    with b.at(x, y, z, yaw, s): b.B(0, 0, 0, 2.7, .55, 2.0, col, .07); b.B(0, .55, 0, 2.2, .14, 1.6, mixc(col, '#FFFFFF', .3), .04); b.tag(base, 0, .28, 1.08, .42)
def r_fedora(b):                               # the hatter's shop: rpm in the drawers, hats on the shelves, the base on the block
    F = b.shell(ROUND(6.5, 4.6, 12, .84), 5.4, '#B9423B', '#9C7B66', roof='#7E1416', top=6.6, s=.45, skirt=b.pal[1], line=False); b.pat(b.floor, 'scale', ['#9C7B66', '#A98873', '#8F6F5B'], .8, .02, .006); [b.pat(f, 'vs', ['#B9423B', '#C2504A'], .32, .02) for f in F[1:-1]]
    with b.at(-3.9, 0, -2.6, 42):
        y = b.shelf(3.3, 4.0, .9, 3, WOOD3, '#6E3A30'); [hat(b, -1.0+1.0*i, y[j], .05, .42, ('#C8231F', '#33343D', '#E6DCC6', '#7A5A3C', '#5268A6')[(i*2+j) % 5], ('#7E1416', '#C98A2B', '#8C3B3A')[(i+j) % 3]) for i in range(3) for j in range(3)]
    with b.at(2.75, 0, -3.35, -24): b.drawers(2.4, 2.6, .8, 3, 5, WOOD3, ['#E8E0D2', '#D9CDB8', b.pal[2]]); b.tag('rpm', 0, 3.0, .2, .6)
    slab(b, -.6, -2.2, 'fedora:43', b.pal[0], 'rpm')
    with b.at(-.6, .69, -2.2, 0, 1., False): b.L([(.5, 0), (.42, .12), (.12, .3), (.12, .75), (.42, .95), (.55, 1.4), (.42, 1.75), (0, 1.85)], WOOD2)
    ht_ = b.part(lambda: hat(b, 0, 0, 0, 1.18, b.pal[0], b.pal[1])); b.move('Hat', ht_, (-.6, 2.25, -2.2), move=lambda t: V(0, 1.0*(ez(t, .55, .7)-ez(t, .8, .95)), 0), turn=lambda t: eu(y=360*ez(t, .55, .95), z=-7))
    b.view(F[4], 0, 4.1, .5, .7, 'arch', b.pal[1], 2, 2); b.view(F[7], 0, 4.1, .5, .7, 'arch', b.pal[1], 2, 2); b.L([(2.1, .01), (2.1, .03), (0, .035)], '#7E1416', -.6, 0, -.6, 30, 0) if 0 else None
    with b.at(-3.6, 0, 1.0, 25): b.table(1.9, 1.1, .95, WOOD2); b.B(.35, .95, 0, .8, .18, .6, '#C8231F'); b.L([(.16, 0), (.16, .32)], '#E6DCC6', -.5, .95, .1, 10)
    b.lamp(-.6, -1.2, 4.6, b.pal[1], .6); return dict(clip='cool')
def r_debian(b):                               # the archive tower: one stair winds past everything that was ever packed
    F = b.shell(ROUND(6.4, 4.6, 16, .88), 6.4, '#E9DEDE', '#A88F92', skirt=b.pal[1], line=False, roof='#C9B2B5', top=7.4, s=.5); b.pat(b.floor, 'arcs', ['#A88F92', '#B59DA0'], .55, .02, .006)
    n = 30; hw = .62
    for k in range(n):                         # the stair along the wall
        q = np.pi*(1.02-.94*k/n); r = 5.35; x, z = -r*np.cos(np.pi-q)*-1, -r*.86*np.sin(q)+.4; yaw = np.degrees(np.arctan2(-x, -z+.4)); y = .16+.145*k; b.P += place(block((0, 0, 0), (.36, .08, hw), b.pal[1] if k % 2 else b.pal[2], .02, .025)+(block((0, -y/2-.05, -.35), (.30, y/2-.03, .12), '#D9C6C8', .02, .02) if k % 3 == 0 and y > .4 else []), (x, y, z), yaw)
        if k % 3 == 0: p = eu(y=yaw).apply([0, 0, hw-.05])+V(x, y, z); b.P += rod(p, p+V(0, .8, 0), .025, INK, 4); b.P += rod(p+V(0, .8, 0), pp, .03, b.pal[3], 5) if k else []; pp = p+V(0, .8, 0)
    with b.at(-3.0, 0, -1.6, 30): b.drawers(2.6, 2.7, .8, 5, 7, WOOD3, ['#F2E8E4', '#E3D3CF', '#D8A5B2']); b.tag('deb', 0, 3.1, .2, .6)
    slab(b, .6, -2.5, 'debian:13', b.pal[1], 'deb'); b.cbox(.6, .69, -2.5, 1.05)
    for k, f in enumerate(F): (k in (5, 9)) and b.view(f, 0, 5.2, .36, .62, 'arch', b.pal[1], 1, 2)
    lt = b.part(lambda: (b.L([(.0, .9), (.10, .8), (.52, .55), (.52, .45), (.45, .42)], b.pal[1], k=8), b.L([(.45, -.42), (.5, -.45), (.3, -.62), (0, -.66)], b.pal[1], k=8), b.E.extend(lathe([(.40, -.42), (.44, 0), (.40, .42)], LIGHT, 0, 8)), [b.P.extend(rod((.45*np.cos(q), -.44, .45*np.sin(q)), (.45*np.cos(q), .44, .45*np.sin(q)), .03, INK, 4)) for q in np.arange(8)*np.pi/4+.4], b.P.extend(rod((0, .85, 0), (0, 3.2, 0), .03, INK, 4)))); b.move('Lantern', lt, (.6, 4.35, -1.7), turn=lambda t: eu(y=45*np.sin(2*np.pi*t), z=3*np.sin(4*np.pi*t)))
    b.fill(F[2], rect(-.36, 4.35, .36, 5.75).union(Point(0, 5.75).buffer(.36)), INK, .02); b.fill(F[2], rect(-.30, 4.35, .30, 5.75).union(Point(0, 5.75).buffer(.30)), b.pal[1], .03); b.fill(F[2], Point(.18, 5.05).buffer(.05), '#C98A2B', .04)
    return dict(clip='read')
def r_ubuntu(b):                               # the round table: somebody already lives here, so the box moves in with them
    F = b.shell(ROUND(6.5, 4.6, 14, .84), 4.6, '#D9835F', '#B08B74', roof='#8E4A34', top=7.0, s=.3, skirt=b.pal[2], line=False); b.pat(b.floor, 'rays', ['#B08B74', '#BD9A83'], .18, .02, .006)
    for k in (3, 5, 9): b.view(F[k], 0, 2.9, .52, .52, 'round', b.pal[2], 2, 2)
    c = V(-1.0, 0, -1.4)
    with b.at(*c): b.L([(.62, .69), (.5, .75), (.3, .8), (.3, .85), (1.9, .95), (1.95, 1.0), (1.95, 1.1), (0, 1.1)], WOOD2, k=30); b.L([(1.2, 1.1), (1.2, 1.13), (0, 1.13)], b.pal[0], k=30, w=0)
    for k in (0, 3, 4, 5, 6, 7): q = 2*np.pi*k/8+.39; b.stool(c[0]+2.75*np.cos(q), c[2]+2.35*np.sin(q), (b.pal[0], b.pal[2], b.pal[1], b.pal[3])[k % 4])
    b.cbox(*(c+V(0, 1.13, 0)), 1.); cup = [b.L([(.12, 0), (.15, .26), (.12, .26)], (b.pal[1], b.pal[0])[k % 2], c[0]+1.5*np.cos(q), 1.1, c[2]+1.5*np.sin(q), 10, .025) for k, q in enumerate(np.arange(8)*np.pi/4+.3)]
    with b.at(-5.2, 0, -.9, 66): b.B(0, 1.95, 0, 2.6, .2, .16, WOOD3); [b.P.extend(rod((x, 2.02, .1), (x, 2.0, .34), .04, STEEL2, 5)) for x in (-.95, -.3, .35, 1.0)]; b.L([(.12, 1.85), (.34, 1.5), (.42, .75), (.40, .7)], b.pal[0], -.95, 0, .32, 10); b.L([(.12, 1.85), (.3, 1.5), (.36, .9), (.34, .85)], b.pal[2], .35, 0, .32, 10); b.tag('ubuntu', 0, 2.55, .1, .5)
    with b.at(2.9, 0, -3.4, -26): b.drawers(2.4, 2.1, .8, 3, 4, WOOD3, [b.pal[1], '#E9D9CF', b.pal[3]]); b.tag('deb', 0, 2.5, .2, .55)
    slab(b, c[0], c[2], 'ubuntu:26.04', b.pal[2], 'deb')
    card = b.part(lambda: (b.B(0, 0, 0, 1.15, .72, .05, PAPER, .03), b.pt(Point(-.33, .40).buffer(.14), b.pal[0], b.fac(0, 0, .03), .01), b.pt(rect(-.52, .10, -.14, .24, .05), b.pal[0], b.fac(0, 0, .03), .01), [b.pt(AF.translate(text(t_, .15), .22, y), DARK, b.fac(0, 0, .03), .01) for t_, y in (('ubuntu', .47), ('uid 1000', .25))])); b.move('Card', card, (-1.0, 2.5, -1.4), move=lambda t: V(0, .12*np.sin(4*np.pi*t), 0), turn=lambda t: eu(y=14*np.sin(2*np.pi*t)))
    b.lamp(-1.0, -1.4, 4.1, b.pal[2], .8); return dict(clip='wave')
def r_arch(b):                                 # under the arches: a bare bench, and four builders in their bays
    F = b.shell(RECT(6.6, 4.6, 4.6), 3.2, '#D6E3EA', '#7F929D', skirt=b.pal[2]); b.pat(b.floor, 'dia', ['#7F929D', '#8C9FAA'], 1.1, .02, .006); a_ = np.linspace(0, np.pi, 15); av = lambda q: (-6.6*np.cos(q), 3.2+3.3*np.sin(q))
    for q0, q1 in zip(a_[:-1], a_[1:]): (x0, y0), (x1, y1) = av(q0), av(q1); b.face([(x0, y0, 4.6), (x1, y1, 4.6), (x1, y1, -4.6), (x0, y0, -4.6)], '#BFD3DD', (0, 60, 0) if 1 else 0, False)
    b.face([(-6.6, 3.2, -4.6), *[(*av(q), -4.6) for q in a_[1:-1]], (6.6, 3.2, -4.6)], '#D6E3EA', (0, 4, -9), False)
    for z in (-4.3, -1.6, 1.1, 3.8): b.P += [r for m, c, rr in ((0, b.pal[0], .16),) for r in pipe(np.array([(*av(q), z) for q in a_])*[.985, .99, 1], rr, c, .035, 6)]; [b.B(m*6.45, 0, z, .32, 3.2, .36, b.pal[0]) for m in (-1, 1)]
    for k, (n, c) in enumerate((('pixi', '#E0A02F'), ('npm', '#B4502E'), ('cargo', '#8A6A4E'), ('aur', b.pal[0]))):
        x = -4.95+2.15*k; f = b.fac(x, 0, -4.6); A = unary_union([rect(-.88, 0, .88, 1.9), Point(0, 1.9).buffer(.88)]); b.pt(A.buffer(.14), b.pal[1], f, .01); b.pt(A.buffer(.04), INK, f, .02); b.pt(A, mixc(c, '#2A2A33', .55), f, .03); b.tag(n, x, 3.15, -4.45, .45)
        with b.at(x, 0, -4.0): b.B(0, 0, 0, 1.35, .9, .7, c); b.cbox(0, .9, 0, .55, mixc(c, '#FFFFFF', .3))
    slab(b, -1.6, .7, 'archlinux', b.pal[0], 'pac'); b.cbox(-1.6, .69, .7, 1.0); pc = b.part(lambda: b.cbox(0, 0, 0, .42, '#C9D8E0'))
    for k in range(4):                         # each bay sends its part to the bench
        x = -4.95+2.15*k; w = lambda t, k=k: (t*4-k) % 4; b.move('Piece', pc, (0, 0, 0), path=lambda t, x=x, w=w: V(x, 1.4, -3.5)+(V(-1.6, 1.55, .7)-V(x, 1.4, -3.5))*ez(w(t), .1, .8)+V(0, 1.1*np.sin(np.pi*ez(w(t), .1, .8)), 0), show=lambda t, w=w: w(t) < .85)
    b.tag('arch-builder', -1.7, 4.3, -4.4, .6); b.view(F[0], .4, 1.75, .9, 1.0, 'arch', b.pal[0]); return dict(clip='fix')
def r_cachyos(b):                              # the wind tunnel: the same base, tuned for the newest processors
    F = b.shell(CHAM(6.6, 4.6, 4.8, 2.0), 5.2, '#2E5F58', '#31403F', roof='#1F3F3B', skirt=b.pal[2]); b.pat(b.floor, 'hs', ['#31403F', '#374847'], .6, .02, .006)
    for f in F: [b.fill(f, rect(-f.w, y, f.w, y+.12), c, .012) for y, c in ((3.75, b.pal[0]), (4.0, b.pal[2]), (4.25, b.pal[0]))]
    b.P += [(v, t, c, o) for v, t, c, o in place(lathe([(2.05, 0), (2.25, .15), (2.25, .75), (2.0, 1.0), (1.85, .75), (1.85, .1)], b.pal[1], .05, 34), (0, 0, 0), R=eu(x=90))] and [(v+V(-1.4, 2.55, -4.75), t, c, o) for v, t, c, o in place(lathe([(1.85, .1), (1.85, .75), (2.0, 1.0), (2.25, .75), (2.25, .15), (2.05, 0)], b.pal[1], .05, 34), (0, 0, 0), R=eu(x=90))]
    b.pt(Point(-1.4, 2.55).buffer(1.9), NIGHT, b.fac(0, 0, -4.75), .03); bl = Polygon([(.15, .10), (.9, .42), (1.72, .40), (1.78, .02), (1.0, -.14), (.2, -.12)]); fn = unary_union([AF.rotate(bl, 60*m, origin=(0, 0)) for m in range(6)]+[Point(0, 0).buffer(.34)]); b.move('Fan', flat(fn.buffer(.04), 0, INK)+flat(fn, .02, '#8FB5AE')+flat(Point(0, 0).buffer(.22), .04, b.pal[2]), (-1.4, 2.55, -4.4), turn=lambda t: eu(z=-360*8*t))
    [b.pt(Point(-1.4, 2.55).buffer(r+.03).difference(Point(-1.4, 2.55).buffer(r-.03)), GALV, b.fac(0, 0, -3.72), .0) for r in (.7, 1.3, 1.9)]
    with b.at(-1.4, 0, -.9, 14): b.B(0, 0, 0, 4.8, .30, 1.9, STEEL2); b.P += hazard(-2.3, 2.3, .16, .08, b.fac(0, 0, .95), .01); b.P += [(eu(z=90).apply(v*[1, 1, .95])+V(0, 1.12, 0), t, c, o) for v, t, c, o in lathe([(.02, -2.1), (.42, -1.75), (.72, -1.0), (.80, -.1), (.66, .9), (.34, 1.8), (.04, 2.3)], b.pal[0], .05, 22)]; b.B(-.35, 1.7, 0, 1.3, .35, .8, '#101616', .14); [b.B(x, .3, 0, .7, .22, .5, STEEL) for x in (-1.1, 1.0)]; b.P += flat(Polygon([(-1.9, 1.3), (-2.4, 2.25), (-1.9, 2.25), (-1.0, 1.75)]), 0, b.pal[2], both=True); b.tag('x86_64_v3', .0, 1.05, .82, .42)
    for k in range(7): y = .95+.33*(k % 5); zz = -.1+.33*(k % 3); b.move('Wind', rod((-.35, 0, 0), (.35, 0, 0), .022, '#BFEDE4', 3), (0, 0, 0), path=lambda t, k=k, y=y, zz=zz: V(1.5-6.5*((t*4+k*.37) % 1), y+.35*np.sin(3*((t*4+k*.37) % 1)), zz))
    with b.at(2.75, 0, -3.5, -16): b.B(0, 0, 0, 2.4, 1.1, .9, b.pal[1]); f = b.fac(0, 1.75, .1); b.B(0, 1.1, -.1, 2.4, 1.35, .3, STEEL2); [b.pt(Point(x, 0).buffer(.44), CREAM, f, .0) or b.pt(Point(x, 0).buffer(.44).difference(Point(x, 0).buffer(.39)), INK, f, .01) for x in (-.55, .55)]
    for m, sp in ((-.55, 1), (.55, 2)): p = eu(y=-16).apply([m, 1.75, .14])+V(2.75, 0, -3.5); b.move('Needle', flat(rect(-.03, -.08, .03, .34), 0, '#C24A30'), p, -16, turn=lambda t, sp=sp: eu(z=-60-22*np.sin(2*np.pi*sp*t)-6*np.sin(22*np.pi*t)))
    slab(b, -5.1, -2.6, 'cachyos-v3', b.pal[0], 'pac', yaw=32, s=.85); b.cbox(-5.1, .59, -2.6, .85, BOX, 32); b.view(F[2], 4.3, 3.0, .01, .01) if 0 else None; return dict(clip='cheer')

# ==================== substrates: where it runs ====================
def r_vm(b):                                   # the glasshouse: a whole machine grown under glass, from any of seven kinds of seed
    F = b.shell(CHAM(6.6, 4.6, 4.8, 1.6), 4.4, '#CFE3DB', '#8FA08C', roof='#BFE3D8', top=6.2, s=.25, skirt=b.pal[0]); b.pat(b.floor, 'brick', ['#8FA08C', '#98A995', '#869883'], .5, .02, .006)
    for f in F: b.view(f, 0, 2.4, f.w-.18, 1.75, 'sq', b.pal[0], max(2, int(f.w*1.5)), 2, False)
    with b.at(-.9, 0, -1.3):                  # a house in the house: its own floor, walls and roof, and a machine inside
        b.B(0, 0, 0, 4.0, .35, 3.0, b.pal[2]); [b.B(sx*1.75, .35, sz*1.25, .16, 2.0, .16, b.pal[3]) for sx in (-1, 1) for sz in (-1, 1)]; b.B(0, .35, -1.28, 3.5, 2.0, .10, b.pal[3]); b.face([(-2.1, 2.3, 1.6), (2.1, 2.3, 1.6), (1.7, 3.5, 0), (-1.7, 3.5, 0)], '#A5502F', (0, 0, 0)); b.face([(-2.1, 2.3, -1.6), (2.1, 2.3, -1.6), (1.7, 3.5, 0), (-1.7, 3.5, 0)], '#8E4630', (0, 0, 0)); [b.face([(m*2.1, 2.3, 1.6), (m*2.1, 2.3, -1.6), (m*1.7, 3.5, 0)], '#94452B', (0, 0, 0)) for m in (-1, 1)]
        b.table(2.3, .9, .85, WOOD2) if 0 else b.B(0, .35, -.4, 2.6, .75, 1.0, WOOD2); b.screen(-.5, 1.72, -.35, 1.25, .85, 'term'); b.B(.75, 1.1, -.3, .5, .95, .8, '#33343D'); b.tag('ssh', .0, .72, .16, .40)
    b.bulb(.1, 2.12, -1.15, .08, lambda t: int(t*16) % 4 != 1)
    with b.at(-4.6, 0, -2.4, 50) if 0 else b.at(2.9, 0, -3.5, -14): b.B(0, 0, .55, 4.4, .55, .9, WOOD2); b.B(0, 0, -.3, 4.4, 1.45, .9, WOOD2)
    S_ = ['cloud_image', 'bootc', 'clone', 'imported', 'bootstrap', 'iso', 'container_disk']; R = eu(y=-14); up = lambda p: R.apply(p)+V(2.9, 0, -3.5)
    for k, n in enumerate(S_):
        back = k % 2 == 0; x = -1.85+.6*k; p = up([x, 1.45 if back else .55, -.3 if back else .55]); b.L([(.17, 0), (.25, .38), (.28, .40), (.28, .48), (.2, .48)], '#A8653B', *p, 12, .03); g_ = .5+.16*(k % 3); b.P += rod(p+V(0, .45, 0), p+V(0, .45+g_, 0), .03, '#4C6A35', 4); b.P += [q for m in (-1, 1) for q in place(flat(Polygon([(0, 0), (.16, .10), (.32, .04), (.16, -.06)]), 0, '#64803E', both=True), p+V(0, .45+g_*.8, 0), 0 if m > 0 else 180)]
    b.board_ = None; [b.tag(n, *up([-2.35+4.7*((k+.5)/7) if 0 else (-1.55 if k % 2 == 0 else 1.0), 3.55-.33*k, -.55]), .36, -18) for k, n in enumerate(S_)] if 0 else None
    with b.at(-4.75, 0, -1.9, 34): b.B(0, 0, 0, 2.7, 3.3, .12, '#33403A'); [b.tag(n, 0, 3.0-.43*k, .12, .37) for k, n in enumerate(S_)]
    can = b.part(lambda: (b.L([(.24, 0), (.27, .05), (.24, .5), (.18, .56)], b.pal[0], k=12), b.P.extend(rod((.2, .12, 0), (.62, .52, 0), .05, b.pal[0], 6)), b.P.extend(rod((-.2, .5, 0), (-.42, .3, 0), .035, INK, 5)), b.P.extend(rod((-.42, .3, 0), (-.22, .08, 0), .035, INK, 5)))); b.move('Can', can, (1.4, 2.9, -2.6), move=lambda t: V(1.9*ez(t, .1, .6)-1.9*ez(t, .7, .98), .1*np.sin(6*np.pi*t), -.55*ez(t, .1, .6)+.55*ez(t, .7, .98)), turn=lambda t: eu(z=-24-8*np.sin(12*np.pi*t)))
    b.plant(-5.7, 2.6, 1.3); b.plant(5.8, -.5, 1.4); return dict(clip='binoculars')
def r_pod(b):                                  # inside the pod: peas that share one skin, one line and one basket
    F = b.shell(ROUND(6.5, 4.6, 14, .80), 3.6, '#8FC47C', '#7D9A66', roof='#A9D693', top=6.6, s=.22, skirt=b.pal[1], line=False); b.pat(b.floor, 'dot', ['#8BA874', '#93B07C'], 1.0, .05, .006)
    P_ = [(-4.4, -1.6, 1.15, 'sidecar'), (-1.75, -2.3, 1.55, 'app'), (.95, -2.7, 1.15, 'sidecar')]
    for k, (x, z, r, n) in enumerate(P_):
        with b.at(x, 0, z): b.L([(r*np.sin(e), r-r*np.cos(e)*.98) for e in np.linspace(0, np.pi, 17)], (b.pal[0], '#B9E08F', b.pal[0])[k], k=26, w=.05); b.L([(r*.62, 0), (r*.55, .16), (r*.3, .2)], b.pal[1], k=20)
        b.P += rod((x, r, z+r*.7), (x, r, z+r*1.02), r*.56, b.pal[1], 24)+[(v, t, c, True) for v, t, c, _ in [(q[0], q[1][:, ::-1], INK, 1) for q in rod((x, r, z+r*.7), (x, r, z+r*1.03), r*.56+.035, INK, 24)]]; f = b.fac(x, 0, z+r*1.03, 0); b.pt(Point(0, r).buffer(r*.47), INK, f, .01); b.pt(Point(0, r).buffer(r*.44), '#33503A', f, .02); b.cbox(x, r*.72, z+r*1.03+r*.26, r*.50); b.tag(n, x, r*2+.42, z+.2, .5)
        b.P += rod((x, .9, z), (x, .9, z+r*.7), .02, INK, 3)
    line = bend([(-5.7, .32, -.4), (-4.4, .32, .05), (-1.75, .32, -.15), (.95, .32, -1.05), (2.6, .32, -1.9)], .8, 5); b.P += pipe(line, .10, '#2F6480', .03, 8); [b.P.extend(rod((x, .32, z), (x, .9, z-.45), .07, '#2F6480', 6)) for x, z in ((-4.4, .02), (-1.75, -.18), (.95, -1.05))]; b.tag('network', -3.1, .82, .42, .42); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]; at_ = lambda u: V(*[np.interp(u*d[-1], d, line[:, j]) for j in range(3)])
    for k in range(4): b.move('Drop', lathe([(0, -.14), (.13, 0), (0, .14)], '#BFEDE4', 0, 8), (0, 0, 0), path=lambda t, k=k: at_((t*2+k/4) % 1)+V(0, .16, .0))
    with b.at(3.0, 0, -2.4, -20, .9): b.L([(.62, 0), (.85, .85), (.92, .88), (.92, .98), (.78, .98), (.72, .4), (0, .35)], WOOD2, k=18); [b.L([(0, 0), (.24, .1), (.24, .32), (0, .42)], c, x, .75, z, 10, .03) for c, x, z in (('#C98A2B', -.3, .1), ('#B4502E', .25, .2), ('#5268A6', .05, -.3))]; b.tag('volume', 0, 1.65, .0, .5)
    for q in np.linspace(.35, 2.8, 6): b.P += [(v, t, b.pal[1], False) for v, _, t, _, _ in ink(np.array([((1-.78*e)*-6.42*np.cos(q), 2.62+3.95*np.sin(e*np.pi/2)**1.0 if 0 else 3.6+3.0*e, (1-.78*e)*(-5.2*np.sin(q)+.4+.9)-.9) for e in np.linspace(0, 1, 5)]), .09)]
    return dict(clip='boxes', board=dict(y=3.35, x=4.55))
def r_kubernetes(b):                           # the bridge: the helm, the chart, and every pod in its place
    F = b.shell(CHAM(6.6, 4.6, 5.0, 3.0), 5.0, '#DCE5F4', '#7A88A8', roof='#A9BBDD', skirt=b.pal[2]); b.pat(b.floor, 'vs', ['#7A88A8', '#8492B1'], .55, .02, .006); [b.view(f, x, 3.45, w, .85, 'sq', b.pal[2], n, 1) for f, x, w, n in ((F[1], 0, 1.65, 2), (F[2], 0, 3.1, 4), (F[3], 0, 1.65, 2))]
    for m in np.arange(-5.5, 5.6, 1.6): b.B(m, 4.72, 0, .16, .26, 9.0, b.pal[0], .03)
    with b.at(-1.0, 0, -3.3): b.L([(.7, 0), (.62, .15), (.24, .3), (.24, 1.35), (.3, 1.4)], b.pal[2]); b.B(0, 1.2, 0, .5, .7, .5, b.pal[2])
    w = unary_union([Point(0, 0).buffer(1.05).difference(Point(0, 0).buffer(.84)), Point(0, 0).buffer(.26)]+[AF.rotate(rect(-.06, 0, .06, 1.42, .05), 360*k/7, origin=(0, 0)) for k in range(7)]); b.move('Helm', flat(w.buffer(.04), -.02, INK, both=True)+flat(w, .03, '#B08A5C')+flat(Point(0, 0).buffer(.14), .05, '#C98A2B'), (-1.0, 1.75, -2.95), turn=lambda t: eu(z=70*np.sin(2*np.pi*t)+18*np.sin(6*np.pi*t)))
    with b.at(-3.0, 0, -.3, 12): b.table(3.6, 2.1, .95, b.pal[0], b.pal[2]); b.B(0, .95, 0, 3.3, .04, 1.8, '#E9E2CF', .02); [b.pt(rect(-1.6+.8*i-.01, -.85, -1.6+.8*i+.01, .85), '#9DB9F5', lambda v, zz: np.c_[v[:, 0], np.full(len(v), .995+zz), -v[:, 1]]) for i in range(5)]
    R = eu(y=12); cube = b.part(lambda: b.cbox(0, 0, 0, .40, b.pal[0]))
    for i in range(4):                         # one pod falls away, and another takes its place
        for j in range(2):
            p = R.apply([-1.2+.8*i, .99, -.4+.8*j])+V(-3.0, 0, -.3)
            if (i, j) == (2, 1): b.move('Pod', cube, p, move=lambda t: V(1.9*ez(t, .15, .3), 0, .0)+V(0, -1.0*ez(t, .28, .36), .0) if t < .40 else V(0, 1.6*(1-ez(t, .5, .68)), 0), show=lambda t: not .36 < t < .5)
            else: b.cbox(*p, .40, b.pal[0], 12)
    b.L([(.55, 0), (.45, .1), (.16, .2), (.16, 1.0), (.5, 1.1)], '#C98A2B', 1.0, 0, -3.8) if 0 else None
    with b.at(2.3, 0, -3.9, -10): b.B(0, 0, 0, 2.6, 1.5, .8, b.pal[2]); f = b.fac(0, 0, .4); [b.pt(rect(x-.36, y-.27, x+.36, y+.27), NIGHT, f, .01) or b.pt(rect(x-.28, y-.27, x+.1, y+.12), PAPER, f, .02) for x in (-.82, 0, .82) for y in (.42, 1.06)]
    b.tag('base', 1.35, 1.85, -3.9, .44, -10); b.tag('overlays', 2.95, 1.85, -3.6, .44, -10); b.lamp(-3.0, -.3, 3.7, b.pal[2]); return dict(clip='point')
def r_local(b):                                # home: the machine you sit at, and a ledger that remembers how to undo everything
    F = b.shell(RECT(6.4, 4.6, 4.2), 3.3, '#E6DCC2', '#8A6A4E', skirt=WOOD3); b.pat(b.floor, 'hs', ['#8A6A4E', '#94745A', '#80614A'], .62, .02, .006); [b.pat(f, 'vs', [WOOD3], 2.1, .02, .012, rect(-9, 0, 9, 3.3).intersection(unary_union([rect(x-.09, 0, x+.09, 3.3) for x in np.arange(-6.3, 6.4, 2.1)]+[rect(-9, 3.1, 9, 3.3)]))) for f in F]
    [b.face([(m*6.4, 3.3, 4.6), (m*6.4, 3.3, -4.2), (0, 6.6, -4.2), (0, 6.6, 4.6)], '#B79C6A', (0, 60, 0) if 1 else 0) for m in (-1, 1)]; b.face([(-6.4, 3.3, -4.2), (6.4, 3.3, -4.2), (0, 6.6, -4.2)], '#E6DCC2', (0, 4, -9)); [b.P.extend(boxy((0, 3.45, z), (6.4, .13, .13), WOOD3, w=.03, edge=.018)) for z in (-3.6,)]
    with b.at(-4.2, 0, -3.5): b.B(0, 0, 0, 3.0, 2.0, 1.3, '#A39A8C'); b.B(0, 2.0, .05, 3.3, .2, 1.5, WOOD3); b.B(0, 2.2, -.2, 1.9, 3.2, .8, '#A39A8C'); f = b.fac(0, 0, .65); A = unary_union([rect(-.85, .15, .85, .9), Point(0, .9).buffer(.85)]).intersection(rect(-2, 0, 2, 1.7)); b.pt(A.buffer(.10), WOOD3, f, .01); b.pt(A, NIGHT, f, .02); b.rods([(-.6, .28, .75), (.6, .34, .72)], .12, WOOD3); b.rods([(-.5, .42, .72), (.55, .26, .82)], .11, WOOD)
    fl = lambda s_: Polygon([(-.5*s_, 0), (-.42*s_, .5*s_), (-.2*s_, .3*s_), (0, 1.0*s_), (.22*s_, .36*s_), (.42*s_, .62*s_), (.5*s_, 0)]); f = b.fac(-4.2, .32, -2.75)
    for k in range(3): b.blink(draw(AF.translate(fl(1.0+.12*k), .06*(k-1), 0), 0, '#F2A33A', f, 9)+draw(AF.translate(fl(.55+.1*k), -.05*(k-1), 0), .02, '#FFE0A0', f, 9), lambda t, k=k: int(t*48) % 3 == k)
    b.L([(.42, 0), (.42, .16), (0, .16)], '#C98A2B', -4.2, 0, 0, 20, 0) if 0 else None; b.P += [(eu(x=90).apply(v)+V(-4.2, 2.95, -3.2), t, c, o) for v, t, c, o in lathe([(.48, 0), (.48, .2), (.40, .24), (0, .24)], b.pal[0], .04, 22)]; b.pt(Point(0, 0).buffer(.39), CREAM, b.fac(-4.2, 2.95, -2.95), .0); [b.move('Hand', flat(rect(-.025, -.05, .025, l), 0, INK), (-4.2, 2.95, -2.93+.01*sp), turn=lambda t, sp=sp: eu(z=360*sp*t)) for l, sp in ((.33, 6), (.22, 1))]
    with b.at(-.6, 0, -1.5, 6):
        b.table(3.2, 1.7, .98, WOOD2); b.B(-.2, .98, 0, 1.75, .14, 1.15, b.pal[0], .03); up = lambda v, zz: np.c_[v[:, 0]-.2, np.full(len(v), 1.13+zz), -v[:, 1]]; [b.pt(rect(m*.42-.39, -.5, m*.42+.39, .5), PAPER, up, .0) for m in (-1, 1)]; [b.pt(rect(m*.42-.30, y, m*.42-.30+.6*b.q.uniform(.5, 1), y+.035), '#8A7B6A', up, .01) for m in (-1, 1) for y in np.arange(-.4, .42, .13)]; b.tag('ledger', -.2, .62, .98, .42); b.L([(.10, 0), (.13, .16)], NIGHT, 1.1, .98, -.3, 10)
    qu = b.part(lambda: b.P.extend(flat(Polygon([(0, 0), (.10, .35), (.16, .85), (.02, .62), (-.05, .3)]), 0, '#F7F1EA', both=True)+rod((0, -.05, 0), (.07, .7, 0), .015, INK, 3))); b.move('Quill', qu, (0, 1.15, -1.5), path=lambda t: V(-1.15+.7*((t*8) % 1), 1.16+.03*np.sin(60*t), -1.75+.10*(int(t*8) % 5)), turn=lambda t: eu(z=-18+5*np.sin(50*np.pi*t)))
    with b.at(-4.9, 0, .7, 58): b.B(0, .25, 0, 1.5, .5, 1.4, b.pal[3], .14); b.B(0, .5, -.6, 1.5, 1.4, .4, b.pal[3], .16); [b.B(m*.75, .3, .05, .34, .75, 1.4, b.pal[0], .12) for m in (-1, 1)]
    b.view(F[1], -1.0, 2.05, .95, .8, 'sq', b.pal[0], 2, 2); b.view(F[0], .2, 1.95, .8, .75, 'sq', b.pal[0], 2, 2)
    with b.at(2.15, 0, -3.5, -8): b.table(2.2, 1.0, .9, WOOD2); b.screen(0, 1.62, -.1, 1.3, .95, 'term', stand=.1); b.tag('this machine', 0, 2.42, -.1, .42)
    b.tube([(2.9, 1.2, -3.8), (2.9, .1, -3.9), (2.95, .1, -4.05), (2.95, 3.0, -4.05)], .05, INK, .25); b.tag('ssh', 2.75, 3.02, -4.0, .45); b.lamp(-.6, -1.4, 3.4, b.pal[0], .5, 6.3); return dict(clip='coffee', board=dict(x=4.2, y=3.1, s=.18), cam=((.5, 2.55, 8.7), (.1, 2.4, 7.7)))
def r_kindcluster(b):                          # the doll's house: a whole cluster of little nodes, living inside one container
    F = b.shell(RECT(6.4, 4.6, 4.4), 4.2, '#D9A87A', '#A4825F', skirt=b.pal[2]); b.pat(b.floor, 'weave', ['#A4825F', '#AE8D6B'], .7, .02, .006); b.pat(F[1], 'peaks', ['#D9A87A', '#DFB389'], 1.0, .02)
    [b.face([(m*6.4, 4.2, 4.6), (m*6.4, 4.2, -4.4), (0, 7.0, -4.4), (0, 7.0, 4.6)], b.pal[2], (0, 60, 0)) for m in (-1, 1)]; b.face([(-6.4, 4.2, -4.4), (6.4, 4.2, -4.4), (0, 7.0, -4.4)], '#D9A87A', (0, 4, -9)); b.view(F[1], 0, 5.0, .01, .01) if 0 else None
    with b.at(-2.0, 0, -2.3):                  # the outer container
        b.B(0, 0, 0, 7.0, .3, 2.9, b.pal[0]); b.B(0, .3, -1.4, 7.0, 3.5, .12, mixc(b.pal[0], '#2A2A33', .25)); [b.B(m*3.44, .3, 0, .14, 3.5, 2.9, b.pal[0]) for m in (-1, 1)]; b.B(0, 3.8, 0, 7.0, .14, 2.9, b.pal[0]); b.B(0, 2.05, 0, 6.8, .10, 2.7, WOOD2)
        for k, (n, x, y, c) in enumerate((('control-plane', -1.8, .3, b.pal[1]), ('worker', 1.7, .3, b.pal[4]), ('worker', 1.7, 2.15, b.pal[1]))):
            with b.at(x, y, .1, 0, 1., False):
                b.B(0, 0, -.55, 2.6, 1.05, .08, mixc(c, '#2A2A33', .2)); [b.B(m*1.28, 0, 0, .09, 1.05, 1.2, c) for m in (-1, 1)]; b.face([(-1.5, 1.05, .7), (1.5, 1.05, .7), (1.2, 1.55, 0), (-1.2, 1.55, 0)], ('#A5502F', '#8F5444', '#4C5560')[k], (0, 0, 0)); [b.face([(m*1.5, 1.05, .7), (m*1.5, 1.05, -.7), (m*1.2, 1.55, 0)], '#7A3F30', (0, 0, 0)) for m in (-1, 1)]; [b.cbox(-.75+.75*i, 0, 0, .46, (BOX, b.pal[0], '#5CA7BF')[(i+k) % 3]) for i in range(3)]
            b.tag(n, x, y-(.15 if k < 2 else .05), 1.52, .40)
        b.P += ladder((-1.9, 2.15, .9), 1.5, eu()); [b.cbox(-3.0+.8*i, 2.15, -.2, .5, (b.pal[1], BOX)[i % 2]) for i in range(3)]
    bk = b.part(lambda: (b.cbox(0, 0, 0, .42), b.P.extend(rod((0, .36, 0), (0, 3.0, 0), .015, INK, 3)))); b.move('Lift', bk, (-2.05, .45, -1.0), move=lambda t: V(0, 1.75*(ez(t, .1, .4)-ez(t, .6, .9)), 0))
    for k, n in enumerate(('podman', 'docker', 'containerd')):
        with b.at(2.95+.05*k, .0+.78*k, -3.5, -14, 1., k == 0): b.B(0, 0, 0, 1.85-.06*k, .74, 1.2, Q_(n)); b.tag(n, 0, .37, .68, .38)
    b.lamp(-1.4, .5, 4.6, b.pal[2], .5, 6.3); return dict(clip='love', cam=((.7, 2.8, 9.0), (.2, 2.65, 8.0)))
def r_kubevirt(b):                             # two racks, one yard: whole machines move house while they keep running
    F = b.shell(RECT(6.6, 4.6, 4.6), 5.6, '#A9CFCF', '#5F7F80', roof='#7FAFB0', skirt=b.pal[1]); b.pat(b.floor, 'plaid', ['#688889', '#5A797A'], 1.3, .02, .006); b.view(F[1], 0, 4.55, 5.6, .62, 'sq', b.pal[1], 8, 1)
    mach = lambda c: (b.B(0, 0, 0, 1.5, 1.15, .95, c, .06), b.screen(0, .66, .50, 1.1, .62, 'term'), b.B(0, 1.15, 0, .5, .08, .3, STEEL2))
    X = (-4.2, .55)
    for k, x in enumerate(X):
        with b.at(x, 0, -2.9): [b.B(m*1.85, 0, sz*.65, .16, 3.5, .16, b.pal[1]) for m in (-1, 1) for sz in (-1, 1)]; [b.B(0, y, 0, 3.8, .14, 1.45, STEEL2) for y in (.12, 1.72, 3.4)]; [b.cbox(-1.25+.82*i, .26, 0, .72, (BOX, b.pal[2])[(i+k) % 2]) for i in range(4)]; b.tag(f'node {k+1}', 0, 3.75, .5, .5)
        with b.at(x+(.9 if k else -.9), 1.86, -2.9, 0, 1., False): mach((b.pal[0], '#C9D3D3')[k])
    vm_ = b.part(lambda: mach('#E0A02F')); go = lambda t: V(-3.3+2.95*(ez(t, .15, .40)-ez(t, .65, .90)), 1.86+.0*t, -2.9)+V(0, .25*(np.sin(np.pi*ez(t, .15, .40))+np.sin(np.pi*ez(t, .65, .90))), 1.3*(np.sin(np.pi*ez(t, .15, .40))+np.sin(np.pi*ez(t, .65, .90)))); b.move('Machine', vm_, go(0), path=go)
    b.P += [(v, t, '#C98A2B', False) for v, t, _, _ in draw(unary_union([stroke([(-1.0, 0), (1.0, 0)], .12), Polygon([(1.0, -.24), (1.45, 0), (1.0, .24)]), Polygon([(-1.0, -.24), (-1.45, 0), (-1.0, .24)])]), 0, '#C98A2B', lambda v, zz: np.c_[v[:, 0]-1.85, np.full(len(v), .03), -v[:, 1]-1.0], 9)]; b.tag('live migration', -1.85, .28, .15, .45)
    [b.tag(n, X[0], y, -2.12, .40) for n, y in (('VirtualMachine', 1.79), ('Pod', .19))]
    b.lamp(-1.8, -.6, 4.3, b.pal[1], .5); return dict(clip='cheer')

# ==================== engines and machine rooms ====================
def r_docker(b):                               # the quay store: boxes on every shelf, one cut open to show its layers
    F = b.shell(RECT(6.8, 4.6, 4.8), 5.8, '#A8C6D8', '#6C7F8A', roof='#4F6B7C', skirt=b.pal[2]); b.pat(F[1], 'vs', ['#A8C6D8', '#9DBDD1'], .36, .02); b.pat(b.floor, 'stairs', ['#6C7F8A', '#748792'], 1.0, .02, .006); cl = [b.pal[0], b.pal[3], b.pal[1], '#5E8FB0', b.pal[2]]
    with b.at(-.2, 0, -3.9):
        for y in (.0, 1.55, 3.1): b.B(0, y, 0, 12.6, .14, 1.5, STEEL2)
        [b.B(x, 0, sz*.68, .16, 4.5, .16, '#C98A2B') for x in (-6.2, -3.1, 0, 3.1, 6.2) for sz in (-1, 1)]
        for i in range(8):
            for j in range(3):
                x = -5.45+1.55*i+(.06 if i % 2 else -.06)
                if (i, j) in ((3, 1), (6, 2), (1, 2)): continue
                c = cl[(i*3+j*2) % 5]; b.B(x, .14+1.55*j, 0, 1.32, 1.12, 1.25, c, .03); f = b.fac(x, .14+1.55*j, .625); [b.pt(rect(q-.025, .1, q+.025, 1.02), mixc(c, '#1D1A1E', .25), f, .012) for q in np.arange(-.5, .55, .2)]
    with b.at(-1.7, 0, -.4, 12):               # the open one
        b.B(0, 0, 0, 3.4, .16, 2.1, b.pal[2]); [b.B(0, .16+.40*k, -.0+.09*k, 3.0-.12*k, .36, 1.7-.12*k, c, .04) for k, c in enumerate((b.pal[2], '#5E8FB0', b.pal[0], b.pal[3], '#BFE0F0'))]; b.tag('layers', 0, .95, 1.02, .46); b.cbox(0, 2.16, .3, .62)
    b.B(0, 5.2, -1.6, 13.2, .22, .3, '#C98A2B'); par = b.part(lambda: (b.B(0, 0, 0, 1.32, 1.12, 1.25, BOX, .03), [b.P.extend(rod((sx*.6, 1.12, 0), (0, 1.8, 0), .02, INK, 3)) for sx in (-1, 1)], b.P.extend(rod((0, 1.8, 0), (0, 3.4, 0), .03, INK, 3)), b.B(0, 3.2, 0, .6, .22, .5, STEEL2))); b.move('Load', par, (0, 2.55, -1.6), path=lambda t: V(-.1+3.4*np.sin(2*np.pi*t), 2.45-.12*np.cos(4*np.pi*t), -1.6), turn=lambda t: eu(z=3*np.sin(4*np.pi*t)))
    for k, n in enumerate(('buildx', 'compose')):
        with b.at(-5.15, 1.38*k, -1.9, 28, 1., k == 0): b.B(0, 0, 0, 1.5, 1.35, .8, (b.pal[0], b.pal[3])[k]); b.tag(n, 0, 1.0, .46, .42); [b.P.extend(wheel((x, .42, .40), eu(), .20, '#C98A2B')) for x in (-.35, .35)]
    return dict(clip='boxes')
def r_podman(b):                               # the boathouse: no one at the head of it, every pod hangs on its own line
    F = b.shell(ROUND(6.5, 4.6, 10, .86), 4.4, '#BFA6C6', '#7D7488', roof='#6E3C7E', top=6.8, s=.3, skirt=b.pal[0]); b.pat(b.floor, 'hs', ['#7D7488', '#877E92'], .55, .02, .006); b.view(F[4], 0, 2.3, .72, 1.0, 'arch', b.pal[0]); b.view(F[6], 0, 2.3, .72, 1.0, 'arch', b.pal[0])
    water = Polygon([(-5.4, 4.5), (-4.9, 1.5), (-3.2, -1.5), (-1.5, -3.6), (.6, -3.9), (.4, -1.8), (-.6, .6), (-1.4, 2.6), (-1.7, 4.5)]).buffer(.3); fl_ = AF.scale(water, 1, -1, origin=(0, 0)); b.fill(b.floor, fl_.intersection(b.fl).buffer(.0), INK, .024); b.fill(b.floor, fl_.buffer(-.10).intersection(b.fl.buffer(-.02)), '#4E8599', .028); [b.fill(b.floor, stroke([(x, -z), (x+.9, -z+.12)], .06).intersection(fl_.buffer(-.2)), '#A6CBD0', .032) for x, z in ((-4.2, 2.8), (-3.4, .6), (-2.2, -.9), (-3.2, 3.6), (-1.2, -2.4))]
    hull_ = lambda c, l=1.: (b.P.extend([(eu(x=90).apply(v*[1, l, .72]), t, cc, o) for v, t, cc, o in lathe([(0, -1.5), (.42, -1.15), (.66, -.4), (.66, .4), (.42, 1.15), (0, 1.5)], c, .05, 20)]), b.pt(AF.scale(Point(0, 0).buffer(1), .34, .62), NIGHT, lambda v, zz: np.c_[v[:, 0], np.full(len(v), .475+zz), -v[:, 1]]), b.cbox(0, .30, 0, .42))
    for k, (x, z, c, yaw) in enumerate(((-3.3, .9, b.pal[0], 68), (-1.7, -1.9, b.pal[2], 74))): b.move('Pod', b.part(lambda c=c: hull_(c)), (x, .48, z), yaw, move=lambda t, k=k: V(0, .07*np.sin(2*np.pi*(2*t+k*.3)), 0), turn=lambda t, k=k: eu(z=4*np.sin(2*np.pi*(2*t+k*.4))))
    for x, z, y, c in ((1.3, -3.2, 3.55, b.pal[1]), (-2.4, -3.6, 4.0, b.pal[0])):
        with b.at(x, y, z, 78, .9, False): hull_(c)
        [b.P.extend(rod((x+m*.8, y-.4, z), (x+m*.8, 6.0, z), .03, INK, 4)) for m in (-1, 1)]
    b.tag('rootless', -4.75, 3.25, -2.75, .55, 52)
    with b.at(2.85, 0, -3.1, -26): b.B(0, 0, 0, 2.6, 1.9, .4, b.pal[3]); f = b.fac(0, 0, .2); [b.pt(rect(-1.1+.78*i, 1.0, -.45+.78*i, 1.7), PAPER, f, .01) for i in range(3)]; [b.pt(rect(-1.03+.78*i, y, -1.03+.78*i+.5*b.q.uniform(.5, 1), y+.04), '#8A7B8F', f, .02) for i in range(3) for y in (1.15, 1.3, 1.45, 1.58)]; [b.pt(rect(-1.0+.78*i, .35, -.55+.78*i, .75, .06), INK, f, .01) for i in range(3)]; b.tag('quadlet', 0, 2.25, .1, .52)
    R = eu(y=-26); [b.blink(draw(rect(-.97+.78*i, .38, -.77+.78*i, .72, .04), .03, '#5FD38A', b.fac(*(R.apply([0, 0, .2])+V(2.85, 0, -3.1)), -26), 9), lambda t, i=i: t*4 > i+.4) for i in range(3)]; b.lamp(1.6, -.6, 4.0, b.pal[0]); return dict(clip='welcome')
def r_containerd(b):                           # raw concrete, one daemon in the middle, two namespaces on either side of it
    F = b.shell(CHAM(6.6, 4.6, 5.0, 2.6), 6.2, '#A3A19C', '#6F6D6A', roof='#7D7B77', skirt=None, line=False); [b.pat(f, 'check', ['#A3A19C', '#9B9994'], 1.55, .02) for f in F]; b.pat(b.floor, 'check', ['#6F6D6A', '#757370'], 1.5, .02, .006); [b.fill(f, Point(x, y).buffer(.05, quad_segs=3), '#5B5956', .02) for f in F for x in np.arange(-f.w+.4, f.w, 1.55) for y in (.5, 2.0, 3.6, 5.1)]
    b.fill(F[2], rect(-.16, .0, .16, 6.2), INK, .02); b.E.append((*tri2(F[2].put, rect(-.10, .0, .10, 6.2), .03), LIGHT, False)); c = V(-1.6, 0, -1.9)
    with b.at(*c): b.L([(1.5, 0), (1.5, .3), (1.1, .4), (1.1, 3.4), (1.3, 3.5), (1.3, 3.8), (.7, 4.0), (.7, 6.2)], '#575757', k=12, w=.05); [b.L([(1.13, y), (1.13, y+.12)], b.pal[3], k=12, w=0) for y in (.7, 2.9)]; b.tag('containerd', 0, 2.35, 1.22, .50)
    for m, n in ((-1, 'default'), (1, 'k8s.io')):
        x = c[0]+m*2.85
        with b.at(x, 0, c[2]-.2): b.B(0, 0, 0, 2.5, .8, 1.5, b.pal[1]); [b.B(-.8+.8*i, .8, 0, .66, .16, 1.0, STEEL, .02, .025) for i in range(3)]; [b.cbox(-.8+.8*i, .96, 0, .62, (BOX, '#8F8F8F', b.pal[3])[(i+(m > 0)) % 3]) for i in range(3)]; b.tag(n, 0, .4, .82, .46)
        b.tube([(c[0]+m*1.0, 3.2, c[2]), (x, 3.2, c[2]-.2), (x, 1.9, c[2]-.2)], .16, GALV, .5); b.B(x, 1.75, c[2]-.2, 2.1, .16, .3, GALV); w = lambda t, m=m: (t*4+(.5 if m > 0 else 0)) % 1; b.move('Image', b.part(lambda: b.B(0, -.12, 0, .34, .24, .34, '#E8E8E6', .03, .03)), (0, 0, 0), path=lambda t, m=m, w=w, x=x: V(c[0]+m*(1.25+1.5*w(t)), 3.52, c[2]+.05))
    b.tag('nerdctl', c[0]-2.95, 3.75, c[2], .44); b.tag('k3s', c[0]+2.95, 3.75, c[2], .44)
    with b.at(3.35, 0, -3.0, -22): b.B(0, 0, 0, 1.6, 2.2, .35, b.pal[1]); f = b.fac(0, 0, .175); b.pt(rect(-.14, .6, .14, 1.5, .1), INK, f, .01); b.tag('krun', 0, 1.82, .22, .40); b.tag('crun', 0, .3, .22, .40)
    p = eu(y=-22).apply([0, 1.05, .2])+V(3.35, 0, -3.0); b.move('Lever', b.part(lambda: (b.P.extend(rod((0, 0, 0), (0, 0, .55), .05, GALV, 6)), b.L([(0, -.12), (.13, 0), (0, .12)], '#C24A30', 0, 0, .58, 8))), p, -22, turn=lambda t: eu(x=-32+64*(ez(t, .2, .28)-ez(t, .7, .78)))); return dict(clip='think')
def r_libvirt(b):                              # the signal box: one lever for everything a machine can do
    F = b.shell(CHAM(6.6, 4.6, 4.8, 1.8), 4.8, '#D9CB6A', '#5F5C52', roof='#3C3B38', top=5.6, s=.7, skirt=b.pal[1]); b.pat(b.floor, 'dg', ['#5F5C52', '#66635A'], .8, .02, .006); [b.view(f, 0, 3.45, f.w-.35, .85, 'sq', b.pal[1], max(2, int(f.w*1.3)), 1, i in (0, 1)) for i, f in enumerate(F)]
    N_ = ['create', 'start', 'stop', 'snapshot', 'clone', 'destroy']; b.B(-1.5, 0, -2.3, 8.4, .55, 1.0, b.pal[1]); b.sh.append(rect(-5.7, -2.8, 2.7, -1.3)); C_ = ['#C24A30', '#3E7563', '#E6DCC6', '#2F6480', '#C98A2B', '#33343D']
    for k, n in enumerate(N_):
        x = -5.05+1.42*k; lv = b.part(lambda k=k: (b.P.extend(rod((0, 0, 0), (0, 1.35, 0), .07, C_[k], 6)), b.P.extend(rod((0, 1.35, 0), (0, 1.75, 0), .085, GALV, 8)))); b.P += hazard(x-.3, x+.3, .30, .06, b.fac(0, 0, -1.8), .01) if 0 else []; b.B(x, .5, -2.3, .34, .10, .8, STEEL2); b.move('Lever', lv, (x, .5, -2.3), turn=lambda t, k=k: eu(x=-16+34*(ez(t*7-k*.9, .2, .5)-ez(t*7, 6.3, 6.6)))); b.tag(n, x, .27, -1.74, .34)
    b.B(-1.5, 1.85, -4.35, 7.4, .0, .1, INK) if 0 else None; b.B(-1.2, 1.15, -4.55, 7.6, 1.15, .16, b.pal[1]); f = b.fac(-1.2, 1.72, -4.47); [b.pt(stroke(p, .07), GALV, f, .01) for p in ([(-3.5, .3), (3.5, .3)], [(-3.5, -.3), (3.5, -.3)], [(-2.2, .3), (-1.4, -.3)], [(.6, -.3), (1.4, .3)], [(2.2, .3), (2.8, -.3)])]; [b.blink(draw(Point(x, y).buffer(.10, quad_segs=4), .03, ('#5FD38A', '#F2A33A')[k % 2], f, 9), lambda t, k=k: t*7 > k*.9+.4 and t < .92) for k, (x, y) in enumerate(((-3.1, .3), (-2.4, -.3), (-.4, .3), (.3, -.3), (1.9, .3), (3.1, -.3)))]
    for k in range(3):
        with b.at(3.75, .0+1.0*k, -3.3, -20, 1., k == 0): b.B(0, 0, 0, 1.9, .96, 1.2, ('#7C858C', '#E6DCC6', '#7C858C')[k]); b.screen(-.35, .5, .63, .85, .6, 'term'); b.pt(Point(.6, .5).buffer(.16), INK, b.fac(0, 0, .6), .02)
    b.L([(.26, .95), (.55, .98), (.55, 1.05), (0, 1.05)], WOOD, -5.6, -.45, 1.2, 14); b.stool(-5.4, .7, b.pal[0], .8); b.lamp(-1.5, -.8, 3.9, b.pal[1], .55, 5.4); return dict(clip='check')
def r_qemu(b):                                 # the bare machine: every part of a computer, set out on a bench and driven by hand
    F = b.shell(RECT(6.2, 4.6, 4.6), 5.8, '#D9D2C4', '#4A4642', roof='#33302E', skirt=b.pal[1] if 0 else b.pal[2]); b.pat(b.floor, 'tri', ['#4A4642', '#524E49'], 1.2, .02, .006); [b.fill(f, rect(-9, 4.3, 9, 5.8).intersection(f.poly), b.pal[0], .01) for f in F]; b.view(F[0], .4, 2.6, .7, .7, 'round', b.pal[2], 1, 1); b.view(F[1], 3.2, 3.4, .7, .7, 'round', b.pal[2], 1, 1)
    with b.at(-1.9, 0, -2.2):
        b.B(0, 0, 0, 7.6, .28, 2.6, b.pal[0]); [b.P.extend(rod((sx*3.65, .28, sz*1.15), (sx*3.65, 4.0, sz*1.15), .08, b.pal[2], 6)) for sx in (-1, 1) for sz in (-1, 1)]; [b.P.extend(rod((-3.65, 4.0, sz*1.15), (3.65, 4.0, sz*1.15), .08, b.pal[2], 6)) for sz in (-1, 1)]; [b.P.extend(rod((sx*3.65, 4.0, -1.15), (sx*3.65, 4.0, 1.15), .08, b.pal[2], 6)) for sx in (-1, 1)]
        b.B(-2.5, .28, 0, 1.7, 1.0, 1.5, STEEL); b.B(-2.5, 1.28, 0, 1.15, .22, 1.1, b.pal[1]); b.pt(rect(-.34, -.34, .34, .34), b.pal[2], lambda v, zz: np.c_[v[:, 0]-2.5, np.full(len(v), 1.51+zz), -v[:, 1]]); b.tag('cpu', -2.5, .78, .86, .5)
        [b.B(-.75+.26*i, .28, -.1, .14, 1.5, 1.2, ('#3E7563', '#4C8A74')[i % 2], .02, .025) for i in range(4)]; b.tag('memory', -.36, .62, .86, .42); b.L([(.75, 0), (.75, .9), (.68, 1.0), (0, 1.0)], GALV, 1.35, .28, 0, 26); b.tag('disk', 1.35, .72, .92, .46); b.B(2.9, .28, 0, 1.0, 1.5, 1.2, '#2F6480'); b.tag('net', 2.9, .95, .72, .44)
        b.screen(-.4, 3.0, -.6, 2.6, 1.35, 'term')
    [b.tube(p, .08, b.pal[2], .25) for p in ([(-4.4, 1.45, -2.7), (-4.4, 2.15, -2.7), (-2.6, 2.15, -2.7), (-2.6, 1.7, -2.6)], [(-1.95, 1.7, -2.6), (-1.95, 2.0, -2.6), (-.7, 2.0, -2.6), (-.7, 1.25, -2.6)], [(-.2, 1.25, -2.5), (-.2, 2.1, -2.5), (1.0, 2.1, -2.5), (1.0, 1.7, -2.5)])]
    pl = Point(0, 0).buffer(.62, quad_segs=8).difference(Point(0, 0).buffer(.10)); b.move('Platter', [(v[:, [0, 2, 1]]*[1, 1, -1], t, c, o) for v, t, c, o in flat(pl.buffer(.02), 0, INK)+flat(pl, .01, '#D9DEDE')+flat(Polygon([(.12, -.03), (.58, -.10), (.58, .10), (.12, .03)]), .02, b.pal[2])], (-.55, 1.30, -2.2), turn=lambda t: eu(y=360*8*t))
    with b.at(2.95, 0, -2.6, -18): b.B(0, 0, 0, .9, 1.35, .9, STEEL2); b.tag('qemu-system', 0, 1.7, .1, .40)
    p = V(2.95, 1.0, -2.6)+eu(y=-18).apply([0, 0, .5]); cw = unary_union([Point(0, 0).buffer(.62).difference(Point(0, 0).buffer(.50)), rect(-.05, -.6, .05, .6), rect(-.6, -.05, .6, .05), Point(0, 0).buffer(.12)]); b.move('Crank', flat(cw.buffer(.03), 0, INK)+flat(cw, .03, b.pal[2])+rod((0, .55, .03), (0, .55, .42), .06, WOOD, 6), p, -18, turn=lambda t: eu(z=-360*4*t))
    for m in (-1, 1): b.L([(.5, 4.5), (.45, 4.62), (.1, 4.9)], b.pal[2], -1.9+m*2, 0, -.6, 14); b.E += lathe([(0, 4.42), (.44, 4.5)], LIGHT, 0, 14, (-1.9+m*2, 0, -.6)); b.P += rod((-1.9+m*2, 4.8, -.6), (-1.9+m*2, 5.8, -.6), .025, INK, 4)
    return dict(clip='experiment')
def r_krun(b):                                 # tall and slim: the same container, but each one brings a small kernel of its own
    F = b.shell(RECT(5.6, 4.6, 4.2), 7.0, '#DFE4EC', '#8F99AC', roof='#B9C4D8', skirt=b.pal[1]); b.pat(F[1], 'dg', ['#DFE4EC', '#D3DAE6'], .9, .02); b.pat(b.floor, 'dia', ['#8F99AC', '#98A2B4'], .8, .02, .006); [b.fill(f, rect(-9, 6.2, 9, 6.5).intersection(f.poly), b.pal[1], .02) for f in F]; b.view(F[0], .3, 3.6, .30, 2.4, 'sq', b.pal[1], 1, 5); b.view(F[0], -1.2, 3.6, .30, 2.4, 'sq', b.pal[1], 1, 5)
    for k in range(4):
        x = -4.35+1.85*k; z = -2.5
        with b.at(x, 0, z): b.L([(.74, 0), (.74, .5), (.62, .56), (0, .56)], b.pal[1], k=20); b.L([(.62, 3.7), (.74, 3.76), (.74, 4.1), (.3, 4.3), (0, 4.35)], b.pal[1], k=20); [b.P.extend(rod((.66*np.cos(q), .55, .66*np.sin(q)), (.66*np.cos(q), 3.72, .66*np.sin(q)), .035, b.pal[3], 5)) for q in np.arange(6)*np.pi/3+.52]; b.L([(.42, 1.75), (.5, 1.82), (0, 1.84)], b.pal[3], k=16)
        b.gear(x, 1.18, z+.12, .42, ('#C98A2B', '#C24A30', '#3E7563', '#6A5A86')[k], (2, -3, 4, -2)[k], 0, 10); b.move('Box', b.part(lambda: b.cbox(0, 0, 0, .72)), (x, 1.86, z), move=lambda t, k=k: V(0, .16+.13*np.sin(2*np.pi*(2*t+k*.25)), 0), turn=lambda t, k=k: eu(y=360*t*(1 if k % 2 else -1)))
    b.tag('own kernel', -1.6, 4.85, -2.3, .55)
    b.B(-1.6, 0, -1.55, 7.6, .14, .5, STEEL2); [b.tube([(-4.35+1.85*k, .3, -1.8), (-4.35+1.85*k, .1, -1.3), (-1.6+(k-1.5)*.18, .1, .1)], .05, INK, .2) for k in range(4)]
    with b.at(-1.6, 0, .45): b.B(0, 0, 0, 2.0, .62, .8, b.pal[2]); b.tag('/dev/kvm', 0, .34, .45, .42)
    with b.at(2.95, 0, -3.3, -14): b.B(0, 0, 0, 1.9, 2.3, .4, b.pal[1]); f = b.fac(0, 0, .2); b.pt(rect(-.14, .7, .14, 1.55, .1), INK, f, .01); b.tag('krun', 0, 1.9, .26, .42); b.tag('crun', 0, .38, .26, .42)
    p = eu(y=-14).apply([0, 1.12, .23])+V(2.95, 0, -3.3); b.move('Lever', b.part(lambda: (b.P.extend(rod((0, 0, 0), (0, 0, .55), .05, GALV, 6)), b.L([(0, -.13), (.14, 0), (0, .13)], '#C24A30', 0, 0, .58, 8))), p, -14, turn=lambda t: eu(x=-30)); return dict(clip='idea', board=dict(x=4.1, y=3.75), cam=((.4, 2.9, 9.2), (.1, 2.8, 8.2)), look=((0, 2.5, -1.6), (0, 2.5, -1.6)))
ROOMS = dict(deploy=(r_deploy, ['charly deploy', '  add <name> <ref>']), verify=(r_verify, ['charly check run', '  <bed>']), platform=(r_platform, ['charly box build', '  <box>']), services=(r_services, ['charly status', 'charly secrets list']), desktop=(r_desktop, ['charly start', '  <image>']), ai=(r_ai, ['charly start', '  ollama']), devtools=(r_devtools, ['charly shell', '  <box>']),
    fedora=(r_fedora, ['charly box build', '  fedora']), debian=(r_debian, ['charly box build', '  debian']), ubuntu=(r_ubuntu, ['charly box build', '  ubuntu']), arch=(r_arch, ['charly box build', '  arch']), cachyos=(r_cachyos, ['charly box build', '  cachyos']),
    vm=(r_vm, ['charly vm create', '  <name>']), pod=(r_pod, ['pod:', '  image: <name>']), kubernetes=(r_kubernetes, ['kubernetes:', '  from: <template>']), local=(r_local, ['local:', '  from: <template>', '  host: <user@machine>']), kindcluster=(r_kindcluster, ['kindcluster:', '  from: <template>']), kubevirt=(r_kubevirt, ['kubevirt:', '  from: <template>']),
    docker=(r_docker, ['charly settings set', '  engine.run docker']), podman=(r_podman, ['charly settings set', '  engine.run podman']), containerd=(r_containerd, ['charly settings set', '  engine.run containerd']), libvirt=(r_libvirt, ['charly settings set', '  vm.backend libvirt']), qemu=(r_qemu, ['charly settings set', '  vm.backend qemu']), krun=(r_krun, ['nerdctl run', '  --runtime', '  /usr/bin/krun']))
