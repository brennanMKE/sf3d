from lib.kit import *

W, D, TOP = 72 * IN, 30 * IN, 36 * IN              # each table
BASE_W, BASE_D, BAR_BOTTOM = 70 * IN, 25 * IN, 32 * IN
TOP_T, LEG, BAR_T, CASTER = 1.25 * IN, 2.5 * IN, 1 * IN, 3 * IN      # estimated
PANEL_H, PANEL_D = 2.75 * IN, 1.75 * IN            # one outlet panel along the back of each table


def table(side):
    """One table. side = -1 or 1: which side of the seam it stands on."""
    y, under = side * D / 2, TOP - TOP_T
    corners = [(sx * (BASE_W - LEG) / 2, y + sy * (BASE_D - LEG) / 2) for sx in (-1, 1) for sy in (-1, 1)]
    bar_h = under - BAR_BOTTOM
    frame = [box(LEG, LEG, under - CASTER, a, b, CASTER) for a, b in corners]
    frame += [box(BASE_W - 2 * LEG, BAR_T, bar_h, 0, y + s * (BASE_D - BAR_T) / 2, BAR_BOTTOM) for s in (-1, 1)]
    frame += [box(BAR_T, BASE_D - 2 * LEG, bar_h, s * (BASE_W - BAR_T) / 2, y, BAR_BOTTOM) for s in (-1, 1)]
    wheels = [Pos(a, b, 1.25 * IN) * Rot(90, 0, 0) * Cylinder(1.25 * IN, 1 * IN) for a, b in corners]
    stems = [cylinder(1 * IN, 0.5 * IN, a, b, 2.5 * IN) for a, b in corners]
    panel = box(W, PANEL_D, PANEL_H, 0, side * PANEL_D / 2, TOP)
    outlets = [box(4.5 * IN, 0.1 * IN, 2.25 * IN, x, side * (PANEL_D + 0.05 * IN), TOP + 0.25 * IN) for x in (-W / 4, W / 4)]
    return {"tops": [box(W, D, TOP_T, 0, y, under)], "frames": frame, "panels": [panel],
            "outlets": outlets, "wheels": wheels, "stems": stems}


def build():
    """Part name -> (shape, colour)."""
    colours = {"tops": "#55585b", "frames": "#e7e9e6", "panels": "#f1f2ee", "outlets": "#c9ccc8",
               "wheels": "#26282a", "stems": "#a9aeb2"}
    a, b = table(-1), table(1)
    return {name: (group(a[name] + b[name]), colour) for name, colour in colours.items()}
