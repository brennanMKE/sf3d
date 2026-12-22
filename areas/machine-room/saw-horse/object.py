"""Inches throughout. The front faces -y; the two halves of the top meet across the middle."""
from math import atan2, degrees, hypot

from lib.kit import *

W, D, H, TOP = 31, 25, 32, 2.5


def block(w, d, h, x, y, z):
    """Box in inches, centred on (x, y), base at z."""
    return box(w * IN, d * IN, h * IN, x * IN, y * IN, z * IN)


def strut(x0, z0, x1, z1, y, wide, deep):
    """Straight bar from (x0, z0) up to (x1, z1), in the plane at y."""
    dx, dz = x1 - x0, z1 - z0
    turn = Rot(0, degrees(atan2(dx, dz)), 0)
    return Pos((x0 + x1) / 2 * IN, y * IN, (z0 + z1) / 2 * IN) * turn * Box(wide * IN, deep * IN, hypot(dx, dz) * IN)


def build():
    """Part name -> (shape, colour)."""
    under = H - TOP
    floor = box(60 * IN, 60 * IN, 10 * IN, z=-10 * IN)
    legs = [strut(s * 9.5, -1, s * 1.6, under + 0.5, y, 2.2, 1.6) - floor for s in (-1, 1) for y in (-10, 10)]
    top = [block(W / 2 - 0.1, D, TOP, s * W / 4, 0, under) for s in (-1, 1)]
    tracks = [block(1.1, D, 0.06, s * 8.2, 0, H - 0.05) for s in (-1, 1)]
    braces = [strut(s * 5.2, 16, s * 10, under, y, 0.5, 0.4) for s in (-1, 1) for y in (-8.8, 8.8)]
    holes = [cylinder(0.45 * IN, 0.05 * IN, s * x * IN, y * IN, H * IN) for s in (-1, 1) for x in (4.5, 12) for y in (-8, 0, 8)]
    return {
        "top": (group(top), "#25272a"),
        "legs": (group(legs), "#1c1d1f"),
        "tray": (block(12.6, 20, 1, 0, 0, 9), "#25272a"),
        "tracks": (group(tracks + braces), "#b4b9be"),
        "holes": (group(holes), "#0d0e0f"),
        "latches": (group([block(1.6, 0.8, 1, s * 8.5, -9.4, 25) for s in (-1, 1)]), "#e8641c"),
    }
