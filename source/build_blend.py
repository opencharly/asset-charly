#!/usr/bin/env python3
"""Makes charly-meadow.blend, or with 'rooms' charly-rooms.blend: the set, Charly's rig, one camera per shot, cut together
on the timeline.   pip install bpy ; python3 build_blend.py charly.blend [rooms]
(meadow.glb and shots.json, or charly-rooms.glb and rooms.json, beside it)"""
import bpy, json, math, sys
from mathutils import Vector
from pathlib import Path
here = Path(__file__).resolve().parent; ROOMS = 'rooms' in sys.argv[2:]; out = here/('charly-rooms.blend' if ROOMS else 'charly-meadow.blend'); D = json.load(open(here/('rooms.json' if ROOMS else 'shots.json'))); G = lambda p: Vector((p[0], -p[2], p[1]))        # glTF to Blender axes
bpy.ops.wm.open_mainfile(filepath=str(Path(sys.argv[1]).resolve())); sc = bpy.context.scene; fps = 24; sc.render.fps = fps
for o in list(sc.objects):
    if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
rig = bpy.data.objects['CharlyRig']; face = bpy.data.objects['CharlyFace']; before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(here/('charly-rooms.glb' if ROOMS else 'meadow.glb'))); new = [o for o in bpy.data.objects if o not in before]
def group(n): c = bpy.data.collections.get(n) or bpy.data.collections.new(n); (n in sc.collection.children) or sc.collection.children.link(c); return c
def move(o, n):
    for c in list(o.users_collection): c.objects.unlink(o)
    group(n).objects.link(o)
for o in new:
    n = o.name; key_ = n.split('.')[0].split('-')[-1]; move(o, ('Marks' if n.startswith('Spot') else 'Room '+key_) if ROOMS else 'Marks' if n.startswith('Spot') else 'Places' if n.startswith('Place') else 'Hives' if n.startswith(('Hive', 'Windows', 'Glow', 'Lamps', 'Fan', 'Cog')) else 'Works' if n.startswith(('Hall', 'Rotor', 'Chimney', 'Repository', 'Watertower', 'Pipes', 'Ropeway', 'Station', 'Tub')) else 'Square' if n.startswith(('Statue', 'Mosaic', 'Bench', 'Flowerbed', 'Linden', 'Streetlamps')) else 'Steam' if n.startswith('Steam') else 'Flowers and trees' if n.startswith(('Flowers-', 'Round', 'Fruit')) else 'Bees and butterflies' if n.startswith(('Bee', 'Butter')) else 'Sky and hills' if n.startswith(('Sky', 'Sun', 'Cloud', 'Hills')) else 'Tree and control room' if n.startswith(('Tree', 'Crown', 'Leaves', 'Home', 'Screens', 'Sign', 'Swing')) else 'Ground')
    ad = o.animation_data
    if ad and ad.action is None and ad.nla_tracks: ad.action = ad.nla_tracks[0].strips[0].action; ad.action_slot = ad.nla_tracks[0].strips[0].action_slot
    if ad:
        for t in list(ad.nla_tracks): ad.nla_tracks.remove(t)
def curves(ad): return [f for l in ad.action.layers for s in l.strips for b in [s.channelbag(ad.action_slot)] if b for f in b.fcurves]
loops = 0
for o in new:
    if o.animation_data and o.animation_data.action:
        for f in curves(o.animation_data): (any(m.type == 'CYCLES' for m in f.modifiers) or f.modifiers.new('CYCLES')); loops += 1
# Charly stands on an empty that the shots move about; his animations are strips on the NLA
stand = bpy.data.objects.new('CharlyMark', None); stand.empty_display_size = 1.2; group('Marks').objects.link(stand); rig.parent = stand
cams = group('Cameras'); f0 = 1; sc.timeline_markers.clear(); tracks = []
for ob in (rig, face.data.shape_keys):
    ob.animation_data_create(); ob.animation_data.action = None; t = ob.animation_data.nla_tracks.new(); t.name = 'Film'; tracks.append((ob, t))
def key(o, path, v, f, how): setattr(o, path, v); o.keyframe_insert(path, frame=f); 
for i, s in enumerate(D['shots']):
    f1 = f0+s['sec']*fps; cd = bpy.data.cameras.new(f"{i+1:02d} {'Inside ' if ROOMS else ''}{s['label']}"); cd.sensor_fit = 'VERTICAL'; cd.angle_y = math.radians(s['fov']); cd.clip_end = 600; c = bpy.data.objects.new(cd.name, cd); cams.objects.link(c); c.rotation_mode = 'QUATERNION'; q0 = None
    for k in range(9):                         # the same soft start and stop as on the page
        u = k/8; e = u*u*(3-2*u); p = G(s['cam'][0]).lerp(G(s['cam'][1]), e); l = G(s['look'][0]).lerp(G(s['look'][1]), e); f = f0+u*(f1-1-f0); q = (l-p).to_track_quat('-Z', 'Y'); q = -q if q0 and q.dot(q0) < 0 else q; q0 = q; key(c, 'location', p, f, 0); key(c, 'rotation_quaternion', q, f, 0)
    m = sc.timeline_markers.new(cd.name, frame=f0); m.camera = c
    for u, f in ((0, f0), (1, f1-1)): key(stand, 'location', G(s['at'][0]).lerp(G(s['at'][1]), u), f, 0); key(stand, 'rotation_euler', (0, 0, math.radians(s['yaw'])), f, 0)
    a = bpy.data.actions[s['clip']]
    for ob, t in tracks:
        kind = 'OBJECT' if ob == rig else 'KEY'; sl = next((x for x in a.slots if x.target_id_type == kind), None)
        if not sl: continue
        st = t.strips.new(s['clip'], int(f0), a); st.action_slot = sl; ln = a.frame_range[1]-a.frame_range[0]; st.action_frame_start, st.action_frame_end = a.frame_range; st.repeat = (f1-f0)/ln; st.extrapolation = 'NOTHING'; st.blend_type = 'REPLACE'
    f0 = f1
for f in curves(stand.animation_data):
    ks = f.keyframe_points
    for j, k in enumerate(ks): k.interpolation = 'LINEAR' if j % 2 == 0 else 'CONSTANT'
sc.frame_start, sc.frame_end = 1, f0-1; sc.camera = sc.timeline_markers[0].camera; sc.frame_set(1)
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080; sc.view_settings.view_transform = 'Standard'; sc.render.film_transparent = False
w = sc.world or bpy.data.worlds.new('Sky'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.02, .03, .025, 1) if ROOMS else (.881, .723, .445, 1); bg.inputs[1].default_value = 1
for m in bpy.data.materials:                   # ink hulls show only their inside, in Cycles too
    if m.name.startswith('Outline') and m.use_nodes:
        nt = m.node_tree; m.use_backface_culling = True; o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
        if not o.inputs[0].links: continue
        src = o.inputs[0].links[0].from_socket; g, t, x = (nt.nodes.new('ShaderNode'+k) for k in ('NewGeometry', 'BsdfTransparent', 'MixShader')); nt.links.new(g.outputs['Backfacing'], x.inputs[0]); nt.links.new(src, x.inputs[1]); nt.links.new(t.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs[0])
bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
# check: at the middle of every shot Charly is on his mark, in his pose, and the marker's camera is where the list says
bad = 0; dg = bpy.context.evaluated_depsgraph_get
f = 1
for s in D['shots']:
    mid = f+s['sec']*fps//2; sc.frame_set(mid); u = (mid-f)/(s['sec']*fps-1); e = u*u*(3-2*u); at = G(s['at'][0]).lerp(G(s['at'][1]), u); cam = max((m for m in sc.timeline_markers if m.frame <= mid), key=lambda m: m.frame).camera
    d1 = (stand.matrix_world.translation-at).length; d2 = (cam.matrix_world.translation-G(s['cam'][0]).lerp(G(s['cam'][1]), e)).length; hand = (rig.matrix_world@rig.pose.bones['HandR'].matrix).translation-stand.matrix_world.translation
    print(f"{s['id']:9} mark {d1:.3f} camera {d2:.3f} hand {tuple(round(x, 2) for x in hand)}"); bad += d1 > .02 or d2 > .15; f += s['sec']*fps
print(loops, 'looping curves,', sc.frame_end, 'frames,', bad, 'wrong'); sys.exit(bad > 0)
