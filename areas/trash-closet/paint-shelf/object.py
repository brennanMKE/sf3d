from lib.kit import *

SHELVES = [6 * IN, 24 * IN, 42 * IN, 60 * IN]     # top of each board


def can(x, z, d=6.6 * IN, h=7.6 * IN):
    return cylinder(d, h, x, 0, z)


def build():
    """Part name -> (shape, colour)."""
    boards = [box(42 * IN, 11 * IN, 1 * IN, z=z - 1 * IN) for z in SHELVES]
    sides = [box(0.9 * IN, 11 * IN, 72 * IN, x=x) for x in (-20.55 * IN, 20.55 * IN)]
    cans = [can((-15.5 + 7.3 * i) * IN, z) for z, n in zip(SHELVES, (5, 5, 3)) for i in range(n)]
    supplies = [box(12.8 * IN, 8.2 * IN, 9 * IN, x=11.9 * IN, z=SHELVES[2]),
                box(15 * IN, 8.2 * IN, 8 * IN, x=-11.2 * IN, z=SHELVES[3]),
                *[can((0.9 + 3.65 * i) * IN, SHELVES[3], 2.6 * IN, 8 * IN) for i in range(5)]]
    return {
        "shelves": (group(boards + sides), "#c9a57a"),
        "paint_cans": (group(cans), "#c3c8cd"),
        "supplies": (group(supplies), "#d9853b"),
    }
