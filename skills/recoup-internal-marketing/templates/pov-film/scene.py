"""Worked example: the record needle. Two sets (above the record, inside the groove) that swap during a blink.
Replace the sets for a new film; keep kit.py. blender -b --python scene.py -- OUT RES SAMPLES f0 f1 ... (or a-b)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; import perf as P
def needle(sc, k, fog=None):
    """Diamond, bushing, cantilever. Origin at the tip, forward +Y, k = size. The body we see, like the squirrel's paws."""
    e = bpy.data.objects.new('needle', None); sc.collection.objects.link(e)
    al = mat('alu', (.80, .80, .82, 1), .22, 1.); di = mat('diamond', (.80, .93, 1., 1), .02, 0., IOR=2.1, Transmission_Weight=.9, Emission_Color=(.45, .8, 1, 1), Emission_Strength=.14)
    a = np.linspace(0, 2 * np.pi, 9)[:-1] + .39; pr = [(.015, 0), (.10, .15), (.20, .33), (.20, .47)]
    v = [(r * np.cos(x), r * np.sin(x), z) for r, z in pr for x in a] + [(0, 0, -.012), (0, 0, .47)]; F = [(i * 8 + j, i * 8 + (j + 1) % 8, i * 8 + 8 + (j + 1) % 8, i * 8 + 8 + j) for i in range(3) for j in range(8)]
    v = np.array(v) * [1.1, 1.1, 1.55]; c_, s_ = math.cos(1.38), math.sin(1.38); v = np.stack([v[:, 0], v[:, 1] * c_ - (v[:, 2]) * s_, v[:, 1] * s_ + v[:, 2] * c_], 1)     # raked forward, so the eye sees it work
    ob = [mesh(sc, 'dia', v, F, di, False), lathe(sc, 'bush', [(.0, .66), (.15, .66), (.165, .68), (.165, .90), (.145, .93), (0, .93)], al, 48), tube(sc, 'canti', [(0, -.86, .17), (0, -1.05, .15), (0, -1.4, .07), (0, -1.9, -.1), (0, -2.8, -.6)], [.055, .06, .065, .07, .07], al, 24)]
    ob[1].rotation_euler = (1.38, 0, 0)
    for o in ob: o.parent = e; o.scale = (k,) * 3; o.location = (0, 0, 0)
    return e
# ================================================================ A: above the record (mm)
def build_macro():
    sc = bpy.data.scenes.new('macro'); world(sc, [(0, (.010, .012, .018, 1)), (.17, (.10, .055, .03, 1)), (.30, (.030, .032, .05, 1)), (1, (.010, .014, .03, 1))], 1.)
    vin = mat('vinyl', (.006, .006, .008, 1), .24, 0., Anisotropic=.85, Specular_IOR_Level=.75, Coat_Weight=.25, Coat_Roughness=.08); N, L = vin.node_tree.nodes, vin.node_tree.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    tg = N.new('ShaderNodeTangent'); tg.direction_type = 'RADIAL'; tg.axis = 'Z'; L.new(tg.outputs[0], b.inputs['Tangent'])
    tc = N.new('ShaderNodeTexCoord'); w = N.new('ShaderNodeTexWave'); w.wave_type = 'RINGS'; w.rings_direction = 'Z'; w.inputs['Scale'].default_value = .62; w.inputs['Distortion'].default_value = .25; w.inputs['Detail'].default_value = 1; w.inputs['Detail Scale'].default_value = .4; bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .55; bp.inputs['Distance'].default_value = .16; L.new(tc.outputs['Object'], w.inputs[0]); L.new(w.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    rec = bpy.data.objects.new('rec', None); sc.collection.objects.link(rec)
    r = np.linspace(52, 145, 400); prof = [(50.5, .05)] + [(x, .05 - .12 * (min(abs(x - g) for g in (76, 101)) < .8)) for x in r] + [(146, .35), (150, .3), (151, -.6), (149, -1.6)]
    d = lathe(sc, 'disc', prof, vin, 256); d.parent = rec
    lab = lathe(sc, 'label', [(3.6, .16), (50, .16), (50.4, 0)], mat('label', lin('#D6FF62'), .55, bump=[(3, .1, .1)]), 128); lab.parent = rec; ink = mat('ink', lin('#152E37'), .5)
    lathe(sc, 'ring', [(46.2, .19), (47.0, .19)], ink, 128).parent = rec
    fnt = bpy.data.fonts.load(os.path.abspath('assets/Nunito.ttf'))
    for s, y, z in (('RECOUP', 22, 15), ('SIDE A', -20, 8.5), ('33 1/3 RPM', -31, 5)):
        c = bpy.data.curves.new(s, 'FONT'); c.body = s; c.font = fnt; c.size = z; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.offset = .012 * z; c.materials.append(ink); o = bpy.data.objects.new(s, c); o.location = (0, y, .22); o.parent = rec; sc.collection.objects.link(o)
    chrome = mat('chrome', (.85, .85, .87, 1), .12, 1.); lathe(sc, 'spindle', [(3.5, -1), (3.5, 7), (3.1, 9), (1.6, 10.6), (0, 11)], chrome, 48)
    lathe(sc, 'platter', [(0, -2), (156, -2), (158, -3), (158, -16)], mat('plat', (.55, .55, .57, 1), .3, 1.), 192); lint = mat('lint', (.75, .68, .58, 1), .9)
    for i in range(60):
        rr, a = rng.uniform(56, 143), rng.uniform(0, 6.28); o = bpy.data.objects.new('d', LUMPS[i % 3]); o.data = LUMPS[i % 3].copy(); o.data.materials.clear(); o.data.materials.append(lint); o.location = (rr * math.cos(a), rr * math.sin(a), .15); o.scale = (rng.uniform(.12, .45),) * 3; o.parent = rec; sc.collection.objects.link(o)
    mesh(sc, 'plinth', [(-230, -190, -18), (190, -190, -18), (190, 190, -18), (-230, 190, -18)], [(0, 1, 2, 3)], mat('wood', (.09, .035, .016, 1), .35, bump=[(.05, .3, 1)], Coat_Weight=.5), False)
    for x, y, z, r_, c_, s_ in [(-520, 330, 150, 34, (1, .52, .2, 1), 16), (-700, -60, 90, 16, (1, .6, .3, 1), 22), (-640, 120, 60, 9, (.3, .7, 1, 1), 20), (-300, 700, 130, 22, (1, .45, .18, 1), 18), (-80, 800, 70, 10, (1, .7, .4, 1), 22), (150, 760, 190, 14, (.35, .7, 1, 1), 18), (-760, 260, 220, 12, (1, .5, .25, 1), 18)]:
        o = lathe(sc, 'bulb', [(r_ * math.sin(a), -r_ * math.cos(a)) for a in np.linspace(0, math.pi, 14)], emit('b', c_, s_ * .16), 24); o.location = (x, y, z)
    area(sc, (-330, 260, 240), (0, 0, 0), 200, 5.0e6, (1, .62, .34)); area(sc, (260, 330, 170), (60, 0, 0), 90, 1.7e6, (.45, .72, 1), 260); area(sc, (-60, -300, 330), (-30, 0, 0), 160, 1.6e6, (1, .9, .8))
    cam = camera(sc, 74, 110, 2.2 , 1); cam.data.sensor_height = 24; nd = needle(sc, 5.2); setup(sc, cam)
    cam.data.dof.aperture_fstop = 9
    for f in range(-1, 90):
        t = f / 30; r_, y, z, yaw, pitch, roll = P.macro(max(t, 0)); M = Matrix.Translation((r_, y, z)) @ look(math.pi / 2, yaw, pitch, roll); key(cam, M, f); cam.data.dof.focus_distance = float(P.keys(t, [(0, 60), (.7, 125), (1.8, 60), (2.8, 9)])); cam.data.dof.keyframe_insert('focus_distance', frame=f)
        N_ = Matrix.Translation((r_, y, z)) @ look(math.pi / 2, yaw * .97, pitch * .35 - 4, roll) @ Matrix.Translation((0, -4.4, -13.5)) @ Matrix.Rotation(-math.pi / 2, 4, 'X'); key(nd, N_, f)
        rec.rotation_euler = (math.radians(.25), 0, -math.radians(200) * t + 1.1); rec.keyframe_insert('rotation_euler', frame=f)
    return sc
# ================================================================ B: inside the groove (half width = 1)
FOG = (.021, (.34, .17, .10, 1), .55)
def build_micro():
    sc = bpy.data.scenes.new('micro'); world(sc, [(0, (.30, .13, .07, 1)), (.17, (.42, .20, .11, 1)), (.24, (.20, .11, .11, 1)), (.45, (.035, .045, .085, 1)), (1, (.012, .02, .05, 1))], .8)
    vin = mat('vinylm', (.010, .010, .013, 1), .27, 0., FOG, [(7, .10, .05), (45, .10, .012)], Specular_IOR_Level=.8, Coat_Weight=.35, Coat_Roughness=.12)
    S1 = float(P.dist(15.7)) + 75
    for n in range(-9, 13):
        near = n in (0, 1); ds = .03 if near else (.07 if n in (-1, 2) else .16); s = np.arange(-6, S1, ds); m = 22 if near else 9; q = np.linspace(0, 1, m); c = P.center(s, n); rl, rr = P.ripple(s, n, -1), P.ripple(s, n, 1); k = 2 ** -.5
        ql = q[::-1][:-1]; b = .06; cols = []
        zf = lambda q_: -np.sqrt((1 - q_) ** 2 + b * b) + b                    # V with a rounded floor
        lx = c[:, None] - ql + (rl[:, None] * k * (.25 + .75 * ql)); lz = zf(ql)[None] + rl[:, None] * k * (.25 + .75 * ql) * (1 - ql ** 6)
        rx = c[:, None] + q - (rr[:, None] * k * (.25 + .75 * q)); rz = zf(q)[None] + rr[:, None] * k * (.25 + .75 * q) * (1 - q ** 6)
        cn = P.center(s, n + 1); e0 = rx[:, -1:]; e1 = P.PITCH + cn[:, None] - 1 + P.ripple(s, n + 1, -1)[:, None] * k; lu = np.array([.03, .10, .5, .90, .97]); hx = e0 + (e1 - e0) * lu; hz = np.broadcast_to(np.array([.022, .035, .035, .035, .022]), hx.shape)
        X = np.concatenate([lx, rx, hx, e1], 1) + n * P.PITCH; Z = np.concatenate([lz, rz, hz, 0 * e1], 1); mesh(sc, f'g{n}', P.world(s[:, None], X, Z), grid(len(s), X.shape[1]), vin)
    # dust
    greys = [mat(f'dust{i}', c, .95, 0., FOG, [(5, .8, .15), (22, .7, .05)], Subsurface_Weight=.15, Subsurface_Scale=.1) for i, c in enumerate([(.46, .37, .28, 1), (.30, .26, .23, 1), (.60, .50, .38, 1)])]
    def lump(s, x, z, r, g=0): o = bpy.data.objects.new('dust', LUMPS[rng.integers(3)].copy()); o.data.materials.clear(); o.data.materials.append(greys[g]); o.location = P.world(s, x, z); o.scale = r * rng.uniform(.8, 1.2, 3); o.rotation_euler = rng.uniform(0, 6, 3); sc.collection.objects.link(o)
    sh = float(P.dist(P.HIT)) + P.LEAD; ex = np.r_[0:3]
    lump(sh + .72, .05 + float(P.center(sh + .7)), -.20, .92, 0); lump(sh + .5, .52, .10, .30, 2); lump(sh + .9, -.62, .22, .36, 1); lump(sh + 1.5, .3, -.1, .42, 2)
    for i in range(520):
        s = rng.uniform(2, S1 - 25); n = int(rng.integers(-3, 6)); q = rng.uniform(-1, 1); r = .018 + .11 * rng.random() ** 5
        if n in (0, 1) and abs(q) < .75: r = min(r, .035)
        lump(s, n * P.PITCH + float(P.center(s, n)) + q, -(1 - abs(q)) + r * .6, r, int(rng.integers(3)))
    for i in range(170):
        s = rng.uniform(4, S1 - 15); n = int(rng.integers(-5, 8)); r = .04 + .26 * rng.random() ** 3; lump(s, n * P.PITCH + 1.5 + rng.uniform(-.3, .3), .03 + r * .55, r, int(rng.integers(3)))
    # lint: every fibre is a loose bundle of hair-thin strands that wander apart, fray at the ends and shed finer hairs
    fib = [mat(f'fib{i}', c, .8, 0., FOG, Subsurface_Weight=.25, Subsurface_Scale=.03) for i, c in enumerate([(.76, .75, .73, 1), (.50, .50, .51, 1), (.29, .29, .31, 1), (.42, .07, .055, 1)])]
    def wander(u, amp, lo=1.5, hi=11, k=7): f, a, ph = rng.uniform(lo, hi, (k, 1)), rng.normal(size=(k, 3)), rng.uniform(0, 6.28, (k, 1)); return amp * np.einsum('kn,kc->nc', np.sin(f * u[None] * 3 + ph) / f ** .8, a)
    def strands(name, L, m, n=5):
        V, F, o = [], [], 0; a = np.linspace(0, 2 * np.pi, n + 1)
        for p, r in L:
            t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9; q = np.cross(t, [.13, .21, .97]); q /= np.linalg.norm(q, axis=1)[:, None] + 1e-9; w = np.cross(t, q); V.append((p[:, None] + np.broadcast_to(r, len(p))[:, None, None] * (q[:, None] * np.cos(a)[None, :, None] + w[:, None] * np.sin(a)[None, :, None])).reshape(-1, 3)); F.append(grid(len(p), n + 1) + o); o += len(p) * (n + 1)
        return mesh(sc, name, np.concatenate(V), np.concatenate(F), fib[m])
    def fibre(s, x, r, span, h, m, a=0., k=4, hairs=12):
        N_ = 110; u = np.linspace(-1, 1, N_); end = np.abs(u) ** 5; base = np.stack([a * u * span, u * span * rng.uniform(.8, 1), .04 + h * np.clip(1 - np.abs(u) ** rng.uniform(1.6, 3.2), 0, 1)], 1); base += wander(u, .20 * min(1, span / 2)) * (.35 + .65 * (1 - u * u))[:, None]; L = []
        def put(p, r_): p = p.copy(); p[:, 2] = np.maximum(p[:, 2], .015); L.append((P.world(s + p[:, 0], x + p[:, 1], p[:, 2]), r_))
        for i in range(k):
            thick = r * rng.uniform(.45, 1.) * (1 + .35 * np.sin(u * rng.uniform(9, 25) + rng.uniform(0, 6)) * np.sin(u * 5.3 + i)); i0, i1 = sorted((int(rng.uniform(0, .22) * N_), int(rng.uniform(.78, 1) * N_))); q = base + wander(u, r * 5.5, 3, 16) + end[:, None] * rng.normal(size=3) * .32 * min(1, span / 2); taper = np.clip(np.minimum(u - u[i0], u[i1 - 1] - u) / .25, .12, 1); put(q[i0:i1], (thick * taper)[i0:i1])
        for i in range(hairs):                                 # loose hairs peel off the bundle
            c = int(rng.integers(8, N_ - 8)); v = np.linspace(0, 1, 22); d = rng.normal(size=3); d /= np.linalg.norm(d); ln = rng.uniform(.12, .55) * min(1, .4 + span / 3); put(base[c] + d * (v ** 1.2)[:, None] * ln + wander(v, .05) * v[:, None], r * .30 * (1 - .75 * v))
        return strands('fibre', L, m)
    def tangle(s, x, z, R_, k, m, r=.007):
        L = []
        for i in range(k): v = np.linspace(0, 1, 120); w = wander(v, R_ * 1.35, .8, 5, 6); w -= w.mean(0) * .7; L.append((P.world(s + w[:, 0], x + w[:, 1] * 1.2, np.maximum(z + w[:, 2] * .8, .015)), r * rng.uniform(.5, 1.2) * (1 - .8 * np.abs(2 * v - 1) ** 6)))
        return strands('tangle', L, m)
    for t, x, r, sp, h, m, a, k in [(4.75, .4, .009, 3.0, 1.25, 0, .5, 5), (5.5, -.4, .013, 3.2, 1.05, 3, -.4, 3), (6.1, -1.6, .012, 1.6, .5, 1, .8, 4), (11.5, 3.2, .008, 3.2, 1.35, 0, -.6, 5), (13.1, 2.7, .012, 2.6, 1.5, 1, .5, 4)]: fibre(float(P.dist(t)), x, r, sp, h, m, a, k, 22)
    g1 = float(P.dist(12.62)); xc = P.PITCH + float(P.center(g1, 1))
    for m, k in ((0, 26), (1, 20), (2, 9)): tangle(g1 + rng.uniform(-.2, .2), xc + rng.uniform(-.15, .15), .62, .62, k, m)     # a soft knot of lint across the second ride
    for i in range(52): fibre(rng.uniform(6, S1 - 10), rng.choice([-1, 1]) * rng.uniform(4, 24) + 1.5, rng.uniform(.010, .017), rng.uniform(.6, 2.6), rng.uniform(.04, .55), int(rng.choice([0, 0, 1, 1, 2])), rng.uniform(-1, 1), 3, 7)
    for i in range(190): n = int(rng.integers(-3, 6)); fibre(rng.uniform(5, S1 - 12), n * P.PITCH + 1.5 + rng.uniform(-.5, .5), rng.uniform(.004, .008), rng.uniform(.15, .8), rng.uniform(.01, .22), int(rng.choice([0, 1, 1, 2])), rng.uniform(-2, 2), 1, 2)
    for i in range(16): tangle(rng.uniform(8, S1 - 14), rng.choice([-1, 1]) * rng.uniform(3, 14) + 1.5, .16, rng.uniform(.16, .4), 9, int(rng.integers(3)), .006)
    # the dust's own fuzz: fine, curled, broken hairs instead of spikes
    for m, k in ((0, 90), (1, 70), (2, 24)):
        L = []; p0 = P.world(sh + .7, 0, -.1)
        for i in range(k): a, b_ = rng.uniform(0, 6.28), rng.uniform(.1, 1.35); v = np.linspace(0, 1, 60); d = np.array([math.cos(a) * math.cos(b_), math.sin(a) * math.cos(b_), math.sin(b_)]); ln = rng.uniform(.85, 1.25) + .7 * rng.random() ** 3; L.append((p0 + d * v[:, None] * ln + (wander(v, .20, .8, 5, 6) - 0) * (v ** 1.5)[:, None], .0032 * rng.uniform(.5, 1.3) * (1 - .8 * v ** 3)))
        strands('fz', L, m)
    # the hit throws crumbs: fast out, then they hang in the slow motion
    for i in range(95):
        o = bpy.data.objects.new('crumb', LUMPS[i % 3].copy()); o.data.materials.clear(); o.data.materials.append(greys[i % 3]); sc.collection.objects.link(o); co = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3); sph = co / np.linalg.norm(co, axis=1)[:, None]; w3 = rng.normal(size=(3, 3)) * 1.6; o.data.vertices.foreach_set('co', (sph * .62 + co * .3 + .10 * np.sin(sph @ w3 + i)).ravel()); d = np.array([-rng.uniform(-.5, 1.), rng.normal() * .9, rng.uniform(.1, 1.3)]); rch = rng.uniform(.5, 2.3); r0 = .012 + .075 * rng.random() ** 3; sp = rng.normal(size=3) * 2.; o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=P.HIT * 30 - 1); o.scale = tuple(r0 * rng.uniform(.7, 1.3, 3)); o.keyframe_insert('scale', frame=P.HIT * 30)
        for t in P.HIT + np.array([0, .03, .07, .12, .2, .35, .6, 1., 1.6, 2.4]): e = t - P.HIT; w = rch * (.75 * (1 - math.exp(-e / .09)) + .22 * e); o.location = P.world(sh + .05 + d[0] * w, float(P.center(sh)) + d[1] * w, max(-.1 + d[2] * w - .10 * e * e, -.5)); o.rotation_euler = sp * e; o.keyframe_insert('location', frame=t * 30); o.keyframe_insert('rotation_euler', frame=t * 30)
    # lights travel with the eye, so every wall keeps its long highlight
    rig = bpy.data.objects.new('rig', None); sc.collection.objects.link(rig)
    LS = [area(sc, (-16, 34, 13), (0, 8, 0), 11, 12000, (1, .55, .26)), area(sc, (15, 16, 15), (0, 5, 0), 5, 6500, (.40, .70, 1), 22), area(sc, (-5, -7, 9), (0, 3, 0), 5, 1100, (1, .85, .7))]
    for l in LS: l.parent = rig
    for l, c0, c1, k in zip(LS, ((1, .55, .26), (.40, .70, 1)), ((1, .34, .30), (.30, .95, .80)), (1.05, 1.7)):          # other side of the skip: other light
        e0 = l.data.energy
        for t, c_, e_ in ((P.HIT + .5, c0, e0), (P.LAND + .1, c1, e0 * k)): l.data.color = c_; l.data.energy = e_; l.data.keyframe_insert('color', frame=t * 30); l.data.keyframe_insert('energy', frame=t * 30)
    lamp = lathe(sc, 'lamp', [(4.2 * math.sin(a), -4.2 * math.cos(a)) for a in np.linspace(0, math.pi, 20)], emit('l', (1, .42, .13, 1), 3.2), 48); lamp.location = (-17, 95, 15); lamp.parent = rig
    cam = camera(sc, 92, 4, 1, 1); nd = needle(sc, .62); setup(sc, cam); ns = 0.
    for f in range(84, 470):
        t = max(f / 30, P.TOUCH + 1e-4); s, x, z, yaw, pitch, roll = P.micro(t); h = math.pi / 2 + s / P.R; E = Matrix.Translation(P.world(s, x, z)); key(cam, E @ look(h, yaw, pitch, roll), f)
        z0 = z - P.ride(t)[1]; air = max(0., min(1., (z0 - .42) / .6)); ts = s + P.LEAD; n = 0 if t < (P.HIT + P.LAND) / 2 else 1; tx = (1 - air) * (n * P.PITCH + float(P.center(ts, n))) + air * (x + .0); tz = (1 - air) * -.84 + air * (z - .86 + .1 * math.sin(t * 5)); key(nd, Matrix.Translation(P.world(ts, tx, tz)) @ Matrix.Rotation(ts / P.R, 4, 'Z') @ Matrix.Rotation(math.radians(air * 6), 4, 'X'), f)
        key(rig, Matrix.Translation(P.world(s, x * .4, 0)) @ Matrix.Rotation(s / P.R, 4, 'Z'), f)
        c = cam.data.dof; c.focus_distance = float(P.keys(t, [(2.9, 2), (3.8, 5), (7.3, 5), (8.0, 1.6), (8.62, 1.2), (9.3, 6), (10.5, 5), (13.7, 5), (14.9, 11)])); c.keyframe_insert('focus_distance', frame=f)
    # aperture radius (scene units) = focal length / (2 fstop); the lens is in mm at scale 1/1000
    cam.data.dof.aperture_fstop = cam.data.lens / 1000 / (2 * .007); return sc
LUMPS = lumps()
run(P, lambda t: 'macro' if t < P.TOUCH - .02 else 'micro', {'macro': build_macro, 'micro': build_micro})
