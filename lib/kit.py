"""What an object.py needs: `from lib.kit import *`.

build123d works in millimetres, so write lengths as 24 * IN or 600 * MM. Model each object standing at the
origin: centred on x and y, its base at z = 0, its front facing -y. object.toml says where it goes.
"""
from build123d import *

MM, IN, FT = 1, 25.4, 304.8
GLASS = "glass"          # use as a colour for see-through parts


def box(w, d, h, x=0, y=0, z=0):
    """Box w wide (x), d deep (y), h high, centred on (x, y), with its base at z."""
    return Pos(x, y, z) * Box(w, d, h, align=(Align.CENTER, Align.CENTER, Align.MIN))


def cylinder(d, h, x=0, y=0, z=0):
    """Upright cylinder of diameter d, centred on (x, y), with its base at z."""
    return Pos(x, y, z) * Cylinder(d / 2, h, align=(Align.CENTER, Align.CENTER, Align.MIN))


def group(shapes):
    """Several shapes that share one colour."""
    return Compound(children=list(shapes))
