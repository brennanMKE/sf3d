from lib.kit import *

SEAT_Z, SEAT_T, SEAT_D = 24 * IN, 1.25 * IN, 13 * IN
FOOT, HEAD = 6 * IN, 3.9 * IN                      # legs: distance from the middle at the floor and under the seat


def rod(a, b, d):
    """Round bar from point a to point b."""
    a, b = Vector(*a), Vector(*b)
    return Solid.make_cylinder(d / 2, (b - a).length, Plane(a, z_dir=b - a))


def foot_cut(leg):
    """The leg, cut level with the floor."""
    return leg & box(200 * IN, 200 * IN, 100 * IN)


def stool(x):
    under = SEAT_Z - SEAT_T

    def leg_at(sx, sy, z):
        r = FOOT + (HEAD - FOOT) * z / under
        return x + sx * r, sy * r, z

    legs = [foot_cut(rod(leg_at(sx, sy, -1 * IN), leg_at(sx, sy, under), 1.2 * IN)) for sx in (-1, 1) for sy in (-1, 1)]
    rungs = [rod(leg_at(-1, s, 8 * IN), leg_at(1, s, 8 * IN), 0.7 * IN) for s in (-1, 1)]
    rungs += [rod(leg_at(s, -1, 11 * IN), leg_at(s, 1, 11 * IN), 0.7 * IN) for s in (-1, 1)]
    return cylinder(SEAT_D, SEAT_T, x, 0, under), legs + rungs


def build():
    """Part name -> (shape, colour)."""
    stools = [stool(x) for x in (-18 * IN, 18 * IN)]
    return {
        "seats": (group(seat for seat, _ in stools), "#d2a670"),
        "legs": (group(p for _, rods in stools for p in rods), "#bf9059"),
    }
