# Working on this repo

A 3D model of the Sequoia Fabrica makerspace, built by many people and their AI agents at once. The rules
below keep changes small and separate so they merge without conflicts. Humans: they apply to you too, but start with
[CONTRIBUTING.md](CONTRIBUTING.md).

## How it fits together

| Path | What it is | Who changes it |
|---|---|---|
| `areas/<area>/<object>/` | One piece of furniture, appliance or tool | Most pull requests |
| `areas/<area>/area.toml` | An area: its corner, outline and sign | Rarely, in its own PR |
| `building/` | Walls, doors, ceiling, stairs, tour route | Rarely, in its own PR |
| `lib/`, `tools/`, `site/`, `Makefile`, `.github/` | Shared code and the viewer | Rarely, in its own PR |

`sf3d.py` walks `areas/` and adds every object it finds. **There is no list to add your object to.** If you
are editing a shared file to add an object, stop: something is wrong.

## Commands

You need [uv](https://docs.astral.sh/uv/) and make.

```sh
make new OBJECT=fab-lab/laser     # start an object
make check OBJECT=fab-lab/laser   # check it against the building, its neighbours and the tour
make check                        # check everything
make serve                        # build, then view at http://localhost:8000
make preview                      # draw preview.png, the README picture
```

`http://localhost:8000/?look=fab-lab/laser` opens on one object. Use it for screenshots.

## Add or replace an object

1. **Claim it.** Find or open an issue for the object and comment that you are on it. If someone else has it,
   pick another.
2. **Branch** from an up-to-date `main`: `object/<area>/<object>`. Without write access, do this in a fork.
3. **Create or edit one folder**, `areas/<area>/<object>/`. Blue blocks are placeholders waiting for this:
   keep the folder, set `status = "modeled"`, replace `plan_outline` and `height` with `at` and `size`, and
   add `object.py`.
4. **Run** `make check OBJECT=...` and look at it in the viewer.
5. **Open a PR** with one object, a screenshot and where the measurements came from.

Know where something goes but not its shape yet? Add only `object.toml` with `status = "placeholder"`,
`at` and `size`. It appears as a blue block.

### object.toml

```toml
name = "Laser cutter"
status = "modeled"        # or "placeholder"
source = "Tape measure, 2026-12-21; height from the manual"
at = [38, 60]             # inches from the area's corner to the middle of the object
rotation = 90             # degrees counterclockwise; at 0 the front faces the area's -y side
size = [48, 30, 40]       # overall width, depth, height in inches
# z = 30                  # inches above the floor, for things on a table or wall
# sign = false            # no name sign: use for small things
```

`area.toml` says which corner to measure from. From there, +x runs along the wall to the right and +y into
the room.

### object.py

```python
from lib.kit import *


def build():
    """Part name -> (shape, colour)."""
    return {
        "cabinet": (box(48 * IN, 30 * IN, 36 * IN), "#d8dade"),
        "lid": (box(46 * IN, 28 * IN, 4 * IN, z=36 * IN), GLASS),
    }
```

- Shapes are [build123d](https://build123d.readthedocs.io). Give every length a unit: `24 * IN` or `600 * MM`.
- Stand it at the origin: centred on x and y, base at z = 0, front facing -y. Never position it in the room
  here; `object.toml` does that.
- Group shapes of one colour into one part with `group([...])`.
- Model what you would notice from a few feet away. Skip screws, threads, small fillets and hidden insides.
- Import only `lib.kit` and the standard library. Don't import another object. If two objects need the
  same helper, copy it, or propose it for `lib/kit.py` in a separate PR.

`areas/trash-closet/paint-shelf/` is a complete example.

## Measurements

- Never invent one. Use a tape measure, the manual or the maker's drawings, and name it in `source`.
- Reference photos may be in `photos/`, which git ignores. Take shape and colour from them, not sizes, unless a
  tape measure or a known length is in view.
- If you must estimate, write "estimated" in `source`. If a size or position is missing, ask in the issue.
- If `make check` says your object hits something, measure again. Don't nudge it to make the check pass, and
  don't move someone else's object: say so in the PR.

## Pull requests

- One object per PR. Related small things, such as four identical stools, can share an object folder.
- Don't reformat, rename or tidy anything outside your folder.
- Rebase on `main` before asking for review: `git fetch && git rebase origin/main && make check`
  (in a fork, fetch and rebase on the original repo's `main`). Two PRs can
  merge cleanly and still put two machines in one spot, so the check has to run on the combined result.
- If your PR conflicts, it touches something shared. Take that part out.
- Agents: don't merge PRs, push to `main`, or force-push anyone else's branch.

## Never commit

- **Generated files:** `site/model.js`, `preview.png`, STEP and STL. They are ignored; don't force them in. GitHub
  redraws the README picture after every merge.
- **Photos and manuals.** Attach them to the issue. Remove location data from photos first, and keep people out
  of them.
- **Private details:** names, phone numbers, email addresses, door codes, alarm or lock details, keys, or
  anything about where and how the site is hosted.
