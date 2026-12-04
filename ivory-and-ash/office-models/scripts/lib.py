"""Shared helpers for building the low-poly town models in Blender.

Conventions while building (Blender space): X = width, Y = depth, Z = up,
and the FRONT of a model faces -Y.  The glTF exporter converts this to
+Y up with the front facing +Z.  Units are metres.
"""
import bpy, bmesh, math, os
from types import SimpleNamespace
from mathutils import Vector, Matrix, Euler

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = os.environ.get("MODELS_DIR") or os.path.join(ROOT, "models")
os.makedirs(MODELS, exist_ok=True)

_parts = []

# name -> (base colour, roughness, metallic, emission colour, emission strength)
DEFAULTS = {
    "Wall":     ("#F7F0E2", 0.85, 0.0, None, 0),
    "Roof":     ("#3D3A37", 0.80, 0.0, None, 0),
    "Trim":     ("#8A6A3C", 0.80, 0.0, None, 0),
    "Door":     ("#5F7D5B", 0.70, 0.0, None, 0),
    "Window":   ("#8FA6A8", 0.35, 0.0, "#FFC97A", 0.22),
    "Sign":     ("#FBF7EE", 0.80, 0.0, None, 0),
    "Flag":     ("#6E8F6A", 0.80, 0.0, None, 0),
    "Metal":    ("#8E9296", 0.50, 0.2, None, 0),
    "Wood":     ("#B48A52", 0.85, 0.0, None, 0),
    "Paint":    ("#7C9A6E", 0.50, 0.0, None, 0),
    "Body":     ("#F7F0E2", 0.55, 0.0, None, 0),
    "Stripe":   ("#8A6A3C", 0.55, 0.0, None, 0),
    "Glass":    ("#A9C4CC", 0.25, 0.0, None, 0),
    "Tyre":     ("#2B2A29", 0.90, 0.0, None, 0),
    "Shirt":    ("#F7F0E2", 0.85, 0.0, None, 0),
    "Trousers": ("#4A5360", 0.85, 0.0, None, 0),
    "Skin":     ("#E0B08A", 0.80, 0.0, None, 0),
    "Hair":     ("#5A3E28", 0.85, 0.0, None, 0),
    "Leaf":     ("#6F9463", 0.90, 0.0, None, 0),
    "Trunk":    ("#7A5A36", 0.90, 0.0, None, 0),
    "Post":     ("#8A6A3C", 0.85, 0.0, None, 0),
    "Box":      ("#6E8F6A", 0.60, 0.0, None, 0),
    "Light":    ("#FFE6B8", 0.50, 0.0, "#FFD08A", 1.0),
    "Paper":    ("#FBF6EA", 0.85, 0.0, None, 0),
    "Seal":     ("#A14B3B", 0.55, 0.0, None, 0),
    "Coin":     ("#D9A441", 0.40, 0.3, None, 0),
    "Accent":   ("#4F7F8C", 0.60, 0.0, None, 0),
    "Stone":    ("#F7F0E2", 0.85, 0.0, None, 0),
    "Slate":    ("#3D3A37", 0.80, 0.0, None, 0),
    "Ink":      ("#4A4642", 0.80, 0.0, None, 0),
    "Gold":     ("#D9A441", 0.40, 0.3, None, 0),
    "Cloud":    ("#F6F7F8", 0.95, 0.0, None, 0),
}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _parts.clear()


def srgb(h):
    h = h.lstrip("#")
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(f(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (1.0,)


def material(name, colour=None, rough=None, metallic=None, emit=None, strength=None):
    d = DEFAULTS.get(name, ("#FFFFFF", 0.8, 0.0, None, 0))
    colour = colour or d[0]
    rough = d[1] if rough is None else rough
    metallic = d[2] if metallic is None else metallic
    emit = emit or d[3]
    strength = d[4] if strength is None else strength
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = srgb(colour)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metallic
    if emit:
        bsdf.inputs["Emission Color"].default_value = srgb(emit)
        bsdf.inputs["Emission Strength"].default_value = strength
    m.diffuse_color = srgb(colour)
    return m


def mats(*names, **colours):
    """mats("Wall", "Roof", Leaf="#4F7458") -> namespace of materials."""
    ns = SimpleNamespace()
    for n in names:
        setattr(ns, n, material(n))
    for n, c in colours.items():
        setattr(ns, n, material(n, c))
    return ns


# --------------------------------------------------------------- primitives
def _finish(bm, mat, name, matrix=None, bevel=0.0, smooth=False, angle=50):
    if bevel > 0:
        lim = math.radians(angle)
        edges = [e for e in bm.edges
                 if len(e.link_faces) == 2 and e.calc_face_angle(0) > lim]
        if edges:
            bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=1,
                            affect="EDGES", profile=0.5, clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if matrix is not None:
        me.transform(matrix)
    for p in me.polygons:
        p.use_smooth = smooth
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    _parts.append(ob)
    return ob


def _rot(rot):
    return Euler(rot, "XYZ").to_matrix().to_4x4()


def box(mat, size, pos, bevel=0.02, rot=(0, 0, 0), c=False, name="box"):
    """Box of `size`.  `pos` is the centre of its bottom face (or its centre if c=True)."""
    sx, sy, sz = size
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    b = min(bevel, 0.4 * min(size))
    x, y, z = pos
    if not c:
        z += sz / 2
    return _finish(bm, mat, name, Matrix.Translation((x, y, z)) @ _rot(rot), bevel=b)


def lathe(mat, profile, segs=12, at=(0, 0, 0), axis="z", bevel=0.0, smooth=False,
          rot=(0, 0, 0), spin=0.0, name="lathe", closed=False):
    """Revolve a list of (radius, height) points around an axis through `at`."""
    bm = bmesh.new()
    rings = []
    for r, h in profile:
        if r < 1e-6:
            rings.append([bm.verts.new((0, 0, h))])
        else:
            rings.append([bm.verts.new((r * math.cos(spin + 2 * math.pi * i / segs),
                                        r * math.sin(spin + 2 * math.pi * i / segs), h))
                          for i in range(segs)])
    for a, b in zip(rings, rings[1:]):
        for i in range(segs):
            j = (i + 1) % segs
            if len(a) == 1 and len(b) == 1:
                continue
            if len(a) == 1:
                bm.faces.new((a[0], b[i], b[j]))
            elif len(b) == 1:
                bm.faces.new((a[i], a[j], b[0]))
            else:
                bm.faces.new((a[i], a[j], b[j], b[i]))
    if closed:                      # ring-shaped solid: join the last ring back to the first
        a, b = rings[-1], rings[0]
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((a[i], a[j], b[j], b[i]))
    else:
        for ring in (rings[0], rings[-1]):
            if len(ring) > 1:
                bm.faces.new(ring)
    ax = {"z": Matrix.Identity(4),
          "y": Matrix.Rotation(-math.pi / 2, 4, "X"),
          "x": Matrix.Rotation(math.pi / 2, 4, "Y")}[axis]
    return _finish(bm, mat, name, Matrix.Translation(at) @ _rot(rot) @ ax,
                   bevel=bevel, smooth=smooth)


def cyl(mat, r, h, pos, segs=12, r2=None, bevel=0.0, axis="z", rot=(0, 0, 0),
        spin=0.0, smooth=False, name="cyl"):
    """Cylinder / cone.  `pos` is the centre of the base (start of the axis)."""
    r2 = r if r2 is None else r2
    return lathe(mat, [(r, 0), (r2, h)], segs, pos, axis, bevel, smooth, rot, spin, name)


def ball(mat, r, pos, sub=2, scale=(1, 1, 1), smooth=False, rot=(0, 0, 0), name="ball"):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    m = Matrix.Translation(pos) @ _rot(rot) @ Matrix.Diagonal((*scale, 1))
    return _finish(bm, mat, name, m, smooth=smooth)


def prism(mat, pts, length, plane="yz", at=(0, 0, 0), bevel=0.0, name="prism"):
    """Extrude a 2D outline.  plane 'yz' extrudes along X, 'xz' along Y, 'xy' along Z."""
    bm = bmesh.new()

    def V(a, b, t):
        return {"yz": (t, a, b), "xz": (a, t, b), "xy": (a, b, t)}[plane]

    f = [bm.verts.new(V(a, b, -length / 2)) for a, b in pts]
    k = [bm.verts.new(V(a, b, length / 2)) for a, b in pts]
    bm.faces.new(f)
    bm.faces.new(k[::-1])
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((f[i], k[i], k[j], f[j]))
    return _finish(bm, mat, name, Matrix.Translation(at), bevel=bevel)


def poly(mat, verts, faces, bevel=0.0, at=(0, 0, 0), name="poly"):
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in verts]
    for f in faces:
        bm.faces.new([vs[i] for i in f])
    return _finish(bm, mat, name, Matrix.Translation(at), bevel=bevel)


def beam(mat, p0, p1, w, t=None, round=False, segs=8, bevel=0.0, name="beam"):
    """Bar from p0 to p1: round (diameter w) or rectangular (w x t)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    L = d.length
    bm = bmesh.new()
    if round:
        for z in (0, L):
            ring = [bm.verts.new((w / 2 * math.cos(2 * math.pi * i / segs),
                                  w / 2 * math.sin(2 * math.pi * i / segs), z))
                    for i in range(segs)]
            bm.faces.new(ring)
        bm.verts.ensure_lookup_table()
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((bm.verts[i], bm.verts[j], bm.verts[segs + j], bm.verts[segs + i]))
    else:
        t = w if t is None else t
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(w, t, L), verts=bm.verts)
        bmesh.ops.translate(bm, vec=(0, 0, L / 2), verts=bm.verts)
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return _finish(bm, mat, name, Matrix.Translation(p0) @ q.to_matrix().to_4x4(), bevel=bevel)


class at:
    """Everything built inside the block is rotated about Z, then moved to `loc`."""

    def __init__(self, loc=(0, 0, 0), rotz=0.0):
        self.m = Matrix.Translation(loc) @ Matrix.Rotation(math.radians(rotz), 4, "Z")

    def __enter__(self):
        self.i = len(_parts)
        return self

    def __exit__(self, *a):
        for ob in _parts[self.i:]:
            ob.data.transform(self.m)


def tag(bone, since):
    """Mark every part created since index `since` as belonging to a bone."""
    for ob in _parts[since:]:
        ob["bone"] = bone


def mark():
    return len(_parts)


# ------------------------------------------------------- building components
def gable_body(mat, span, length, wall, rise, base=0.0, ridge="x", center=(0, 0), bevel=0.02):
    """House-shaped block: walls plus the triangular gable ends."""
    h = span / 2
    pts = [(-h, 0), (h, 0), (h, wall), (0, wall + rise), (-h, wall)]
    return prism(mat, pts, length, "yz" if ridge == "x" else "xz",
                 at=(center[0], center[1], base), bevel=bevel, name="body")


def gable_roof(mat, span, length, rise, base, ridge="x", eave=0.18, gable=0.18, t=0.12,
               center=(0, 0), bevel=0.015):
    """Two roof slabs sitting on a gable_body of the same span/rise."""
    h = span / 2
    S = h + eave
    zs = rise * (1 - S / h)
    for sg in (1, -1):
        pts = [(0, rise), (sg * S, zs), (sg * S, zs + t), (0, rise + t)]
        prism(mat, pts, length + 2 * gable, "yz" if ridge == "x" else "xz",
              at=(center[0], center[1], base), bevel=bevel, name="roof")


def hip_roof(mat, a, b, rise, base, center=(0, 0), slab=0.1, bevel=0.02):
    """Hipped roof over a rectangle with half-extents a (x) and b (y), a >= b."""
    cx, cy = center
    box(mat, (2 * a, 2 * b, slab), (cx, cy, base), bevel=bevel)
    r = a - b
    z0, z1 = base + slab, base + slab + rise
    v = [(-a, -b, z0), (a, -b, z0), (a, b, z0), (-a, b, z0), (-r, 0, z1), (r, 0, z1)]
    f = [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)]
    poly(mat, v, f, at=(cx, cy, 0), name="hip")


def window(M, w, h, bars=(1, 1), bevel=0.012, sill=True, shutters=False, f=0.07):
    """Window facing -Y; local origin = bottom centre of the glass on the wall plane."""
    box(M.Window, (w, 0.06, h), (0, -0.01, 0), bevel=0)
    box(M.Trim, (w + 2 * f, 0.1, f), (0, -0.03, h), bevel=bevel)
    if sill:
        box(M.Trim, (w + 2 * f + 0.1, 0.16, f), (0, -0.05, -f), bevel=bevel)
    else:
        box(M.Trim, (w + 2 * f, 0.1, f), (0, -0.03, -f), bevel=bevel)
    for sx in (-1, 1):
        box(M.Trim, (f, 0.1, h), (sx * (w / 2 + f / 2), -0.03, 0), bevel=bevel)
    nv, nh = bars
    for i in range(nv):
        box(M.Trim, (0.035, 0.07, h), (-w / 2 + w * (i + 1) / (nv + 1), -0.02, 0), bevel=0)
    for i in range(nh):
        box(M.Trim, (w, 0.07, 0.035), (0, -0.02, h * (i + 1) / (nh + 1) - 0.0175), bevel=0)
    if shutters:
        sw = min(0.22, w * 0.3)
        for sx in (-1, 1):
            box(M.Door, (sw, 0.05, h + f), (sx * (w / 2 + f + sw / 2 + 0.01), -0.025, -f / 2),
                bevel=0.012)


def door(M, w, h, double=False, glass=True, bevel=0.012, f=0.08):
    """Door facing -Y; local origin = bottom centre on the wall plane."""
    box(M.Trim, (w + 2 * f, 0.1, f), (0, -0.03, h), bevel=bevel)
    for sx in (-1, 1):
        box(M.Trim, (f, 0.1, h), (sx * (w / 2 + f / 2), -0.03, 0), bevel=bevel)
    leaves = [(-w / 4, w / 2 - 0.015), (w / 4, w / 2 - 0.015)] if double else [(0, w)]
    for cx, lw in leaves:
        box(M.Door, (lw, 0.07, h), (cx, -0.02, 0), bevel=bevel)
        if glass:
            gw, gh = lw * 0.56, h * (0.5 if double else 0.26)
            box(M.Window, (gw, 0.03, gh), (cx, -0.055, h - gh - lw * 0.22), bevel=0)
    for kx in ((-0.06, 0.06) if double else (w * 0.32,)):
        ball(M.Trim, 0.035, (kx, -0.08, h * 0.45), sub=1)


def pixels(mat, rows, cell, depth=0.03, bevel=0.0):
    """Blocky glyph from rows of '#'/'.', facing -Y: centred in x, bottom at z=0, back on y=0."""
    w = len(rows[0]) * cell
    for r, row in enumerate(rows):
        z = (len(rows) - 1 - r) * cell
        c = 0
        while c < len(row):
            if row[c] != "#":
                c += 1
                continue
            n = 1
            while c + n < len(row) and row[c + n] == "#":
                n += 1
            box(mat, (n * cell, depth, cell), (-w / 2 + (c + n / 2) * cell, -depth / 2, z),
                bevel=bevel)
            c += n


GLYPH = {
    "S": [".###", "#...", ".##.", "...#", "###."],
    "O": [".##.", "#..#", "#..#", "#..#", ".##."],
    "L": ["#...", "#...", "#...", "#...", "####"],
    "D": ["###.", "#..#", "#..#", "#..#", "###."],
    "$": ["..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."],
}


# ------------------------------------------------------------------ finishing
def bounds(obs):
    lo = Vector((1e9, 1e9, 1e9))
    hi = Vector((-1e9, -1e9, -1e9))
    for ob in obs:
        for v in ob.data.vertices:
            for i in range(3):
                lo[i] = min(lo[i], v.co[i])
                hi[i] = max(hi[i], v.co[i])
    return lo, hi


def finish(name, keep=(), recenter=True):
    """Join all parts into one mesh object called `name` (origin: footprint centre, ground)."""
    if recenter:
        lo, hi = bounds(_parts)
        m = Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z))
        for ob in _parts:
            ob.data.transform(m)
    obs = [o for o in _parts if o not in keep]
    bm = bmesh.new()
    materials, groups = [], []
    for ob in obs:
        me = ob.data
        mat = me.materials[0]
        if mat not in materials:
            materials.append(mat)
        f0, v0 = len(bm.faces), len(bm.verts)
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        for f in bm.faces[f0:]:
            f.material_index = materials.index(mat)
        if "bone" in ob:
            groups.append((ob["bone"], v0, len(bm.verts)))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in materials:
        me.materials.append(m)
    me.validate()
    out = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(out)
    for bone, a, b in groups:
        vg = out.vertex_groups.get(bone) or out.vertex_groups.new(name=bone)
        vg.add(list(range(a, b)), 1.0, "REPLACE")
    for ob in obs:
        old = ob.data
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(old)
    for k in keep:
        k.parent = out
    _parts.clear()
    lo, hi = bounds([out] + list(keep))
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    print(f"[{name}] size {hi.x - lo.x:.2f} x {hi.y - lo.y:.2f} x {hi.z - lo.z:.2f} m  "
          f"(w x d x h), {tris} tris, materials: {[m.name for m in materials]}")
    return out


def export(name, **extra):
    path = os.path.join(MODELS, name + ".glb")
    kw = dict(filepath=path, export_format="GLB", export_yup=True, export_apply=True,
              export_texcoords=False, export_normals=True, export_tangents=False,
              export_materials="EXPORT", export_cameras=False, export_lights=False,
              export_animations=False, export_skins=False, export_morph=False,
              export_draco_mesh_compression_enable=False, export_extras=False,
              export_vertex_color="NONE", use_selection=False)
    kw.update(extra)
    props = {p.identifier for p in bpy.ops.export_scene.gltf.get_rna_type().properties}
    kw = {k: v for k, v in kw.items() if k in props}
    bpy.ops.export_scene.gltf(**kw)
    print(f"[{name}] wrote {path} ({os.path.getsize(path) / 1024:.0f} KB)")
