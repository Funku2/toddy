"""Build the seven landmarks in one scene and render them side by side, without exporting.

    Blender --background --python scripts/preview_landmarks.py            # front three-quarter
    Blender --background --python scripts/preview_landmarks.py -- back    # from behind
Writes preview/_raw_landmarks[_back].png; scripts/landmark_sheet.py adds background and labels.
"""
import bpy, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
import lib, build_landmarks

back = "back" in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else False
PREVIEW = os.path.join(lib.ROOT, "preview")
SPACING = 3.3

lib.reset()
scn = bpy.context.scene
scn.render.engine = "CYCLES"
scn.cycles.samples = 96
scn.cycles.use_denoising = True
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
    scn.cycles.device = "GPU"
except Exception as e:
    print("GPU not used:", e)
scn.render.film_transparent = True
scn.render.image_settings.file_format = "PNG"
scn.render.image_settings.color_mode = "RGBA"
scn.view_settings.view_transform = "Standard"
world = bpy.data.worlds.new("World")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (1.0, 0.97, 0.93, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.55
scn.world = world
sun = bpy.data.lights.new("Sun", "SUN")
sun.energy, sun.angle = 2.0, math.radians(25)
so = bpy.data.objects.new("Sun", sun)
so.rotation_euler = (math.radians(52), 0, math.radians(38 + (180 if back else 0)))
scn.collection.objects.link(so)

d = Vector((-0.72, 1.0, 0.5) if back else (0.72, -1.0, 0.5)).normalized()
right = Vector((0, 0, 1)).cross(d).normalized()          # camera's right, along the ground
names = list(build_landmarks.BUILD)
pts = []
for i, name in enumerate(names):
    ob = build_landmarks.BUILD[name]()
    ob.location = right * SPACING * (i - (len(names) - 1) / 2)
    bpy.context.view_layer.update()
    pts += [ob.matrix_world @ Vector(c) for c in ob.bound_box]

me = bpy.data.meshes.new("ground")
me.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)])
ground = bpy.data.objects.new("ground", me)
ground.location.z = -0.002
ground.is_shadow_catcher = True
scn.collection.objects.link(ground)

cam = bpy.data.cameras.new("Cam")
cam.type = "ORTHO"
co = bpy.data.objects.new("Cam", cam)
scn.collection.objects.link(co)
scn.camera = co
co.location = d * 80
co.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
bpy.context.view_layer.update()
inv = co.matrix_world.inverted()
loc = [inv @ p for p in pts]
x0, x1 = min(p.x for p in loc), max(p.x for p in loc)
y0, y1 = min(p.y for p in loc), max(p.y for p in loc)
co.location = co.matrix_world @ Vector(((x0 + x1) / 2, (y0 + y1) / 2, 0))
w, h = (x1 - x0) * 1.04, (y1 - y0) * 1.16
cam.ortho_scale = w
cam.clip_end = 500
scn.render.resolution_x = 3000
scn.render.resolution_y = int(3000 * h / w)
scn.render.filepath = os.path.join(PREVIEW, "_raw_landmarks%s.png" % ("_back" if back else ""))
import json
mid = (x0 + x1) / 2
with open(scn.render.filepath[:-4] + ".json", "w") as fh:     # where each model sits, for labels
    json.dump({n: 0.5 + (SPACING * (i - (len(names) - 1) / 2) - mid) / w for i, n in enumerate(names)}, fh)
bpy.ops.render.render(write_still=True)
