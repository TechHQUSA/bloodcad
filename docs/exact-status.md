# Exact kernel: status

The design is `docs/superpowers/specs/2026-12-27-exact-kernel-design.md`. This page holds the numbers of
each stage. The times are of the owner's Mac.

## Stage 0 (2026-12-27)

### Writers

A round on a straight edge is one true cylinder face in STEP, IGES and BREP. The round must end at flat
faces. A round that ends at a corner ball, a ring or another curved face is still written as triangles.

| Case | Faces before | Faces now | FreeCAD (STEP, BREP and IGES) |
|---|---|---|---|
| Box with one round (`box_round`) | not in the set | 7 | one valid solid, volume 23931.3274 mm3, exact |
| Box with four rounds (`box_fillet`) | 70 | 10 | one valid solid, volume 23725.3096 mm3, exact |
| Box with a pocket with four hollow rounds (`pocket`) | not in the set | 15 | one valid solid, volume 18908.7080 mm3, exact |
| The rounded box cut in two by a groove (`groove`) | not in the set | 14 | two valid solids, volume 19145.0619 mm3, exact |
| Half of a rod, an arc of 180 degrees (`half`) | not in the set | 4 | one valid solid, volume 2356.1945 mm3, exact |
| A rod without a quarter, an arc of 270 degrees (`pie`) | not in the set | 5 | one valid solid, volume 3534.2917 mm3, exact |
| The rounded box, tilted (`tilted`) | not in the set | 7 | one valid solid, volume 23931.3274 mm3, exact |

The files of the other ten cases of `x3d_tests.blood` did not change by a byte.

FreeCAD also read the 200 generated projects of the fixed set, each as STEP, BREP and IGES. All 600 files
gave valid, closed solids with a volume within 1 % of the mesh. The STEP files hold 274 cylinder faces;
the program before stage 0 wrote 70.

### Speed baseline

Command: `out/bloodcad --exact-check FOLDER --record`. Each time is the median of five replays with an empty
cache. The time of each step is in `tools/check/baseline.json`.

| Project | Steps | Replay (ms) | Slowest step |
|---|---|---|---|
| gridfinity-baseplate-3x2 | 1 | 0.217 | Gridfinity baseplate, 0.213 ms |
| gridfinity-bin-2x1 | 1 | 0.140 | Gridfinity bin, 0.136 ms |
| m6-bolt | 1 | 0.142 | Bolt, 0.126 ms |
| m6-nut | 1 | 0.051 | Nut, 0.046 ms |
| demo | 6 | 4.481 | Round edge, 3.471 ms |

Eleven compare runs after it, three of them the first run of a new program file, gave 0.86 to 1.12 times the
baseline.

Goal 9 has no smallest time for a whole replay, and four of the five projects take less than 0.25 ms. One
trial run before the baseline measured 0.55 ms for the baseplate, 2.5 times the baseline. The cause is not
known, and it did not come back. When only these small projects fail, run the check again first.

A reviewer's compare run on the same Mac, while other work ran, gave 1.13 to 1.47 times (demo 1.30). The
whole replay of an example takes under 0.25 ms, so noise can pass the 2 times limit of goal 9. Goal 9 has no
lower bound for a whole replay. Open for the owner: a bound of 50 ms, as a single step has.

`--old` writes what it measured to `FOLDER/exact_old_now.txt`, never to the recorded list.

### Fixed set of old projects

| What | Number |
|---|---|
| Generated projects (`tools/check/old/001` to `200`) | 200 |
| Example projects | 4 |
| Bodies in `tools/check/exact_old.txt` | 335 |
| Steps in a generated project | 3 to 8 |
| Different orders of step kinds in the 200 projects | 200 |

`out/bloodcad --exact-check FOLDER --old` gave the recorded hash and volume for all 335 bodies.
The files are made one time only. `--record` leaves them alone when `exact_old.txt` exists, and then
writes only the baseline.

| Step kind | Times used |
|---|---|
| Box, Cylinder, Sphere, Extrude | 149, 153, 162, 139 |
| Hole, Round edge, Chamfer, Shell | 61, 31, 44, 27 |
| Combine, Mirror, Row pattern, Move | 21, 106, 111, 96 |

## Stage 1 (2026-12-27)

Stage 1 gives the curve library, control-point curves, curves through points, bridges in 3D and in a sketch,
and a sweep along a 3D curve. 815 of 815 tests pass (after the review fixes of the curve tools).

### Goal 4: curves

`--exact-check FOLDER` runs the curves group: 51 fixed cases. Each case is a project that is saved, opened
and replayed. **51 of 51 pass (100 %).** The end tangent and curvature come from the points of the curve
(differences), not from the function that made the bridge.

| Measure | Worst value | Limit |
|---|---|---|
| Curvature difference at a G2 end | 1.0e-10 % | 1 % |
| Angle between tangents at a G1 or G2 end | 2.8e-10 degrees | 0.001 degrees |
| Distance (a curve from its points or its definition, a bridge from its ends) | 6.0e-14 mm | 0.000001 mm |
| Volume of a sweep against curve length times section | 0.0673 % | 0.3333 % |

The section in the last row is the polygon that the program draws for the circle (radius 2 mm). Against a
true circle the sweeps are 1.15 to 1.20 % too small, because the bodies are still triangles.

### Goal 9: speed

Six compare runs of `out/bloodcad_next --exact-check out/xc` against the stage 0 baseline. **One of the six
failed.** The worst whole replay is 2.02 times the baseline. The worst single step is 2.12 times.

| Run | Four examples | demo | Worst single step | Result |
|---|---|---|---|---|
| 1 | 0.94 to 0.98 | 1.08 | 1.14 | pass |
| 2 | 0.92 to 0.99 | 1.04 | 1.14 | pass |
| 3 | 0.96 to 1.07 | **2.02** (9.07 ms, baseline 4.48 ms) | 2.12 (Round edge, 7.34 ms) | **fail: more than 2 times** |
| 4 | 0.95 to 1.00 | 1.09 | 1.57 (Extrude, 0.01 ms) | pass |
| 5 | 0.94 to 1.02 | 1.07 | 1.18 | pass |
| 6 | 0.94 to 1.00 | 1.08 | 1.29 | pass |

The cause of run 3 is not proven. Other work ran on the Mac, and the five other runs gave 1.04 to 1.09 for the
demo. A single step fails only above 50 ms, so the step in run 3 did not fail. The question of stage 0 is still
open for the owner: a lower bound of 50 ms for a whole replay.

The curves group has its own baseline, `tools/check/baseline_curves.json`, written only by
`--exact-check FOLDER --record-curves`. Its replays take 0.001 to 0.8 ms. They were at most 1.29 times the
baseline in five runs, and 2.85 times in run 3. A curves replay fails only above 2 times and above 50 ms.

### Goal 10: old projects

`--exact-check out/xc --old`: 204 projects, 335 bodies, 0 failures. Every recorded hash and volume is the same.

### The geometry process

`--geo-check out/gc`: 0 FAIL. A curve through 150 points, its bridge and its sweep are the same from the
process as in the window. An edit of the sweep does not send the curve again. When the process is killed in
the curve step, the message names the curve step.

### What stage 1 does not have

- Bodies are still triangles. A body from a curve is made from points on the curve.
- There is no exact body, no "Exact bodies" switch and no "exact" or "faceted" label.
- There is no FreeCAD referee (`tools/check/exact_ref.py`). That is stage 2.
- Surface tools, exact booleans and exact rounds do not exist. The curve offset, the curve crossing, the
  nearest point and the surface functions of `nurbs.blood` have tests, but no tool uses them.
- The 3D curve tool starts on the bed plane when no plane or face is selected. In a view along that plane (Front, Side) a click
  that is not on a body places no point. Select a plane first. (Read from the code, not run.)
- The curve tools were not tried by hand in the window for this page.

### Where stage 1 differs from the design text

An audit of entries 1 to 15 against the code found these differences. None was changed for this page.

- Entry 3: `nb_cross` and `nb_nearest_surf` still call the old `brl_curve_param` and `brl_surf_uv` for an
  ellipse and for the surface kinds they do not handle. `nb_from_arc`, `nb_bridge`, `nb_end` and the
  evaluators take no work budget, because they do not search.
- Entry 5: an end index that is not 0 is read as the last point. `sk_dims` gives a bridge only its Tension.
- Entry 6: the spline test uses points written in the test, not a spline from an old project. None of the
  200 old projects has a spline.
- Entry 8: only curves with more than 100 points go to the geometry process.
- Entry 9: the sweep path is chosen in the panel row "Path", not by a click in the view. Rebuild is limited
  to 64 spans. A bridge has no Raise degree and no Rebuild.
- The curves group of `--exact-check` already uses a 50 ms lower bound. The owner has not yet approved that
  bound for whole replays (goal 9).
