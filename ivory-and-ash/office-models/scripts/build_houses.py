"""house_a / house_b / house_c: three small family houses, about 3.6 x 3.1 x 3.4 m."""
from lib import *


def _mats():
    return mats("Wall", "Roof", "Trim", "Door", "Window")


def house_a():
    """Side-gabled cottage with an offset front porch."""
    M = _mats()
    base, cy, fy = 0.15, 0.25, -0.85
    box(M.Roof, (3.3, 2.3, base), (0, cy, 0))
    gable_body(M.Wall, 2.2, 3.2, 1.95, 0.95, base, "x", (0, cy))
    gable_roof(M.Roof, 2.2, 3.2, 0.95, base + 1.95, "x", eave=0.2, gable=0.2, center=(0, cy))
    # front
    with at((-0.75, fy, base)):
        door(M, 0.62, 1.4)
    with at((0.72, fy, base + 0.72)):
        window(M, 0.95, 0.85, shutters=True)
    # sides and back
    for sx, rz in ((1, 90), (-1, -90)):
        with at((sx * 1.6, cy, base + 0.72), rz):
            window(M, 0.75, 0.85)
        with at((sx * 1.6, cy, base + 2.08), rz):
            window(M, 0.36, 0.36, bars=(0, 0), sill=False)
    for x in (-0.8, 0.8):
        with at((x, 1.35, base + 0.72), 180):
            window(M, 0.7, 0.85)
    # porch
    box(M.Trim, (1.5, 0.6, base), (-0.75, fy - 0.3, 0))
    box(M.Trim, (1.05, 0.22, 0.08), (-0.75, fy - 0.68, 0))
    for x in (-1.4, -0.1):
        box(M.Trim, (0.09, 0.09, 1.5), (x, fy - 0.53, base))
    box(M.Trim, (1.5, 0.08, 0.09), (-0.75, fy - 0.53, base + 1.5))
    prism(M.Roof, [(fy, 1.88), (fy - 0.7, 1.68), (fy - 0.7, 1.77), (fy, 1.97)], 1.7, "yz",
          at=(-0.75, 0, 0), bevel=0.015)
    # chimney
    box(M.Trim, (0.42, 0.42, 1.15), (0.85, 0.6, 2.18))
    box(M.Roof, (0.52, 0.52, 0.07), (0.85, 0.6, 3.33))
    return finish("house_a")


def house_b():
    """Cross-gabled house: a front-facing wing on the left, porch on the right."""
    M = _mats()
    base, wall = 0.15, 1.9
    my, mfy = 0.5, -0.45                      # main block centre / front wall
    wx, wfy = -0.75, -1.35                    # wing centre x / front wall
    box(M.Roof, (3.2, 2.0, base), (0, my, 0))
    box(M.Roof, (1.7, 1.0, base), (wx, wfy + 0.45, 0))
    gable_body(M.Wall, 1.9, 3.1, wall, 0.9, base, "x", (0, my))
    gable_body(M.Wall, 1.6, 1.75, wall, 0.75, base, "y", (wx, wfy + 0.875))
    gable_roof(M.Roof, 1.9, 3.1, 0.9, base + wall, "x", eave=0.18, gable=0.15, center=(0, my))
    gable_roof(M.Roof, 1.6, 1.6, 0.75, base + wall, "y", eave=0.15, gable=0.15,
               center=(wx, -0.55))
    # wing front
    with at((wx, wfy, base + 0.7)):
        window(M, 0.9, 0.9, shutters=True)
    with at((wx, wfy, base + 2.0)):
        window(M, 0.3, 0.3, bars=(0, 0), sill=False)
    # main front: door under a lean-to porch
    with at((0.8, mfy, base)):
        door(M, 0.62, 1.4)
    box(M.Trim, (1.5, 0.6, base), (0.8, mfy - 0.3, 0))
    box(M.Trim, (1.0, 0.22, 0.08), (0.8, mfy - 0.68, 0))
    box(M.Trim, (0.09, 0.09, 1.52), (1.46, mfy - 0.52, base))
    box(M.Trim, (1.5, 0.08, 0.09), (0.8, mfy - 0.52, base + 1.5))
    prism(M.Roof, [(mfy, 1.9), (mfy - 0.72, 1.7), (mfy - 0.72, 1.79), (mfy, 1.99)], 1.62, "yz",
          at=(0.86, 0, 0), bevel=0.015)
    # left side, back
    for y in (-0.55, 0.75):
        with at((-1.55, y, base + 0.7), -90):
            window(M, 0.65, 0.9)
    for x in (-0.8, 0.8):
        with at((x, 1.45, base + 0.7), 180):
            window(M, 0.7, 0.9)
    with at((1.55, 1.05, base + 0.8), 90):
        window(M, 0.45, 0.75, bars=(0, 1))
    # outside chimney on the right gable
    box(M.Trim, (0.3, 0.55, 3.33), (1.66, 0.42, 0))
    box(M.Trim, (0.36, 0.75, 1.3), (1.66, 0.42, 0))
    box(M.Roof, (0.38, 0.63, 0.07), (1.66, 0.42, 3.33))
    return finish("house_b")


def house_c():
    """Hip-roofed bungalow with a centred portico and a dormer."""
    M = _mats()
    base, cy, fy, wall = 0.2, 0.15, -1.0, 1.85
    box(M.Roof, (3.1, 2.4, base), (0, cy, 0))
    box(M.Wall, (3.0, 2.3, wall), (0, cy, base))
    hip_roof(M.Roof, 1.8, 1.4, 1.05, base + wall, (0, cy))
    # portico
    with at((0, fy, base)):
        door(M, 0.64, 1.4)
    box(M.Trim, (1.2, 0.55, base), (0, fy - 0.275, 0))
    box(M.Trim, (0.95, 0.2, 0.1), (0, fy - 0.64, 0))
    for sx in (-1, 1):
        box(M.Trim, (0.09, 0.09, 1.45), (sx * 0.5, fy - 0.45, base))
    gable_body(M.Wall, 1.15, 0.5, 0.1, 0.38, base + 1.45, "y", (0, fy - 0.26), bevel=0.01)
    gable_roof(M.Roof, 1.15, 0.5, 0.38, base + 1.55, "y", eave=0.1, gable=0.05, t=0.09,
               center=(0, fy - 0.27))
    # windows
    for sx in (-1, 1):
        with at((sx * 1.0, fy, base + 0.68)):
            window(M, 0.7, 0.9)
        with at((sx * 1.5, cy, base + 0.68), sx * 90):
            window(M, 0.8, 0.9, shutters=True)
        with at((sx * 0.8, cy + 1.15, base + 0.68), 180):
            window(M, 0.7, 0.9)
    # dormer
    gable_body(M.Wall, 0.62, 0.9, 0.45, 0.25, 2.3, "y", (0, -0.4), bevel=0.01)
    gable_roof(M.Roof, 0.62, 0.9, 0.25, 2.75, "y", eave=0.08, gable=0.06, t=0.07,
               center=(0, -0.4))
    with at((0, -0.85, 2.47)):
        window(M, 0.34, 0.26, bars=(1, 0), sill=False, f=0.05)
    # chimney
    box(M.Trim, (0.4, 0.4, 1.0), (1.0, 0.35, 2.33))
    box(M.Roof, (0.5, 0.5, 0.07), (1.0, 0.35, 3.33))
    return finish("house_c")


BUILD = {"house_a": house_a, "house_b": house_b, "house_c": house_c}
