from lib.kit import *


def build():
    """Part name -> (shape, colour)."""
    body = box(21 * IN, 23.75 * IN, 36 * IN)
    lid = box(23.25 * IN, 25.5 * IN, 3 * IN, z=36 * IN)
    return {"bin": (group([body, lid]), "#3c5147")}
