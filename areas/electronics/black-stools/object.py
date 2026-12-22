from lib.kit import *

SEAT_Z, SEAT_T, SEAT_D = 25 * IN, 3 * IN, 16 * IN
FOOT, HEAD, RING_Z = 7.9 * IN, 5 * IN, 9 * IN      # legs: distance from the middle at the floor and under the seat
TUBE = 0.9 * IN


def rod(a, b, d=TUBE):
    """Round bar from point a to point b."""
    a, b = Vector(*a), Vector(*b)
    return Solid.make_cylinder(d / 2, (b - a).length, Plane(a, z_dir=b - a))


def foot_cut(leg):
    """The leg, cut level with the floor."""
    return leg & box(200 * IN, 200 * IN, 100 * IN)


def ring(x, r, z, d=TUBE):
    """Flat hoop with a square section: far lighter to draw than a round one."""
    return cylinder(2 * r + d, d, x, 0, z - d / 2) - cylinder(2 * r - d, d, x, 0, z - d / 2)


def stool(x):
    under = SEAT_Z - SEAT_T

    def leg_at(sx, sy, z):
        r = (FOOT + (HEAD - FOOT) * z / under) * 0.7071
        return x + sx * r * 1.35, sy * r * 1.35, z

    chrome = [foot_cut(rod(leg_at(sx, sy, -1 * IN), leg_at(sx, sy, under))) for sx in (-1, 1) for sy in (-1, 1)]
    chrome.append(ring(x, (FOOT + (HEAD - FOOT) * RING_Z / under) * 1.35 - TUBE, RING_Z))
    chrome += [rod((x + s * 5 * IN, 7.4 * IN, under + 1 * IN), (x + s * 5 * IN, 7.4 * IN, 34 * IN)) for s in (-1, 1)]
    seat = cylinder(SEAT_D, SEAT_T, x, 0, under)
    # the back pad is a slice of a tube, curving round the sitter
    arc = cylinder(17 * IN, 8 * IN, x, 0, 30 * IN) - cylinder(13 * IN, 8 * IN, x, 0, 30 * IN)
    back = arc & box(15 * IN, 8 * IN, 8 * IN, x, 6.5 * IN, 30 * IN)
    return [seat, *back.solids()], chrome


def build():
    """Part name -> (shape, colour)."""
    stools = [stool(x) for x in (-18 * IN, 18 * IN)]
    return {
        "leather": (group(p for pads, _ in stools for p in pads), "#26272a"),
        "chrome": (group(p for _, metal in stools for p in metal), "#c5cace"),
    }
