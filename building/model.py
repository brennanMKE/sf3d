"""The suite itself: slab, walls, doors, ceiling, mezzanine and fixtures. No furniture or equipment."""
from lib.plan import *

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


# --- every named body: (shape, colour); names with "wall", "glazing", "fixtures", "storefront" or "gate" stop walkers ---
WHITE, GLASS, WOOD, METAL = "#ffffff", "glass", "#c49a6c", "#3d4148"
BODIES = {
    "floor": (floor, "#c9c4bb"),
    "perimeter_walls": (fuse(shell), "#f3f1ec"),
    "interior_walls": (fuse(partitions), WHITE),
    "kitchen_wall": (kitchen_wall_part, WHITE),
    "mezzanine_floor": (mezz_floor, WOOD),
    "mezzanine_wall": (fuse(mezz_wall), WHITE),
    "stair": (stair, WOOD),
    "glazing": (Compound(children=glass), GLASS),
    "doors": (Compound(children=doors), "#b98b5e"),
    "big_restroom_door": (big_restroom_door, WHITE),
    "shop_door_frames": (Compound(children=shop_door_frame), WHITE),
    "shop_door_glass": (Compound(children=shop_door_glass), GLASS),
    "storefront_glass": (storefront_glass, GLASS),
    "storefront_frame": (storefront_frame, METAL),
    "front_door_glass": (front_door_glass, GLASS),
    "front_door_frame": (front_door_frame, METAL),
    "gate_housing": (gate_housing, "#8d939b"),
    "tile_ceiling": (ceiling, "#efece5"),
    "ceiling_fascia": (ceiling_fascia, "#e6e1d6"),
    "fixtures": (Compound(children=fixtures), "#e4e8ea"),
    "security_gate": (gate_curtain, "#b4bac1"),        # lowered; the site raises it, CAD exports leave it out
}
