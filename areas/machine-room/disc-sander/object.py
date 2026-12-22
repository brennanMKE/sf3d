"""Inches throughout. The front, where the operator stands, faces -y."""
from lib.kit import *


def rod(d, length, x, y, z, axis):
    """Round bar through (x, y, z), running from there along +x or +y."""
    turn = Rot(0, 90, 0) if axis == "x" else Rot(-90, 0, 0)
    return Pos(x * IN, y * IN, z * IN) * turn * Cylinder(d / 2 * IN, length * IN, align=(Align.CENTER, Align.CENTER, Align.MIN))


def post(d, h, x, y, z):
    return cylinder(d * IN, h * IN, x * IN, y * IN, z * IN)


def block(w, d, h, x, y, z):
    """Box in inches with its low left front corner at (x, y, z)."""
    return box(w * IN, d * IN, h * IN, (x + w / 2) * IN, (y + d / 2) * IN, z * IN)



def build():
    """Part name -> (shape, colour). A 12 in disc with a tilting table in front of it."""
    return {
        "base": (block(15, 13, 3, -7.5, -5.5, 0), "#8f969c"),
        "motor": (group([rod(7, 8, 0, -0.5, 7, "y"), block(4, 4, 3, -8, 1, 3)]), "#2f6350"),
        "guard": (rod(12.8, 1, 0, -0.5, 7, "y") - block(14, 2, 14, -7, -1, -8), "#c4c8cb"),
        "disc": (rod(12, 1, 0, -1.5, 7, "y"), "#b07a4f"),
        "table": (block(17, 6, 0.5, -8.5, -7.5, 6), "#c4c8cb"),
    }
