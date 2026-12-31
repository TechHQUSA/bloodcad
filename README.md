# BloodCAD

A CAD program for makers and 3D printing, written from scratch in [Blood](https://github.com/anomalyco/blood).

- **Fast on old hardware.** Software renderer, no GPU needed. It draws only when something changes.
- **Easy.** Tools show the real result while you work. Every size is a field you can type in.
- **Made for printing.** Print check, lay flat, drop to bed, teardrop holes, fit clearance, Gridfinity, threads.
- **Private.** No cloud, no account, no telemetry. Nothing leaves the machine unless you save or export it.

Everything is Blood: geometry kernel, booleans, document, renderer, file formats, app. There is no C++ and no
OpenCASCADE. The shapes are exact triangle meshes that stay closed (watertight), which is what a slicer needs.

## Build and run

Needs Blood 0.0.23 (`~/.blood/bin/blood`). Built and tested on macOS 15+ (Apple Silicon) and Linux x86_64.
The GPU view is a macOS slice: elsewhere the window keeps its software picture. The buttons take their icons
from macOS system symbols; other hosts draw them from the ui package's Unicode table, so some read as plain glyphs.

```sh
export PATH="$HOME/.blood/bin:$PATH"
blood build bw.main -o out/bloodcad --release
out/bloodcad                 # open the app
out/bloodcad help            # the command line
```

## The app

| Area | What it holds |
|---|---|
| Left | Tools: Add (sketch and basic shapes), Change (extrude, round, shell, holes, move, patterns), Maker (Gridfinity, bolt, nut) |
| Middle | The 3D view with the printer bed |
| Right | Bodies, steps (the history), the open tool's sizes, named values, print check |
| Top | File, export, undo, views, **Print check**, **Commands** |

Every tool adds a **step**. Steps replay in order, so you can click an old step, change a size, and the model
rebuilds. A size can be a number or a formula with named values, for example `wall * 2 + 0.4`.
(A size typed in a sketch is worked out once and stored as a number.)

### Mouse

| Input | Effect |
|---|---|
| Click | select, or place with the open tool. Shift+click adds. Double-click selects the body |
| Drag | orbit. Shift+drag pans |
| Two-finger scroll | orbit: the model goes with your fingers. With Shift: pan. With Cmd, Opt or Ctrl: zoom, up is larger. The commands "Touch pad: two fingers" and "Touch pad: reverse direction" change this |
| Mouse wheel | zoom at the cursor |

### Keys

| Key | Effect |
|---|---|
| `Space` or `Cmd+K` | search all commands |
| `K` `B` `C` | sketch, box, cylinder |
| `E` `P` `H` | extrude, push/pull, hole |
| `G` `R` `S` | move, turn, scale. Then `X` `Y` `Z` locks an axis and digits type an exact value |
| `Enter` / `Esc` | accept / cancel the tool |
| `Delete` | delete the selection |
| `F` `1` `3` `7` `0` `5` | fit, front, right, top, iso, ortho on/off |
| `Cmd+Z` / `Shift+Cmd+Z` | undo / redo |
| `Cmd+S` `Cmd+O` `Cmd+N` `Cmd+E` | save, open, new, export STL |

### Tools

- **Shapes:** box, cylinder, sphere, cone, ring. Each can make a new body, add to a body, cut from it, or keep the overlap.
- **Sketch:** rectangle, circle, polygon, slot, rounded rectangle, line path, curve (control points),
  bridge (a smooth join between two ends), with snapping and live sizes. Then extrude or revolve.
- **Curves in space:** 3D curve and 3D bridge, with a curvature comb, Raise degree and Rebuild. A sweep can follow one.
- **Change:** push/pull a face, round or chamfer edges, shell, hole (clearance, tap drill, heat-set insert,
  counterbore, countersunk, teardrop), threaded hole, move/turn/scale, combine, mirror, row and circle patterns,
  split, grow/shrink for fit clearance.
- **Maker:** Gridfinity bin (lip, magnets, compartments) and baseplate, bolts and nuts M2 to M12 with printable threads.
- **Print:** print check (closed mesh, bed fit, overhang area, thin walls, volume, mass, layers), lay flat, drop to bed.
- **Files:** project `.bloodcad` (projects with the old ending `.bwproj` open too, and keep their name when saved); import STEP, IGES, BREP, STL and 3MF; export STEP, IGES, BREP, STL, 3MF and OBJ; screenshot.

## Command line

```sh
bloodcad gridfinity --x 3 --y 2 --u 4 --magnets -o bin.3mf
bloodcad bolt M8 --length 30 -o bolt.stl
bloodcad check bin.3mf --printer "Generic 220" --material PETG
bloodcad render bin.3mf -o bin.png --view iso
bloodcad info part.bloodcad
bloodcad set part.bloodcad wall=2.4 -o thicker.bloodcad
```

`bloodcad help` lists every command.

## Examples

`examples/` holds four small projects made with the command line: a Gridfinity bin, a baseplate, an M6 bolt
and an M6 nut. Open one with **Open** in the app, or look at it with `out/bloodcad info examples/m6-bolt.bloodcad`.

## Develop

```sh
blood test            # all tests
blood test -k words   # tests whose name contains "words"
blood check
blood lint
```

A picture of the app without a person at the keyboard (the script drives the real tools):

```sh
out/bloodcad --shot out/app.png --demo                       # the example project
out/bloodcad --shot out/box.png --run "10,113,c:390:321,26"  # box, OK, click the top, Hole
```

`--run` takes command ids (see `CMD_*` in `src/app/session.blood`) and pointer steps: `c:x:y` click,
`s:x:y` shift-click, `2:x:y` double-click, `d:x0:y0:x1:y1` drag, `f:i:text` set field `i`, `t:text` type.
Positions are in points inside the 3D view.

Read `AGENTS.md` before you write Blood. The design is in
`docs/superpowers/specs/2026-12-26-bendwright-blood-design.md`; the app behaviour is in `docs/app-spec.md`.

| Folder | Holds |
|---|---|
| `src/kernel` | vectors, mesh, 2D polygons, primitives, booleans, modeling operations |
| `src/doc` | expressions, sketches, the document (steps, replay, undo, project file) |
| `src/maker` | Gridfinity, threads, fastener table, print check |
| `src/io` | STL, OBJ, 3MF, PNG |
| `src/render` | camera, rasterizer, font |
| `src/app` | session (tools, picking, drawing) and shell (window) |
| `src/cli` | command line |

## Limits (v0.1)

- Shapes are triangle meshes inside the program. Import reads STEP, IGES and BREP and makes triangles of them (0.02 mm by default).
  Export writes STEP, IGES and BREP: flat faces, whole cylinders and rounds on straight edges are exact there, every other surface is
  many small flat faces. A very large model is refused for these formats.
- Curves and bridges are exact curves, but a body made from one (extrude, sweep) is still triangles.
- Old `.flexproj` files do not open.
- Round and chamfer work on straight edges, on circles, and on arcs where a flat face meets a rounded corner. Other edges are refused with a reason.
- Shell refuses a wall that is thicker than the shape allows.
- Split keeps one side. Duplicate the body first to keep both.
- A teardrop hole cannot have a counterbore or a countersink yet.
- A fault inside the program closes it. Unsaved work goes to the recovery file about 10 seconds after each change.
- macOS gives the app no right or middle mouse button, so navigation uses left drag, Shift and scroll.
- Drag arrows exist for Extrude and Push/Pull. Other tools take numbers in the panel (Move, Turn and Scale also follow the mouse).
- Closing the window does not ask to save. It keeps unsaved work in `~/.bloodcad`, and the next start offers it.
- The program was named Bendwright before. The first start copies the settings and the recent projects from `~/.bendwright` and offers the unsaved work there. It only reads that folder.
- The print check is a first version: size, volume, mass, layers, thinnest wall, overhang, bed contact. It is not a slicer.
- Size limits, so that a damaged or hostile file cannot fill the memory. Each one fails with a reason:
  - One step makes at most 5,000,000 triangles, and no point may be farther than 1 km from the origin.
  - A sketch holds at most 400 shapes, and a path at most 1000 points.
  - A bolt is at most 1000 mm long. A threaded hole is at most 1000 mm deep.
  - A project holds at most 5000 steps and 500 named values.
  - The model part of a 3MF file is at most 128 MB of text (about 1.2 million triangles). STL has no such limit below 5,000,000 triangles.
  - A file with more than 24 objects comes in as one body.
- The app window was tested by screenshots and scripted input. Native file dialogs, resize and long sessions by hand are not tested yet.

## Licence

GPL-3.0-or-later. See `LICENSE`.
