# /// script
# requires-python = ">=3.11"
# dependencies = ["build123d==0.15.0"]
# ///
"""Checks every area and object. Run by contributors, agents and CI: make check

    uv run tools/check.py                    everything
    uv run tools/check.py fab-lab/laser      one object (still compared with its neighbours)
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


from building.model import BODIES  # noqa: E402
from lib.plan import IN, MEZZ_Z, SHELL_H, S, bar, prism  # noqa: E402
from lib.scene import AREAS, Problem, load_areas, tour  # noqa: E402

MAX_TRIANGLES = 4000        # per object, so the site stays quick on phones
MAX_PARTS = 12
SIZE_SLACK = 1 * IN         # modeled size against the size in object.toml
OVERLAP = 2 * IN**3         # shared volume that counts as a collision
WALK = 0.4 * 1000           # width of the tour's path, mm
SLUG = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
COLOUR = re.compile(r"#[0-9a-f]{6}|glass", re.I)
SKIP = {"floor", "security_gate", "tile_ceiling"}     # touched on purpose, or not normally there

errors, warnings = [], []


def boxes_touch(a, b):
    return all(getattr(a.min, k) < getattr(b.max, k) and getattr(b.min, k) < getattr(a.max, k) for k in "XYZ")


def shared(a, b):
    """Volume two shapes have in common, in cubic mm."""
    if not boxes_touch(a.bounding_box(), b.bounding_box()):
        return 0
    total = 0
    for p in a.solids():
        for q in b.solids():
            if boxes_touch(p.bounding_box(), q.bounding_box()):
                both = p & q
                if both is not None:
                    total += sum(s.volume for s in (both if isinstance(both, list) else [both]))
    return total


def tour_path():
    """The space the tour's camera moves through. The stair itself is left out."""
    out, points = [], tour()
    for a, b in zip(points, points[1:]):
        north = [p[1] < 590 for p in (a, b)]
        if a[:2] == b[:2] or min(a[1], b[1]) < 700 and not all(north):
            continue
        z = MEZZ_Z if all(north) else 0
        out.append(bar(a[:2], b[:2], WALK / S, z + 100, z + 1750, (4, 4)))
    return out


def check_object(area, o):
    def bad(text):
        (warnings if o.placeholder else errors).append(f"{o.id}: {text}")

    def fail(text):
        errors.append(f"{o.id}: {text}")

    if not SLUG.fullmatch(o.id.split("/")[1]):
        fail("folder names are lowercase words joined by hyphens")
    if not str(o.info["source"]).strip():
        fail("say where the measurements come from in source")
    triangles = 0
    for name, (shape, colour) in o.parts.items():
        if not COLOUR.fullmatch(str(colour)):
            fail(f'{name}: colour must be "#rrggbb" or GLASS, not {colour!r}')
        if not shape.solids() or not shape.is_valid or shape.volume <= 0:
            fail(f"{name}: not a valid solid")
            continue
        triangles += len(shape.tessellate(2.0, 0.3)[1])
    if triangles > MAX_TRIANGLES:
        fail(f"{triangles} triangles, the limit is {MAX_TRIANGLES}: leave out small detail, fillets and threads")
    if len(o.parts) > MAX_PARTS:
        fail(f"{len(o.parts)} parts, the limit is {MAX_PARTS}: group shapes that share a colour")

    if o.local is not None:
        b = o.local.bounding_box()
        for word, got, want in zip(("wide", "deep", "high"), b.size, (v * IN for v in o.info["size"])):
            if abs(got - want) > SIZE_SLACK:
                fail(f"modeled {got / IN:.1f} in {word}, object.toml says {want / IN:.1f}")
        if abs(b.min.Z) > 1 or abs(b.center().X) > SIZE_SLACK or abs(b.center().Y) > SIZE_SLACK:
            fail("model it standing at the origin: centred on x and y, base at z = 0")

    b = o.shape.bounding_box()
    if b.min.Z < area.z - 1:
        fail(f"goes {(area.z - b.min.Z) / IN:.1f} in below the floor")
    room = area.info.get("outline")
    if room:
        inside = prism(room, area.z - 1000, SHELL_H)
        out = sum(s.volume for s in o.shape.solids()) - shared(o.shape, inside)
        if out > 0.02 * sum(s.volume for s in o.shape.solids()):
            bad(f"sticks out of {area.info['name']}")


def check_files():
    """Files that should never be committed."""
    try:
        files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split("\n")
    except (OSError, subprocess.CalledProcessError):
        return
    for f in files:
        if re.search(r"\.(step|stp|stl|3mf|heic|dng)$|^site/model\.js$|^preview\.png$|^Floorplan\.png$", f, re.I):
            errors.append(f"{f}: generated or private, take it out of git")
        elif re.match(r"areas/.*\.(jpe?g|png|webp|gif|pdf|glb|obj)$", f, re.I):
            errors.append(f"{f}: attach photos and manuals to the issue instead")
    for toml in AREAS.glob("*/*/object.py"):
        if not (toml.parent / "object.toml").exists():
            errors.append(f"{toml.parent.relative_to(ROOT)}: object.py without an object.toml")


def main():
    only = [a.strip("/").removeprefix("areas/") for a in sys.argv[1:]]
    try:
        areas = load_areas()
    except Problem as e:
        sys.exit(f"FAIL  {e}")
    everything = [(a, o) for a in areas for o in a.objects]
    chosen = [(a, o) for a, o in everything if not only or o.id in only]
    if missing := set(only) - {o.id for _, o in everything}:
        sys.exit(f"FAIL  no such object: {', '.join(sorted(missing))}")
    path, seen = tour_path(), set()
    for area, o in chosen:
        check_object(area, o)
        for name, (shape, _) in BODIES.items():
            if name not in SKIP and (v := shared(o.shape, shape)) > OVERLAP:
                (warnings if o.placeholder else errors).append(f"{o.id}: runs into {name} ({v / IN**3:.0f} cubic in)")
        for _, other in everything:
            pair = frozenset((o.id, other.id))
            if other is o or pair in seen:
                continue
            seen.add(pair)
            if (v := shared(o.shape, other.shape)) > OVERLAP:
                both = o.placeholder and other.placeholder
                (warnings if both else errors).append(f"{o.id}: runs into {other.id} ({v / IN**3:.0f} cubic in)")
        if any(shared(o.shape, p) > OVERLAP for p in path):
            errors.append(f"{o.id}: blocks the guided tour (building/tour.toml)")
    check_files()
    for w in warnings:
        print("warn ", w)
    for e in errors:
        print("FAIL ", e)
    print(f"{len(chosen)} objects checked, {len(errors)} errors, {len(warnings)} warnings")
    sys.exit(bool(errors))


if __name__ == "__main__":
    main()
