"""Render a three-quarter preview of every exported .glb into ./preview.

The previews are made from the exported files (re-imported), so they show what the page gets.

    Blender --background --python scripts/render_previews.py            # all
    Blender --background --python scripts/render_previews.py -- van     # some
"""
import bpy, math, os, sys
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS, PREVIEW = os.environ.get("MODELS_DIR") or os.path.join(ROOT, "models"), os.path.join(ROOT, "preview")
os.makedirs(PREVIEW, exist_ok=True)
RES, SAMPLES = 900, 96
# camera sits front-right-above (front of a model is -Y in Blender); "back" views the rear
VIEWS = {"": Vector((0.72, -1.0, 0.62)), "_back": Vector((-0.72, 1.0, 0.62))}


def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scn = bpy.context.scene
    scn.render.engine = "CYCLES"
    scn.cycles.samples = SAMPLES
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
    scn.render.resolution_x = scn.render.resolution_y = RES
    scn.render.film_transparent = True
    scn.render.image_settings.file_format = "PNG"
    scn.render.image_settings.color_mode = "RGBA"
    scn.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("World")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (1.0, 0.97, 0.93, 1)
    bg.inputs[1].default_value = 0.55
    scn.world = world
    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy = 2.0
    sun.angle = math.radians(25)
    so = bpy.data.objects.new("Sun", sun)
    so.rotation_euler = (math.radians(52), 0, math.radians(38))
    scn.collection.objects.link(so)
    cam = bpy.data.cameras.new("Cam")
    cam.type = "ORTHO"
    co = bpy.data.objects.new("Cam", cam)
    scn.collection.objects.link(co)
    scn.camera = co
    return scn, co


def render(name, views=("",)):
    scn, cam = setup()
    bpy.ops.import_scene.gltf(filepath=os.path.join(MODELS, name + ".glb"))
    pts = []
    for ob in scn.objects:
        if ob.type == "MESH" and ob.visible_get() and not ob.hide_render:
            pts += [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    centre = (lo + hi) / 2
    # shadow catcher ground
    r = max(hi.x - lo.x, hi.y - lo.y, hi.z - lo.z) * 6
    me = bpy.data.meshes.new("ground")
    me.from_pydata([(-r, -r, 0), (r, -r, 0), (r, r, 0), (-r, r, 0)], [], [(0, 1, 2, 3)])
    ground = bpy.data.objects.new("ground", me)
    ground.location = (centre.x, centre.y, lo.z - 0.002)
    ground.is_shadow_catcher = True
    scn.collection.objects.link(ground)
    corners = [Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
    for suffix in views:
        d = VIEWS[suffix].normalized()
        cam.location = centre + d * 60
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        bpy.context.view_layer.update()
        inv = cam.matrix_world.inverted()
        loc = [inv @ c for c in corners]
        w = max(p.x for p in loc) - min(p.x for p in loc)
        h = max(p.y for p in loc) - min(p.y for p in loc)
        mid = Vector(((max(p.x for p in loc) + min(p.x for p in loc)) / 2,
                      (max(p.y for p in loc) + min(p.y for p in loc)) / 2, 0))
        cam.location = cam.matrix_world @ mid
        cam.data.ortho_scale = max(w, h) * 1.18
        cam.data.clip_end = 500
        scn.render.filepath = os.path.join(PREVIEW, f"_raw_{name}{suffix}.png")
        bpy.ops.render.render(write_still=True)


args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
views = ("", "_back") if "--back" in args else ("",)
names = [a for a in args if not a.startswith("--")] or \
    sorted(f[:-4] for f in os.listdir(MODELS) if f.endswith(".glb"))
for n in names:
    render(n, views)
