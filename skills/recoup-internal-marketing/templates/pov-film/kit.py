"""Blender helpers shared by every POV film: meshes, materials with haze, lights, camera, keyframes, the frame loop.
Runs inside Blender only: blender -b --python scene.py -- OUT RES SAMPLES f0 f1 ... (frames or a-b ranges)"""
import sys, os, math, time
try: import bpy, numpy as np; from mathutils import Matrix, Vector
except ImportError: sys.exit('kit.py runs inside Blender: blender -b --python scene.py -- OUT RES SAMPLES FRAMES')
A = sys.argv[sys.argv.index('--') + 1:]; OUT, RES, SPP = A[0], int(A[1]), int(A[2])
FR = [f for a in A[3:] for f in (range(int(a.split('-')[0]), int(a.split('-')[1]) + 1) if '-' in a else [int(a)])]
rng = np.random.default_rng(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
def lin(h): return tuple((((int(h[i:i + 2], 16) / 255) + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (1, 3, 5)) + (1,)
# ---------------------------------------------------------------- helpers
def mesh(sc, name, v, f, mat, smooth=True):
    v = np.asarray(v, np.float32).reshape(-1, 3); f = np.asarray(f, np.int32); k = f.shape[1]; m = bpy.data.meshes.new(name); m.vertices.add(len(v)); m.vertices.foreach_set('co', v.ravel()); m.loops.add(f.size); m.loops.foreach_set('vertex_index', f.ravel()); m.polygons.add(len(f)); m.polygons.foreach_set('loop_start', np.arange(0, f.size, k, dtype=np.int32)); m.update(calc_edges=True); m.validate()
    if smooth: m.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
    m.materials.append(mat); o = bpy.data.objects.new(name, m); sc.collection.objects.link(o); return o
def grid(ns, nu): i = np.arange(ns - 1)[:, None] * nu + np.arange(nu - 1)[None]; i = i.ravel(); return np.stack([i, i + 1, i + nu + 1, i + nu], 1)
def lathe(sc, name, prof, mat, n=96, axis=None):
    p = np.array(prof, float); a = np.linspace(0, 2 * np.pi, n + 1); v = np.stack([p[None, :, 0] * np.cos(a)[:, None], p[None, :, 0] * np.sin(a)[:, None], np.broadcast_to(p[None, :, 1], (n + 1, len(p)))], -1); return mesh(sc, name, v, grid(n + 1, len(p)), mat)
def tube(sc, name, pts, r, mat, n=8):
    p = np.array(pts, float); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; u = np.cross(t, [.13, .21, .97]); u /= np.linalg.norm(u, axis=1)[:, None]; w = np.cross(t, u); a = np.linspace(0, 2 * np.pi, n + 1); r = np.broadcast_to(r, len(p))[:, None, None]
    return mesh(sc, name, p[:, None] + r * (u[:, None] * np.cos(a)[None, :, None] + w[:, None] * np.sin(a)[None, :, None]), grid(len(p), n + 1), mat)
def mat(name, col, rough=.4, metal=0., fog=None, bump=None, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); out = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
    b.inputs['Base Color'].default_value = col; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    for k, v in kw.items(): b.inputs[k.replace('_', ' ')].default_value = v
    if bump:
        prev = None
        for sc_, st, dist in bump:
            c = N.new('ShaderNodeTexCoord'); t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = sc_; t.inputs['Detail'].default_value = 5; u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = st; u.inputs['Distance'].default_value = dist; L.new(c.outputs['Object'], t.inputs['Vector']); L.new(t.outputs['Fac'], u.inputs['Height'])
            if prev: L.new(prev.outputs[0], u.inputs['Normal'])
            prev = u
        L.new(prev.outputs[0], b.inputs['Normal'])
    if fog:                                             # haze: distance from the camera fades to the colour of the air
        c = N.new('ShaderNodeCameraData'); e = N.new('ShaderNodeMath'); e.operation = 'MULTIPLY'; e.inputs[1].default_value = -fog[0]; x = N.new('ShaderNodeMath'); x.operation = 'EXPONENT'; y = N.new('ShaderNodeMath'); y.operation = 'SUBTRACT'; y.inputs[0].default_value = 1.; g = N.new('ShaderNodeEmission'); g.inputs[0].default_value = fog[1]; g.inputs[1].default_value = fog[2]; lp = N.new('ShaderNodeLightPath'); q = N.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; mx = N.new('ShaderNodeMixShader')
        L.new(c.outputs['View Distance'], e.inputs[0]); L.new(e.outputs[0], x.inputs[0]); L.new(x.outputs[0], y.inputs[1]); L.new(y.outputs[0], q.inputs[0]); L.new(lp.outputs['Is Camera Ray'], q.inputs[1]); L.new(q.outputs[0], mx.inputs[0]); L.new(b.outputs[0], mx.inputs[1]); L.new(g.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m
def emit(name, col, s):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; N.clear(); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = col; e.inputs[1].default_value = s; o = N.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(e.outputs[0], o.inputs[0]); return m
def world(sc, stops, strength):
    w = bpy.data.worlds.new(sc.name); sc.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; bg = next(n for n in N if n.type == 'BACKGROUND'); c = N.new('ShaderNodeTexCoord'); s = N.new('ShaderNodeSeparateXYZ'); r = N.new('ShaderNodeValToRGB'); L.new(c.outputs['Generated'], s.inputs[0]); mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -.2; mr.inputs[2].default_value = 1; L.new(s.outputs[2], mr.inputs[0]); L.new(mr.outputs[0], r.inputs[0]); L.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = strength
    e = r.color_ramp.elements; e[0].position, e[0].color = stops[0]; e[1].position, e[1].color = stops[-1]
    for p, col in stops[1:-1]: q = e.new(p); q.color = col
def area(sc, loc, look, size, power, col, sy=None):
    l = bpy.data.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.size = size; l.size_y = sy or size; l.energy = power; l.color = col[:3]; o = bpy.data.objects.new('a', l); o.location = loc; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o); return o
def setup(sc, cam):
    sc.camera = cam; r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, RES; r.fps = 30; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.compression = 20; r.use_motion_blur = True; r.motion_blur_shutter = .36; r.use_persistent_data = True
    c = sc.cycles; c.device = 'CPU'; c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 7; c.diffuse_bounces = 2; c.glossy_bounces = 4; c.transmission_bounces = 6; c.sample_clamp_indirect = 4; c.caustics_reflective = False; c.caustics_refractive = False
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
def camera(sc, fov, focus, fstop, unit):
    c = bpy.data.cameras.new('cam'); c.sensor_fit = 'VERTICAL'; c.sensor_height = 24; c.lens = 12 / math.tan(math.radians(fov / 2)); c.clip_start = .01; c.clip_end = 5000; c.dof.use_dof = True; c.dof.focus_distance = focus; c.dof.aperture_fstop = fstop; o = bpy.data.objects.new('cam', c); sc.collection.objects.link(o); return o
def look(f, yaw, pitch, roll):                          # f heading angle in the plane; camera looks down -Z, up +Y
    return Matrix.Rotation(f + math.radians(yaw) - math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2 + math.radians(pitch), 4, 'X') @ Matrix.Rotation(math.radians(roll), 4, 'Z')
def key(o, M, f):
    o.rotation_mode = 'QUATERNION'; q = M.to_quaternion(); q0 = o.get('_q')
    if q0 and Vector(q0).dot(Vector(q)) < 0: q.negate()
    o['_q'] = list(q); o.location = M.to_translation(); o.rotation_quaternion = q; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
def lumps():
    o = []
    for k in range(3):
        n = 40; a = np.linspace(0, np.pi, n); b = np.linspace(0, 2 * np.pi, 2 * n + 1); d = np.stack([np.sin(a)[:, None] * np.cos(b), np.sin(a)[:, None] * np.sin(b), np.broadcast_to(np.cos(a)[:, None], (n, 2 * n + 1))], -1); r = np.ones(d.shape[:2])
        for i in range(26): w = rng.normal(size=3); f = rng.uniform(1.5, 9); w *= f / np.linalg.norm(w); r += .55 / f ** .9 * np.sin(d @ w + rng.uniform(0, 6)) * .5
        sc = bpy.context.scene; ob = mesh(sc, f'lump{k}', d * r[..., None] * [1, .85, .8], grid(n, 2 * n + 1), bpy.data.materials.new('x')); o.append(ob.data); ob.hide_render = True
    return o
def run(P, which, build):
    """Render the frames asked for. which(t) names the set a frame belongs to, build[name]() makes it once."""
    SC = {}; T0 = time.time(); os.makedirs(OUT, exist_ok=True)
    for f in FR:
        k = which(f / P.FPS); t1 = time.time()
        if k not in SC: SC[k] = build[k](); print('[built]', k, round(time.time() - T0, 1), flush=True)
        sc = SC[k]; bpy.context.window.scene = sc if bpy.context.window else sc; sc.frame_set(f); sc.render.filepath = os.path.abspath(f'{OUT}/f_{f:04d}.png')
        if P.lids(f / P.FPS) <= .004:                      # shut eyes need no render
            im = bpy.data.images.new('k', 1080 * RES // 100, 1920 * RES // 100); im.filepath_raw = sc.render.filepath; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)
        else: bpy.ops.render.render(write_still=True, scene=sc.name)
        print(f'[frame] {f} {time.time() - t1:.1f}s', flush=True)
    print(f'[done] total {time.time() - T0:.1f}s', flush=True)
