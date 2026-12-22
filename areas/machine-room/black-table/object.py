"""Inches throughout. The front, with the WEN label, faces -y."""
from lib.kit import *

W, D, H = 23, 20, 26            # without the rollers on each side


def block(w, d, h, x, y, z):
    """Box in inches, centred on (x, y), base at z."""
    return box(w * IN, d * IN, h * IN, x * IN, y * IN, z * IN)


def rod(d, length, x, y, z, axis="y"):
    """Round bar centred on (x, y, z), lying along x or y."""
    turn = Rot(0, 90, 0) if axis == "x" else Rot(90, 0, 0)
    return Pos(x * IN, y * IN, z * IN) * turn * Cylinder(d / 2 * IN, length * IN)


def build():
    """Part name -> (shape, colour)."""
    x, y = W / 2, D / 2
    steel = [block(W, D, 0.2, 0, 0, H - 0.2), block(W - 1, D - 1, 0.4, 0, 0, 10)]                 # top, shelf
    steel += [block(W, 0.2, 4, 0, s * (y - 0.1), H - 4) for s in (-1, 1)]                          # aprons
    steel += [block(0.2, D, 4, s * (x - 0.1), 0, H - 4) for s in (-1, 1)]
    steel += [block(2.5, 0.2, H - 4, a * (x - 1.25), b * (y - 0.1), 0) for a in (-1, 1) for b in (-1, 1)]   # corner posts
    steel += [block(0.2, 2.5, H - 4, a * (x - 0.1), b * (y - 1.25), 0) for a in (-1, 1) for b in (-1, 1)]
    steel += [block(W, 1.2, 1.5, 0, s * (y - 0.6), 0) for s in (-1, 1)]                            # floor rails
    steel += [block(1.2, D, 1.5, s * (x - 0.6), 0, 0) for s in (-1, 1)]
    steel += [block(1.6, 0.5, 2.5, a * (x + 0.8), b * 8.2, H - 4) for a in (-1, 1) for b in (-1, 1)]    # roller brackets

    # the top is pierced with short slots, in four panels
    slots = [block(1.7, 0.5, 0.04, a * (2.4 + 2.5 * i), b * (2 + 1.9 * j), H)
             for a in (-1, 1) for b in (-1, 1) for i in range(4) for j in range(4)]
    wheels = [rod(2, 0.8, a * (x - 2.2), b * (y - 3), 1, "x") for a in (-1, 1) for b in (-1, 1)]
    pedal = [block(2.2, 6, 0.4, x + 1.2, 0, 2.2), block(0.6, 0.8, 1.5, x + 0.3, 0, 1)]
    return {
        "steel": (group(steel), "#2a2c2f"),
        "slots": (group(slots), "#0d0e0f"),
        "rollers": (group([rod(1.6, 16, s * (x + 1.7), 0, H - 1.6) for s in (-1, 1)]), "#c4c8cb"),
        "wheels": (group(wheels), "#17181a"),
        "pedal": (group(pedal), "#4a4e53"),
        "label": (block(9, 0.1, 2.6, 0, -y + 0.02, H - 3.4), "#e8641c"),
    }
