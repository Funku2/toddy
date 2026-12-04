"""office: the two-storey head office (about 10 x 7 x 8 m) and scaffold (0.9 x 3.0 x 3.2 m)."""
from lib import *


def office():
    M = mats("Wall", "Roof", "Trim", "Door", "Window", "Sign", "Flag")
    base, W, D, cy, top = 0.25, 9.2, 5.6, 0.3, 6.05
    fy, by, bw = cy - D / 2, cy - D / 2 - 0.5, 3.0        # front wall, bay front, bay width
    H = top - base
    # main block and entrance bay
    box(M.Roof, (W + 0.2, D + 0.2, base), (0, cy, 0), bevel=0.03)
    box(M.Wall, (W, D, H), (0, cy, base), bevel=0.03)
    box(M.Roof, (bw + 0.2, 0.7, base), (0, by + 0.25, 0), bevel=0.03)
    box(M.Wall, (bw, 0.6, H), (0, by + 0.3, base), bevel=0.03)
    for z, t, o in ((3.2, 0.14, 0.1), (top - 0.18, 0.18, 0.16)):   # band course, cornice
        box(M.Trim, (W + o, D + o, t), (0, cy, z))
        box(M.Trim, (bw + o, 0.6 + o, t), (0, by + 0.3, z))
    for sx in (-1, 1):                                             # corner boards
        for sy in (-1, 1):
            box(M.Trim, (0.22, 0.22, H), (sx * (W / 2 - 0.07), cy + sy * (D / 2 - 0.07), base))
        box(M.Trim, (0.2, 0.2, H), (sx * (bw / 2 - 0.06), by + 0.06, base))
    # roofs
    hip_roof(M.Roof, W / 2 + 0.4, D / 2 + 0.4, 1.25, top, (0, cy), slab=0.12, bevel=0.03)
    gable_body(M.Wall, bw, 2.4, 0.02, 0.85, top - 0.02, "y", (0, by + 1.2))
    gable_roof(M.Roof, bw, 2.15, 0.85, top, "y", eave=0.3, gable=0.25, t=0.14,
               center=(0, by + 1.075))
    lathe(M.Trim, [(0.34, 0), (0.34, 0.06)], 16, (0, by, top + 0.32), "y", rot=(0, 0, math.pi))
    lathe(M.Window, [(0.25, 0), (0.25, 0.09)], 16, (0, by, top + 0.32), "y", rot=(0, 0, math.pi))
    # entrance: steps, double door, transom, awning
    box(M.Trim, (2.6, 0.5, 0.085), (0, by - 0.25, 0))
    box(M.Trim, (2.2, 0.28, 0.17), (0, by - 0.14, 0))
    with at((0, by, base)):
        door(M, 1.7, 2.3, double=True)
    with at((0, by, base + 2.45)):
        window(M, 1.7, 0.38, bars=(2, 0), sill=False, bevel=0)
    prism(M.Trim, [(by, 3.1), (by - 0.62, 2.86), (by - 0.62, 2.94), (by, 3.18)], 2.5, "yz",
          bevel=0.015)
    box(M.Trim, (2.5, 0.04, 0.16), (0, by - 0.6, 2.72), bevel=0.01)
    for sx in (-1, 1):
        beam(M.Trim, (sx * 1.15, by, 2.6), (sx * 1.15, by - 0.58, 2.86), 0.05, 0.05)
    # sign board (blank; the board itself is a separate UV-mapped node, see below)
    box(M.Trim, (2.7, 0.08, 1.0), (0, by - 0.04, 3.42), bevel=0.015)
    # windows: front
    with at((0, by, 4.65)):
        window(M, 1.5, 0.95, bars=(2, 1), bevel=0)
    for sx in (-1, 1):
        with at((sx * 3.05, fy, 0.9)):
            window(M, 2.4, 2.0, bars=(2, 1), bevel=0, f=0.09)
        for x in (2.3, 3.8):
            with at((sx * x, fy, 3.85)):
                window(M, 1.0, 1.5, bevel=0)
        # sides
        for y in (cy - 1.4, cy + 1.4):
            with at((sx * W / 2, y, 1.0), sx * 90):
                window(M, 1.2, 1.8, bevel=0)
            with at((sx * W / 2, y, 3.85), sx * 90):
                window(M, 1.0, 1.5, bevel=0)
    # back
    for x in (-3, -1, 1, 3):
        with at((x, cy + D / 2, 3.85), 180):
            window(M, 1.0, 1.5, bevel=0)
        if x != 1:
            with at((x, cy + D / 2, 1.0), 180):
                window(M, 1.2, 1.8, bevel=0)
    with at((1, cy + D / 2, base), 180):
        door(M, 0.95, 2.1)
    box(M.Trim, (1.4, 0.4, 0.12), (1, cy + D / 2 + 0.2, 0))
    # flagpole, free-standing at the front right corner
    px, py = 4.25, by - 0.25
    cyl(M.Roof, 0.24, 0.16, (px, py, 0), 10, bevel=0.02)
    cyl(M.Trim, 0.055, 7.78, (px, py, 0.16), 8, r2=0.035)
    ball(M.Trim, 0.085, (px, py, 7.95), sub=1)
    n, L, z0, z1, t = 6, 1.45, 6.85, 7.75, 0.03
    v, f = [], []
    for i in range(n + 1):
        x = px - 0.04 - L * i / n
        y = py + 0.09 * math.sin(i * 1.25) * (i / n) ** 0.5
        v += [(x, y - t, z0), (x, y + t, z0), (x, y + t, z1), (x, y - t, z1)]
    for i in range(n):
        a, b = 4 * i, 4 * i + 4
        f += [(a, b, b + 3, a + 3), (a + 1, a + 2, b + 2, b + 1),
              (a, a + 1, b + 1, b), (a + 3, b + 3, b + 2, a + 2)]
    f += [(0, 3, 2, 1), (4 * n, 4 * n + 1, 4 * n + 2, 4 * n + 3)]
    poly(M.Flag, v, f, name="flag")
    # the sign: its own node with 0..1 UVs on the front face so the page can map text onto it
    sign = box(M.Sign, (2.5, 0.05, 0.8), (0, by - 0.105, 3.52), bevel=0, name="Sign")
    lo, hi = bounds([sign])
    uv = sign.data.uv_layers.new(name="UVMap")
    for loop in sign.data.loops:
        co = sign.data.vertices[loop.vertex_index].co
        uv.data[loop.index].uv = ((co.x - lo.x) / (hi.x - lo.x), (co.z - lo.z) / (hi.z - lo.z))
    out = finish("office", keep=[sign])
    sign.name = "Sign"
    return out


def scaffold():
    """Stands against a house's left wall: its +X side is the house side."""
    M = mats("Metal", "Wood", "Paint")
    xs, ys, z1, z2, top = (-0.4, 0.4), (-1.42, 0.0, 1.42), 1.15, 2.25, 3.2
    r = 0.055
    for x in xs:
        for y in ys:
            box(M.Metal, (0.14, 0.14, 0.03), (x, y, 0), bevel=0.008)
            cyl(M.Metal, r / 2, top - 0.03, (x, y, 0.03), 8)
    for y in ys:                                    # transoms across the width
        for z in (z1 - 0.05, z2 - 0.05, top - 0.06):
            beam(M.Metal, (xs[0], y, z), (xs[1], y, z), r * 0.85, round=True, segs=6)
    for x in xs:                                    # ledgers along the length
        for z in (z1 - 0.1, z2 - 0.1):
            beam(M.Metal, (x, ys[0], z), (x, ys[2], z), r * 0.85, round=True, segs=6)
    for z in (z1 + 0.5, z1 + 0.95, z2 + 0.5, top - 0.06):   # guard rails, outer side
        beam(M.Metal, (xs[0], ys[0], z), (xs[0], ys[2], z), r * 0.8, round=True, segs=6)
    beam(M.Metal, (xs[1], ys[0], top - 0.06), (xs[1], ys[2], top - 0.06), r * 0.8,
         round=True, segs=6)
    beam(M.Metal, (xs[0], ys[1], 0.12), (xs[0], ys[2], z1 - 0.12), r * 0.7, round=True, segs=6)
    beam(M.Metal, (xs[0], ys[1], 0.12), (xs[0], ys[0], z1 - 0.12), r * 0.7, round=True, segs=6)
    for z in (z1, z2):                              # planks
        for i, x in enumerate((-0.26, 0.0, 0.26)):
            box(M.Wood, (0.235, 2.96 - 0.05 * (i % 2), 0.045), (x, 0.0, z), bevel=0.008)
        box(M.Wood, (0.03, 2.9, 0.14), (xs[0] + 0.045, 0, z + 0.045), bevel=0.006)  # toe board
    # ladder on the front end frame, leaning a little
    y, h = ys[0] - 0.06, 2.95
    for x0 in (-0.27, 0.07):
        beam(M.Wood, (x0, y, 0), (x0 + 0.2, y, h), 0.055, 0.035, bevel=0.006)
    for i in range(9):
        z = 0.28 + i * 0.31
        x = -0.1 + 0.2 * z / h
        box(M.Wood, (0.34, 0.03, 0.03), (x, y, z), bevel=0)
    # paint cans
    for (x, y, z) in ((0.12, 0.55, z1 + 0.045), (-0.08, -0.5, z2 + 0.045)):
        cyl(M.Metal, 0.105, 0.21, (x, y, z), 12, bevel=0.006)
        cyl(M.Paint, 0.109, 0.1, (x, y, z + 0.05), 12)
        cyl(M.Paint, 0.09, 0.012, (x, y, z + 0.205), 12)
        prism(M.Paint, [(-0.03, 0), (0.03, 0), (0.022, -0.07), (-0.022, -0.07)], 0.012, "xz",
              at=(x, y - 0.111, z + 0.2))
    return finish("scaffold")


# the Sign node needs its texture coordinates in the file
EXPORT = {"office": dict(export_texcoords=True)}
BUILD = {"office": office, "scaffold": scaffold}
