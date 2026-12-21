# Help build Sequoia Fabrica in 3D

Every blue block in the model is a real thing waiting for its shape: the laser, the loom, the marble table.
Plenty more isn't there yet. You can help with a tape measure and a phone, and your AI agent can do the
modeling. You don't need to know CAD.

## Two ways to help

**Share measurements and photos.** [Open an issue](https://github.com/brennanMKE/sf3d/issues/new/choose)
with the measurements below. Someone else, or their agent, can model it.

**Model it yourself.** Measure one object, then let your agent build it and open a pull request.

## 1. Pick one object

Look through the [open issues](https://github.com/brennanMKE/sf3d/issues) first. Comment on the one you want so
nobody does it twice, or open a new one.

## 2. Measure it

- **Size:** overall width, depth and height, plus the parts you'd notice, such as the height of a tabletop.
- **Position:** the distance from two walls to its nearest sides, and how high it sits if it isn't on the floor.
- **Direction:** which way its front faces.
- **Make and model**, if there is a label. The manual often has a dimensioned drawing.

Inches or millimetres are both fine; say which. If you had to guess something, say that too.

## 3. Take photos

Front, side and back, standing back far enough to get the whole object in. Add one with a tape measure in view if
you can.

**Before sharing a photo,** remove its location data and check that it shows no people, screens, paperwork, keys,
door codes or alarm panels. On an iPhone, tap Options at the top of the share sheet and turn Location off.

## 4. Hand it to your agent

You need [git](https://git-scm.com), make and [uv](https://docs.astral.sh/uv/).
[Fork the repo](https://github.com/brennanMKE/sf3d/fork), clone your fork, and put your photos in a folder named
`photos/` inside it. Git ignores that folder, so they stay on your computer.

Start your agent in the project folder and paste this, with your details filled in:

> Read AGENTS.md and follow it. I want to add one object to the model.
>
> - Object: [what it is, make and model]
> - Area: [electronics, fab-lab, kitchen, machine-room, main-room, mezzanine, sewing, trash-closet or wood-shop]
> - Size: [width × depth × height]
> - Position: [distance from which two walls, and which way it faces]
> - Issue: [number]
> - Photos: in photos/
>
> Use the photos for shape and colour, and my measurements for every size. Ask me about any measurement you're
> missing instead of guessing. Run make check, then make serve so I can look at it before you open a pull request.

## 5. Check it and send it

Look at your object at `http://localhost:8000/?look=area/object`, then walk up to it in the full model. Does it look
like the real one, in the right place? If so, have your agent open the pull request with a screenshot.

GitHub runs the same checks as `make check`, then a maintainer reviews and merges it. Each object has its own folder,
so your work won't collide with anyone else's.

## Something else?

Wrong wall, missing door, idea for the viewer? Open an issue first. Those files are shared, so changes to them go in
separate pull requests.

By contributing, you agree that your work is shared under the [MIT license](LICENSE).
