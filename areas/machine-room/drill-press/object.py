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
    """Part name -> (shape, colour). WEN 4212T; the column stands at (0, 2)."""
    c, head, top, table = 2, 22, 34, 13.5
    iron = [block(8.25, 13.5, 2, -4.125, c - 11, 0), post(4, 0.75, 0, c, 2)]
    steel = [post(2.4, head - 1, 0, c, 2), post(2, 2, 0, c - 5, head - 2), post(1.8, 2.75, 0, c - 5, head - 4.75)]
    orange = [post(3.75, 3, 0, c, table - 3.5), block(2, 3, 1.5, -1, c - 4.5, table - 2.25),
              block(7.5, 8, 0.75, -3.75, c - 9, table - 0.75), block(7.5, 10.5, 8, -3.75, c - 8, head)]
    black = [block(9.5, 15.5, 4, -4.75, c - 8.5, top - 4), rod(6, 6, 0, c + 2.5, head + 4, "y"),
             block(4.5, 2, 5, 0, c - 8.05, head + 1.5), rod(3.5, 1, -5.75, c, head + 4.5, "x")]
    # feed handle: a hub with three arms and round grips
    hub = head + 4
    steel += [rod(1.5, 1.5, 3.75, c - 2, hub, "x"), rod(0.4, 5, 5.55, c - 7, hub + 1, "y"),
              post(0.4, 4.5, 5.55, c - 2, hub - 4.5), rod(0.4, 4.5, 5.55, c - 2, hub + 2.5, "y")]
    black += [rod(1, 1.25, 5.55, c - 8.2, hub + 1, "y"), post(1, 1.25, 5.55, c - 2, hub - 5.75),
              rod(1, 1.25, 5.55, c + 2.5, hub + 2.5, "y")]
    parts = {"iron": (group(iron), "#34373a"), "steel": (group(steel), "#c9cdd1"),
            "orange": (group(orange), "#e8641c"), "black": (group(black), "#222426"),
            "plywood": (block(16, 20, 0.75, -8, -10, -0.75), "#e3c690")}
    return {name: (Pos(0, -0.25 * IN, 0.75 * IN) * shape, colour) for name, (shape, colour) in parts.items()}
