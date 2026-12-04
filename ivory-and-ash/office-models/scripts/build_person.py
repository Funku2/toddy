"""person: a stylized standing figure, 1.75 m tall, with a looping "Walk" animation."""
from lib import *

FPS, LOOP = 24, 24          # one-second loop


def person():
    M = mats("Shirt", "Trousers", "Skin", "Hair")
    tilt = math.radians(12)
    # --- hips and legs
    i = mark()
    box(M.Trousers, (0.42, 0.25, 0.2), (0, 0, 0.83), bevel=0.03)
    tag("Hips", i)
    for name, sx in (("Leg.L", 1), ("Leg.R", -1)):
        i = mark()
        box(M.Trousers, (0.18, 0.2, 0.82), (sx * 0.115, 0, 0.08), bevel=0.03)
        box(M.Hair, (0.19, 0.31, 0.1), (sx * 0.115, -0.04, 0), bevel=0.03)      # shoe
        tag(name, i)
    # --- torso
    i = mark()
    v = [(-0.215, -0.125, 0), (0.215, -0.125, 0), (0.215, 0.125, 0), (-0.215, 0.125, 0),
         (-0.255, -0.135, 0.45), (0.255, -0.135, 0.45), (0.255, 0.135, 0.45), (-0.255, 0.135, 0.45)]
    f = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    poly(M.Shirt, v, f, bevel=0.035, at=(0, 0, 0.99))
    tag("Torso", i)
    # --- head
    i = mark()
    cyl(M.Skin, 0.065, 0.1, (0, 0, 1.4), 8)
    ball(M.Skin, 0.15, (0, 0, 1.59), sub=2, smooth=True)
    ball(M.Hair, 0.158, (0, 0.025, 1.635), sub=2, scale=(1.02, 1.0, 0.74), smooth=True)
    for sx in (-1, 1):
        ball(M.Hair, 0.017, (sx * 0.055, -0.143, 1.6), sub=1)                   # eyes
    tag("Head", i)
    # --- arms, slightly out from the body
    sh = {}
    for name, sx in (("Arm.L", 1), ("Arm.R", -1)):
        i = mark()
        box(M.Shirt, (0.125, 0.145, 0.36), (0, 0, -0.33), bevel=0.03)
        box(M.Skin, (0.1, 0.115, 0.27), (0, 0, -0.58), bevel=0.03)
        piv = Vector((sx * 0.3, 0, 1.385))
        m = Matrix.Translation(piv) @ Matrix.Rotation(-sx * tilt, 4, "Y")
        for ob in parts_since(i):
            ob.data.transform(m)
        sh[name] = (piv, m @ Vector((0, 0, -0.58)))
        tag(name, i)
    mesh = finish("person_mesh", recenter=False)

    # --- armature
    arm = bpy.data.armatures.new("person")
    rig = bpy.data.objects.new("person", arm)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    fwd = Vector((0, -1, 0))

    def bone(name, head, tail, parent=None):
        b = arm.edit_bones.new(name)
        b.head, b.tail = head, tail
        b.align_roll(fwd)
        if parent:
            b.parent = arm.edit_bones[parent]
        return b

    bone("Hips", (0, 0, 0.9), (0, 0, 1.0))
    bone("Torso", (0, 0, 1.0), (0, 0, 1.42), "Hips")
    bone("Head", (0, 0, 1.42), (0, 0, 1.75), "Torso")
    for name, sx in (("Leg.L", 1), ("Leg.R", -1)):
        bone(name, (sx * 0.115, 0, 0.9), (sx * 0.115, 0, 0.05), "Hips")
    for name in ("Arm.L", "Arm.R"):
        bone(name, sh[name][0], sh[name][1], "Torso")
    bpy.ops.object.mode_set(mode="OBJECT")
    mesh.parent = rig
    mod = mesh.modifiers.new("Armature", "ARMATURE")
    mod.object = rig

    # --- Walk: legs and arms swing in opposition, small bob and twist
    scn = bpy.context.scene
    scn.render.fps = FPS
    scn.frame_start, scn.frame_end = 0, LOOP
    rig.animation_data_create()
    act = bpy.data.actions.new("Walk")
    rig.animation_data.action = act
    pb = rig.pose.bones
    for b in pb:
        b.rotation_mode = "XYZ"
    leg, swing = math.radians(32), math.radians(26)
    for fr in range(0, LOOP + 1, 2):
        p = 2 * math.pi * fr / LOOP
        s = math.sin(p)
        # bones point down with local X = world -X, so +X rotation swings the limb forward
        pb["Leg.L"].rotation_euler = (leg * s, 0, 0)
        pb["Leg.R"].rotation_euler = (-leg * s, 0, 0)
        pb["Arm.L"].rotation_euler = (-swing * s, 0, 0)
        pb["Arm.R"].rotation_euler = (swing * s, 0, 0)
        pb["Torso"].rotation_euler = (0, math.radians(5) * s, 0)
        pb["Head"].rotation_euler = (0, -math.radians(4) * s, 0)
        pb["Hips"].location = (0, 0.02 * math.cos(2 * p) - 0.02, 0)
        for n in ("Leg.L", "Leg.R", "Arm.L", "Arm.R", "Torso", "Head"):
            pb[n].keyframe_insert("rotation_euler", frame=fr)
        pb["Hips"].keyframe_insert("location", frame=fr)
    scn.frame_set(0)
    for b in pb:
        b.rotation_euler = (0, 0, 0)
        b.location = (0, 0, 0)
    return rig


def parts_since(i):
    import lib
    return lib._parts[i:]


EXPORT = {"person": dict(export_apply=False, export_skins=True, export_animations=True,
                         export_animation_mode="ACTIONS", export_frame_range=True,
                         export_force_sampling=True, export_anim_slide_to_zero=True,
                         export_def_bones=False, export_rest_position_armature=True)}
BUILD = {"person": person}
