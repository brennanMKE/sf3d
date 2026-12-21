"""Units, heights and drawing helpers shared by the building and the areas.

Plan coordinates are pixels in the 2003 floor plan (1236 x 1598); P() converts them to mm.
Origin: inside face of the west wall at the south (street) face. +Y = north, Z = 0 = floor.
"""
from math import hypot

from build123d import *

FT = 304.8
IN = 25.4

# --- scale: fitted to the printed room dimensions (10'-0", 9'-8", 12'-0", 11'-8") ---
PX_PER_FT = 13.15
ORIGIN_PX = (313.0, 1491.5)

# --- heights: ASSUMED unless noted, the plan has none ---
SHELL_H = 16 * FT        # perimeter walls
PARTITION_H = 107 * IN   # interior walls: measured from photos of the mural wall (8'11")
CEILING_H = PARTITION_H  # tile ceiling over everything south of the sewing area
MEZZ_Z = 8 * FT          # top of mezzanine floor
MEZZ_T = 8 * IN
DOOR_H = 80 * IN
SILL_H = 3 * FT
HEAD_H = 7 * FT
KITCHEN_WALL_H = PARTITION_H  # hand-drawn black line: "at least 8 ft", hides the kitchen
COUNTER_H = 36 * IN
SLAB_T = 6 * IN
ZONE_T = 1 * IN
GLASS_T = 1 * IN
LEAF_T = 1.75 * IN
ROLL_D = 12 * IN          # housing of the rolled-up security gate, tight under the ceiling
TRANSOM_TOP = CEILING_H - ROLL_D   # top of the shop window over the front doors
DOOR_FRAME = 5.5 * IN     # white border around the glass in the three shop doors
STAIR_TREADS = 10        # as drawn

S = FT / PX_PER_FT


def P(p):
    return ((p[0] - ORIGIN_PX[0]) * S, (ORIGIN_PX[1] - p[1]) * S)


def prism(pts, z0, z1):
    """Extrude a pixel-space polygon from z0 to z1."""
    face = Face(Wire.make_polygon([Vector(*P(p), z0) for p in pts], close=True))
    if face.normal_at().Z < 0:
        face = -face
    return Solid.extrude(face, Vector(0, 0, z1 - z0))


def bar(a, b, t, z0, z1, ext=(0, 0)):
    """Straight wall piece, centreline a-b, thickness t (px), ends lengthened by ext (px)."""
    n = hypot(b[0] - a[0], b[1] - a[1])
    ux, uy = (b[0] - a[0]) / n, (b[1] - a[1]) / n
    a = (a[0] - ux * ext[0], a[1] - uy * ext[0])
    b = (b[0] + ux * ext[1], b[1] + uy * ext[1])
    ox, oy = -uy * t / 2, ux * t / 2
    return prism([(a[0] + ox, a[1] + oy), (b[0] + ox, b[1] + oy),
                  (b[0] - ox, b[1] - oy), (a[0] - ox, a[1] - oy)], z0, z1)


def fuse(parts):
    return parts[0].fuse(*parts[1:]) if len(parts) > 1 else parts[0]
