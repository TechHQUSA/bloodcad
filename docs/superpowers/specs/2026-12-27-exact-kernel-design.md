# Exact kernel: NURBS bodies for BloodCAD

*   **Author:** BloodCAD owner, with Claude
*   **Status:** Proposed
*   **Date:** 2026-12-27

--------------------------------------------------------------------------------

## Overview

BloodCAD keeps every body as a closed triangle mesh with a table of faces. This
design adds a second way to keep a body: as exact surfaces (planes, cylinders,
cones, spheres, tori and trimmed NURBS) joined along exact edges. The mesh is
then made from the exact body, for the picture, the print check and the mesh
file formats.

The work has seven stages, 0 to 6. Each stage leaves the program working. A tool that
cannot give an exact result gives the mesh result it gives today, and the body
is marked "faceted" with the reason.

This document covers the kernel only. The Quiet layout (a planned, simpler arrangement of the window) and the small interface
changes get their own document after this one.

### What can go wrong (read this first)

1.  **Most bodies end up faceted.** If exact booleans and exact rounds fail
    often, real models fall back to meshes after their second or third step.
    The kernel then exists and gives no benefit. Mitigation: pass rates per
    stage, a pass mark for chains of steps, and a stop rule at stage 4.
2.  **Slower replays.** An exact boolean between two NURBS faces costs far more
    arithmetic than a mesh boolean. The owner's first goal for the program was
    "fast on old hardware". Mitigation: goal 9 and the work budget.
3.  **Two kernels to keep correct.** Every tool that gets an exact form has two
    paths, for good: the exact one and the mesh one it falls back to. A fault
    can sit in one path and not show in the other. Mitigation: every stage
    runs the tests once with each exact tool forced to fail.
4.  **Mesh output changes.** With the switch on, the triangles of a body can
    differ from today's. Mitigation: the exact mesher uses the segment rule of
    the mesh kernel for circles, and the switch off gives today's meshes.
5.  **Size.** Commercial kernels took many years. This plan gets a working
    subset. It will not match them on tangent or coincident surfaces.
    Mitigation: none; those cases fall back and are counted.

The Technical Plan has the risks of the plan itself, under "Risks of the plan
and mitigations".

The strongest argument against this design: a maker who prints parts gets the
same print from a mesh at 0.02 mm tolerance. The gain is for people who send
STEP files to a machine shop or to another CAD program, who want smooth
surfaces with measured continuity, and for the project as an experiment in the
Blood language. The owner has chosen the experiment.

## The Problem

1.  **Exported STEP files are mostly facets.** The writer in
    `src/io/step_out.blood` gives a true surface only for a flat face and for a
    cylinder whose outline is two circles. Every other triangle becomes its own
    flat face. A box with one rounded edge exports as hundreds of small flat
    faces. Another CAD program cannot select that round as one face, change its
    radius or measure it.
2.  **Curved shape is fixed when it is made.** A round is cut into segments at
    the chord tolerance. A later step works on the segments, not on the round.
    Tolerance error adds up across steps.
3.  **No smooth-surface tools.** There is no curve with control points to drag,
    no surface that meets its neighbour with matched tangent or curvature, and
    no view that shows whether two surfaces meet smoothly.
4.  **The NURBS code that exists is read-only.** `src/io/brl.blood` and
    `src/io/brl_tess.blood` hold a boundary model with NURBS mathematics and a
    tessellator that gives closed meshes. Only the STEP, BREP and IGES readers
    use it. An imported NURBS body is turned into a mesh at once and the
    surfaces are thrown away.

## Goals

Each goal has a number that a test can check. The referee is FreeCAD on this
Mac, which uses the OpenCascade kernel. It is used by tests only and is not
part of the program.

1.  **Exact bodies from the making tools.** Box, cylinder, cone, sphere, ring,
    extrude and revolve give exact bodies in stage 2; sweep and loft in
    stage 3. Measure: the volume of
    each exact primitive agrees with its formula within 1 part in 1,000,000.
2.  **STEP export with true surfaces.** An exact body exports with one STEP face
    per exact face. Measure: FreeCAD reads each file of the test set as one
    valid solid, with the same face count as BloodCAD and a volume within
    1 part in 100,000.
3.  **Imported surfaces are kept.** A STEP, BREP or IGES body that the reader
    accepts today, whose largest gap is 0.01 mm or less and whose face
    directions are known, stays exact after import. Measure: export it again;
    FreeCAD reports the same face count and a volume within 1 part in 100,000.
4.  **Curve tools.** Control-point curve, through-point curve and bridge curve
    in the sketch and in 3D, with drag of a control point, raise degree,
    rebuild, and a curvature comb. Measure: a bridge curve set to G2 (equal curvature at the join) has a
    curvature difference under 1 % at each end.
5.  **Surface tools.** Loft, sweep, patch and bridge surface with G0, G1 or G2
    at each boundary, and a zebra-stripe view. Measure: along a G1 boundary the
    angle between the two surface normals stays under 0.1 degrees; along a G2
    boundary the normal curvature differs by under 2 %.
6.  **Exact booleans.** Union, subtract and intersect of exact bodies give an
    exact body. Measure, on fixed test sets checked against FreeCAD (volume
    within 1 part in 10,000). Each set of 60 pairs has 40 pairs that cross
    cleanly, 10 with two faces on the same surface, and 10 with a tangent
    contact. A pair that falls back counts as a fail.
    *   pairs of planes, cylinders, cones, spheres and tori: 80 % pass at the
        end of stage 4;
    *   pairs with a NURBS face: 70 % pass at the end of stage 4, 80 % at the
        end of stage 6;
    *   20 chains of 10 steps each (make, cut, add, round): reported at the
        end of stages 4 and 5; 60 % of the chains end exact at the end of
        stage 6.
7.  **Exact round, chamfer, shell and offset.** Measure: on the test set of
    straight, arc and circle edges between flat and cylinder faces, 95 % give
    an exact body that FreeCAD reads as one valid solid; a round has the asked radius within
    0.001 mm.
8.  **No silent fallback.** With the switch on, every body shows "exact" or "faceted". A faceted
    body names the step that made it faceted and why. Measure: the two
    Gridfinity example projects are 100 % exact bodies at the end of stage 6.
    The bolt and nut examples need exact threads; their share is reported and
    has no pass mark. The share is reported at the end of every stage.
9.  **Speed.** Stage 0 records the baseline: the replay time of the four
    example projects and of the demo model, and the time of each step.
    Measure, with the exact path on:
    *   each replay where no step falls back takes at most 2 times its
        baseline. From stage 2 the timed set also has the primitive and export
        cases of the referee, because the examples use tools that are not
        exact before stage 6;
    *   during a drag, a single step answers in at most 2 times its baseline
        or 50 ms, whichever is larger;
    *   a step that falls back spends at most the full work budget once
        (1,000,000,000 units, about 1 s on this Mac) before its mesh tool
        runs. The result is cached, so the cost is not paid again until the
        step or its inputs change. A test project whose exact tools use up the
        whole budget and then fail measures this.
10. **Old projects open.** Every `.bloodcad` and `.bwproj` file that opens today
    opens after each stage. Measure: the four examples and the 200 generated
    projects of the fixed set (see "The fixed set of old projects") open, pass
    the solid check, and each body's volume is within 0.1 % of the recorded one.

## Non-Goals

*   Removing the mesh kernel. It stays for display, print check, mesh formats
    and as the fallback.
*   Linking an outside kernel (OpenCascade or other) into the program.
*   Byte-identical mesh output for bodies that move to the exact path.
*   Subdivision surfaces, T-splines and sculpting.
*   G3 continuity.
*   Assemblies, joints and drawings.
*   A mode without history.
*   The Quiet layout, the command line and the other interface changes (next
    document).
*   Edits to `package.blood`, any remote, any push.

## Open Questions

*   **Stages 4 to 6**: this document gives their architecture and pass
    criteria. Their file-level detail is written after stage 3, when the
    failure cases of the first stages are known.
*   **Tangent and coincident contact in booleans**: stage 4 handles two faces
    on the same plane, cylinder, cone, sphere or torus. Every other tangent
    contact fails and falls back. Whether stage 6 can do better is not known.
*   **Vertex blends**: stage 5 handles a corner where three rounds of the same
    radius meet. Corners with different radii or more than three edges fail
    and fall back. The method for those is not chosen.
*   **Carried to the layout document**: the direction of the edge pull (ours is
    the opposite of Shapr3D), and whether a mockup comes before the small
    interface changes.


## Critical User Journeys (CUJs)

### CUJ 1: A rounded bracket goes to a machine shop

*   **Given**: a plate made by Extrude, with two holes and four rounded edges.
*   **When**: the user exports STEP and opens the file in FreeCAD.
*   **Then**: FreeCAD shows one solid. Each hole is one cylinder face and each
    round is one face with the radius the user typed. The Bodies list in
    BloodCAD showed the body as exact before the export.

### CUJ 2: A handle drawn with a curve

*   **Given**: an empty project.
*   **When**: the user draws a control-point curve in 3D, drags one control
    point, then sweeps a circle along the curve.
*   **Then**: the handle follows the curve while the point moves. The swept
    body is exact. The curvature comb shows no jump along the curve.

### CUJ 3: Two surfaces that must meet smoothly

*   **Given**: two lofted bodies with a gap between them.
*   **When**: the user makes a bridge surface between two edges and sets both
    sides to G2, then turns on the zebra view.
*   **Then**: the stripes cross both joins without a kink or a step.

### CUJ 4: A boolean that the exact kernel cannot do

*   **Given**: two exact bodies whose faces touch along a tangent line.
*   **When**: the user subtracts one from the other and the exact boolean
    fails.
*   **Then**: the step still gives a closed body, made by the mesh boolean. The
    body shows "faceted", and the step shows the reason in one sentence. No
    crash and no wait longer than 30 s, the limit of a slow step today (`GEO_SLOW_NS`).

### CUJ 5: An old project

*   **Given**: a `.bwproj` file saved before this work.
*   **When**: the user opens it.
*   **Then**: it opens with the same steps and the same sizes. Bodies made by
    tools that are on the exact path show "exact"; the others show "faceted".

## Technical Plan (Architecture)

### Risks of the plan and mitigations

1.  **The fallback hides failures.** A tool that fails exactly still gives a
    body, so a low pass rate does not stop anyone from working. Mitigation: the
    pass rate is measured and written to `docs/exact-status.md` at every stage.
2.  **Trying exact first costs time when it fails.** Mitigation: a fixed work
    budget (goal 9), and the result of a step, exact or not, is cached under
    its key, so a failure is not tried again until the step or its inputs
    change.
3.  **The `BrlModel` risk.** The model was written for reading files. It has
    first derivatives of B-spline surfaces only (`brl_bsurf_d`), no second
    derivatives, no derivatives of the other kinds, no curves in the (u, v) of
    a face, no tolerance, and no explicit seams on a whole sphere or torus.
    Its point inversion returns a value even when it did not converge.
    Mitigation: `nurbs.blood` adds the derivatives and a point inversion that
    reports failure; the normal form below adds seams and known face
    directions; and stage 2 ends with the projection test below. If that test fails, (u, v) curves are
    added to the model before stage 4 starts.
4.  **The tessellator becomes the display path for every body.** Today it runs
    once per import. Mitigation: a rigid move reuses the mesh; meshing spends
    from the budget of the step; a mesh failure falls back.
5.  **Mesh tools get meshes from another mesher.** After an exact step, a mesh
    tool that falls back reads a mesh made by the tessellator, and some mesh
    tools depend on the segment counts of `circle_segments` (`ops.blood`).
    Mitigation: `ex_mesh` cuts every circle and arc with
    `circle_segments(r, CHORD_TOL)`, as the mesh kernel does, and each stage
    runs every tool after a forced exact failure.

**Scale limits.** An exact body may have at most 20,000 faces and 200,000
control points in all; over that, the step falls back with reason 5. The work
budget bounds time. The limits of the readers (`BRL_MAX_*`) bound an import.


### Decisions

| Question | Decision | Reason |
|---|---|---|
| Which boundary model | `BrlModel` (`src/io/brl.blood`), moved to `src/kernel/` | It has the curve and surface types, evaluation, and a tessellator that gives closed meshes. `StpoBrep` knows planes and whole cylinders only. |
| What happens to `StpoBrep` | Stays inside the writers, for faceted bodies only, until stage 6. Then a faceted body is turned into a `BrlModel` of planes and cylinders, and `StpoBrep` is removed. | Changing it now would change every export of today and break the byte-identical check of old projects. |
| Tolerance | One length tolerance per body. A body made by the kernel from nothing has 0.00001 mm. An imported body has the largest gap that `ex_gap` measures (loop ends, vertices against surfaces, edge curves against surfaces), and at least 0.00001 mm; over 0.01 mm it stays faceted. The result of a tool has the largest tolerance of its inputs, and every curve or surface the tool fits (intersections, offsets, blends) is fitted within that tolerance. The STEP writer declares the largest tolerance of the exact parts it writes. | A tolerance on each edge and vertex (as OpenCascade has) is where much of the difficulty of a kernel sits. Bodies we make ourselves are tight. |
| Edges | An edge keeps its 3D curve only. A face finds the (u, v) of its edges by projection, as the tessellator does now. | No change to the model or the readers. The `BrlModel` risk names the cost. If (u, v) curves are added later, the file mark changes from "BRX1" to "BRX2". |
| Project file | Stores the steps, as today. Exact bodies are made again by replay. An imported body also stores its exact form in a new entry `exact/KEY.brx` beside its mesh. | The reader of today skips entries outside `assets/`, so an older BloodCAD still opens a new file. |
| Geometry process | The exact body travels from the geometry process (which runs the steps) to the window process (which draws and exports), with the step result. | Export, the zebra view and the continuity measure run in the window. An exact body is smaller than its mesh. |
| Switch | A setting "Exact bodies" (also `--exact on\|off`). Off until stage 2 passes its numbers, then on. | With the switch off, the program gives the mesh output of today and the STEP, IGES and BREP output of stage 0, byte for byte. The fixed set checks the STL and STEP of every body. This is the way back. |

### The exact body

```text
ExBody
  m      BrlModel with exactly one body (points, curves, surfaces, edges, faces, shells)
  tags   one (step id, local id) per face: the same tags the mesh face table has
  tol    length tolerance of this body, in mm
```

*   Rule of every `ExBody`: it has one body, and its shells list the faces in
    index order. The tessellator fills the face table in shell order, so face
    `i` of the exact body is then entry `i` of the face table of its mesh. A
    click on the mesh gives the face index, and the face index gives the exact
    face. `FRef` and `ERef` keep working: they name faces by tag, and both forms
    carry the same tags.
*   **Normal form.** `ex_normalize(body)` runs when a body is made or
    imported. A whole cylinder, cone, sphere or torus face gets an explicit
    seam edge. Every face has a known direction (`sense` 1 or 2) and its outer
    loop first. A face whose direction is not known in the file makes the body
    faceted. A face that gives no triangles makes the exact result fail.
*   `ex_problem(body) -> str` is the validity check, like `Solid.problem()`:
    the body is in normal form, every edge is used exactly twice, in opposite
    directions (by two faces, or twice by one face at a seam), every loop closes within `tol`, every vertex lies on
    its surfaces within `tol`, every edge curve lies on both of its surfaces
    within `tol` at 8 points, and the volume is positive. Every exact tool
    that makes a solid ends with this check. A body that fails it is never
    kept.
*   `ex_sheet_problem(body) -> str` is the check for an open sheet: the same
    rules, but an edge may be used by one face, and there is no volume rule. An
    open `ExBody` is allowed in two places only: as a reference body (which may
    be open today too), and as an input of `xs_sew`.
*   A `Body`, a `DocSet` (the cache of one step) and a `DocAsset` (an imported
    mesh) each get one new field: `exact: Option<ExBody>`. `None` means faceted.
    `DocStep` gets `faceted: str`: the reason, shown to the user (the texts are listed under "How one step runs").

### How one step runs

```text
            step (kind, sizes, references)
                        |
        exact switch on, tool has an exact path,
        and every input body is exact?
              | yes                         | no
              v                             |
     exact tool, with a work budget         |
        | ok            | fails or          |
        v               | budget used up    v
   ex_problem == ""? ---no---------> mesh tool (the code of today)
        | yes                               |
        v                               Solid, exact = None,
   ex_mesh(body, 0.02) -> Solid         faceted = "why"
   exact = Some(body)                       |
        +----------------+------------------+
                         v
        DocSet { id, solid, exact }  ->  cache, wire, window
                         |
     picture, print check, STL/3MF/OBJ  <- solid
     STEP/IGES/BREP, zebra, continuity  <- exact (or solid when faceted)
```

*   **Meshing.** `ex_mesh` calls `brl_mesh_in` in a kernel mode: circles and
    arcs are cut with `circle_segments(r, CHORD_TOL)`, so an exact primitive
    gets the same segment counts as its `prim_*` mesh. Meshing spends from the
    same budget as the exact tool of the step. A move, turn or uniform
    scale transforms the cached mesh and does not mesh again. If the
    tessellator leaves out a face, or the mesh does not pass `problem() == ""`,
    the exact result is dropped and the step falls back to the mesh tool.
*   **The reason texts.** `DocStep.faceted` is the first of these that applies:
    1.  "The exact bodies switch is off" (not shown as a mark).
    2.  "TOOL has no exact form yet".
    3.  "BODY was already faceted" (an input body has no exact form).
    4.  "TOOL took too long as exact" (budget used up).
    5.  "TOOL could not do this exactly: REASON" (the tool failed, `ex_problem`
        failed, or the meshing failed; REASON is the message of the failure).
*   **Work budget.** Each exact tool counts its work in units of about 1 ns,
    as `BrlBudget` does for the readers, and fails when the count is used up.
    The budget is a fixed count, not a time, so the same project gives the
    same exact and faceted bodies on every machine. During a drag it is
    30,000,000 (about 30 ms on this Mac). On release or on replay it is
    1,000,000,000 (about 1 s). The exact tool and the meshing of its result
    share it.
*   **Cache.** The key of a step also holds the switch, so a change of the
    switch replays. A result that fell back during a drag because the small
    budget ran out (reason 4) is not put in the cache; the step runs again
    with the full budget on release.
*   **Once faceted, a body stays faceted** in later steps, until a step makes it
    from nothing again. No step turns a mesh back into surfaces, except the
    plane-and-cylinder recognition that `stpo_brep` does at export.

### New code, by stage

| Stage | New module (name prefix) | What it holds |
|---|---|---|
| 0 | `src/app/exact_check.blood` (`exc_`) | The speed baseline and the fixed set of old projects. In the writers: a round on a straight edge is written as one cylinder face |
| 1 | `src/kernel/nurbs.blood` (`nb_`) | Derivatives of curves and surfaces, curvature, knot insertion, split, raise degree, rebuild, fit through points, circle and ellipse as rational curves, offset of a curve, nearest point, curve with curve intersection |
| 1 | `src/doc/sk_nurbs.blood` (`skn_`), `src/app/ses_curve.blood` (`sesc_`) | Control-point curve and bridge curve in the sketch and in 3D, control point drag, curvature comb |
| 2 | `src/kernel/exact.blood` (`ex_`) | `ExBody`, `ex_problem`, volume and area, exact box, cylinder, cone, sphere, ring, extrude, revolve, move and turn |
| 2 | `src/doc/sk_exact.blood` (`ske_`) | A sketch as exact profile curves (lines, arcs, splines), beside `sk_profiles` which gives points |
| 2 | `src/io/brx.blood` (`brx_`) | The exact body as bytes: the wire and the `exact/KEY.brx` entry, with count limits on reading |
| 2 | `src/app/exact_check.blood` (`exc_`), `tools/check/exact_ref.py` | The referee run (below) |
| 3 | `src/kernel/exsurf.blood` (`xs_`) | Loft, sweep, patch, bridge surface, continuity measure, sew of sheets into a closed body |
| 3 | `src/render/zebra.blood` (`zb_`) | Stripe view from the surface normals |
| 4 | `src/kernel/exssi.blood` (`xi_`), `src/kernel/exbool.blood` (`xb_`) | Surface with surface intersection; split, classify, pick and sew |
| 5 | `src/kernel/exblend.blood` (`xf_`) | Round, chamfer, shell, offset |
| 6 | exact paths for the tools still on meshes | Push/Pull, Hole, Mirror, patterns, Split, Scale face and the other direct edits, Gridfinity, threads, text |

Changed code: `brl.blood` and `brl_tess.blood` move to `src/kernel/` (one
namespace, so no name changes); the three writers get an input path from
`BrlModel`; the three readers hand over the model they already build; `doc`,
`geo_wire` and the Bodies list carry and show the new field.

### Stage 3: surfaces and continuity

*   A surface tool makes an open sheet. The program already has open
    "reference bodies". `xs_sew` joins sheets whose edges agree within `tol`
    into one closed exact body.
*   G0 means the two surfaces touch. G1 means they also share the tangent
    plane along the join. G2 means they also have the same curvature across
    it.
*   Continuity at a boundary is set by the rows of control points next to it:
    one row for G0, two for G1, three for G2. `xs_continuity(body, edge)` gives
    the gap, the largest angle between normals and the largest curvature
    difference, sampled at 64 points. The goals are checked with it.
*   Zebra: the mesh gets its corner normals from the exact surface, not from
    the triangles. The renderer colours by the angle between the normal and a
    fixed direction.

### Stage 4: booleans

1.  Find face pairs whose boxes overlap.
2.  Intersect each pair. Closed formulas where the result is a line, a circle
    or another conic: plane with each of plane, cylinder, cone and sphere;
    sphere with sphere; plane with torus when the plane holds the axis or is
    square to it; two cylinders with a shared or parallel axis. Every other
    pair, also crossed cylinders and a tilted plane with a torus: find start
    points by subdividing both surfaces, then march along the intersection
    with a step length set by curvature, and fit a NURBS curve through the
    points within `tol`.
3.  Cut each intersection curve to the inside of both faces.
4.  Split each face along its curves. In (u, v) this is a flat problem; a face that wraps around (cylinder, cone, sphere, torus) is first cut at its seam.
5.  Classify each piece as inside or outside the other body with a ray.
6.  Keep the pieces the operation asks for, sew them, run `ex_problem`.

Two faces on the same surface are found before step 2 and handled as a flat
boolean in (u, v). Any other tangent contact, a start point that cannot be
found, a march that does not close, or a failed `ex_problem` makes the tool
fail, and the step falls back.

### Stage 5: rounds, chamfers, shell, offset

*   Round between two planes: a cylinder. Around a circular edge between a
    plane and a cylinder: a torus. Every other case: the centre of a rolling
    ball is followed along the edge, and circular sections are joined into a
    NURBS surface.
*   Chamfer: a ruled surface between two offset curves.
*   Shell and offset: each surface is offset (exactly for the five simple
    kinds, by a fitted NURBS within `tol` otherwise), then neighbours are
    intersected again with the stage 4 code. An offset that crosses itself
    fails.

### Stage 6: the remaining tools

Push/Pull, Hole, Mirror and the patterns are built from the stage 2 to 5 tools
(extrude, boolean, transform). Scale face and the other direct edits change
one surface and intersect its neighbours again. Gridfinity bodies are
extrudes, booleans and rounds. A thread is a sweep along a helix. Text stays
faceted. Then a faceted body is written as a `BrlModel` of planes and
cylinders at export, and `StpoBrep` is removed.

### The projection test (end of stage 2)

For every face of the stage 2 test bodies and of the imported samples: project
each edge into the (u, v) of the face at 32 points and map the points back.
The largest distance must be under `tol`, and the projection must report that
it converged. If under 99 % of faces pass, stored (u, v) curves are added to
the model before stage 4. `exact_check.blood` runs it (file 25).

### Goals by stage

| Stage | Goals that must pass |
|---|---|
| 0 | A rounded box exports with one face per round and FreeCAD reads it. Baseline and fixed set recorded. |
| 1 | 4, 9, 10 |
| 2 | 1 (without sweep and loft), 2, 3, 8 (share reported), 9, 10, and the projection test |
| 3 | 1 (sweep and loft), 5, 9, 10 |
| 4 | 6 at its stage 4 rates, 9, 10 |
| 5 | 7, 9, 10 |
| 6 | 6 at its stage 6 rates, 8, 9, 10 |

### The referee

`out/bloodcad --exact-check FOLDER` writes one STEP file per test case and a
file with the expected face count and volume of each. `tools/check/exact_ref.py`
runs under `freecadcmd`, reads each STEP file, and prints per case: valid
solid or not, face count, volume, pass or fail. It then prints the pass rate
per group (primitives, export, import, booleans of simple surfaces, booleans
with NURBS, chains, rounds). It reads files only and does not change FreeCAD
settings. The test cases are fixed lists in `exact_check.blood`, so a pass rate
means the same thing from one stage to the next.

### The fixed set of old projects

The check of old projects needs files that were saved by today's program. In
stage 0, `--exact-check FOLDER --record` makes 200 projects from a fixed list
of seeds (random tool scripts; the shape generator of `csg_fuzz.blood` is the
model), saves them as `tools/check/old/NNN.bloodcad`, and writes one line per
body to `tools/check/exact_old.txt`: project, body id, the hash of its STL,
the hash of its STEP, and its volume. The four examples are in the list too.
The files and the list are committed once and never made again.
`--exact-check FOLDER --old` opens the committed files and compares. (The 845
projects of the earlier review were in a temporary folder and are not a
durable set.)

### The BRX1 layout

| Field | Type |
|---|---|
| mark | 4 bytes "BRX1" |
| `tol` | f64 |
| points | u64 count, then 3 f64 each |
| curves | u64 count; each: kind u8, closed u8, `o` `x` `y` as 9 f64, degree u64, knots (count, f64 each), poles (count, 3 f64 each), weights (count, f64 each; count 0 = all 1) |
| surfaces | u64 count; each: kind u8, `o` `x` `y` `z` as 12 f64, `r` `r2` as 2 f64, then the other fields of `BrlSurf` in the order of the struct, arrays as count then values |
| edges | u64 count; each: curve u64, `t0` `t1` as 2 f64, `a` `b` as 2 u64 |
| faces | u64 count; each: surf u64, sense u8, loops (count; each: count, then edge u64 and rev u8 per use) |
| shells | u64 count; each: count, then face u64 each |
| tags | one per face: feat u64, local u64 |

### When a stage is done

A stage is done when its goals in "Goals by stage" pass, the full test suite
passes with the switch on, with it off, and with every exact tool forced to
fail, and the fixed set of old projects gives the recorded STL and STEP
hashes with the switch off. If the pass rate for NURBS pairs is under 70 % at the end of
stage 4, work stops and the owner decides: accept the rate, limit exact
booleans to the simple surfaces, or spend more time.

## Alternatives Considered

### Alternative A: Replace the mesh kernel with the exact kernel

*   **Pros**: One kernel to keep correct. No fallback code and no "faceted"
    state. Every tool is forced onto the exact path.
*   **Cons**: Nothing works until exact booleans work, because most models use
    a boolean in their first few steps. The program is broken for the whole of
    stages 1 to 4. A tangent contact that the exact boolean cannot do becomes
    an error the user cannot get around.
*   **Reason for Rejection**: The exact booleans are the part with the highest
    chance of a low pass rate. With no mesh path there is no working program to
    measure that rate in, and no way back.

### Alternative B: NURBS surfaces only, booleans stay on meshes

*   **Pros**: About half the work. No surface with surface intersection, which
    is the hardest part. Curve and surface tools, zebra and continuity all
    still arrive.
*   **Cons**: The first boolean or round turns a body into a mesh. A bracket
    with holes still exports as facets, so Problem 1 stays. The surfaces are
    for looking at only.
*   **Reason for Rejection**: The owner asked for full NURBS. This option is
    stages 1 to 3 of the chosen plan, so nothing is lost by starting the same
    way and going on.

### Alternative C: Link OpenCascade into the program

*   **Pros**: Booleans, rounds and shells that already handle most tangent and
    coincident cases. STEP reading and writing of the full standard. Years of
    fixes.
*   **Cons**: A C++ library of several million lines behind a foreign-function
    layer. The program is no longer written in Blood, which was the point of
    the experiment. A much larger binary and a slower start on old hardware.
    The owner chose "own kernel in Blood" at the start of the project.
*   **Reason for Rejection**: It contradicts the owner's first decision. It is
    kept as the referee in tests, where its strength helps and its size does
    not ship.

### Alternative D: A signed-distance kernel (bodies as functions)

*   **Pros**: A boolean is a `min` or `max` of two functions and cannot fail.
    Rounds and shells are offsets of the function. It is the more unusual
    design, which suits an experimental program.
*   **Cons**: A function has no faces or edges, so there is nothing to click,
    measure or reference in a later step. STEP export needs surfaces, so
    Problem 1 gets worse: every export is a mesh made from the function. Sharp
    edges need care to stay sharp.
*   **Reason for Rejection**: It solves the failures of booleans and gives up
    the two things this design is for: true surfaces in STEP files, and
    surfaces with measured continuity.

### Alternative E: A new boundary model written for the kernel

*   **Pros**: Could store edge curves in the (u, v) of each face, a tolerance
    on each edge, and neighbour links, from the first day. No shape inherited
    from a file reader.
*   **Cons**: A third boundary model in the program. The readers and the
    tessellator (about 4,500 lines with their tests) would be rewritten or
    would need a converter. More code before the first exact body appears.
*   **Reason for Rejection**: `BrlModel` already gives closed meshes from exact
    faces, which is the hardest part of showing an exact body. The missing
    parts can be added to it when a stage needs them.

### Alternative F: Turn meshes back into surfaces

*   **Pros**: A faceted body could become exact again. Old projects and STL
    imports would gain exact faces. The rule "once faceted, stays faceted"
    would go.
*   **Cons**: Fitting surfaces to triangles is a research problem of its own.
    The result is an approximation that claims to be exact, so the "exact"
    mark would stop meaning what it says.
*   **Reason for Rejection**: It weakens goal 8 (no silent fallback). The
    plane-and-cylinder recognition that export already does stays, because it
    checks every point against the plane or cylinder within 0.00001 mm.

### Alternative G: Only teach the writers more face kinds

*   **Pros**: A few hours of work. The mesh kernel already tags a round on a
    straight edge as a cylinder with its axis and radius; only the writer
    refuses it, because the outline is not two whole circles. Fixing that gives
    most of journey CUJ 1 with no second kernel.
*   **Cons**: The mesh face table knows planes and cylinders only. Rounds on
    curved edges, cones, spheres, lofts and imported surfaces stay facets.
    Nothing for curves, continuity or exact booleans.
*   **Reason for Rejection**: Not rejected as work: it is stage 0 of this plan,
    because it is cheap and keeps its value for faceted bodies. Rejected as the
    whole answer, because it meets none of goals 3 to 7.

### Alternative H: Keep exact bodies in the geometry process only

*   **Pros**: The wire format between the window and the geometry process does
    not change. Less data crosses it.
*   **Cons**: Export, the zebra view and the continuity measure run in the
    window and need the surfaces. Each would need a new request to the
    geometry process and a wait.
*   **Reason for Rejection**: An exact body is smaller than its mesh, which
    already crosses the wire. Sending it costs less than three new request
    kinds.

--------------------------------------------------------------------------------

## Non-Functional Requirements

*   **Untrusted input.** An exact body arrives from three places that are not
    trusted: an imported file, the `exact/KEY.brx` entry of a project file, and
    the wire from the geometry process. Each reader checks counts and sizes
    before it allocates, with the limits `brl.blood` already has
    (`BRL_MAX_DEGREE`, `BRL_MAX_POLES`, `BRL_MAX_COORD`), and runs
    `ex_problem` before the body is used.
*   **No hang.** Every loop in the exact tools spends from the work budget.
    A used-up budget is a normal failure that falls back.
*   **Way back.** The "Exact bodies" switch off gives the mesh output of today and the STEP output of stage 0, byte for byte. The fixed set checks STL and STEP; the other formats are written from the same data.

--------------------------------------------------------------------------------

## Detailed Implementation Plan

Stages 1 to 3 are listed file by file. Stages 4 to 6 are listed by module with
their pass criteria; their file-level list is written after stage 3.

Time is an estimate for agent work with review, not a promise: stage 0 about
3 hours, stage 1 about
6 hours, stage 2 about 10 hours, stage 3 about 10 hours, stage 4 two to four
days, stage 5 one to three days, stage 6 one to two days.

### What can go wrong with this list

*   A new step kind touches about ten files in this program. Stage 1 adds one
    (the 3D curve) and stage 3 adds one (the bridge surface). The list below
    names each file, but a missed file shows only as a tool that half works.
*   `src/app/shell.blood` has about 3,100 lines and three stages edit it. Two
    workers must not edit it at the same time.
*   The exact form of an old spline must be the same curve the mesh path draws
    today, or old projects change shape. File 6 below has the test for it.

### Stage 0: partial cylinders in the writers

About 3 hours. It needs no exact kernel and helps every faceted body for good.

#### 0. `src/io/step_out.blood`, `src/io/iges_out.blood`, `src/io/brep_out.blood`, `src/io/x3d_tests.blood` (Modify)

*   **Type / Scope**: Export.
*   **Proposed Changes**: Today `stpo_cylinder` makes a true cylinder only when
    the outline of a `CYL` face is two whole circles. A round on a straight
    edge is already tagged `CYL` with its axis and radius, but its outline is
    two arcs and two lines, so it is written as facets. The writer learns that
    outline: two arcs on the cylinder and two lines along the axis give one
    cylinder face. `StpoBrep` knows a circle only as a whole loop today, so
    `StpoEdge` gets an arc kind (start and end vertex, centre, axis, radius)
    and `stpo_cylinder` learns to replace part of the loop of a flat
    neighbour face, not the whole loop. Every point is checked against the cylinder within
    `STPO_ROUND`, as now. Tests: a box with one rounded edge writes 7 STEP
    faces; FreeCAD reads it as one valid solid (added to `check_export.py`'s
    list). This changes STEP, IGES and BREP output of today's rounds; STL, OBJ
    and SVG do not change.

#### 0b. `src/app/exact_check.blood` (Create), `src/main.blood` (Modify), `docs/exact-status.md` (Create), `tools/check/old/*.bloodcad` (Create), `tools/check/exact_old.txt` (Create)

*   **Type / Scope**: Blood module, prefix `exc_`; program entry; records.
*   **Proposed Changes**: `out/bloodcad --exact-check FOLDER` replays the four
    example projects and the demo model five times each and writes the median
    time of each whole replay and of each step to `FOLDER/baseline.json`, as a
    list of
    `{ "project": str, "replay_ms": number, "steps": [{ "id": number, "kind": number, "ms": number }] }`.
    `--record` makes the fixed set of old projects once (see "The fixed set of
    old projects"). `--old` opens the committed files and compares hashes and
    volumes. `main.blood` routes the flag. The numbers go into
    `docs/exact-status.md`. This runs after file 0 and before any stage 1
    change.

### Stage 1: curves

#### 1. `src/io/brl.blood` -> `src/kernel/brl.blood` (Move)

*   **Type / Scope**: Blood module, moved with `git mv`.
*   **Proposed Changes**: No content change. The model is now kernel code, not
    reader code, and the file sits where the kernel map says kernel code is.

#### 2. `src/io/brl_tess.blood` -> `src/kernel/brl_tess.blood` (Move)

*   **Type / Scope**: Blood module, moved with `git mv`.
*   **Proposed Changes**: No content change in this stage. The tessellator
    becomes the way every exact body is shown.

#### 3. `src/kernel/nurbs.blood` (Create)

*   **Type / Scope**: Blood module, prefix `nb_`. Works on `BrlCurve` and
    `BrlSurf`. Every function that loops takes `mut left: u64` (work budget).
*   **Proposed Changes**:
    *   `nb_curve_d(c, t, order) -> Vec<V3>`: point and first and second
        derivative, for every curve kind.
    *   `nb_surf_d(s, curves, u, v) -> NbSurfD`: point, `du`, `dv`, `duu`,
        `duv`, `dvv`, and the unit normal.
    *   `nb_curvature(c, t) -> f64`; `nb_surf_curvature(s, curves, u, v, dir) -> f64`
        (normal curvature in a direction).
    *   `nb_insert_knot`, `nb_split(c, t) -> (BrlCurve, BrlCurve)` as a struct
        `NbPair`, `nb_raise_degree(c) -> BrlCurve`,
        `nb_rebuild(c, degree, spans, tol) -> BrlCurve fails { NbError }`.
    *   `nb_through(pts, degree, closed) -> BrlCurve` (curve through points),
        `nb_catmull(pts, closed) -> BrlCurve` (the centripetal Catmull-Rom
        curve of `skc_spline_points`, as a degree 3 curve).
    *   `nb_from_arc(o, x, y, a0, sweep) -> BrlCurve`: a circle or ellipse arc
        as a rational degree 2 curve.
    *   `nb_offset(c, plane_n, d, tol) -> BrlCurve fails { NbError }`.
    *   `nb_cross(a, b, tol) -> Vec<NbHit>` (curve with curve, parameters on
        both). The nearest point on a curve is `brl_curve_param`, which exists.
    *   `nb_bridge(a_end, a_tan, a_curv, b_end, b_tan, b_curv, ga, gb, tension) -> BrlCurve`:
        degree 5 curve with G0, G1 or G2 at each end.
    *   `nb_comb(c, n, scale) -> Vec<V3>`: `n` pairs of points for the
        curvature comb.

#### 4. `src/kernel/nurbs_tests.blood` (Create)

*   **Type / Scope**: Tests.
*   **Proposed Changes**: derivative against finite differences; a split curve
    gives the same points as the whole; raise degree and insert knot do not
    move the curve (largest distance under 0.000000001 mm); `nb_from_arc`
    points lie on the circle; `nb_through` passes its points; `nb_bridge` at G2
    has under 1 % curvature difference at each end (goal 4); a budget of 0
    fails and does not loop.

#### 5. `src/doc/sketch.blood` (Modify)

*   **Type / Scope**: Sketch data.
*   **Proposed Changes**: Two shape kinds: `SK_CURVE` (control points in
    `pts`, degree in `n`, optional weights) and `SK_BRIDGE` (joins the ends
    of two other shapes; continuity in `n` as `ga + 3 * gb`, where `ga` and `gb` are 0, 1 or 2 for the first and second end; tension in `r`; each of the two `ends` is an `SkRef` of kind point, whose `index` is 0 for the start of the named shape and its last point number for the end). Two
    optional fields on `SkShape`, so old files still read: `w: Option<Vec<f64>>`
    and `ends: Option<Vec<SkRef>>`. The two kinds take the next two free numbers after
    `SK_TEXT`. `sk_pick`, `sk_snap`, `sk_dims` and
    `sk_profiles` learn the two kinds (for the mesh path they sample the
    curve at `CHORD_TOL`).

#### 6. `src/doc/sk_nurbs.blood` (Create), `src/doc/sk_nurbs_tests.blood` (Create)

*   **Type / Scope**: Blood module, prefix `skn_`, and its tests.
*   **Proposed Changes**: `skn_curve(sk, shape) -> BrlCurve fails { NbError }`
    for `SK_SPLINE` (through `nb_catmull`), `SK_CURVE` and `SK_BRIDGE`, in the
    plane of the sketch. `skn_flat(sk, shape) -> Vec<V2>`: the points the mesh
    path uses. Tests: for a spline of an old project, every point of
    `skc_spline_points` lies on `skn_curve` within 0.000000001 mm; a bridge
    follows its two shapes when one of them moves.

#### 7. `src/doc/doc.blood`, `src/doc/doc_graph.blood`, `src/doc/doc_key.blood` (Modify)

*   **Type / Scope**: Steps and replay.
*   **Proposed Changes**: Step kind `FK_CURVE` (the next free number in the Plane and Axis group), reference geometry like
    Plane and Axis. One optional field on `Feature`: `pts3: Option<Vec<V3>>`
    (control points or through points). `feat_new`, `feat_slots` (degree, kind:
    control points or through points), `feat_flags` (closed), `feat_title`.
    `Doc.curves: Vec<DocCurve>` after a replay (`DocCurve { id, curve }`), as
    `DocFrame` is for planes. Sweep accepts a `FK_CURVE` step as its path.
    `doc_graph` records that a Sweep reads its curve step. `doc_key` adds
    `pts3` to the cache key of a step.

#### 8. `src/app/geo_wire.blood`, `src/app/geo_worker.blood` (Modify)

*   **Type / Scope**: Wire to the geometry process.
*   **Proposed Changes**: The answer carries the curves of `FK_CURVE` steps, as
    it carries planes (`GeoPlane`). Reading checks degree, counts and
    coordinates with the `BRL_MAX_*` limits.

#### 9. `src/app/ses_curve.blood` (Create)

*   **Type / Scope**: Blood module, prefix `sesc_`. The curve tools.
*   **Proposed Changes**: The 3D curve tool (click to add a point on the work
    plane or on a face, drag a point, drag along the plane normal with a
    modifier key, Backspace removes the last point). The sketch curve and
    bridge tools. Raise degree and Rebuild as panel buttons. Drawing of the
    curve, its control polygon and its curvature comb.

#### 10. `src/app/session.blood`, `ses_cmds.blood`, `ses_panel.blood`, `ses_input.blood`, `ses_overlay.blood`, `ses_sketch.blood`, `ses_skedit.blood`, `ses_sweep.blood` (Modify)

*   **Type / Scope**: Session.
*   **Proposed Changes**: `session.blood`: commands `CMD_CURVE`,
    `CMD_SK_CURVE`, `CMD_SK_BRIDGE`, `CMD_COMB` (comb on or off).
    `ses_cmds.blood`: start the tools. `ses_panel.blood`: the fields of the
    curve step. `ses_input.blood`: pointer events go to `ses_curve` while a
    curve tool is open. `ses_overlay.blood`: calls the curve drawing.
    `ses_sketch.blood` and `ses_skedit.blood`: the two sketch shapes can be
    drawn, picked and edited. `ses_sweep.blood`: a 3D curve can be picked as
    the path.

#### 11. `src/app/shell.blood` (Modify)

*   **Type / Scope**: Window.
*   **Proposed Changes**: A "Curve" button in the Add group, "Curve" and
    "Bridge" in the sketch tools, and the four commands in the command list.
    No layout change (the layout has its own document).

#### 12. `src/app/ses_curve_tests.blood` (Create)

*   **Type / Scope**: Tests.
*   **Proposed Changes**: Journey CUJ 2 as a test: make a 3D curve by clicks,
    drag a control point, sweep a circle along it, the result passes
    `is_closed()`. Undo restores the dragged point.

#### 13. `src/app/exact_check.blood` (Modify)

*   **Type / Scope**: Referee.
*   **Proposed Changes**: The 3D curve step joins the random tool scripts of
    the fixed set only in a second list, so the recorded set of stage 0 does
    not change. A check of goal 4 (bridge curve at G2) is added and printed.

#### 14. `docs/exact-status.md` (Modify)

*   **Type / Scope**: Record.
*   **Proposed Changes**: The stage 1 numbers (goals 4, 9, 10).

#### 15. `AGENTS.md`, `docs/app-spec.md` (Modify)

*   **Type / Scope**: Documentation.
*   **Proposed Changes**: Kernel map rows for `brl.blood`, `brl_tess.blood`
    and `nurbs.blood` with the new paths and prefixes. The curve tools in the
    app specification.

### Stage 2: exact bodies and true-surface export

#### 16. `src/kernel/exact.blood` (Create), `src/kernel/exact_tests.blood` (Create)

*   **Type / Scope**: Blood module, prefix `ex_`, and its tests.
*   **Proposed Changes**: `ExBody { m, tags, tol }`, `ExTag { feat, local }`,
    `ExError { msg }`. `ex_normalize(mut b) fails { ExError }`,
    `ex_gap(m: BrlModel, mut left: u64) -> f64`, `ex_problem(b) -> str`, `ex_sheet_problem(b) -> str`. `ex_mesh(b, tol, mut left: u64) -> Solid fails { ExError }`
    (calls `brl_mesh_in` with the budget, fails on a left-out face or a mesh
    that is not a valid solid, then writes the tags into the face table).
    `ex_volume(b, mut left) -> f64` and `ex_area` by integration over the faces,
    refined until two rounds agree to 1 part in 10,000,000. `ex_box`,
    `ex_cylinder`, `ex_cone`, `ex_sphere`, `ex_torus`, with the same arguments
    and face tags as the `prim_*` functions. `ex_extrude(profile, frame, z0, z1)`
    and `ex_revolve(profile, frame, deg)` from an `SkeProfile` (file 17), with
    the face tags of `prim_extrude` and `prim_revolve`: `local` 0 and 1 for the
    caps, and the id of the profile edge for each side. Like the `prim_*`
    functions they leave `feat` 0; `doc_apply_shape` writes the step id, for
    both forms.
    `ex_xf(b, m4) -> ExBody` for move, turn and uniform scale. Tests: each
    primitive passes `ex_problem`, has its formula volume within 1 part in
    1,000,000 (goal 1), and its mesh passes `problem() == ""` with the same
    face tags as the `prim_*` mesh.

#### 17. `src/doc/sk_exact.blood` (Create), `src/doc/sk_exact_tests.blood` (Create)

*   **Type / Scope**: Blood module, prefix `ske_`, and its tests.
*   **Proposed Changes**: `SkeProfile { loops: Vec<SkeLoop> }`,
    `SkeLoop { curves: Vec<BrlCurve>, ids: Vec<u64> }`.
    `ske_profiles(sk) -> Vec<SkeProfile> fails { NbError }`: the same loops,
    in the same order and with the same edge ids as `sk_profiles`, but each
    side is a line, an arc or a NURBS curve and not sampled points. Text
    outlines fail (text stays faceted until stage 6). Test: for every sketch of
    the examples, the loops match `sk_profiles` in count, order, ids and area
    within 0.001 %.

#### 18. `src/io/brx.blood` (Create), `src/io/brx_tests.blood` (Create)

*   **Type / Scope**: Blood module, prefix `brx_`, and its tests.
*   **Proposed Changes**: `brx_encode(b) -> Vec<u8>`,
    `brx_decode(data) -> ExBody fails { IoError }`. Little-endian, a 4-byte
    mark "BRX1", then the fields listed under "The BRX1 layout", little-endian. Reading checks every count against
    the bytes that are left and against the `BRL_MAX_*` limits, then runs
    `brl_model_check`. Tests: round trip of every primitive; a cut, a padded
    and a random file fail and do not trap.

#### 18b. `src/kernel/brl_tess.blood` (Modify)

*   **Type / Scope**: Tessellator.
*   **Proposed Changes**: A kernel mode of `brl_mesh_in` (a flag in its
    arguments; the readers pass false and get today's result): circle and arc
    edges are cut with `circle_segments(r, CHORD_TOL)`, starting at the edge
    start, in place of the angle rule of `brl_edge_params`. Test: the mesh of
    `ex_cylinder` has the vertex count of `prim_cylinder`, for radii 0.5, 5
    and 50 mm; the volumes of the exact sphere, cone and ring meshes are
    within 0.1 % of their `prim_*` meshes.

#### 19. `src/doc/doc.blood`, `src/doc/doc_body.blood`, `src/doc/doc_key.blood`, `src/doc/docops.blood`, `src/doc/docops_shape.blood` (Modify)

*   **Type / Scope**: Replay.
*   **Proposed Changes**: `Body.exact`, `DocSet.exact`, `DocAsset.exact`
    (`Option<ExBody>`), `DocStep.faceted: str`, `Doc.exact_on: bool`.
    `doc_exec_kind` tries the exact tool first under the rules of "How one step
    runs", for Box, Cylinder, Sphere, Cone, Ring, Extrude (new body, no draft),
    Revolve (new body), Move, Copy, Delete and Import. Every other kind sets
    `faceted` to one of the texts listed under "How one step runs". `doc_step_key`
    (in `doc.blood`) mixes in the switch. A drag result with reason 4 is not
    cached. A test hook `Doc.exact_fail: u8` makes every exact tool fail, at
    once (1) or after it has used up its budget (2), for the forced-failure
    run and for the speed check of goal 9. Move, turn and uniform scale transform the cached mesh. `doc_apply_shape` gets a twin
    that takes an `ExBody`.
    Project file: write and read `exact/KEY.brx` for an asset that has an exact
    body; a missing or bad entry gives a faceted asset and no error.

#### 20. `src/doc/doc_import.blood`, `src/io/step_in.blood`, `src/io/iges_in.blood`, `src/io/brep_in.blood` (Modify)

*   **Type / Scope**: Import.
*   **Proposed Changes**: `DocMeshes` gets `bodies: Vec<Option<ExBody>>`, one
    per solid. The model the readers already build is split into one `ExBody`
    per body, put in normal form with `ex_normalize`. Its `tol` is the larger of 0.00001 mm and what `ex_gap` measures (loop ends, vertices against surfaces, edge curves against surfaces). The first of these is the gap between a loop end and the
    next loop start. A body with a gap over 0.01 mm, or one that fails
    `ex_problem`, is `None` (faceted, as today). The readers themselves do not
    change what they accept.

#### 21. `src/io/step_out.blood`, `src/io/iges_out.blood`, `src/io/brep_out.blood`, `src/io/gltf.blood` (Modify)

*   **Type / Scope**: Export.
*   **Proposed Changes**: `XPart` (in `gltf.blood`) gets
    `exact: Option<ExBody>`. Each writer: a part with an exact body is written
    from its `BrlModel` (plane, cylinder, cone, sphere, torus, B-spline
    surface; line, circle, ellipse, B-spline curve), one file face per exact
    face. A part without one goes through `StpoBrep` exactly as today. The
    triangle limits of `x_limit.blood` apply to faceted parts only.

#### 22. `src/app/ses_export.blood`, `src/cli/cli.blood` (Modify)

*   **Type / Scope**: Export callers and command line.
*   **Proposed Changes**: Both pass the exact body of each body into `XPart`.
    `cli.blood`: `--exact on|off` on every verb that replays, and `info`
    prints "exact" or "faceted: reason" per body.

#### 23. `src/app/geo_wire.blood`, `src/app/geo_worker.blood`, `src/app/geo_doc.blood` (Modify)

*   **Type / Scope**: Wire.
*   **Proposed Changes**: A step result and an asset carry the exact body as
    `brx` bytes and the `faceted` text. The request carries `exact_on`.
    `geo_sig` includes `exact_on`, so a change of the switch replays.

#### 24. `src/app/theme.blood`, `src/app/shell.blood`, `src/app/geo_ui.blood` (Modify)

*   **Type / Scope**: Window.
*   **Proposed Changes**: `ThmSettings.exact: Option<bool>` in `settings.json`
    (missing = off until this stage passes, then missing = on). A command
    "Exact bodies: on/off". In the Bodies list, a faceted body gets a small
    mark; its tooltip and the step row show `DocStep.faceted`.

#### 25. `src/app/exact_check.blood` (Modify), `tools/check/exact_ref.py` (Create), `tools/check/README.txt` (Modify)

*   **Type / Scope**: Referee.
*   **Proposed Changes**: `exact_check.blood` writes the STEP files and
    `expect.json` (a list of `{ "file": str, "group": str, "faces": number, "volume": number }`) for three groups: primitives (20 cases), export (the example
    projects and 20 made cases), import (every STEP, BREP and IGES sample of
    `tools/check/make_samples.py` that the reader accepts, exported again).
    `exact_ref.py` as in "The referee". `exact_check.blood` also runs the
    projection test and times the primitive and export cases for goal 9. The README gets the two commands.

#### 26. `src/app/geo_check.blood`, `src/doc/doc_core_tests.blood`, `src/io/x3d_tests.blood` (Modify)

*   **Type / Scope**: Tests.
*   **Proposed Changes**: Real-child check: a box step answers with an exact
    body, and a damaged `brx` answer is refused. Replay tests: the switch off
    gives the recorded meshes of the fixed set, byte for byte; the switch on
    gives volumes within 0.1 % (goal 10); a project saved with an exact import
    opens with the exact body, and opens in a build without this work
    (simulated by dropping the `exact/` entries). Export tests: an exact box
    with a hole (one Extrude of a rectangle with a circle inside; the Hole tool is not exact until stage 4) writes 7 STEP faces.

#### 27. `AGENTS.md`, `README.md`, `docs/app-spec.md`, `docs/exact-status.md` (Modify)

*   **Type / Scope**: Documentation.
*   **Proposed Changes**: Kernel map rows for `exact.blood`, `sk_exact.blood`
    and `brx.blood`. README "Limits": remove the line that says there is no
    STEP or IGES; say which tools are exact. Status record: the stage 2 numbers.

### Stage 3: surfaces and continuity

#### 28. `src/kernel/exsurf.blood` (Create), `src/kernel/exsurf_tests.blood` (Create)

*   **Type / Scope**: Blood module, prefix `xs_`, and its tests.
*   **Proposed Changes**: `XsEdge { curve: BrlCurve, g: u8, side: Option<BrlSurf> }`: a boundary with the
    continuity asked (0, 1 or 2) and the neighbour face to match.
    Every function below takes `mut left: u64` last and `fails { ExError }`.
    `xs_loft(sections: [XsSection], start: XsEdge, end: XsEdge) -> ExBody`
    (`XsSection { loop: SkeLoop, frame: Frame }`; `start` and `end` say how the
    first and last section meet a neighbour face, or G0 with no neighbour),
    `xs_sweep(profile: SkeProfile, frame: Frame, path: BrlCurve, twist_deg: f64, end_scale: f64) -> ExBody`,
    `xs_patch(edges: [XsEdge]) -> ExBody` (a sheet inside a closed ring of 3 to 6 edges),
    `xs_bridge(a: XsEdge, b: XsEdge, tension: f64) -> ExBody` (a sheet between two edges),
    `xs_sew(parts: [ExBody], tol: f64) -> ExBody`,
    `xs_continuity(b, edge) -> XsCont { gap, angle_deg, curv_pct }`. Tests:
    goal 5 numbers on 10 made cases; a loft of two circles sewn with its two
    caps passes `ex_problem`; a sew with a gap over `tol` fails with a sentence.

#### 29. `src/doc/doc.blood`, `src/doc/docops_shape.blood`, `src/doc/doc_graph.blood`, `src/doc/doc_key.blood` (Modify)

*   **Type / Scope**: Replay.
*   **Proposed Changes**: Exact paths for Sweep, Loft, Patch and Sew. Loft and
    Patch get one choice slot per boundary: Position, Tangent, Curvature
    (default Position, so old steps do not change). Step kind
    `FK_BRIDGE` (the next free number in the Sew and Patch group): two edge references, two continuity choices, tension.

#### 30. `src/render/zebra.blood` (Create), `src/render/raster.blood` (Modify), `src/render/post_tests.blood` (Modify)

*   **Type / Scope**: Renderer.
*   **Proposed Changes**: `RenderMesh.build_exact(solid, body) -> RenderMesh`
    takes corner normals from the exact surface. `zb_shade(normal, view) -> u32`
    gives the stripe colour. `Canvas.draw_mesh` uses it when the zebra view is
    on. Test: on a sphere the stripes are unbroken rings (no triangle shows).

#### 31. `src/app/ses_surface.blood` (Create), `src/app/ses_surface_tests.blood` (Create)

*   **Type / Scope**: Blood module, prefix `sess_`, and its tests.
*   **Proposed Changes**: The Bridge surface tool (pick two edges, drag the
    tension). The continuity read-out: with an edge selected between two exact
    faces, the status line shows gap, angle and curvature difference. Tests:
    journey CUJ 3.

#### 32. `src/app/session.blood`, `ses_cmds.blood`, `ses_panel.blood`, `ses_scene.blood`, `shell.blood` (Modify)

*   **Type / Scope**: Session and window.
*   **Proposed Changes**: Commands `CMD_BRIDGE`, `CMD_ZEBRA`. The continuity
    choices in the Loft and Patch panels. `ses_scene.blood` builds render
    meshes with `build_exact` for exact bodies. A "Bridge" button in the
    Change group and "Zebra" in the view controls.

#### 33. `src/app/exact_check.blood`, `docs/exact-status.md`, `AGENTS.md`, `docs/app-spec.md` (Modify)

*   **Type / Scope**: Referee and documentation.
*   **Proposed Changes**: A "surfaces" group in the referee (10 cases: FreeCAD
    reads each sewn body as one valid solid). Stage 3 numbers. Kernel map row
    for `exsurf.blood`.

### Stages 4 to 6 (module level)

| Stage | Files | Done when |
|---|---|---|
| 4 | Create `src/kernel/exssi.blood`, `exbool.blood` and tests. Modify `doc.blood` (Combine, Split and every tool that adds to or cuts from a body: Extrude, Revolve, Sweep, Loft with Add or Cut, Hole), `exact_check.blood` (two boolean groups, 60 fixed pairs each). | Goal 6 at its stage 4 marks: 80 % of simple-surface pairs, 70 % of NURBS pairs, chains reported. Goal 9 holds. |
| 5 | Create `src/kernel/exblend.blood` and tests. Modify `doc.blood` and `docops.blood` (Round edge, Chamfer, Shell, Grow/Shrink), `ses_live.blood` (the edge pull asks the exact tool for its largest size), `exact_check.blood` (rounds group, 60 cases). | Goal 7: 95 % pass, radius within 0.001 mm. |
| 6 | Modify `docops.blood`, `direct.blood` callers, `src/maker/*.blood`, `step_out.blood` (remove `StpoBrep`; a faceted body becomes a `BrlModel` of planes and cylinders). | Goal 6 at its stage 6 marks: 80 % of NURBS pairs, 60 % of chains. Goal 8: the two Gridfinity examples are 100 % exact; the share of the bolt and nut is reported. |

### Order of work

0.  Stage 0.
1.  Stage 1, files 1 to 4 first (no window code), then 5 to 12, then 13 to 15.
2.  Stage 2, files 16 to 18 first (no replay code), then 19 to 24, then 25 to 27.
3.  Stage 3.
4.  Write the file-level list for stage 4. Review it. Then stages 4, 5, 6 the
    same way.

After each stage: full tests, the referee run, the numbers into
`docs/exact-status.md`, a review of the stage's diff, one commit series. No
stage starts before the one before it has passed its numbers.

### Verification Plan

*   **Compilation/Build**: `blood check`; `blood build bw.main -o out/bloodcad --release`.
*   **Unit Tests**: `blood test --timeout 240`, with the switch on and off (the
    replay tests set `Doc.exact_on` themselves). 707 tests pass today.
*   **Static Analysis & Linting**: `blood lint` with no line of level `error`.
*   **Real-child check**: `out/bloodcad --geo-check FOLDER` with 0 FAIL.
*   **Referee**: `out/bloodcad --exact-check FOLDER`, then
    `/Applications/FreeCAD-1.1.1.app/Contents/Resources/bin/freecadcmd tools/check/exact_ref.py FOLDER`.
    The pass rate of each group meets its goal.
*   **Old projects**: `out/bloodcad --exact-check FOLDER --old` replays the fixed
    set. With the switch off every STL hash equals the recorded one. With it
    on every volume is within 0.1 % of the recorded one.
*   **Speed**: `--exact-check` prints each replay time beside its baseline;
    none is over 2 times.
*   **By hand in the window**: journeys CUJ 1 to CUJ 5.

--------------------------------------------------------------------------------

*Drafted with EGM*
