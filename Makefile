# Needs uv (https://docs.astral.sh/uv/). It fetches Python and the CAD library by itself.
# sf3d.py walks areas/ and gathers the objects, so this file never lists them.
.PHONY: build check cad serve new preview clean

build:            ## write site/model.js
	uv run sf3d.py

check:            ## check everything, or one object: make check OBJECT=fab-lab/laser
	uv run tools/check.py $(OBJECT)

cad:              ## also write sf3d.step and sf3d.stl
	uv run sf3d.py --cad

serve:            ## build, then show the site at http://localhost:8000
	uv run sf3d.py --serve

new:              ## start an object: make new OBJECT=fab-lab/laser
	uv run --no-project tools/new.py $(OBJECT)

preview: build   ## draw preview.png, the README picture (needs Chrome or Chromium)
	uv run --no-project tools/preview.py

clean:
	rm -f site/model.js sf3d.step sf3d.stl preview.png
