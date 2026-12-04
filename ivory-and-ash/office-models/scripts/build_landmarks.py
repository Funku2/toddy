"""Seven lot landmarks (mark_*.glb): footprint within 2.4 x 2.4 m, 3 to 4.5 m tall.

Each has a material named exactly "Accent" on its main coloured part; the page recolours it.
"""
from lib import *

cos, sin, pi, rad = math.cos, math.sin, math.pi, math.radians


def _arch(r, s, n=10):
    """Outline of a box with a half-round top: width 2r, straight sides s."""
    return [(-r, 0), (r, 0), (r, s)] + \
           [(r * cos(pi * i / n), s + r * sin(pi * i / n)) for i in range(1, n)] + [(-r, s)]


def _star(R, r, cz=0.0, n=5):
    return [((R if i % 2 == 0 else r) * cos(pi / 2 + pi * i / n),
             cz + (R if i % 2 == 0 else r) * sin(pi / 2 + pi * i / n)) for i in range(2 * n)]


def mark_lead():
    """Leads: a giant mailbox with letters sticking out and an envelope floating above."""
    M = mats("Accent", "Wood", "Paper", "Seal", "Slate", "Metal", Flag="#B5573F")
    cy, L, r, s, z0 = 0.25, 1.3, 0.55, 0.45, 1.65
    fy = cy - L / 2
    box(M.Wood, (0.75, 0.75, 0.14), (0, cy, 0), bevel=0.03)
    box(M.Wood, (0.3, 0.3, 1.47), (0, cy, 0.12), bevel=0.03)
    beam(M.Wood, (0, cy + 0.1, 0.85), (0, cy + 0.5, 1.56), 0.15, 0.15)
    beam(M.Wood, (0, cy - 0.1, 0.85), (0, cy - 0.5, 1.56), 0.15, 0.15)
    box(M.Wood, (0.62, L, 0.1), (0, cy, 1.55), bevel=0.02)
    arch = _arch(r, s)
    prism(M.Accent, arch, L, "xz", at=(0, cy, z0), bevel=0.03)
    prism(M.Slate, [(a * 0.84, 0.07 + b * 0.84) for a, b in arch], 0.04, "xz",
          at=(0, fy - 0.004, z0))
    # the door, open and lying flat in front
    prism(M.Accent, [(a * 0.97, -b * 0.97) for a, b in arch], 0.07, "xy",
          at=(0, fy - 0.02, z0 + 0.035), bevel=0.02)
    ball(M.Metal, 0.05, (0, fy - 0.9, z0 + 0.1), sub=1)
    # letters sticking out of the opening, one resting on the door
    for x, y, z, rz, tilt in ((-0.2, 0.0, 0.16, 8, -6), (0.02, -0.1, 0.22, -4, 5),
                              (0.24, 0.05, 0.14, -12, 10)):
        box(M.Paper, (0.05, 0.95, 0.56), (x, fy + 0.08 + y, z0 + z),
            rot=(0, rad(tilt), rad(rz)), bevel=0.012)
    box(M.Paper, (0.62, 0.42, 0.045), (0.05, fy - 0.5, z0 + 0.075), rot=(0, 0, rad(14)),
        bevel=0.01)
    cyl(M.Seal, 0.06, 0.015, (0.05, fy - 0.5, z0 + 0.12), 10)
    # flag
    box(M.Flag, (0.05, 0.07, 0.62), (r + 0.03, cy - 0.15, z0 + 0.3), bevel=0.01)
    box(M.Flag, (0.05, 0.42, 0.26), (r + 0.03, cy + 0.03, z0 + 0.92), bevel=0.01)
    cyl(M.Metal, 0.06, 0.05, (r, cy - 0.15, z0 + 0.36), 8, axis="x")
    # envelope floating above
    with at((0, cy - 0.15, 3.02), -22):
        box(M.Paper, (1.0, 0.07, 0.64), (0, 0, 0), bevel=0.01, rot=(rad(-8), 0, 0))
        prism(M.Paper, [(-0.47, 0.61), (0.47, 0.61), (0.03, 0.28), (-0.03, 0.28)], 0.02, "xz",
              at=(0, -0.045, 0), bevel=0.005)
        lathe(M.Seal, [(0.09, 0), (0.09, 0.02), (0.06, 0.03), (0, 0.03)], 12, (0, -0.05, 0.31),
              "y", rot=(0, 0, pi))
    return finish("mark_lead")


def mark_estimating():
    """Estimating: a surveyor's tripod, a drafting table with blueprints, a giant ruler."""
    M = mats("Accent", "Wood", "Trim", "Metal", "Paper", "Ink", "Glass", "Stone")
    # giant upright ruler at the back
    rx, ry = -0.5, 0.72
    box(M.Stone, (0.8, 0.44, 0.16), (rx, ry, 0), bevel=0.03)
    box(M.Accent, (0.44, 0.1, 3.4), (rx, ry, 0.16), bevel=0.02)
    for i in range(1, 17):
        w = 0.24 if i % 5 == 0 else (0.17 if i % 5 == 0 else 0.12)
        for sy in (-1, 1):
            box(M.Ink, (w, 0.02, 0.035), (rx - sy * (0.22 - w / 2), ry + sy * 0.052, 0.14 + i * 0.2),
                bevel=0)
    # drafting table, top tilted towards the front
    tx, ty, tz, th = -0.48, -0.5, 1.25, rad(20)

    def P(u, v, n=0.0):                       # point on the tilted top
        return (tx + u, ty + v * cos(th) - n * sin(th), tz + v * sin(th) + n * cos(th))

    box(M.Wood, (1.4, 0.95, 0.07), P(0, 0), rot=(th, 0, 0), c=True, bevel=0.02)
    for sx in (-1, 1):
        box(M.Trim, (0.09, 0.09, 1.1), (tx + sx * 0.58, ty - 0.33, 0), bevel=0.02)
        box(M.Trim, (0.09, 0.09, 1.34), (tx + sx * 0.58, ty + 0.33, 0), bevel=0.02)
        box(M.Trim, (0.07, 0.66, 0.07), (tx + sx * 0.58, ty, 0.4), bevel=0.01)
    box(M.Trim, (1.16, 0.07, 0.07), (tx, ty + 0.33, 0.4), bevel=0.01)
    box(M.Trim, (1.4, 0.05, 0.06), P(0, -0.46, 0.05), rot=(th, 0, 0), c=True, bevel=0.01)
    # blueprint sheet with a little plan drawn on it
    box(M.Accent, (1.02, 0.62, 0.02), P(-0.1, -0.08, 0.045), rot=(th, 0, 0), c=True, bevel=0)
    for u, v, lu, lv in ((-0.1, 0.12, 0.6, 0.025), (-0.1, -0.28, 0.6, 0.025),
                         (-0.4, -0.08, 0.025, 0.4), (0.2, -0.08, 0.025, 0.4),
                         (-0.02, -0.08, 0.025, 0.4), (-0.21, -0.08, 0.38, 0.025)):
        box(M.Paper, (lu, lv, 0.012), P(u, v, 0.058), rot=(th, 0, 0), c=True, bevel=0)
    # rolled blueprints
    c = P(0, 0.34, 0.125)
    cyl(M.Accent, 0.09, 1.2, (c[0] - 0.6, c[1], c[2]), 10, axis="x")
    cyl(M.Paper, 0.06, 1.24, (c[0] - 0.62, c[1], c[2]), 10, axis="x")
    beam(M.Accent, (tx + 0.82, ty + 0.2, 0), (tx + 0.74, ty + 0.44, 1.5), 0.16, round=True, segs=10)
    beam(M.Paper, (tx + 0.82, ty + 0.2, 0), (tx + 0.737, ty + 0.449, 1.53), 0.1, round=True, segs=10)
    # surveyor's tripod and level
    cx, cyy, top = 0.68, -0.25, 1.55
    for a in (90, 210, 330):
        beam(M.Wood, (cx + 0.5 * cos(rad(a)), cyy + 0.5 * sin(rad(a)), 0),
             (cx + 0.05 * cos(rad(a)), cyy + 0.05 * sin(rad(a)), top), 0.08, 0.08, bevel=0.012)
    cyl(M.Metal, 0.15, 0.08, (cx, cyy, top - 0.02), 10, bevel=0.01)
    box(M.Ink, (0.24, 0.3, 0.26), (cx, cyy, top + 0.06), bevel=0.03)
    cyl(M.Metal, 0.085, 0.62, (cx, cyy + 0.31, top + 0.42), 10, axis="y", rot=(0, 0, pi))
    cyl(M.Glass, 0.065, 0.02, (cx, cyy - 0.31, top + 0.42), 10, axis="y", rot=(0, 0, pi))
    box(M.Metal, (0.1, 0.14, 0.1), (cx, cyy, top + 0.3), bevel=0.01)
    return finish("mark_estimating")


def mark_quoted():
    """Quoted: a billboard showing a quote sheet with a dollar sign, hourglass on top."""
    M = mats("Accent", "Wood", "Slate", "Paper", "Ink", "Gold", "Glass")
    W, H, z0, lx = 2.02, 1.6, 1.25, 0.68
    for sx in (-1, 1):
        box(M.Wood, (0.22, 1.0, 0.12), (sx * lx, 0.1, 0), bevel=0.03)
        box(M.Wood, (0.16, 0.16, z0 + H * 0.9), (sx * lx, 0.1, 0.1), bevel=0.03)
        beam(M.Wood, (sx * lx, 0.52, 0.1), (sx * lx, 0.16, 1.5), 0.1, 0.1)
    box(M.Wood, (2 * lx, 0.09, 0.12), (0, 0.1, 0.6), bevel=0.02)
    box(M.Slate, (W, 0.1, H), (0, -0.03, z0), bevel=0.02)
    box(M.Accent, (W + 0.28, 0.2, 0.14), (0, -0.04, z0 - 0.14), bevel=0.025)
    box(M.Accent, (W + 0.28, 0.2, 0.14), (0, -0.04, z0 + H), bevel=0.025)
    for sx in (-1, 1):
        box(M.Accent, (0.14, 0.2, H), (sx * (W / 2 + 0.07), -0.04, z0), bevel=0.025)
    # the quote: a sheet of paper with lines, and a dollar sign
    fy = -0.08
    with at((-0.4, fy, z0 + 0.14), 0):
        box(M.Paper, (1.02, 0.035, 1.32), (0, -0.0175, 0), bevel=0.008)
        box(M.Ink, (0.5, 0.012, 0.085), (-0.16, -0.04, 1.1), bevel=0)
        for i in range(6):
            box(M.Ink, (0.78 if i % 3 != 2 else 0.5, 0.012, 0.045),
                (0 if i % 3 != 2 else -0.14, -0.04, 0.9 - i * 0.14), bevel=0)
        box(M.Ink, (0.3, 0.012, 0.012), (0.24, -0.04, 0.1), bevel=0)
    with at((0.57, fy, z0 + 0.5), 0):
        pixels(M.Gold, GLYPH["$"], 0.092, 0.05, bevel=0.01)
    # hourglass on top
    zt = z0 + H + 0.14
    cyl(M.Wood, 0.24, 0.06, (0, -0.04, zt), 12, bevel=0.01)
    lathe(M.Glass, [(0.17, 0), (0.17, 0.06), (0.035, 0.29), (0.17, 0.52), (0.17, 0.58)], 12,
          (0, -0.04, zt + 0.06))
    lathe(M.Gold, [(0.175, 0), (0.175, 0.07), (0.1, 0.19)], 12, (0, -0.04, zt + 0.058))
    cyl(M.Wood, 0.24, 0.06, (0, -0.04, zt + 0.64), 12, bevel=0.01)
    for a in (30, 150, 270):
        cyl(M.Wood, 0.022, 0.6, (0.2 * cos(rad(a)), -0.04 + 0.2 * sin(rad(a)), zt + 0.05), 6)
    return finish("mark_quoted")


def mark_sold():
    """Sold: a stone gateway with a SOLD banner and a big gold key hanging under the arch."""
    M = mats("Accent", "Stone", "Trim", "Paper", "Gold", "Metal")
    px, zc, Ro, Ri, n = 0.84, 2.37, 1.07, 0.62, 12
    for sx in (-1, 1):
        box(M.Trim, (0.62, 0.62, 0.15), (sx * px, 0, 0), bevel=0.03)
        box(M.Stone, (0.46, 0.46, 2.1), (sx * px, 0, 0.15), bevel=0.03)
        box(M.Trim, (0.56, 0.56, 0.12), (sx * px, 0, 2.25), bevel=0.02)
    ring = [(Ro * cos(pi * i / n), Ro * sin(pi * i / n)) for i in range(n + 1)] + \
           [(Ri * cos(pi * i / n), Ri * sin(pi * i / n)) for i in range(n, -1, -1)]
    prism(M.Stone, ring, 0.42, "xz", at=(0, 0, zc), bevel=0.02)
    box(M.Trim, (0.26, 0.5, 0.5), (0, 0, zc + Ri - 0.02), bevel=0.03)
    # banner with raised letters, on the front and on the back
    for rz in (0, 180):
        with at((0, 0, 0), rz):
            prism(M.Accent, [(-1.17, 0), (1.17, 0), (1.05, 0.29), (1.17, 0.58), (-1.17, 0.58),
                             (-1.05, 0.29)], 0.08, "xz", at=(0, -0.33, 2.33), bevel=0.012)
            cell, gap = 0.076, 0.11
            step = 4 * cell + gap
            for i, ch in enumerate("SOLD"):
                with at(((i - 1.5) * step, -0.37, 2.33 + 0.1), 0):
                    pixels(M.Paper, GLYPH[ch], cell, 0.035)
    # the key, hanging from the keystone
    beam(M.Metal, (0, 0, zc + Ri), (0, 0, 2.2), 0.035, round=True, segs=6)
    lathe(M.Gold, [(0.19, -0.055), (0.33, -0.055), (0.33, 0.055), (0.19, 0.055)], 16,
          (0, 0, 1.9), "y", closed=True, bevel=0.012)
    box(M.Gold, (0.12, 0.11, 1.02), (0, 0, 0.58), bevel=0.02)
    box(M.Gold, (0.2, 0.13, 0.08), (0, 0, 1.5), bevel=0.02)
    box(M.Gold, (0.27, 0.11, 0.13), (0.17, 0, 0.58), bevel=0.02)
    box(M.Gold, (0.2, 0.11, 0.11), (0.14, 0, 0.82), bevel=0.02)
    return finish("mark_sold")


def _can(M, r, h, x, y, z, open_top=False, spin=0.0):
    cyl(M.Metal, r, h, (x, y, z), 18, bevel=0.02, spin=spin)
    for zz in (0.0, h - 0.07):
        cyl(M.Metal, r + 0.022, 0.07, (x, y, z + zz), 18, bevel=0.012, spin=spin)
    cyl(M.Paper, r + 0.008, h * 0.56, (x, y, z + h * 0.2), 18, spin=spin)
    cyl(M.Trim, r + 0.013, h * 0.1, (x, y, z + h * 0.43), 18, spin=spin)
    if not open_top:
        cyl(M.Metal, r - 0.07, 0.03, (x, y, z + h - 0.005), 18, bevel=0.01, spin=spin)


def mark_in_progress():
    """In progress: a stack of giant paint cans, dripping, with roller, brush and step ladder."""
    M = mats("Accent", "Metal", "Paper", "Trim", "Wood")
    r, h, cy = 0.48, 1.05, 0.3
    _can(M, r, h, -0.68, cy, 0)
    _can(M, r, h, 0.3, cy, 0, spin=0.4)
    _can(M, r, h, -0.19, cy, h, spin=0.2)
    rt, ht, tx, zt = 0.42, 0.9, -0.19, 2 * h
    _can(M, rt, ht, tx, cy, zt, open_top=True)
    top = zt + ht
    # paint brimming over, and drips down the sides
    lathe(M.Accent, [(rt + 0.04, -0.035), (rt + 0.04, 0.02), (rt * 0.7, 0.055), (0, 0.065)], 18,
          (tx, cy, top))
    for a, L, w in ((-75, 0.42, 0.13), (-38, 0.78, 0.15), (-5, 0.3, 0.11), (30, 0.6, 0.14),
                    (72, 0.36, 0.12), (130, 0.55, 0.14), (185, 0.3, 0.12), (235, 0.66, 0.14)):
        with at((tx, cy, top), a):
            box(M.Accent, (w, 0.06, L), (0, -(rt + 0.03), -L), bevel=0.02)
            ball(M.Accent, w * 0.62, (0, -(rt + 0.03), -L), sub=1, scale=(1, 0.5, 1.15))
    # wire handle
    arc = [((rt + 0.03) * cos(pi * i / 10), 0.52 * sin(pi * i / 10)) for i in range(11)] + \
          [((rt - 0.005) * cos(pi * i / 10), 0.485 * sin(pi * i / 10)) for i in range(10, -1, -1)]
    prism(M.Metal, arc, 0.035, "xz", at=(tx, cy, top - 0.1))
    # roller leaning on the left can
    beam(M.Wood, (-0.98, -0.95, 0), (-0.82, -0.3, 1.45), 0.075, round=True, segs=8)
    beam(M.Metal, (-0.82, -0.3, 1.45), (-0.78, -0.2, 1.74), 0.035, round=True, segs=6)
    beam(M.Metal, (-0.78, -0.2, 1.74), (-0.44, -0.2, 1.74), 0.035, round=True, segs=6)
    cyl(M.Accent, 0.13, 0.62, (-1.1, -0.2, 1.74), 12, axis="x", bevel=0.02)
    # brush leaning on the left can, bristles up
    p0, p1 = Vector((-0.42, -0.95, 0)), Vector((-0.5, -0.2, 1.45))
    d = (p1 - p0).normalized()
    beam(M.Wood, p0, p0 + d * 0.62, 0.1, 0.06, bevel=0.015)
    beam(M.Metal, p0 + d * 0.6, p0 + d * 0.8, 0.3, 0.085, bevel=0.01)
    beam(M.Trim, p0 + d * 0.8, p0 + d * 1.2, 0.29, 0.075, bevel=0.01)
    beam(M.Accent, p0 + d * 1.12, p0 + d * 1.36, 0.3, 0.085, bevel=0.02)
    # step ladder
    lx, fy, by, ay, lh = 0.84, -1.15, -0.38, -0.78, 2.0
    for sx in (-1, 1):
        beam(M.Wood, (lx + sx * 0.3, fy, 0), (lx + sx * 0.25, ay, lh), 0.07, 0.045, bevel=0.008)
        beam(M.Wood, (lx + sx * 0.3, by, 0), (lx + sx * 0.25, ay, lh), 0.06, 0.04, bevel=0.008)
        beam(M.Metal, (lx + sx * 0.29, fy + 0.19, 0.95), (lx + sx * 0.29, by - 0.2, 0.95), 0.025,
             round=True, segs=6)
    for i in range(5):
        z = 0.34 + i * 0.34
        box(M.Wood, (0.58 - 0.02 * i, 0.17, 0.04), (lx, fy + (ay - fy) * z / lh, z), bevel=0.008)
    box(M.Wood, (0.62, 0.24, 0.06), (lx, ay, lh - 0.03), bevel=0.012)
    box(M.Wood, (0.5, 0.04, 0.06), (lx, by + (ay - by) * 0.3, 0.6 - 0.03), bevel=0.008)
    return finish("mark_in_progress")


def mark_complete():
    """Complete: a tall post with a big rosette ribbon, a check mark, and a gold star on top."""
    M = mats("Accent", "Stone", "Trim", "Paper", "Gold")
    zc = 2.62
    box(M.Stone, (1.1, 1.1, 0.18), (0, 0, 0), bevel=0.03)
    box(M.Stone, (0.76, 0.76, 0.17), (0, 0, 0.18), bevel=0.03)
    cyl(M.Trim, 0.14, 0.12, (0, 0, 0.35), 10, bevel=0.015)
    cyl(M.Trim, 0.1, 2.5, (0, 0.03, 0.45), 10, r2=0.08)
    # ribbon tails, then the pleated rosette
    for sx in (-1, 1):
        prism(M.Accent, [(sx * 0.04, -0.4), (sx * 0.4, -0.4), (sx * 0.72, -1.5), (sx * 0.5, -1.36),
                         (sx * 0.34, -1.56)], 0.06, "xz", at=(0, -0.06 - 0.02 * sx, zc), bevel=0.012)
    n = 16
    pleat = [((0.8 if i % 2 == 0 else 0.69) * cos(pi * i / n), (0.8 if i % 2 == 0 else 0.69) * sin(pi * i / n))
             for i in range(2 * n)]
    prism(M.Accent, pleat, 0.14, "xz", at=(0, -0.08, zc), bevel=0.012)
    prism(M.Accent, [(a * 0.8, b * 0.8) for a, b in pleat[1:] + pleat[:1]], 0.2, "xz",
          at=(0, -0.08, zc), bevel=0.012)
    lathe(M.Paper, [(0.5, 0), (0.5, 0.25), (0.46, 0.27), (0.46, -0.02)], 20, (0, -0.205, zc), "y",
          closed=True)
    lathe(M.Paper, [(0.46, 0.0), (0.46, 0.25)], 20, (0, -0.2, zc), "y")
    check = [(-0.3, 0.0), (-0.19, 0.11), (-0.07, -0.01), (0.2, 0.26), (0.31, 0.15), (-0.07, -0.23)]
    prism(M.Gold, check, 0.31, "xz", at=(0, -0.08, zc), bevel=0.012)
    # gold star on top
    cyl(M.Trim, 0.07, 0.25, (0, 0.0, zc + 0.72), 8)
    prism(M.Gold, _star(0.44, 0.19), 0.14, "xz", at=(0, 0, zc + 1.25), bevel=0.02)
    return finish("mark_complete")


def mark_closed():
    """Finished and paid: a little bank with columns, a vault door, and a gold coin on the roof."""
    M = mats("Accent", "Stone", "Trim", "Gold", "Metal", "Slate")
    box(M.Stone, (2.3, 2.14, 0.14), (0, 0, 0), bevel=0.02)
    box(M.Stone, (2.12, 1.96, 0.14), (0, 0.04, 0.14), bevel=0.02)
    fy = -0.4
    box(M.Stone, (1.8, 1.32, 1.72), (0, fy + 0.66, 0.28), bevel=0.03)
    for x in (-0.8, -0.27, 0.27, 0.8):
        box(M.Trim, (0.3, 0.3, 0.1), (x, -0.72, 0.28), bevel=0.02)
        cyl(M.Stone, 0.115, 1.5, (x, -0.72, 0.38), 10, r2=0.1)
        box(M.Trim, (0.3, 0.3, 0.1), (x, -0.72, 1.88), bevel=0.02)
    box(M.Stone, (2.06, 1.9, 0.24), (0, 0.04, 1.98), bevel=0.02)
    box(M.Trim, (2.14, 1.98, 0.08), (0, 0.04, 2.2), bevel=0.015)
    gable_body(M.Stone, 2.06, 1.84, 0.02, 0.55, 2.26, "y", (0, 0.04))
    gable_roof(M.Accent, 2.06, 1.9, 0.55, 2.28, "y", eave=0.12, gable=0.06, t=0.12,
               center=(0, 0.04))
    lathe(M.Gold, [(0.15, 0), (0.15, 0.04), (0, 0.04)], 12, (0, 0.04 - 0.92, 2.5), "y",
          rot=(0, 0, pi))
    # vault door
    lathe(M.Metal, [(0.6, 0), (0.6, 0.05), (0, 0.05)], 20, (0, fy, 1.07), "y", rot=(0, 0, pi))
    lathe(M.Accent, [(0.5, 0), (0.5, 0.1), (0.43, 0.14), (0, 0.14)], 20, (0, fy, 1.07), "y",
          rot=(0, 0, pi))
    lathe(M.Metal, [(0.25, 0), (0.31, 0), (0.31, 0.045), (0.25, 0.045)], 16, (0, fy - 0.2, 1.07),
          "y", closed=True)
    for a in (0, 60, 120):
        box(M.Metal, (0.56, 0.035, 0.05), (0, fy - 0.2, 1.07), rot=(0, rad(a), 0), c=True, bevel=0)
    cyl(M.Metal, 0.085, 0.1, (0, fy - 0.14, 1.07), 10, axis="y", rot=(0, 0, pi))
    for i in range(3):
        box(M.Metal, (0.09, 0.05, 0.14), (0.6, fy - 0.03, 0.8 + i * 0.27), bevel=0.012)
    # barred side windows
    for sx in (-1, 1):
        box(M.Slate, (0.04, 0.6, 0.75), (sx * 0.9, fy + 0.72, 0.85), bevel=0)
        for k in (-0.18, 0, 0.18):
            box(M.Metal, (0.06, 0.04, 0.75), (sx * 0.91, fy + 0.72 + k, 0.85), bevel=0)
        box(M.Trim, (0.1, 0.72, 0.07), (sx * 0.91, fy + 0.72, 0.78), bevel=0.012)
    # the coin on the roof
    R, t, zr = 0.52, 0.07, 2.28 + 0.55 + 0.1
    box(M.Trim, (0.5, 0.34, 0.14), (0, 0.04, zr - 0.06), bevel=0.02)
    prof = [(0, -t + 0.02), (R - 0.12, -t + 0.02), (R - 0.1, -t), (R - 0.02, -t), (R, -t + 0.02),
            (R, t - 0.02), (R - 0.02, t), (R - 0.1, t), (R - 0.12, t - 0.02), (0, t - 0.02)]
    lathe(M.Gold, prof, 24, (0, 0.04, zr + R), "y")
    for rz in (0, 180):
        with at((0, 0.04, 0), rz):
            with at((0, -(t - 0.02), zr + R - 0.224), 0):
                pixels(M.Gold, GLYPH["$"], 0.064, 0.018)
    return finish("mark_closed")


BUILD = {"mark_lead": mark_lead, "mark_estimating": mark_estimating, "mark_quoted": mark_quoted,
         "mark_sold": mark_sold, "mark_in_progress": mark_in_progress,
         "mark_complete": mark_complete, "mark_closed": mark_closed}
