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
