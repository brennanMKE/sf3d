from lib.kit import *

W, D, H = 48 * IN, 24 * IN, 34 * IN
MDF = 0.75 * IN
LEG = 3.5 * IN                      # 4x4
APRON_T, APRON_H = 1.5 * IN, 3.5 * IN    # 2x4 on edge
SHELF = 6 * IN                      # top of the lower shelf


def rails(top):
    """Four 2x4s on edge between the legs, flush with their outer faces."""
    x, y = (W - APRON_T) / 2, (D - APRON_T) / 2
    long = [box(W - 2 * LEG, APRON_T, APRON_H, 0, s * y, top - APRON_H) for s in (-1, 1)]
    return long + [box(APRON_T, D - 2 * LEG, APRON_H, s * x, 0, top - APRON_H) for s in (-1, 1)]


def build():
    """Part name -> (shape, colour)."""
    legs = [box(LEG, LEG, H - MDF, sx * (W - LEG) / 2, sy * (D - LEG) / 2) for sx in (-1, 1) for sy in (-1, 1)]
    shelf = box(W, D, MDF, z=SHELF - MDF)
    for leg in legs:
        shelf -= leg
    return {
        "frame": (group(legs + rails(H - MDF) + rails(SHELF - MDF)[:2]), "#8a5a35"),
        "top": (box(W, D, MDF, z=H - MDF), "#dcc494"),
        "shelf": (shelf, "#c9a878"),
    }
