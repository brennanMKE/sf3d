# /// script
# requires-python = ">=3.11"
# dependencies = ["build123d==0.15.0"]
# ///
"""Builds the suite: the building, plus every object found in areas/.

    uv run sf3d.py              write site/model.js, which the site loads
    uv run sf3d.py --cad        also write sf3d.step and sf3d.stl
    uv run sf3d.py --serve      then show the site at http://localhost:8000

The Makefile has shorter names for these.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from build123d import Color, Compound, export_step, export_stl  # noqa: E402

from building.model import BODIES  # noqa: E402
from lib.plan import IN, ORIGIN_PX, S  # noqa: E402
from lib.scene import ZONE, Problem, load_areas, tour, zones  # noqa: E402


def bodies(areas):
    """Everything in the suite: name -> (shape, colour)."""
    out = dict(BODIES)
    out |= {f"area/{name}": (shape, ZONE) for name, shape in zones(areas).items()}
    for area in areas:
        for o in area.objects:
            out |= {f"object/{o.id}/{part}": body for part, body in o.parts.items()}
    return out


def mesh(shape, colour):
    verts, tris = shape.tessellate(2.0, 0.3)
    return {"color": colour, "v": [round(c) for p in verts for c in (p.X, p.Y, p.Z)], "t": [i for t in tris for i in t]}


def signs(areas):
    """Name signs: text and position in mm."""
    out = []
    for a in areas:
        if "sign_at" in a.info:
            x, y = a.info["sign_at"]
            out.append([a.info["name"], round((x - ORIGIN_PX[0]) * S), round((ORIGIN_PX[1] - y) * S),
                        round(a.z + a.info.get("sign_height", 59) * IN)])
        for o in a.objects:
            if o.info.get("sign", True):
                b, c = o.shape.bounding_box(), o.shape.center()
                top = a.z + o.info["sign_height"] * IN if "sign_height" in o.info else b.max.Z + 15 * IN
                out.append([o.info["name"], round(c.X), round(c.Y), round(top)])
    return out


def write_site(areas):
    suite = {"signs": signs(areas), "tour": tour(), "bodies": {n: mesh(*b) for n, b in bodies(areas).items()}}
    path = ROOT / "site" / "model.js"
    path.write_text("window.SUITE=" + json.dumps(suite, separators=(",", ":")) + ";\n")
    print(f"{path.relative_to(ROOT)}: {path.stat().st_size // 1024} KB")


def write_cad(areas):
    children = []
    for name, (shape, colour) in bodies(areas).items():
        if name == "security_gate":
            continue
        shape.label = name
        shape.color = Color("lightblue" if colour == "glass" else colour)
        children.append(shape)
    suite = Compound(label="Suite 1736", children=children)
    export_step(suite, str(ROOT / "sf3d.step"))
    export_stl(suite, str(ROOT / "sf3d.stl"))
    print("sf3d.step, sf3d.stl")


def serve(port=8000):
    from functools import partial
    from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
    print(f"http://localhost:{port}  (Ctrl-C to stop)")
    try:
        ThreadingHTTPServer(("127.0.0.1", port), partial(SimpleHTTPRequestHandler, directory=ROOT / "site")).serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    try:
        found = load_areas()
    except Problem as e:
        sys.exit(f"Fix this first: {e}")
    done = [o for a in found for o in a.objects if not o.placeholder]
    todo = [o for a in found for o in a.objects if o.placeholder]
    print(f"{len(found)} areas, {len(done)} objects modeled, {len(todo)} placeholders")
    write_site(found)
    if "--cad" in sys.argv:
        write_cad(found)
    if "--serve" in sys.argv:
        serve()
