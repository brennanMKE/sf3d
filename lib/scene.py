"""Finds every area and object by walking areas/, so there is no list to keep up to date."""
import importlib.util
import tomllib
from dataclasses import dataclass, field
from math import cos, radians, sin
from pathlib import Path

from build123d import Compound, Location

from lib.kit import box
from lib.plan import IN, P, ZONE_T, prism

ROOT = Path(__file__).resolve().parents[1]
AREAS = ROOT / "areas"
PLACEHOLDER, ZONE = "#7568f5", "#b9b2ff"
AREA_KEYS = {"name", "corner", "origin", "angle", "floor", "outline", "zone", "sign_at", "sign_height"}
OBJECT_KEYS = {"name", "status", "source", "at", "rotation", "z", "size", "plan_outline", "height", "sign", "sign_height"}


class Problem(Exception):
    """Something a contributor needs to fix, worded for them."""


@dataclass
class Object:
    id: str                 # area/object
    info: dict
    parts: dict             # name -> (shape in suite coordinates, colour)
    local: object = None    # the whole object as modeled, before placement
    shape: object = field(init=False)

    def __post_init__(self):
        self.shape = Compound(children=[s.moved(Location()) for s, _ in self.parts.values()])

    @property
    def placeholder(self):
        return self.info["status"] == "placeholder"


@dataclass
class Area:
    id: str
    info: dict
    objects: list

    @property
    def z(self):
        return self.info.get("floor", 0) * IN


def read(path, allowed, required):
    try:
        info = tomllib.loads(path.read_text())
    except tomllib.TOMLDecodeError as e:
        raise Problem(f"{path.relative_to(ROOT)}: {e}") from None
    for word, keys in (("unknown", set(info) - allowed), ("missing", required - set(info))):
        if keys:
            raise Problem(f"{path.relative_to(ROOT)}: {word} {', '.join(sorted(keys))}")
    return info


def place(area, info):
    """Location of an object: area corner, then inches along its walls, then the object's own turn."""
    x, y = P(area["origin"])
    dx, dy = (v * IN for v in info["at"])
    a = radians(area["angle"])
    return Location((x + dx * cos(a) - dy * sin(a), y + dx * sin(a) + dy * cos(a),
                     (area.get("floor", 0) + info.get("z", 0)) * IN), (0, 0, area["angle"] + info.get("rotation", 0)))


def load_object(folder, area):
    oid = f"{folder.parent.name}/{folder.name}"
    info = read(folder / "object.toml", OBJECT_KEYS, {"name", "status", "source"})
    if info["status"] not in ("placeholder", "modeled"):
        raise Problem(f'{oid}: status must be "placeholder" or "modeled"')
    code = folder / "object.py"
    if info["status"] == "placeholder" and "plan_outline" in info:
        if "height" not in info:
            raise Problem(f"{oid}: plan_outline needs a height")
        z = area.get("floor", 0) * IN
        shape = prism(info["plan_outline"], z, z + info["height"] * IN)
        return Object(oid, info, {"block": (shape, PLACEHOLDER)})
    if "at" not in info or "size" not in info:
        raise Problem(f"{oid}: object.toml needs at and size")
    if info["status"] == "placeholder":
        parts = {"block": (box(*(v * IN for v in info["size"])), PLACEHOLDER)}
    else:
        if not code.exists():
            raise Problem(f"{oid}: a modeled object needs an object.py")
        spec = importlib.util.spec_from_file_location("object_" + oid.replace("/", "_").replace("-", "_"), code)
        module = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(module)
            parts = module.build()
        except Exception as e:
            raise Problem(f"areas/{oid}/object.py: {type(e).__name__}: {e}") from e
        if not isinstance(parts, dict) or not parts:
            raise Problem(f"{oid}: build() must return a dict of part name -> (shape, colour)")
    where = place(area, info)
    return Object(oid, info, {n: (s.moved(where), c) for n, (s, c) in parts.items()},
                  Compound(children=[s.moved(Location()) for s, _ in parts.values()]))


def load_areas():
    areas = []
    for path in sorted(AREAS.glob("*/area.toml")):
        info = read(path, AREA_KEYS, {"name", "corner", "origin", "angle"})
        objects = [load_object(p.parent, info) for p in sorted(path.parent.glob("*/object.toml"))]
        areas.append(Area(path.parent.name, info, objects))
    return areas


def zones(areas):
    """The coloured floor of each area that asks for one."""
    return {a.id: prism(a.info["outline"], a.z, a.z + ZONE_T) for a in areas if a.info.get("zone")}


def tour():
    return tomllib.loads((ROOT / "building" / "tour.toml").read_text())["route"]
