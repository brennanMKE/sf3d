# SF3D

A 3D model of Suite 1736, home of the [Sequoia Fabrica](https://sequoiafabrica.org) makerspace, traced from its floor plan, and a web page for walking through it.

![The suite from above, with the roof off](https://raw.githubusercontent.com/brennanMKE/sf3d/preview/preview.png)

*Redrawn from the model after every merge. Blue blocks still need modeling.*

| Path | What it is |
|---|---|
| `sf3d.py` | Builds the suite: the building, plus every object it finds in `areas/`. |
| `areas/` | One folder per area, holding one folder per piece of furniture, appliance or tool. |
| `building/` | Walls, doors, ceiling, mezzanine, fixtures and the tour route. Assumed heights are in `lib/plan.py`. |
| `site/` | The walkthrough: a static site. Its `model.js` is generated and not in git. |
| `site/mural/`, `tools/mural.py` | The mural on the Fab Lab wall, and the script that rebuilds it from photos. |
| `site/plan.png`, `tools/plan_image.py` | The drawing the site opens on, and the script that cleans it up from the original floor plan. |
| `sf-logo.svg` | The Sequoia Fabrica logo, used for the lettering in the mural. Its tree is the site's icon. |

The original floor plan and the mural photos are not in git, because they carry contact details and location
data. The images made from them are.

## Help fill it in

Blue blocks are placeholders for real things. Bring a tape measure and a phone, and your AI agent can do the
modeling: [CONTRIBUTING.md](CONTRIBUTING.md) walks you through it. [AGENTS.md](AGENTS.md) has the rules your agent
follows.

## Accuracy

Horizontal positions are scaled from the room dimensions printed on the plan. The footprint comes to
2,306 sq ft, against 2,280 on the plan. The long diagonal dimensions (37'-10" and 23'-9") don't match the
drawing's own scale and were not used, so measure the pointed north end before relying on it.

The plan has no heights. Interior walls and the tile ceiling are at 8'11", measured from photos of the mural
wall; the ceiling covers everything south of the sewing area. These are assumed: 16' outer walls,
mezzanine floor at 8', shop window top at 7'11" (what fits under the ceiling with the gate roll), door and window heights, and the size of every piece of equipment.

## Build it

Install [uv](https://docs.astral.sh/uv/), then:

```sh
make          # write site/model.js
make serve    # build, then show the site at http://localhost:8000
make check    # look for collisions, wrong sizes and other mistakes
make cad      # also write sf3d.step and sf3d.stl
```

## The mural

Artwork by MeriDrop. `tools/mural.py` straightens two photos to the wall plane, evens out the light, and
separates the cut-out pieces, which stand off the wall, from what is painted on it:

```sh
uv run --with opencv-python-headless --with numpy tools/mural.py
```

It needs `mural/IMG_5150.HEIC` and `mural/IMG_6773.HEIC`, which are git-ignored. The mural is only on the
site; the STEP and STL exports have a plain wall there.

## The site

- It opens on the flat floor plan, which rises into the model before the camera swings to the front door.
  Visitors who ask for reduced motion start at the door instead.
- **Tour** plays a guided flight. **Walk** is first person: mouse to look, W A S D to move, left and right
  arrows to turn, Shift to run, G for the security gate, Esc to free the mouse. **Overview** orbits the
  suite with the roof off.
- `site/vendor/three.min.js` is three.js 0.160.0 (MIT).

## License

[MIT](LICENSE) for the code and models. The mural, the logo and the floor plan drawing are not included; see
[NOTICE.md](NOTICE.md).

## Neon club version

`site/cyberdalia/` dresses the suite as Night Compiler, an imaginary 1990s hacker club with moving lights and a
playable arcade game. It is decoration in the viewer only: nothing in it is part of the measured model.

- See it at `/cyberdalia/`, or add `?club=1` to the main page's address.
- To make it the main page for everyone, set `club: true` in `site/flags.js`. It is off by default.
