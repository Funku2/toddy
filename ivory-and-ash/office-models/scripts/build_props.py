"""Small props: trees, mailbox, street lamp, envelope, coin, cloud."""
from lib import *


def tree_a():
    """Conifer, 4.2 m."""
    M = mats("Trunk", Leaf="#4F7458")
    cyl(M.Trunk, 0.17, 0.95, (0, 0, 0), 8, r2=0.12)
    for i, (r, h, z) in enumerate(((1.15, 1.45, 0.7), (0.95, 1.3, 1.5), (0.72, 1.15, 2.3),
                                   (0.48, 1.0, 3.2))):
        lathe(M.Leaf, [(0, -0.12), (r, 0), (0.02, h)], 8, (0, 0, z), spin=i * 0.39)
    return finish("tree_a")


def tree_b():
    """Round leafy tree, 3.6 m."""
    M = mats("Trunk", Leaf="#7FA36B")
    cyl(M.Trunk, 0.19, 1.7, (0, 0, 0), 8, r2=0.12)
    beam(M.Trunk, (0, 0, 1.15), (0.5, 0.1, 1.85), 0.13, round=True, segs=6)
    beam(M.Trunk, (0, 0, 1.3), (-0.45, -0.15, 1.9), 0.11, round=True, segs=6)
    for r, p, rz in ((1.05, (0, 0, 2.5), 0.0), (0.74, (0.72, 0.2, 2.12), 0.7),
                     (0.7, (-0.68, -0.25, 2.18), 1.3), (0.62, (0.1, 0.62, 2.95), 2.1),
                     (0.6, (-0.12, -0.6, 2.8), 2.9)):
        ball(M.Leaf, r, p, sub=2, rot=(0.3 * rz, 0.2, rz))
    return finish("tree_b")


def mailbox():
    """Post mailbox, 1.1 m; the door faces the front."""
    M = mats("Post", "Box", Flag="#B5573F")
    box(M.Post, (0.11, 0.11, 0.86), (0, 0, 0))
    box(M.Post, (0.2, 0.42, 0.04), (0, 0, 0.83), bevel=0.01)
    beam(M.Post, (0, 0.05, 0.5), (0, 0.19, 0.83), 0.06, 0.06)
    r, s, n = 0.125, 0.11, 8
    arch = [(-r, 0), (r, 0), (r, s)] + \
           [(r * math.cos(math.pi * i / n), s + r * math.sin(math.pi * i / n)) for i in range(1, n)] + \
           [(-r, s)]
    prism(M.Box, arch, 0.5, "xz", at=(0, 0, 0.87), bevel=0.012)
    prism(M.Box, [(a * 1.07, b * 1.04) for a, b in arch], 0.03, "xz", at=(0, -0.25, 0.865))
    ball(M.Post, 0.022, (0, -0.275, 1.0), sub=1)
    # flag on the right side, raised
    box(M.Flag, (0.015, 0.025, 0.15), (r + 0.012, -0.08, 0.93), bevel=0)
    box(M.Flag, (0.015, 0.12, 0.075), (r + 0.012, -0.03, 1.08), bevel=0)
    cyl(M.Flag, 0.022, 0.02, (r, -0.08, 0.945), 8, axis="x")
    return finish("mailbox")


def lamp():
    """Street lamp, 3.2 m, lantern on top."""
    M = mats("Light", Metal="#3D3A37")
    lathe(M.Metal, [(0.17, 0), (0.17, 0.2), (0.11, 0.26), (0.11, 0.4), (0.06, 0.46)], 8,
          bevel=0.012)
    cyl(M.Metal, 0.055, 2.14, (0, 0, 0.44), 8, r2=0.04)
    lathe(M.Metal, [(0.04, 0), (0.15, 0.05), (0.15, 0.09)], 6, (0, 0, 2.53))
    lathe(M.Light, [(0.12, 0), (0.2, 0.36)], 6, (0, 0, 2.62))
    for i in range(6):                                   # lantern cage bars
        a = math.pi / 3 * i
        beam(M.Metal, (0.125 * math.cos(a), 0.125 * math.sin(a), 2.62),
             (0.205 * math.cos(a), 0.205 * math.sin(a), 2.98), 0.022, 0.022)
    lathe(M.Metal, [(0.27, 0), (0.27, 0.03), (0.06, 0.15), (0.03, 0.19)], 6, (0, 0, 2.98))
    ball(M.Metal, 0.04, (0, 0, 3.16), sub=1)
    return finish("lamp")


def envelope():
    """Sealed envelope standing on its long edge, 0.95 x 0.07 x 0.62; flap and seal face front."""
    M = mats("Paper", "Seal")
    box(M.Paper, (0.95, 0.05, 0.62), (0, 0, 0), bevel=0.008)
    prism(M.Paper, [(-0.455, 0.60), (0.455, 0.60), (0.03, 0.27), (-0.03, 0.27)], 0.012, "xz",
          at=(0, -0.031, 0), bevel=0.004)
    prism(M.Paper, [(-0.455, 0.02), (0.455, 0.02), (0.455, 0.05), (0, 0.33), (-0.455, 0.05)],
          0.006, "xz", at=(0, -0.028, 0))
    lathe(M.Seal, [(0.085, 0), (0.085, 0.012), (0.06, 0.02), (0.0, 0.02)], 12,
          (0, -0.037, 0.3), "y", rot=(0, 0, math.pi))
    return finish("envelope")


def coin():
    """Coin standing on its rim, radius 0.62, 0.17 thick; faces point front and back."""
    M = mats("Coin")
    R, t = 0.62, 0.085
    prof = [(0, -t + 0.02), (0.49, -t + 0.02), (0.51, -t), (R - 0.02, -t), (R, -t + 0.02),
            (R, t - 0.02), (R - 0.02, t), (0.51, t), (0.49, t - 0.02), (0, t - 0.02)]
    lathe(M.Coin, prof, 28, (0, 0, R), "y")
    star = []
    for i in range(10):
        a = math.pi / 2 + math.pi * i / 5
        r = 0.27 if i % 2 == 0 else 0.115
        star.append((r * math.cos(a), R + r * math.sin(a)))
    prism(M.Coin, star, 2 * t - 0.012, "xz")
    return finish("coin")


def cloud():
    """Soft puffy cloud, about 6 m wide."""
    M = mats("Cloud")
    for r, p, sub in ((1.25, (0, 0, 1.1), 3), (1.0, (-1.35, 0.1, 0.9), 3),
                      (0.95, (1.4, -0.05, 0.9), 3), (0.72, (-2.3, 0, 0.68), 2),
                      (0.74, (2.3, 0.05, 0.7), 2), (0.85, (0.55, 0.3, 1.65), 3),
                      (0.7, (-0.6, -0.35, 1.5), 2), (0.8, (0.3, -0.55, 0.75), 2)):
        ball(M.Cloud, r, p, sub=sub, scale=(1, 0.9, 0.82), smooth=True)
    return finish("cloud")


BUILD = {"tree_a": tree_a, "tree_b": tree_b, "mailbox": mailbox, "lamp": lamp,
         "envelope": envelope, "coin": coin, "cloud": cloud}
