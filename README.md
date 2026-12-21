# SF3D

A 3D model of Suite 1736, home of the [Sequoia Fabrica](https://sequoiafabrica.org) makerspace, traced from `Floorplan.png`, and a web page for walking through it.

| Path | What it is |
|---|---|
| `sf3d.py` | The model, written for [build123d](https://github.com/gumyr/build123d). All dimensions and assumptions are named at the top. |
| `Floorplan.png` | The 2003 floor plan with our equipment marked in purple. Not in git, because it carries contact details; `site/plan.png` is the cleaned drawing. |
| `sf-logo.svg` | The Sequoia Fabrica logo, used for the lettering in the mural. Its tree is the site's icon. |
| `site/` | The walkthrough: a static site with no build step. |
| `site/mural/`, `tools/mural.py` | The mural on the Fab Lab wall, and the script that rebuilds it from photos. |
| `tools/web_mesh.py` | Converts the model to the mesh the site loads. |
| `tools/plan_image.py` | Makes `site/plan.png`, the drawing the site opens on, without the letterhead and contact details. |

Spotted something wrong or missing? Open an issue or send a pull request.

## Accuracy

Horizontal positions are scaled from the room dimensions printed on the plan. The footprint comes to
2,306 sq ft, against 2,280 on the plan. The long diagonal dimensions (37'-10" and 23'-9") don't match the
drawing's own scale and were not used, so measure the pointed north end before relying on it.

The plan has no heights. Interior walls and the tile ceiling are at 8'11", measured from photos of the mural
wall; the ceiling covers everything south of the sewing area. These are assumed: 16' outer walls,
mezzanine floor at 8', shop window top at 7'11" (what fits under the ceiling with the gate roll), door and window heights, and the size of every piece of equipment.

## Change the model

The model runs in the `build123d-mcp` server, which supplies `show()` and the exports.

1. Edit `sf3d.py`, then run it with `execute_file("sf3d.py")`.
2. For CAD files, call `export("sf3d", "step,stl", object_name="*")`. They are large and git-ignored.
   Set `GATE_CLOSED = True` first to include the lowered security gate.
3. For the site, run the contents of `tools/web_mesh.py` with `execute()`, then wrap the JSON it saves:

   ```sh
   (printf 'window.MODEL='; cat /path/to/sf3d_mesh.json; echo ';') > site/model.js
   ```

A body with a new name also needs adding to `tools/web_mesh.py`, and to `COLOR` in `site/app.js`.

## The mural

Artwork by MeriDrop. `tools/mural.py` straightens two photos to the wall plane, evens out the light, and
separates the cut-out pieces, which stand off the wall, from what is painted on it:

```sh
uv run --with opencv-python-headless --with numpy tools/mural.py
```

It needs `mural/IMG_5150.HEIC` and `mural/IMG_6773.HEIC`, which are git-ignored. The mural is only on the
site; the STEP and STL exports have a plain wall there.

## Run the site locally

Serve the folder (opening `site/index.html` directly also works, but skips the opening animation):

```sh
batty server serve site --open
```

- It opens on the flat floor plan, which rises into the model before the camera swings to the front door.
  Visitors who ask for reduced motion start at the door instead.
- **Tour** plays a guided flight. **Walk** is first person: mouse to look, W A S D to move, left and right
  arrows to turn, Shift to run, G for the security gate, Esc to free the mouse. **Overview** orbits the
  suite with the roof off.
- `site/vendor/three.min.js` is three.js 0.160.0 (MIT).
