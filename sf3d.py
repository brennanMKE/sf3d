"""1736 18th Street, Suite 1736 - basic 3D model traced from Floorplan.png.

Plan coordinates are pixels in Floorplan.png (1236 x 1598); P() converts them to mm.
Origin: inside face of the west wall at the south (street) face. +Y = north, Z=0 = floor.
Run with the build123d MCP server: execute_file("sf3d.py").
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
GATE_CLOSED = False       # True puts the lowered gate in the STEP/STL export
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


shell, partitions, glass, doors = [], [], [], []


def run(out, t, h, pts, kinds, ext=(0, 0), z=0.0):
    """Wall along pts. One kind per span: w = solid, d = door, g = window, G = full glazing."""
    last = len(kinds) - 1
    for i, k in enumerate(kinds):
        a, b = pts[i], pts[i + 1]
        e = (ext[0] if i == 0 else 0, ext[1] if i == last else 0)
        if k == "w":
            out.append(bar(a, b, t, z, z + h, e))
            continue
        head = DOOR_H if k in "dG" else HEAD_H
        out.append(bar(a, b, t, z + head, z + h, e))
        if k == "g":
            out.append(bar(a, b, t, z, z + SILL_H, e))
        if k in "gG":
            glass.append(bar(a, b, GLASS_T / S, z + (SILL_H if k == "g" else 0), z + head))


def leaf(hinge, tip, z=0.0):
    doors.append(bar(hinge, tip, LEAF_T / S, z + 0.5 * IN, z + DOOR_H - 0.5 * IN))


shop_door_frame, shop_door_glass = [], []


def glass_leaf(hinge, tip):
    """White door with one large window, bordered by DOOR_FRAME on all sides."""
    z0, z1, f, t = 0.5 * IN, DOOR_H - 0.5 * IN, DOOR_FRAME, LEAF_T / S
    n = hypot(tip[0] - hinge[0], tip[1] - hinge[1])
    ux, uy = (tip[0] - hinge[0]) / n * f / S, (tip[1] - hinge[1]) / n * f / S
    a, b = (hinge[0] + ux, hinge[1] + uy), (tip[0] - ux, tip[1] - uy)
    shop_door_frame.append(fuse([bar(hinge, a, t, z0, z1), bar(b, tip, t, z0, z1),
                                 bar(a, b, t, z0, z0 + f), bar(a, b, t, z1 - f, z1)]))
    shop_door_glass.append(bar(a, b, GLASS_T / 4 / S, z0 + f, z1 - f))


# --- floor slab (outer footprint) ---
APEX = (303.4, 285.6)
EAST = (852.8, 1195.2)      # outer corner of storage room
FOOT = [APEX, EAST, (765, 1248), (815.7, 1331), (815.7, 1491.5), (304.0, 1491.5)]
floor = prism(FOOT, -SLAB_T, 0)

# --- perimeter ---
W_IN = 313.0
HYP = (EAST[0] - APEX[0]) / (EAST[1] - APEX[1])


def hyp_x(y, inset=0.0):
    """x of the diagonal wall's outer face at y, moved in by inset px (perpendicular)."""
    return APEX[0] + HYP * (y - APEX[1]) - inset * hypot(1, HYP)


shell += [
    prism([APEX, (W_IN, APEX[1] + (W_IN - APEX[0]) / HYP), (W_IN, 1491.5), (304, 1491.5)], 0, SHELL_H),
    prism([APEX, EAST, (hyp_x(1195.2, 6), 1195.2), (hyp_x(287, 6), 287)], 0, SHELL_H),
]
hyp_y_at_w = APEX[1] + (W_IN - APEX[0]) / HYP
shell += [
    bar((693.8, 942.8), (717.2, 982.8), 12, 0, SHELL_H),                       # behind shower
    prism([(815, 1147), (hyp_x(1140), 1140), EAST, (837, 1191)], 0, SHELL_H),  # thick wall at storage
    prism([EAST, (765, 1248), (760, 1239.8), (838, 1192), (848, 1187.5)], 0, SHELL_H),
    prism([(312, 1210.8), (330.3, 1203.1), (335.5, 1214.3), (312, 1224)], 0, SHELL_H),  # west pier
]
run(shell, 7, SHELL_H, [(731.5, 1197.5), (762, 1247.5), (812, 1332.5)], "ww", (3, 1))
run(shell, 8.3, SHELL_H, [(811.6, 1331), (811.6, 1491.5)], "w")
run(shell, 8.5, SHELL_H, [(604, 1487.2), (645.4, 1487.2), (683.9, 1487.2),
                          (757.4, 1487.2), (795.9, 1487.2), (815.7, 1487.2)], "wgwgw")
# street entry
shell.append(prism([(304, 1480.9), (335.5, 1480.9), (335.5, 1491.5), (304, 1491.5)], 0, SHELL_H))
SHOP_Y = 1425.5                              # storefront wall centreline
SHOP_X = (334, 359, 439.3, 464.7)            # sidelight, door pair, sidelight
run(shell, 6, SHELL_H, [(312, SHOP_Y), (SHOP_X[0], SHOP_Y)], "w")
run(shell, 6, SHELL_H, [(SHOP_X[3], SHOP_Y), (608, SHOP_Y)], "w")
shell.append(bar((SHOP_X[0], SHOP_Y), (SHOP_X[3], SHOP_Y), 6, TRANSOM_TOP, SHELL_H))
run(shell, 6, SHELL_H, [(476, 1425.5), (476, 1445.8), (476, 1471.2), (476, 1491.5)], "wdw")
run(shell, 6, SHELL_H, [(530, 1425.5), (530, 1491.5)], "w")
run(shell, 8.5, SHELL_H, [(476, 1487.2), (530, 1487.2)], "w")     # trash closet, street side
run(shell, 5.5, SHELL_H, [(605.2, 1425.5), (605.2, 1430.9), (605.2, 1472), (605.2, 1491.5)], "wdw")
run(shell, 14.7, SHELL_H, [(527, 1484.15), (548.3, 1484.15), (588.7, 1484.15), (608, 1484.15)], "wdw")

# --- west offices ---
run(partitions, 7.5, PARTITION_H, [(312, 806.5), (411, 814.5)], "w", (0, 2))
run(partitions, 6, PARTITION_H, [(410.5, 814.5), (414.2, 827.6), (435.6, 914), (437.2, 924.2),
                                 (449, 965.5)], "wgwd", (2, 0))
run(partitions, 6.4, PARTITION_H, [(312, 973.2), (452.6, 973.2)], "w")
run(partitions, 5.8, PARTITION_H, [(449.7, 963.6), (449.7, 987.6), (449.7, 1048.4), (449.7, 1058),
                                   (449.7, 1098), (449.7, 1110.9)], "wgwdw")
run(partitions, 5.8, PARTITION_H, [(312, 1108), (452.6, 1108)], "w")

# --- machine shop ---
run(partitions, 5, PARTITION_H, [(482, 806.2), (577, 747.8)], "w", (2.5, 0))
run(partitions, 5, PARTITION_H, [(482, 806.2), (486.2, 821.2), (506, 906), (508.2, 918.2),
                                 (518.8, 957.2), (526.8, 977)], "wgwdw")
run(partitions, 5, PARTITION_H, [(521, 967.4), (659.6, 884.2)], "w")

# --- restrooms, kitchen, storage ---
run(partitions, 5, PARTITION_H, [(526.8, 977), (547.6, 1012.2), (579.6, 1067.6)], "dw")
run(partitions, 13, PARTITION_H, [(577.4, 1063.4), (720.4, 983.8)], "w")
run(partitions, 6, PARTITION_H, [(651.6, 963), (674, 1002)], "w")
run(partitions, 10, PARTITION_H, [(649.6, 1030), (679, 1085.8)], "w")
run(partitions, 6, PARTITION_H, [(678, 1084), (705.9, 1138.2), (674.6, 1156.2)], "ww", (0, 0))
partitions.append(bar((705.9, 1138.2), (674.6, 1156.2), 6, 0, PARTITION_H, (3, 0)))
run(partitions, 6, PARTITION_H, [(679, 1083.8), (714.2, 1065.6), (747, 1044), (757, 1039)], "wdw")
run(partitions, 7, PARTITION_H, [(731, 1197.5), (772.8, 1173.4), (796.8, 1158.4), (818, 1146)], "wdw")

# hand-drawn black line: full wall between the marble table and the kitchen
kitchen_wall_part = fuse([bar((536, 1117.8), (536, 1139), 6, 0, KITCHEN_WALL_H, (0, 3)),
                          bar((536, 1139), (674.6, 1157), 6, 0, KITCHEN_WALL_H)])

# --- doors, open as drawn ---
for h, t in [((448, 964), (415, 970)),       # Wood Shop
             ((447, 1096), (408, 1096)),     # Fab Lab
             ((519, 955), (548, 946.5))]:    # Machine Shop
    glass_leaf(h, t)
big_restroom_door = bar((529, 975), (565.8, 956.6), LEAF_T / S, 0.5 * IN, DOOR_H - 0.5 * IN)   # white, solid
for h, t in [((748.8, 1048), (766.4, 1082.6)), ((796, 1156), (779.2, 1130.6)),  # restroom 2, storage
             ((473, 1446.5), (446.5, 1446.5)), ((608, 1470.5), (648.5, 1470.5)),
             ((549, 1476), (549, 1445))]:
    leaf(h, t)

# --- storefront: glass doors opening out only, shop window above, roll-down gate inside ---
FRAME = 2.5 * IN / S
front_glass, front_frame = [], []


def framed(a, b, z0, z1, f=FRAME):
    """Glass pane a-b in a metal frame."""
    n = hypot(b[0] - a[0], b[1] - a[1])
    ux, uy = (b[0] - a[0]) / n * f, (b[1] - a[1]) / n * f
    a2, b2 = (a[0] + ux, a[1] + uy), (b[0] - ux, b[1] - uy)
    h = f * S
    front_glass.append(bar(a2, b2, GLASS_T / 2 / S, z0 + h, z1 - h))
    front_frame.extend([bar(a, a2, f, z0, z1), bar(b2, b, f, z0, z1),
                        bar(a2, b2, f, z0, z0 + h), bar(a2, b2, f, z1 - h, z1)])


framed((SHOP_X[0], SHOP_Y), (SHOP_X[1], SHOP_Y), 0, DOOR_H)
framed((SHOP_X[2], SHOP_Y), (SHOP_X[3], SHOP_Y), 0, DOOR_H)
framed((SHOP_X[0], SHOP_Y), (SHOP_X[3], SHOP_Y), DOOR_H, TRANSOM_TOP)
storefront_glass, storefront_frame = Compound(children=front_glass), Compound(children=front_frame)
front_glass, front_frame = [], []
LEAF_LEN = (SHOP_X[2] - SHOP_X[1]) / 2 - 0.3
for hx in (SHOP_X[1] + FRAME / 2, SHOP_X[2] - FRAME / 2):       # both leaves swing south, to the street
    framed((hx, SHOP_Y + 3.2), (hx, SHOP_Y + 3.2 + LEAF_LEN), 0.5 * IN, DOOR_H - 0.5 * IN)
front_door_glass, front_door_frame = Compound(children=front_glass), Compound(children=front_frame)

GATE_Y = SHOP_Y - 3 - 1.8                    # just inside the wall
SLAT_H = 3 * IN
gate_curtain = Compound(children=[
    bar((SHOP_X[0] - 1, GATE_Y), (SHOP_X[3] + 1, GATE_Y), 0.8, i * SLAT_H, (i + 1) * SLAT_H - 0.2 * IN)
    for i in range(round(TRANSOM_TOP / SLAT_H))])
roll_r = ROLL_D / 2 / S
gate_housing = Compound(children=[
    bar((SHOP_X[0] - 3, SHOP_Y - 3 - roll_r), (SHOP_X[3] + 3, SHOP_Y - 3 - roll_r), 2 * roll_r,
        TRANSOM_TOP, TRANSOM_TOP + ROLL_D),
    *[bar((x - 1.2, GATE_Y), (x + 1.2, GATE_Y), 3.4, 0, TRANSOM_TOP) for x in (SHOP_X[0] - 2, SHOP_X[3] + 2)]])

# --- tile ceiling, and the wall that closes the gap above it on the sewing side ---
CEILING_EDGE = [(312, 806.5), (411, 814.5), (482, 806.2), (577, 747.8), (hyp_x(747.8, 3), 747.8)]
ceiling = prism([*CEILING_EDGE, (hyp_x(1192, 3), 1192), (765, 1245), (812, 1331), (812, 1488), (606, 1488),
                 (606, 1425.5), (312, 1425.5)], CEILING_H, CEILING_H + 1 * IN) - fuse(shell)
ceiling_fascia = fuse([bar(a, b, 5, CEILING_H + 1 * IN, SHELL_H, (0, 2)) for a, b in zip(CEILING_EDGE, CEILING_EDGE[1:])])

# --- trash closet: paint shelf on the left as you walk in, bin at the back right ---
SHELF_X, SHELF_Y = (480, 526), (1429, 1441)
SHELF_Z = [6 * IN, 24 * IN, 42 * IN, 60 * IN]


def rect(x, y, z0, z1):
    return prism([(x[0], y[0]), (x[1], y[0]), (x[1], y[1]), (x[0], y[1])], z0, z1)


def can(x, y, z, d=6.6 * IN, h=7.6 * IN):
    return Solid.make_cylinder(d / 2, h, Plane((*P((x, y)), z)))


closet_shelf = Compound(children=[
    *[rect(SHELF_X, SHELF_Y, z - 1 * IN, z) for z in SHELF_Z],
    *[rect((x, x + 1), SHELF_Y, 0, 72 * IN) for x in (SHELF_X[0], SHELF_X[1] - 1)]])
closet_cans = Compound(children=[can(486 + 8 * i, 1435, z) for z, n in ((SHELF_Z[0], 5), (SHELF_Z[1], 5), (SHELF_Z[2], 3))
                                 for i in range(n)])
closet_supplies = Compound(children=[
    rect((509, 523), (1430.5, 1439.5), SHELF_Z[2], SHELF_Z[2] + 9 * IN),
    rect((482.5, 499), (1430.5, 1439.5), SHELF_Z[3], SHELF_Z[3] + 8 * IN),
    *[can(504 + 4 * i, 1435, SHELF_Z[3], 2.6 * IN, 8 * IN) for i in range(5)]])
closet_bin = Compound(children=[rect((502, 525), (1453, 1479), 2 * IN, 38 * IN),
                                rect((500.5, 526), (1452, 1480), 38 * IN, 41 * IN)])

# --- mezzanine and stair (mezzanine drawing overlaid on the main plan: shift -601, -4 px) ---
LOFT_Y = 586.0
STAIR_X = (313.0, 366.0)
STAIR_END_Y = 695.0
mezz_floor = prism([(W_IN, hyp_y_at_w + 9), (hyp_x(LOFT_Y + 2.5, 6), LOFT_Y + 2.5),
                    (W_IN, LOFT_Y + 2.5)], MEZZ_Z - MEZZ_T, MEZZ_Z)
mezz_wall = []
run(mezz_wall, 5, SHELL_H - MEZZ_Z, [(W_IN, LOFT_Y), (320, LOFT_Y), (359, LOFT_Y), (380, LOFT_Y),
                                     (457, LOFT_Y), (hyp_x(LOFT_Y, 6), LOFT_Y)], "wdwgw", z=MEZZ_Z)
leaf((321, 583), (321, 545), MEZZ_Z)
partitions.append(bar((W_IN, LOFT_Y), (STAIR_X[1], LOFT_Y), 5, 0, MEZZ_Z - MEZZ_T))

rise = MEZZ_Z / (STAIR_TREADS + 1)
top_y = LOFT_Y + 2.5
going = (STAIR_END_Y - top_y) / STAIR_TREADS
stair = fuse([prism([(STAIR_X[0], top_y), (STAIR_X[1], top_y),
                     (STAIR_X[1], STAIR_END_Y - i * going), (STAIR_X[0], STAIR_END_Y - i * going)],
                    i * rise, (i + 1) * rise) for i in range(STAIR_TREADS)])

# --- fixtures ---
counter = prism([(582.8, 1071.8), (642.5, 1038.5), (677, 1091), (702, 1135.5), (675.6, 1151),
                 (635.6, 1075), (597.2, 1094.8)], 0, COUNTER_H)


def toilet(tank_a, tank_b, bowl):
    x, y = P(bowl)
    return [bar(tank_a, tank_b, 7, 0, 30 * IN),
            Solid.make_cylinder(8 * IN, 16 * IN, Plane((x, y, 0)))]


fixtures = [counter,
            *toilet((585, 1044), (602, 1034.5), (585, 1024)),
            *toilet((672, 1056), (681, 1073), (691.5, 1055)),
            bar((627, 1016), (644, 1007), 13, 28 * IN, 34 * IN),      # sinks
            bar((661, 1027), (671, 1043), 11, 28 * IN, 34 * IN),
            prism([(661, 966), (688.5, 951), (706.5, 981), (678.5, 997)], 0, 4 * IN)]  # shower

# --- labelled areas and equipment; heights are placeholders ---
AREAS = {
    "Sewing": [(314, 707), (382, 707), (494, 631), (567, 736), (478, 797), (411, 802), (314, 798)],
    "Wood Shop": [(315.6, 813.8), (406.2, 819), (441.4, 963.6), (317.8, 959.8)],
    "Fab Lab": [(314, 977.5), (439.8, 978), (444.9, 1099.6), (315, 1097)],
    "Machine Shop": [(487.4, 806.8), (575.4, 755.6), (648.4, 878.8), (517.8, 957.2)],
    "Electronics": [(696.9, 1337.2), (804.1, 1336), (804.8, 1477.5), (696.9, 1478.7)],
}
EQUIPMENT = {  # name: (height, base z, footprint)
    "Riso": (3.5 * FT, 0, [(318.4, 1230.4), (349.7, 1228.9), (349.7, 1291.3), (319.1, 1293.5)]),
    "Laser": (3.5 * FT, 0, [(319.1, 1341.3), (360.2, 1341.3), (357.2, 1414.1), (320.2, 1414.1)]),
    "Knitting Machine": (4 * FT, 0, [(472.9, 1245.7), (519.2, 1248.7), (517.7, 1368.5), (475.2, 1367.4)]),
    "Marble Table": (3 * FT, 0, [(535.4, 1146.6), (649.9, 1161.6), (646.7, 1190.1), (528.3, 1177.9)]),
    "TV": (6 * FT, 0, [(703, 1219.2), (724.2, 1204.2), (774.4, 1279), (752.6, 1295)]),
    "Chair Storage": (4 * FT, 0, [(684.8, 1089), (713, 1073.6), (738.6, 1119), (709.8, 1132.8)]),
    "Loom": (4.5 * FT, MEZZ_Z, [(358, 494), (410, 489), (462, 578), (358, 572)]),
}
LABELS = {  # name: (centre px, rotation deg, text height px, z)
    "Sewing": ((430, 752), 0, 24, ZONE_T),
    "Wood Shop": ((368, 890), 0, 16, ZONE_T),
    "Fab Lab": ((380, 1038), 0, 22, ZONE_T),
    "Machine Shop": ((563, 856), 31, 14, ZONE_T),
    "Electronics": ((751, 1407), 0, 17, ZONE_T),
    "Riso": ((334, 1261), 90, 17, 3.5 * FT),
    "Laser": ((339, 1378), 90, 20, 3.5 * FT),
    "Knitting Machine": ((496, 1307), 90, 13, 4 * FT),
    "Marble Table": ((590, 1169), -7, 14, 3 * FT),
    "TV": ((738.5, 1249.5), -56, 18, 6 * FT),
    "Chair Storage": ((711.5, 1103.5), -60, 7, 4 * FT),
    "Loom": ((404, 540), 0, 20, MEZZ_Z + 4.5 * FT),
}


def label(name):
    (cx, cy), rot, size, z = LABELS[name]
    x, y = P((cx, cy))
    txt = Text(name, font_size=size * S, align=(Align.CENTER, Align.CENTER))
    return extrude(txt, amount=1 * IN).moved(Location((x, y, z), (0, 0, rot)))


# --- register named bodies ---
def reg(shape, name, color):
    shape.color = Color(color)
    shape.label = name
    show(shape, name)


reg(floor, "floor", "lightgray")
reg(fuse(shell), "perimeter_walls", "dimgray")
reg(fuse(partitions), "interior_walls", "beige")
reg(kitchen_wall_part, "kitchen_wall", "beige")
reg(mezz_floor, "mezzanine_floor", "tan")
reg(fuse(mezz_wall), "mezzanine_wall", "beige")
reg(stair, "stair", "peru")
reg(Compound(children=glass), "glazing", "lightblue")
reg(Compound(children=doors), "doors", "saddlebrown")
reg(big_restroom_door, "big_restroom_door", "white")
reg(Compound(children=shop_door_frame), "shop_door_frames", "white")
reg(Compound(children=shop_door_glass), "shop_door_glass", "lightblue")
reg(storefront_glass, "storefront_glass", "lightblue")
reg(storefront_frame, "storefront_frame", "dimgray")
reg(front_door_glass, "front_door_glass", "lightblue")
reg(front_door_frame, "front_door_frame", "dimgray")
reg(ceiling, "tile_ceiling", "white")
reg(ceiling_fascia, "ceiling_fascia", "beige")
reg(closet_shelf, "closet_shelf", "tan")
reg(closet_cans, "closet_paint_cans", "silver")
reg(closet_supplies, "closet_supplies", "orange")
reg(closet_bin, "closet_trash_bin", "darkslategray")
reg(gate_housing, "gate_housing", "gray")
if GATE_CLOSED:
    reg(gate_curtain, "security_gate", "silver")
reg(Compound(children=fixtures), "fixtures", "white")
for n, pts in AREAS.items():
    reg(prism(pts, 0, ZONE_T), "area_" + n.lower().replace(" ", "_"), "mediumpurple")
for n, (h, z, pts) in EQUIPMENT.items():
    reg(prism(pts, z, z + h), "equip_" + n.lower().replace(" ", "_"), "slateblue")
reg(Compound(children=[s for n in LABELS for s in label(n).solids()]), "labels", "white")

print("outer footprint sq ft:", round(floor.volume / SLAB_T / FT**2))
print("mezzanine floor sq ft (inside):", round(mezz_floor.volume / MEZZ_T / FT**2))
