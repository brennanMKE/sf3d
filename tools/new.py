"""Starts a new object: make new OBJECT=fab-lab/laser-cutter"""
import re
import sys
from pathlib import Path

AREAS = Path(__file__).resolve().parents[1] / "areas"
TOML = '''name = "{name}"
status = "placeholder"    # "modeled" once object.py is ready
source = ""               # where the measurements come from: tape measure, manual, estimate

at = [24, 24]             # inches from the area's corner (see ../area.toml) to the middle of the object
rotation = 0              # degrees counterclockwise; at 0 the front faces the area's -y side
size = [24, 24, 36]       # overall width, depth, height in inches
'''
CODE = '''from lib.kit import *


def build():
    """Part name -> (shape, colour). Centred on x and y, base at z = 0, front facing -y."""
    return {
        "body": (box(24 * IN, 24 * IN, 36 * IN), "#8d939b"),
    }
'''

if len(sys.argv) != 2 or not re.fullmatch(r"[a-z0-9-]+/[a-z0-9]+(-[a-z0-9]+)*", sys.argv[1]):
    sys.exit("Usage: make new OBJECT=area/object-name")
folder = AREAS / sys.argv[1]
if not (folder.parent / "area.toml").exists():
    sys.exit("No such area. Choose from: " + ", ".join(sorted(p.parent.name for p in AREAS.glob("*/area.toml"))))
if folder.exists():
    sys.exit(f"areas/{sys.argv[1]} already exists")
folder.mkdir()
(folder / "object.toml").write_text(TOML.format(name=folder.name.replace("-", " ").capitalize()))
(folder / "object.py").write_text(CODE)
print(f"areas/{sys.argv[1]}/object.toml\nareas/{sys.argv[1]}/object.py")
