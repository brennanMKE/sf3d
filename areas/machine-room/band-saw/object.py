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
    """Part name -> (shape, colour). WEN 3962 on its stand and mobile base."""
    # corner of the mobile base; u runs to the operator's right, v toward the operator
    def at(w, d, h, u, v, z):
        return block(w, d, h, u - 12, 11.75 - v - d, z)

    head, table, blade, mid = 29.5, 41.25, 14.5, 10.5          # heights of head and table; blade position
    upper = table + 6.5
    top = upper + 13.5
    base = [at(24, 1.5, 1.5, 0, v, 1) for v in (0, 19.5)] + [at(1.5, 18, 1.5, u, 1.5, 1) for u in (0, 22.5)]
    wheels = [rod(2, 0.9, u - 12.45, 11.75 - v, 1, "x") for u in (1.5, 22.5) for v in (1.5, 19.5)]
    stand = [at(1.25, 1.25, 26.5, u, v, 2.5) for u in (3.5, 19.25) for v in (2, 17.75)]
    stand += [at(17, 17, 0.5, 3.5, 2, 29), at(17, 17, 1.25, 3.5, 2, 4.5)]
    body = [at(13.5, 8.5, 10.5, 2.75, 6.25, head), at(3, 4, upper - head - 10.5, 2.75, 6.75, head + 10.5),
            at(13.5, 8.5, 13.5, 2.75, 6.25, upper), rod(5.5, 5.5, -2.5, 5.5, head + 5, "y"),
            post(2.25, 1.5, -2.5, 1.25, top), post(1.75, 1.25, 0.5, 1.25, top)]
    plate = [at(14.125, 12.5, 1.25, blade - 7.06, mid - 6.25, table - 1.25), at(4, 4, 1, blade - 2, mid - 2, table - 2.25),
             at(20, 1.25, 1.75, blade - 12, mid + 6.25, table - 1.5)]
    guide = [at(0.1, 0.5, 3, blade - 0.05, mid - 0.25, table), at(1, 1, upper - table - 3, blade - 0.5, mid - 1.6, table + 3),
             at(2, 2, 1.5, blade - 1, mid - 1.4, table + 3)]
    orange = [at(4, 0.15, 2.5, 7.5, 14.75, upper + 4), *[at(3, 3, 1, u, 20.5, 2) for u in (1, 20)]]
    return {
        "mobile_base": (group(base), "#9aa1a7"), "stand": (group(stand + wheels), "#2b2d30"), "saw": (group(body), "#232527"),
        "table": (group(plate), "#b9bec2"), "blade_guide": (group(guide), "#dfe2e4"), "orange": (group(orange), "#e8812a"),
        "switch": (at(2, 1.5, 3, 3.25, 10.75, head + 11.5), "#c8312b"), "shelf": (at(15, 15, 0.25, 4.5, 3, 11.5), "#b58d5a"),
    }
