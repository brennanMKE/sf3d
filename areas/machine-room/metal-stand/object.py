from lib.kit import *

W, D, H, POST, T = 32 * IN, 20 * IN, 24 * IN, 2 * IN, 0.2 * IN


def angle(sx, sy):
    """Corner post: an L of sheet steel."""
    x, y = sx * W / 2, sy * D / 2
    return [box(POST, T, H - 1 * IN, x - sx * POST / 2, y - sy * T / 2), box(T, POST, H - 1 * IN, x - sx * T / 2, y - sy * POST / 2)]


def shelf(top):
    rim = [box(W, T, 2 * IN, 0, s * (D - T) / 2, top - 2 * IN) for s in (-1, 1)]
    rim += [box(T, D, 2 * IN, s * (W - T) / 2, 0, top - 2 * IN) for s in (-1, 1)]
    return [box(W, D, T, z=top - T), *rim]


def build():
    """Part name -> (shape, colour)."""
    posts = [p for sx in (-1, 1) for sy in (-1, 1) for p in angle(sx, sy)]
    return {"steel": (group(posts + shelf(H) + shelf(8 * IN)), "#8b9096")}
