"""A royalty penny. Three sets: the hopper (0 to 2.85 s), the sorting rail (to 10 s), the heap (to the end)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; import perf as P
R_, T_ = Matrix.Rotation, Matrix.Translation; rad = math.radians
# ---------------------------------------------------------------- materials
def bsdf(m): return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
def noise(m, scale, detail=4, stretch=None):
    N, L = m.node_tree.nodes, m.node_tree.links; c = N.new('ShaderNodeTexCoord'); g = N.new('ShaderNodeMapping'); g.inputs['Scale'].default_value = stretch or (1, 1, 1); t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = detail; L.new(c.outputs['Object'], g.inputs[0]); L.new(g.outputs[0], t.inputs['Vector']); return t.outputs['Fac']
def ramp(m, src, stops):
    N, L = m.node_tree.nodes, m.node_tree.links; r = N.new('ShaderNodeValToRGB'); L.new(src, r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[0].color = stops[0]; e[1].position, e[1].color = stops[-1]
    for p, c in stops[1:-1]: q = e.new(p); q.color = c
    return r.outputs[0]
def mix(m, f, a, b, mode='MIX'):
    N, L = m.node_tree.nodes, m.node_tree.links; x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = mode
    for s, v in ((x.inputs[0], f), (x.inputs[6], a), (x.inputs[7], b)):
        if isinstance(v, (float, int, tuple)): s.default_value = v
        else: L.new(v, s)
    return x.outputs[2]
g1 = lambda v: (v, v, v, 1)
def steel(name, col, rough, fog, stretch=(26, .7, 26), dirt=.5, metal=1., k=.10):
    """Worn metal: long scratches along the travel, blotches in the gloss, grime."""
    m = mat(name, col, rough, metal, fog); L = m.node_tree.links; b = bsdf(m); u = m.node_tree.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value = k; u.inputs['Distance'].default_value = .04; L.new(noise(m, 3, 3, stretch), u.inputs['Height']); L.new(u.outputs[0], b.inputs['Normal'])
    bl = noise(m, .9, 3); L.new(ramp(m, bl, [(.3, g1(rough * .75)), (.7, g1(min(1, rough * 1.55)))]), b.inputs['Roughness']); L.new(mix(m, ramp(m, bl, [(.42, g1(0)), (.72, g1(dirt))]), col, tuple(c * .30 for c in col[:3]) + (1,)), b.inputs['Base Color']); return m
def copper(name, fog, tarnish=.35, green=0., rough=.27):
    """Coin metal: dark in the recesses, bright on the relief, each coin a little different."""
    m = mat(name, (.7, .3, .16, 1), rough, 1., fog); N, L = m.node_tree.nodes, m.node_tree.links; b = bsdf(m); c = N.new('ShaderNodeTexCoord'); x = N.new('ShaderNodeSeparateXYZ'); L.new(c.outputs['Object'], x.inputs[0]); a = N.new('ShaderNodeMath'); a.operation = 'ABSOLUTE'; L.new(x.outputs[2], a.inputs[0]); s = N.new('ShaderNodeMath'); s.operation = 'MULTIPLY'; s.inputs[1].default_value = 10; L.new(a.outputs[0], s.inputs[0])
    col = ramp(m, s.outputs[0], [(.0, (.60, .23, .11, 1)), (.44, (.56, .20, .09, 1)), (.54, (.20, .062, .030, 1)), (.60, (.52, .19, .088, 1)), (.84, (.90, .40, .21, 1))]); nz = noise(m, 2.1, 3)
    oi = N.new('ShaderNodeObjectInfo'); w = N.new('ShaderNodeMath'); w.operation = 'MULTIPLY_ADD'; L.new(oi.outputs['Random'], w.inputs[0]); w.inputs[1].default_value = .30; w.inputs[2].default_value = -.15; ad = N.new('ShaderNodeMath'); L.new(nz, ad.inputs[0]); L.new(w.outputs[0], ad.inputs[1])
    f = ramp(m, ad.outputs[0], [(.36, g1(0)), (.70, g1(min(1, tarnish * 2)))]); col = mix(m, f, col, (.16, .068, .040, 1))
    if green: col = mix(m, ramp(m, noise(m, 3.7, 2), [(.56, g1(0)), (.70, g1(green))]), col, (.07, .20, .165, 1))
    L.new(col, b.inputs['Base Color']); L.new(ramp(m, nz, [(.3, g1(rough * .8)), (.72, g1(rough * 1.9))]), b.inputs['Roughness'])
    u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .13; u.inputs['Distance'].default_value = .02; L.new(noise(m, 9, 3, (1, 7, 1)), u.inputs['Height']); L.new(u.outputs[0], b.inputs['Normal']); return m
# ---------------------------------------------------------------- the coin: beamed notes, a ring of beads, a raised rim
def relief(x, y):
    def ell(cx, cy): c, s = math.cos(.38), math.sin(.38); a, b = (x - cx) * c + (y - cy) * s, -(x - cx) * s + (y - cy) * c; return (np.hypot(a / .185, b / .135) - 1) * .15
    def bar(x0, x1, y0, y1, sk=0.): yy = y - sk * x; return np.maximum(np.abs(x - (x0 + x1) / 2) - (x1 - x0) / 2, np.abs(yy - (y0 + y1) / 2) - (y1 - y0) / 2)
    d = np.minimum.reduce([ell(-.29, -.38), ell(.27, -.27), bar(-.165, -.105, -.36, .42), bar(.395, .455, -.25, .50), bar(-.165, .455, .33, .50, .16)]); r = np.hypot(x, y); a = np.arctan2(y, x); n = 60; q = (a * n / 2 / np.pi) % 1 - .5; bead = np.hypot(q * 2 * np.pi * .80 / n, r - .80)
    st = lambda e0, e1, v: np.clip((v - e0) / (e1 - e0), 0, 1) ** 2 * (3 - 2 * np.clip((v - e0) / (e1 - e0), 0, 1)); h = .054 + .006 * (1 - r * r)
    return np.maximum.reduce([h, .054 + .034 * st(.016, -.020, d), .054 + .022 * st(.026, .004, bead), .054 + .034 * st(.865, .895, r)]) - .022 * st(.965, 1., r)
def coin(name, material, na=192, nr=64):
    a = np.linspace(0, 2 * np.pi, na + 1); r = np.concatenate([np.linspace(.001, .86, nr), np.linspace(.866, .90, 6), np.linspace(.94, 1, 6)]); x, y = r[:, None] * np.cos(a), r[:, None] * np.sin(a); z = relief(x, y); zb = -relief(-x, y); X = np.concatenate([x, x[::-1]]); Y = np.concatenate([y, y[::-1]]); Z = np.concatenate([z, zb[::-1]])
    o = mesh(bpy.context.scene, name, np.stack([X, Y, Z], -1), grid(len(X), na + 1)[:, ::-1], material); o.hide_render = True; return o.data
def put(sc, me, M, scale=1.):
    o = bpy.data.objects.new('c', me); o.matrix_world = M @ Matrix.Scale(scale, 4); sc.collection.objects.link(o); return o
def box(sc, c, size, m, M=Matrix(), bevel=.04, parent=None):
    x, y, z = (np.array(size) / 2); v = [(i * x, j * y, k * z) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]; o = mesh(sc, 'box', v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, False)
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 2
    o.matrix_world = M @ T_(c)
    if parent: o.parent = parent
    return o
FNT = bpy.data.fonts.load(os.path.abspath('assets/NunitoSign.ttf'))
def text(sc, s, size, m, M, parent=None, bold=0.):
    c = bpy.data.curves.new(s, 'FONT'); c.body = s; c.font = FNT; c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.offset = bold * size; c.space_character = 1.04; c.extrude = .02 * size; c.materials.append(m); o = bpy.data.objects.new(s, c); o.matrix_world = M; sc.collection.objects.link(o); o.parent = parent; return o
def sign(sc, words, w, h, size, M, ms, parent=None, gap=1.02):
    """Enamel plate on local XZ, facing -Y: steel back, cream face, ink letters, four screws."""
    st, cream, ink = ms; box(sc, (0, .03, 0), (w + .16, .10, h + .16), st, M, .03, parent); box(sc, (0, -.05, 0), (w, .06, h), cream, M, .025, parent); n = len(words)
    for i, s in enumerate(words): text(sc, s, size, ink, M @ T_((0, -.09, ((n - 1) / 2 - i) * size * gap - .02 * size)) @ R_(math.pi / 2, 4, 'X'), parent)
    for x in (-1, 1):
        for z in (-1, 1): o = lathe(sc, 'screw', [(.03 * h ** .5, -.02), (.05 * h ** .5, .02), (0, .035)], st, 12); o.matrix_world = M @ T_((x * (w / 2 - .09 * h ** .5), -.085, z * (h / 2 - .09 * h ** .5))) @ R_(math.pi / 2, 4, 'X'); o.parent = parent
def light(*a, **k): o = area(*a, **k); o.visible_camera = False; return o
def gentle(sc, me, pairs, grow):                             # our own coin gets a wider, weaker copy of these lights: no hot spot on the near copper
    no, yes = (bpy.data.collections.new(n) for n in ('notours', 'ours'))
    for c, st in ((no, 'EXCLUDE'), (yes, 'INCLUDE')): c.objects.link(me); c.collection_objects[0].light_linking.link_state = st
    out = []
    for l, k in pairs:
        o = bpy.data.objects.new('soft', l.data.copy()); o.data.animation_data_clear(); o.data.size *= grow; o.data.size_y *= grow; o.data.energy *= k; o.location = l.location; o.rotation_euler = l.rotation_euler; o.parent = l.parent; o.visible_camera = False; sc.collection.objects.link(o); l.light_linking.receiver_collection = no; o.light_linking.receiver_collection = yes; out.append(o)
    return out
def bulb(sc, p, r, col, s): o = lathe(sc, 'bulb', [(r * math.sin(a), -r * math.cos(a)) for a in np.linspace(0, math.pi, 12)], emit('bulb', col, s), 20); o.location = p; return o
def eye(C, yaw, pitch, roll, d=P.D, up=P.UP, follow=.6):       # C: frame of our coin without tilt. The eye keeps the coin low in view
    return C @ look(math.pi / 2, yaw * follow, pitch, 0) @ T_((0, up, d)), yaw * (1 - follow)
def tune(sc):                                          # mostly metal and few bounces: cheap frames
    c = sc.cycles; c.max_bounces = 4; c.diffuse_bounces = 1; c.glossy_bounces = 3; c.transmission_bounces = 0; c.adaptive_threshold = .05; c.adaptive_min_samples = 6; c.light_sampling_threshold = .03; c.denoising_prefilter = "FAST"; c.samples = min(SPP, 8); c.use_light_tree = False
    for m in bpy.data.materials:
        if m.name.split('.')[0] in ('bulb', 'g', 'tube', 'cool', 'red'): m.cycles.emission_sampling = 'NONE'
def lens(sc, fov=85): return camera(sc, fov, 4, 1, 1)
def stop_(cam, a=.012): cam.data.dof.aperture_fstop = cam.data.lens / 1000 / (2 * a)
def focus(cam, v, f): cam.data.dof.focus_distance = float(v); cam.data.dof.keyframe_insert('focus_distance', frame=f)
def aim(cam, C, yaw, pitch, roll, f, **k):
    E, rest = eye(C, yaw, pitch, roll, **k); p = E.to_translation(); h = (C.to_quaternion() @ Vector((0, 1, 0))); H = Matrix.Translation(p) @ C.to_3x3().to_4x4() @ look(math.pi / 2, yaw, pitch, roll); key(cam, H, f)
def plates(fog): return steel('signsteel', (.5, .5, .5, 1), .35, fog), steel('cream', (.80, .73, .58, 1), .42, fog, (1, 1, 1), .35, 0., .06), mat('ink', (.012, .012, .014, 1), .5, 0., fog)
# ================================================================ A: the hopper above the slot
OURS = [(P.top(t)[1], P.top(t)[0]) for t in np.arange(0, 2.9, .05)]
def build_top():
    fog = (.012, (.20, .10, .045, 1), .6); sc = bpy.data.scenes.new('top'); world(sc, [(0, (.05, .025, .014, 1)), (.17, (.20, .095, .045, 1)), (.5, (.07, .04, .03, 1)), (1, (.03, .025, .03, 1))], .8)
    st = steel('tray', (.60, .58, .55, 1), .30, fog); dk = steel('panel', (.045, .085, .095, 1), .38, fog, (1, 1, 1), .5, .35, .08); ms = plates(fog); cop = coin('cA', copper('copA', fog)); own = coin('ownA', copper('ownA', fog, .22, 0, .22), 512, 180)
    y = np.linspace(-8, P.SLOT + 14, 160); wd = lambda y: np.interp(y, [-8, 4, 20, 22, 60], [10, 8.4, 3.0, 2.5, 2.5]); X = wd(y)[:, None] * np.linspace(-1, 1, 30)[None]; Z = P.ramp(y)[:, None] + 0 * X; mesh(sc, 'floor', np.stack([X, np.broadcast_to(y[:, None], X.shape), Z], -1), grid(len(y), 30), st)
    for sd in (-1, 1):
        pr = np.array([(0, 0), (.05, .9), (.12, 1.0), (.3, 1.02), (.42, .9), (.45, -.5)]); mesh(sc, 'side', np.stack([sd * (wd(y)[:, None] + pr[None, :, 0]), np.broadcast_to(y[:, None], (len(y), 6)), P.ramp(y)[:, None] + pr[None, :, 1] * (1 + .25 * np.clip((P.SLOT - y) / 20, 0, 1))[:, None]], -1), grid(len(y), 6), st)
    S = P.SLOT; hw, ht = 2.9, 2.0
    for c, s in (((-13 - hw, S, 4), (26, .8, 26)), ((13 + hw, S, 4), (26, .8, 26)), ((0, S, ht + 8), (2 * hw, .8, 16)), ((0, S, -5.1), (2 * hw, .8, 10))): box(sc, c, s, dk, bevel=.02)
    for c, s in (((-hw, S - .5, ht / 2), (.34, .5, ht + .3)), ((hw, S - .5, ht / 2), (.34, .5, ht + .3)), ((0, S - .5, ht + .05), (2 * hw + .34, .5, .34))): box(sc, c, s, st, bevel=.08)
    mesh(sc, 'glow', [(-5, S + 12, -2), (5, S + 12, -2), (5, S + 12, 6), (-5, S + 12, 6)], [(0, 1, 2, 3)], emit('g', (1, .50, .17, 1), 2.6), False)
    sign(sc, ['ROYALTIES'], 11, 2.5, 1.95, T_((0, S - .55, 4.35)), ms); warm = (1, .62, .28, 1)
    for i in range(12):
        for z in (2.72, 5.98): bulb(sc, (-5.9 + i * 11.8 / 11, S - .75, z), .17, warm, 9)
    for z in (3.8, 4.9):
        for x in (-5.9, 5.9): bulb(sc, (x, S - .75, z), .17, warm, 9)
    for i in range(44):
        for z in (7.6, 13.): o = lathe(sc, 'rivet', [(.16, 0), (.12, .08), (0, .12)], st, 10); o.matrix_world = T_((-21 + i, S - .4, z)) @ R_(math.pi / 2, 4, 'X')
    # resting coins at the sides, sliding coins, and the stream that falls
    lie = lambda x, y, z, tilt: T_((x, y, float(P.ramp(y)) + z)) @ R_(math.atan(float(P.ramp(y + .1) - P.ramp(y - .1)) / .2), 4, 'X') @ R_(rng.normal() * tilt, 4, 'Y') @ R_(rng.normal() * tilt, 4, 'X') @ R_(rng.uniform(0, 6.28), 4, 'Z')
    for i in range(210):
        yy = rng.uniform(1, 18.5); w = float(wd(yy)); x = rng.choice([-1, 1]) * w * (1 - .55 * rng.random() ** 1.5 * (1 - yy / 30)) * .93
        if min(math.hypot(x - a, yy - b) for a, b in OURS) < 2.15: continue
        put(sc, cop, lie(x, yy, .1 + .28 * max(0, abs(x) / w - .4) * rng.uniform(.2, 2.6), .13))
    for i in range(62):
        t0 = -1.6 + 4.2 * i / 62; x0 = (-1 if i % 2 else 1) * rng.uniform(2.7, 4.7); y0 = rng.uniform(9.5, 15); tf = .62; ax = Vector(rng.normal(size=3)).normalized(); w = rng.uniform(5, 11); sp = rng.uniform(0, 6.28); o = put(sc, cop, Matrix()); zl = float(P.ramp(y0)); sg = rng.uniform(-1, 1); way = []
        for f in range(-2, 92, 2):
            e = f / 30 - t0
            if e < 0: M = T_((x0, y0 - 3 + 4 * e, zl + 13 - 30 * e)) @ R_(w * (e - tf), 4, ax)
            elif e < tf: M = T_((x0, y0 - 3 * (1 - e / tf), zl + .12 + 13 * (1 - (e / tf) ** 1.6))) @ R_(w * (e - tf) * .9, 4, ax) @ R_(sp, 4, 'Z')
            else:
                q = e - tf; yy = y0 + 2.5 * q + 8.5 * q * q; xx = x0 * min(1, float(wd(yy)) / float(wd(y0)) * .92); M = T_((xx, yy, float(P.ramp(yy)) + .13 + .02 * (i % 5) + .7 * abs(math.sin(q * 11)) * math.exp(-q / .13))) @ R_(math.atan(float(P.ramp(yy + .1) - P.ramp(yy - .1)) / .2) + .35 * math.exp(-q / .2) * math.sin(q * 30), 4, 'X') @ R_(sp + sg * q * 3, 4, 'Z')
            key(o, M, f); p_ = M.to_translation(); a, b = OURS[min(57, max(0, int(f / 1.5)))]; way.append((p_ - Vector((a, b, float(P.ramp(b))))).length)
        if min(way) < 2.1: bpy.data.objects.remove(o)
    light(sc, (-9, 17, 16), (0, 9, 1), 9, 9000, (1, .70, .42)); light(sc, (9, 4, 13), (0, 10, 1), 7, 4200, (1, .84, .66)); light(sc, (0, S - 5, 11), (0, S, 4), 5, 1500, (1, .8, .55)); light(sc, (-4, -6, 9), (0, 4, 3), 5, 1100, (.72, .84, 1))
    cam = lens(sc); me = put(sc, own, Matrix()); setup(sc, cam); tune(sc); stop_(cam, .014)
    for f in range(-1, 90):
        t = max(f / 30, 0); y_, x, yaw, pitch, roll = P.top(t); z = float(P.ramp(y_)); C = T_((x, y_, z + .12)); aim(cam, C, yaw, pitch, roll, f); a = math.atan(float(P.ramp(y_ + .2) - P.ramp(y_ - .2)) / .4); key(me, C @ R_(a, 4, 'X') @ R_(rad(-10 + 9 * t), 4, 'Z'), f); focus(cam, P.keys(t, [(0, 9), (.6, 13), (2.2, 8), (2.8, 4)]), f)
    return sc
# ================================================================ B: the sorting rail
FM = lambda s: (lambda p, r, f, u: Matrix(((r[0], f[0], u[0], p[0]), (r[1], f[1], u[1], p[1]), (r[2], f[2], u[2], p[2]), (0, 0, 0, 1))))(*P.frame(float(s)))
def sweep(sc, name, prof, s0, s1, m, ds=.25):
    s = np.linspace(s0, s1, max(2, int((s1 - s0) / ds))); p, r, f, u = P.frame(s); q = np.array(prof, float); return mesh(sc, name, p[:, None] + r[:, None] * q[None, :, 0, None] + u[:, None] * q[None, :, 1, None], grid(len(s), len(q)), m)
def gear(sc, R, n, th, m):
    a = np.linspace(0, 2 * np.pi, n * 8 + 1); r = R * (1 + .10 * np.tanh(5 * np.sin(a * n))); V = []
    for rr, z in ((r * 0 + R * .22, th), (r * 0 + R * .30, th), (r * 0 + R * .32, th * .55), (r * 0 + R * .74, th * .55), (r * 0 + R * .78, th), (r * .985, th), (r, th * .85), (r, -th)): V.append(np.stack([rr * np.cos(a), rr * np.sin(a), 0 * a + z], -1))
    return mesh(sc, 'gear', np.stack(V, 1), grid(len(a), 8), m)
def build_rail():
    fog = (.026, (.105, .060, .034, 1), .55); sc = bpy.data.scenes.new('rail'); world(sc, [(0, (.030, .020, .016, 1)), (.17, (.12, .060, .030, 1)), (.34, (.075, .045, .030, 1)), (.6, (.03, .03, .036, 1)), (1, (.02, .02, .028, 1))], .8)
    st = steel('rail', (.58, .56, .53, 1), .28, fog); dk = steel('dark', (.16, .16, .165, 1), .40, fog, (1, 1, 1)); wall = steel('wall', (.050, .080, .088, 1), .45, fog, (1, 1, 1), .5, .3); ms = plates(fog); cop = coin('cB', copper('copB', fog)); own = coin('ownB', copper('ownB', fog, .22, 0, .22), 512, 180); G = P.GATE; W = 1.32
    # rail: floor with two guide ridges, side walls that stop at each opening
    fl = [(-W, -.14), (-W, 0), (-.60, 0), (-.55, .035), (-.50, 0), (.50, 0), (.55, .035), (.60, 0), (W, 0), (W, -.14), (-W, -.14)]; sweep(sc, 'floor', fl, -8, G - 4.6, st)
    side = lambda k: [(k * W, -.14), (k * W, .40), (k * (W + .03), .46), (k * (W + .10), .46), (k * (W + .13), .40), (k * (W + .13), -.14)]
    for k in (-1, 1):
        a = -8
        for s, sd, n in P.OPEN:
            if sd == k: sweep(sc, 'side', side(k), a, s - 1.5, st); a = s + 1.5
        sweep(sc, 'side', side(k), a, G - 4.6, st)
    # named trays: a coin leaves the rail for each of them
    warm = (1, .66, .34, 1); lamps = []
    for i, (s, sd, n) in enumerate(P.OPEN):
        M = FM(s); cx = sd * 3.72; tr = steel('tray' + n, (.42, .41, .39, 1), .35, fog, (1, 1, 1))
        for c, q in (((cx, .3, -2.3), (4.3, 5.2, .1)), ((cx, 2.9, -1.1), (4.3, .12, 2.5)), ((cx, -2.3, -1.3), (4.3, .12, 2.0)), ((sd * 5.85, .3, -1.1), (.12, 5.2, 2.5)), ((sd * 1.62, .3, -1.4), (.12, 5.2, 1.9))): box(sc, c, q, tr, M, .03)
        lip = [(0, 0), (1.0, -.16), (1.35, -.5)]; mesh(sc, 'lip', [(sd * (W + a), y, z) for a, z in lip for y in (-1.5, 1.5)], [(0, 1, 3, 2), (2, 3, 5, 4)], st, True).matrix_world = M
        for j in range(74): put(sc, cop, M @ T_((sd * rng.uniform(2.2, 5.3), rng.uniform(-1.7, 2.3), -1.55 + .95 * j / 74 + rng.uniform(-.08, .08))) @ R_(rng.normal() * .22, 4, 'X') @ R_(rng.normal() * .22, 4, 'Y') @ R_(rng.uniform(0, 6.28), 4, 'Z'))
        sign(sc, [n], 4.3, 1.35, .98 if len(n) < 8 else .76, M @ T_((cx, 2.95, 1.05)), ms); box(sc, (cx, 2.75, 2.35), (3.6, .5, .16), dk, M); box(sc, (cx, 2.7, 2.25), (3.2, .22, .08), emit('tube', warm, 7), M, 0)
        for x in (-1.9, 1.9): box(sc, (cx + x, 3.05, 0), (.14, .14, 4.8), dk, M)
        l = light(sc, (cx, 1.0, 3.3), (cx, .5, 0), 3, 420, (1, .72, .42)); l.matrix_world = M @ T_((cx, .6, 3.4)); l2 = light(sc, (0, 0, 0), (0, 1, 0), 1.6, 130, (1, .85, .66)); l2.matrix_world = M @ T_((cx, -1.2, 2.6)) @ look(math.pi / 2, 0, -28, 0); lamps += [l, l2]
        # the coin that has an owner
        o = put(sc, cop, Matrix()); te = float(np.interp(s - .3 - (11.0 + .3 * i), P._S, P._T)); g0 = 11.0 + .3 * i
        for f in range(84, 256, 2):
            t = f / 30; e = t - te; gap = g0 + 2.3 * max(0., -e) ** .8 * (1 + .15 * i); sc_ = float(P.dist(t)) + gap; roll = -sc_ * 1.0
            if e < 0:
                wob = .55 * math.sin(t * 4.3 + i * 2) ; lean = .30 * math.sin(t * 5.1 + i); M2 = FM(sc_) @ T_((.35 * math.sin(t * 3 + i * 1.7), 0, 1.0 * math.cos(lean))) @ R_(wob, 4, 'Z') @ R_(lean, 4, 'Y') @ R_(math.pi / 2, 4, 'Y') @ R_(roll, 4, 'Z')
            else:
                s2 = s - .3 + 1.5 * (1 - math.exp(-e / .25)); x = sd * (3.7 * (1 - math.exp(-e / .30))); z = max(-.45, 1.0 + 1.2 * e - 9 * e * e); k = float(P.ss(0, .5, e)); M2 = M @ T_((x, s2 - s, z)) @ R_(-sd * 1.0 * k + .55 * math.sin(te * 4.3 + i * 2) * (1 - k), 4, 'Z') @ R_(math.pi / 2 - (math.pi / 2 - .3) * float(P.ss(.25, .62, e)), 4, 'Y') @ R_(roll, 4, 'Z')
            key(o, M2, f)
    clear = lambda s: all(not (o - 3.2 < s < o + 3.9) for o, _, _ in P.OPEN) and s < G - 6
    # frames overhead with a lamp: they sweep past and show the speed
    for s in np.arange(4.5, G - 5, 1.0):
        if clear(s) and int(s) % 3 == 0:
            M = FM(s)
            for x in (-2.0, 2.0): box(sc, (x, 0, .6), (.22, .22, 7.2), dk, M)
            box(sc, (0, 0, 4.1), (4.3, .26, .30), dk, M); o = bulb(sc, (0, 0, 0), .20, (1, .62, .28, 1), 14); o.matrix_world = M @ T_((0, 0, 3.72))
    # legs under the rail, second rails with rolling coins, gears, outer walls
    for k in (-1, 1):
        for s0, s1, x, z in ((2, G - 6, 8.6, 2.2),):
            sweep(sc, 'r2', [(k * (x - .22), z - .12), (k * (x - .22), z + .2), (k * (x - .16), z + .2), (k * (x - .16), z), (k * (x + .16), z), (k * (x + .16), z + .2), (k * (x + .22), z + .2), (k * (x + .22), z - .12)], s0, s1 + 20, st, .6)
            for j in range(15):
                o = put(sc, cop, Matrix()); b0 = 4 + j * 4.1 + rng.uniform(-.8, .8)
                for f in range(84, 300, 4): sv = b0 + (f / 30 - 3) * 3.2; key(o, FM(sv) @ T_((k * x, 0, z + 1.0)) @ R_(math.pi / 2, 4, 'Y') @ R_(-sv, 4, 'Z'), f)
        sweep(sc, 'wall', [(k * 11, -16), (k * 11, -3), (k * 10.7, -2.8), (k * 10.7, -2.4), (k * 11, -2.2), (k * 11, 6), (k * 10.6, 6.2), (k * 10.6, 7), (k * 11, 7.2), (k * 11, 16)], -8, G + 50, wall, 1.)
        for j, s in enumerate(np.arange(6, G + 30, 9.5)):
            g_ = gear(sc, 3.2 + .7 * (j % 2), 18 + 4 * (j % 2), .35, dk); M = FM(s + 2 * k) @ T_((k * 10.1, 0, -2.2 + 2.2 * (j % 3))) @ R_(k * math.pi / 2, 4, 'Y')
            for f in (80, 310): key(g_, M @ R_((f / 30) * (1.1 if j % 2 else -1.1) * .5, 4, 'Z'), f)
            for fc_ in (0,): g_.rotation_mode = 'QUATERNION'
    # the gate, the section of rail that tips, the hatch beside it
    Mg = FM(P.STOP); y0 = G - P.STOP; gt = bpy.data.objects.new('gate', None); sc.collection.objects.link(gt); gs = steel('gatesteel', (.30, .30, .31, 1), .36, fog, (1, 14, 1), .6)
    I = Matrix(); box(sc, (0, .16, 2.6), (3.9, .26, 5.2), gs, I, .05, gt)
    for z in (.10, 3.45, 4.7): box(sc, (0, -.03, z), (3.9, .20, .22), gs, I, .04, gt)
    sign(sc, ['NO', 'OWNER', 'FOUND'], 2.24, 1.98, .64, T_((0, -.06, 1.50)), ms, gt, .92)
    red = bpy.data.materials.new('red'); red.use_nodes = True; rb = bsdf(red); rb.inputs['Base Color'].default_value = (.5, .01, .006, 1); rb.inputs['Roughness'].default_value = .2; rb.inputs['Emission Color'].default_value = (1, .03, .012, 1)
    for t, v in ((7.9, .15), (7.95, 7), (8.9, 7), (9.6, 7)): rb.inputs['Emission Strength'].default_value = v; rb.inputs['Emission Strength'].keyframe_insert('default_value', frame=t * 30)
    lathe(sc, 'lampbase', [(.30, 0), (.30, .10), (.24, .13), (0, .13)], gs, 32).matrix_world = I; lb = sc.collection.objects[-1]; lb.matrix_world = T_((0, -.10, 2.84)) @ R_(math.pi / 2, 4, 'X'); lb.parent = gt
    lp = lathe(sc, 'lamp', [(.215 * math.cos(a), .10 + .22 * math.sin(a)) for a in np.linspace(0, math.pi / 2, 14)], red, 32); lp.matrix_world = T_((0, -.10, 2.84)) @ R_(math.pi / 2, 4, 'X'); lp.parent = gt
    for f in range(200, 312):
        t = f / 30; u = float(np.clip((t - 7.93) / (P.HIT - 7.93), 0, 1)); b = .10 * abs(math.sin((t - P.HIT) * 26)) * math.exp(-(t - P.HIT) / .06) if t > P.HIT else 0; key(gt, Mg @ T_((0, y0, 10.0 * (1 - u * u) + b)), f)
    for x in (-2.12, 2.12): box(sc, (x, y0 + .16, 3.0), (.42, .7, 24), dk, Mg, .05)
    box(sc, (0, y0 + .16, 14.8), (5.0, .8, .7), dk, Mg, .06)
    for x in (-1.72, 1.72): o = lathe(sc, 'lamp2', [(.13 * math.sin(a), -.13 * math.cos(a)) for a in np.linspace(0, math.pi, 12)], red, 20); o.matrix_world = Mg @ T_((x * 1.235, y0 - .28, 1.9))
    rl = light(sc, (0, 0, 0), (0, 0, -1), .8, 0, (1, .035, .015)); rl.matrix_world = Mg @ T_((0, y0 - .75, 3.3)) @ R_(rad(-18), 4, 'X'); kl = light(sc, (0, 0, 0), (0, 1, 0), 1.6, 0, (1, .90, .78)); kl.matrix_world = Mg @ T_((-1.5, y0 - 3.6, 3.2)) @ look(math.pi / 2, -20, -24, 0)
    for l, v in ((rl, 130), (kl, 95)):
        for t, q in ((7.9, 0), (7.95, v * .5), (8.1, v * .6), (8.2, v), (9.3, v), (9.7, v * .5)): l.data.energy = q; l.data.keyframe_insert('energy', frame=t * 30)
    fp = bpy.data.objects.new('flap', None); sc.collection.objects.link(fp); q = np.array(fl); ys = np.array([y0 - 4.55, y0 - .06])
    for prof in (fl, side(-1)): q = np.array(prof, float); o = mesh(sc, 'flap', [(x - W, y, z) for y in ys for x, z in q], grid(2, len(q)), st); o.parent = fp
    for f in range(240, 312): key(fp, Mg @ T_((W, 0, 0)) @ R_(rad(float(P.tip(f / 30))), 4, 'Y'), f)
    ho = steel('shaft', (.10, .10, .105, 1), .5, None, (1, 1, 1)); ya, yb = y0 - 4.7, y0 + .3; ym = (ya + yb) / 2; x0, x1 = 1.55, 5.4; bl = mat('black', (.004, .004, .005, 1), 1.)
    for z, h, m in ((-1.6, 2.2, ho), (-4.4, 3.2, ho), (-8.6, 5., ho), (-15, 7.6, ho)):
        for c, q in ((((x0 + x1) / 2, ya, z), (x1 - x0, .2, h)), (((x0 + x1) / 2, yb, z), (x1 - x0, .2, h)), ((x0, ym, z), (.2, yb - ya, h)), ((x1, ym, z), (.2, yb - ya, h))): box(sc, c, q, m, Mg, .03)
    co = light(sc, (0, 0, 0), (0, 0, 1), 3, 900, (.45, .70, 1)); co.matrix_world = Mg @ T_(((x0 + x1) / 2, ym, -19)) @ R_(math.pi, 4, 'X')
    for t, v in ((9.2, 0), (9.6, 900), (10., 2600)): co.data.energy = v * 2.2; co.data.keyframe_insert('energy', frame=t * 30)
    box(sc, ((x0 + x1) / 2, ym, -20), (6, 7, .1), emit('deep', (.06, .11, .19, 1), .8), Mg, 0)
    for c, q in ((((x0 + x1) / 2, ya, -.42), (x1 - x0 + .5, .5, .2)), (((x0 + x1) / 2, yb, -.42), (x1 - x0 + .5, .5, .2)), ((x1, ym, -.42), (.5, yb - ya + .5, .2))): box(sc, c, q, st, Mg, .06)
    # light that travels with us
    rig = bpy.data.objects.new('rig', None); sc.collection.objects.link(rig)
    ride = [light(sc, (-4.5, 15, 10.5), (0, 5, 0), 5, 1050, (1, .60, .30)), light(sc, (6, 3, 8), (0, 4, 0), 3, 420, (.62, .78, 1)), light(sc, (-3, -5, 7), (0, 3, 0), 3, 260, (1, .86, .72))]
    for l in ride: l.parent = rig
    cam = lens(sc); me = put(sc, own, Matrix()); gentle(sc, me, [(l, .55) for l in ride], 2.2); gentle(sc, me, [(l, .30) for l in lamps], 1.6); setup(sc, cam); tune(sc); stop_(cam, .012)
    for f in range(83, 312):
        t = f / 30; s, x, yaw, pitch, roll = P.rail(max(t, P.TOUCH)); key(rig, FM(min(s, P.STOP - 1)), f); hum = .012 * math.sin(t * 61) * (t < P.HIT)
        if t < P.TIP: C = FM(s + P.D * .93) @ T_((x, 0, .10 + hum)); tilt = Matrix()
        else: xd, zd, a, yaw, pitch, roll = P.drop(t); C = FM(P.STOP + P.D * .93) @ T_((xd, 0, zd)); tilt = R_(rad(a), 4, 'Y')
        aim(cam, C, yaw, pitch, roll, f); sp = P.keys(t, [(2.85, 14), (4.0, -30), (5.2, 40), (6.4, -34), (7.6, 24), (8.2, 6), (9.0, 6), (10., -80)]); key(me, C @ tilt @ R_(rad(sp), 4, 'Z'), f); focus(cam, P.keys(t, [(2.9, 5), (3.6, 8), (7.5, 8), (8.15, 2.3), (9.1, 2.3), (9.5, 5)]), f)
    return sc
# ================================================================ C: the heap of pennies nobody claimed
def build_heap():
    fog = (.030, (.020, .036, .058, 1), .55); sc = bpy.data.scenes.new('heap'); world(sc, [(0, (.006, .010, .016, 1)), (.17, (.020, .036, .058, 1)), (.4, (.012, .020, .034, 1)), (1, (.004, .007, .014, 1))], .9)
    cs = [coin(f'cC{i}', copper(f'copC{i}', fog, a, g_, .36)) for i, (a, g_) in enumerate(((.42, 0.), (.50, .35), (.48, .75)))]; own = coin('ownC', copper('ownC', fog, .16, 0, .20), 512, 180); st = steel('bin', (.20, .22, .24, 1), .45, fog, (1, 1, 1)); ms = plates(fog)
    X, Y = np.meshgrid(np.linspace(-46, 46, 110), np.linspace(-84, 84, 200)); mesh(sc, 'under', np.stack([X, Y, P.heap(X, Y) - .42], -1), grid(200, 110), copper('underC', fog, .5))
    px = np.interp
    ty = np.array([(P.slide(t)[1], P.slide(t)[0]) for t in np.arange(P.LAND, 13.9, .05)])
    def lay(x, y, dz, tilt, scale=1.):
        dx, dy = float(P.heap(x + .4, y) - P.heap(x - .4, y)) / .8, float(P.heap(x, y + .4) - P.heap(x, y - .4)) / .8; put(sc, cs[int(rng.choice(3, p=[.6, .28, .12]))], T_((x, y, float(P.heap(x, y)) + dz)) @ R_(-math.atan(dx) + rng.normal() * tilt, 4, 'Y') @ R_(math.atan(dy) + rng.normal() * tilt, 4, 'X') @ R_(rng.uniform(0, 6.28), 4, 'Z'), scale)
    for y in np.arange(-9, 38, 1.22):
        for x in np.arange(-13, 13.1, 1.22):
            for l in (0, 1):
                a, b = x + rng.uniform(-.55, .55) + .6 * l, y + rng.uniform(-.55, .55) + .6 * l; on = abs(a - float(np.interp(b, ty[:, 0], ty[:, 1]))) < 2.1
                lay(a, b, -.20 + (.0 if on else .20) * l + rng.uniform(-.06, .06), .06 if on else .21)
    for y in np.arange(-82, 82, 1.75):
        for x in np.arange(-44, 44, 1.75):
            if abs(x) < 13 and -9 < y < 38: continue
            if abs(x) > 14 + .62 * max(abs(y - 14), 0): continue
            lay(x + rng.uniform(-.8, .8), y + rng.uniform(-.8, .8), -.05 + rng.uniform(-.15, .2), .24, 1.4)
    EYE = []
    for t in np.arange(P.LAND - .2, 13.9, 1 / 30): x_, y_, u_ = P.slide(t)[:3]; EYE.append((t, Vector((x_, y_ - P.D, float(P.heap(x_, y_)) + .14 + u_ + P.UP))))
    # some stand on edge like headstones, notes toward us
    for y, x, yaw, sink, sz in ((9.5, 3.7, .35, .35, 1), (11.5, -4.4, -.4, .3, 1), (14.5, -3.4, -.3, .45, 1), (17.5, 4.4, .5, .3, 1), (19.5, -3.4, -.25, .3, 1), (22.5, 3.6, .3, .4, 1), (25, -5, -.5, .3, 1), (27.5, -3.6, -.2, .3, 1), (32, 3.5, .2, .3, 1.), (36, -3, -.1, .3, 1.2), (3, -3.5, 2.8, .3, 1), (6, 4.6, 3.4, .3, 1), (1, 4.0, 3.0, .3, 1), (15, 7, .4, .3, 1.), (21, -7.5, -.5, .3, 1.)):
        x += float(np.interp(y, ty[:, 0], ty[:, 1])) if 5 < y < 30 else 0; c_ = Vector((x, y, float(P.heap(x, y)) + 1 - sink))
        if min((c_ - e).length for _, e in EYE) < 1.9: continue
        put(sc, cs[int(rng.integers(3))], T_((x, y, float(P.heap(x, y)) + 1 - sink)) @ R_(yaw, 4, 'Z') @ R_(rad(72 + rng.normal() * 7), 4, 'X') @ R_(rng.normal() * .5, 4, 'Z'), sz)
    # we land: a few jump
    xl, yl = P.slide(P.LAND)[:2]
    for i in range(26):
        an = rng.uniform(0, 6.28); r = rng.uniform(1.2, 2.6); vx, vy, vz = math.cos(an) * rng.uniform(1, 3.4), math.sin(an) * rng.uniform(1, 3.4) + 3, rng.uniform(3.5, 8.5); o = put(sc, cs[i % 3], Matrix()); ax = Vector(rng.normal(size=3)).normalized(); w = rng.uniform(3, 10); bx, by = xl + math.cos(an) * r, yl + math.sin(an) * r + 1; tl = 2 * vz / 17; near = 9.
        for f in range(318, 366, 2):
            e = min(max(0., f / 30 - P.LAND), tl); a, b = bx + vx * e, by + vy * e; c_ = Vector((a, b, float(P.heap(a, b)) + .05 + vz * e - 8.5 * e * e)); near = min([near] + [(c_ - q).length for t_, q in EYE if abs(t_ - f / 30) < .05]); key(o, T_(c_) @ R_(w * (e - tl), 4, ax) @ R_(i, 4, 'Z'), f)
        if near < 2.2: bpy.data.objects.remove(o)
    # the bin label, behind us until we turn; bin posts that vanish into the dark
    zs = 11.2; ys = -5.5; F = T_((0, ys, zs)) @ R_(math.pi, 4, 'Z'); sign(sc, ['UNCLAIMED'], 18.5, 4.1, 3.15, F, ms)
    for x in (-10.2, 10.2): box(sc, (x, ys - .2, 5), (.8, .8, 19), st)
    box(sc, (0, ys - .3, 14.4), (21.4, .7, .8), st); box(sc, (0, ys - .3, 8.2), (21.4, .5, .5), st)
    for x in (-10.2, 10.2):
        for y in (-34, -62, 22, 50): box(sc, (x * 1.55, y, 8), (.9, .9, 34), st)
    for x in (-5.5, 0, 5.5): box(sc, (x, ys + 1.9, 15.4), (2.6, .5, .3), st); box(sc, (x, ys + 1.9, 15.2), (2.3, .3, .12), emit('cool', (.75, .88, 1, 1), 7), bevel=0); box(sc, (x, ys + .8, 15.3), (.12, 2.2, .12), st, bevel=0)
    sl = light(sc, (0, ys + 5, 16.5), (0, ys, 11), 14, 1500, (.80, .90, 1), 2)
    rig = bpy.data.objects.new('rig', None); sc.collection.objects.link(rig); co = (.44, .69, 1.); L1 = light(sc, (-9, 24, 15), (0, 7, 0), 8, 9000, co); L2 = light(sc, (8, 3, 11), (0, 5, 0), 4, 700, (.85, .92, 1)); L3 = light(sc, (-2, -5, 9), (0, 3, 0), 4, 300, (1, .9, .8)); B1 = light(sc, (9, -22, 17), (0, -5, 0), 9, 0, co); B2 = light(sc, (-5, 9, 11), (0, -3, 0), 4, 0, (.9, .94, 1))
    for l in (L1, L2, L3, B1, B2): l.parent = rig
    for l, a, b in ((L1, 9000, 500), (L2, 700, 250), (L3, 300, 100), (B1, 0, 9000), (B2, 0, 420)):
        for t, v in ((13.4, a), (14.3, b)): l.data.energy = v; l.data.keyframe_insert('energy', frame=t * 30)
    cam = lens(sc); me = put(sc, own, Matrix()); setup(sc, cam); tune(sc); stop_(cam, .012)
    for l, a, b, k in zip(gentle(sc, me, [(L1, 1), (L2, 1), (L3, 1)], 1.6), (9000, 700, 300), (500, 250, 100), (.70, 1.2, 1.2)):
        for t, v in ((13.4, a), (14.3, b)): l.data.energy = v * k; l.data.keyframe_insert('energy', frame=t * 30)
    for f in range(298, 468):
        t = max(f / 30, P.SWAP); x, y, up, turn, pitch, roll, d, eu = P.slide(t); z = float(P.heap(x, y)); a = min(1., up / 3); C = T_((x, y, z + .14 + up)); dy = float(P.heap(x, y + .8) - P.heap(x, y - .8)) / 1.6; dx = float(P.heap(x + .8, y) - P.heap(x - .8, y)) / 1.6
        H = C @ R_(rad(turn), 4, 'Z'); aim(cam, H, 0, pitch, roll, f, d=d, up=eu); key(me, C @ R_((1 - a) * -math.atan(dx) + a * .5, 4, 'Y') @ R_((1 - a) * math.atan(dy) - a * .8, 4, 'X') @ R_(rad(P.keys(t, [(10, 200), (10.7, 20), (11.5, -40), (12.5, 35), (13.6, 178)])), 4, 'Z'), f); key(rig, T_((x * .5, y, float(P.heap(0, y)) * .5)), f); focus(cam, P.keys(t, [(10, 16), (10.7, 6), (13.6, 7), (14.4, 18)]), f)
    return sc
run(P, lambda t: 'top' if t < P.TOUCH - .02 else 'rail' if t < P.SWAP - .001 else 'heap', {'top': build_top, 'rail': build_rail, 'heap': build_heap})
