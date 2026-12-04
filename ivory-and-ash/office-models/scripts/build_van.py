"""van: a painter's work van, about 1.6 x 3.4 x 1.9 m, ladder on the roof rack."""
from lib import *


def van():
    M = mats("Body", "Stripe", "Glass", "Tyre", "Metal")
    bw = 1.46
    # body: side outline (y, z), front at -y
    side = [(-1.66, 0.32), (-1.68, 0.72), (-1.50, 1.02), (-1.02, 1.08), (-0.60, 1.68),
            (1.64, 1.70), (1.66, 0.32)]
    prism(M.Body, side, bw, "yz", bevel=0.06)
    # glass
    a = math.atan2(0.60, 0.42)
    box(M.Glass, (bw - 0.24, 0.58, 0.05), (0, -0.81, 1.38), rot=(a, 0, 0), c=True, bevel=0.01)
    prism(M.Glass, [(-0.89, 1.14), (-0.25, 1.14), (-0.25, 1.55), (-0.60, 1.55)], bw + 0.02, "yz")
    for sx in (-1, 1):
        box(M.Glass, (0.5, 0.03, 0.36), (sx * 0.32, 1.652, 1.14), bevel=0.008)
        box(M.Glass, (0.26, 0.04, 0.13), (sx * 0.5, -1.675, 0.5), bevel=0.01)   # headlights
        box(M.Body, (0.07, 0.09, 0.15), (sx * (bw / 2 + 0.03), -0.98, 1.12), bevel=0.015)
        box(M.Metal, (0.02, 0.08, 0.03), (sx * (bw / 2 + 0.012), 0.05, 1.0), bevel=0)  # handles
    # stripe (one bar through the body shows on both sides) and rear band
    box(M.Stripe, (bw + 0.02, 3.02, 0.17), (0, 0.06, 0.76), bevel=0)
    box(M.Stripe, (bw - 0.2, 0.02, 0.17), (0, 1.655, 0.76), bevel=0)
    # grille, bumpers, rear door line and handle
    box(M.Metal, (0.6, 0.03, 0.13), (0, -1.675, 0.5), bevel=0.01)
    for y in (-1.67, 1.67):
        box(M.Metal, (bw + 0.02, 0.12, 0.15), (0, y, 0.3), bevel=0.03)
    box(M.Metal, (0.02, 0.02, 1.2), (0, 1.655, 0.42), bevel=0)
    box(M.Metal, (0.1, 0.03, 0.03), (0.08, 1.665, 1.0), bevel=0)
    # wheels: dark wells through the body, tyres, hubs
    for y in (-1.02, 1.0):
        cyl(M.Tyre, 0.39, bw + 0.012, (-bw / 2 - 0.006, y, 0.34), 16, axis="x")
        for sx in (-1, 1):
            cyl(M.Tyre, 0.31, 0.22, (sx * 0.56, y, 0.31), 16, axis="x", bevel=0.03,
                rot=(0, 0, 0 if sx > 0 else math.pi))
            cyl(M.Metal, 0.17, 0.02, (sx * 0.775, y, 0.31), 12, axis="x",
                rot=(0, 0, 0 if sx > 0 else math.pi))
    # roof rack
    for y in (-0.25, 1.25):
        box(M.Metal, (1.3, 0.05, 0.04), (0, y, 1.76), bevel=0.008)
        for sx in (-1, 1):
            box(M.Metal, (0.05, 0.05, 0.08), (sx * 0.6, y, 1.69), bevel=0)
    for sx in (-1, 1):
        box(M.Metal, (0.04, 1.9, 0.04), (sx * 0.63, 0.5, 1.76), bevel=0.008)
    # ladder lying on the rack
    lx = -0.12
    for sx in (-1, 1):
        box(M.Metal, (0.045, 2.3, 0.06), (lx + sx * 0.2, 0.42, 1.8), bevel=0.008)
    for i in range(8):
        box(M.Metal, (0.4, 0.035, 0.03), (lx, -0.58 + i * 0.285, 1.815), bevel=0)
    return finish("van")


BUILD = {"van": van}
