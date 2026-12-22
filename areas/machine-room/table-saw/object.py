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

CART_W, CART_D, CART_H, CASTER, TOP = 23, 26, 18.75, 4, 33       # the member-built wood base, and the saw's table height


def cart():
    """Two-by-four frame with a plywood top and shelf, on locking casters."""
    x, y = -CART_W / 2, -CART_D / 2
    wood = [block(1.5, 3.5, CART_H - CASTER - 0.75, a, b, CASTER) for a in (x, -x - 1.5) for b in (y, -y - 3.5)]
    wood += [block(1.5, CART_D - 7, 3.5, a, y + 3.5, z) for a in (x, -x - 1.5) for z in (CASTER, CART_H - 4.25)]
    ply = [block(CART_W - 3, CART_D, 0.75, x + 1.5, y, CASTER + 3.5), block(CART_W, CART_D, 0.75, x, y, CART_H - 0.75)]
    casters = [p for a in (x + 2, -x - 2) for b in (y + 2, -y - 2)
               for p in (block(2.75, 2.75, 0.25, a - 1.375, b - 1.375, CASTER - 0.25), rod(3, 1, a - 0.5, b, 1.5, "x"),
                         block(0.3, 1.2, 2.4, a + 0.6, b - 0.6, 1.4))]
    return wood, ply, casters


def build():
    """Part name -> (shape, colour). SawStop Compact Table Saw on its cart."""
    wood, ply, casters = cart()
    blade = -1                                                   # the blade's place across the table
    dark = [block(19, 20, 9, -9.5, -10, CART_H), rod(5, 1, blade, -11, CART_H + 5.5, "y")]
    top = [block(23, 22.625, 1.5, -11.5, -11.3, TOP - 1.5)]
    rails = [block(23, 1.25, 1.75, -11.5, y, TOP - 1.75) for y in (-12.55, 11.3)]
    fence = [block(1.75, 25.1, 3, 5, -12.55, TOP)]
    for x in (-12.1, 12.1):                                      # carry handles down each side
        rails += [rod(1, 18, x, -9, CART_H + 8, "y"), post(1, 8, x, -9, CART_H), post(1, 8, x, 9, CART_H)]
    return {
        "cart_frame": (group(wood), "#d8b47a"), "cart_plywood": (group(ply), "#e3c690"), "casters": (group(casters), "#2a2a2a"),
        "saw": (group(dark), "#2b2d2f"), "housing": (block(21.5, 22, TOP - 1.5 - CART_H - 9, -10.75, -11, CART_H + 9), "#3d4144"),
        "table": (group(top), "#55595d"), "rails": (group(rails), "#c4c8cb"), "fence": (group(fence), "#aab0b5"),
        "red": (group([block(3.5, 13, 0.05, blade - 1.75, -6.5, TOP), block(3, 1, 2, blade - 7, -11, CART_H + 6)]), "#d22630"),
        "case": (block(6, 9, 4, -7, -5, CASTER + 4.25), "#c62f2f"),
    }
