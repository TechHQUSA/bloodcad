# Bendwright in Blood: design and build plan

Date: 2026-12-26. Status: approved by the owner as a one-shot build (no sign-off gate, no Hermes bots).

## Intent

Bendwright is a desktop CAD program for makers and 3D printing. This is a rewrite from scratch in
the Blood language (v0.0.23). The old program was a C++/OpenCASCADE engine plus a Rust viewer and
had no modeling UI. The rewrite must be fast on old hardware, rich in features, easy to learn, and
built around 3D-printer needs.

## Decisions made by the owner

1. Own geometry kernel in pure Blood. No OpenCASCADE, no C++.
2. Depth goes to the interactive modeler. Print tools and maker generators get a first version.
3. Local git only. Name stays Bendwright. Licence stays GPLv3.

## Goals

- One native binary, `bendwright`. With no arguments it opens the modeler. With a subcommand it is a CLI.
- A real modeler: viewport, picking, sketch then extrude, push/pull, booleans, fillet, chamfer, shell,
  transforms, patterns, a feature timeline with edit and rollback, undo, save, export.
- Parametric: named parameters and expressions in every numeric field.
- Print-forward: STL and 3MF export, print checks, auto-orient, split, Gridfinity, threads, holes.
- Crash safety: a crash loses at most the operation that caused it.

## Non-goals (v0.1)

- STEP, IGES and BREP exchange (not possible without an exact B-rep kernel).
- Opening old `.flexproj` files or keeping old op `typeId` strings.
- Constraint solver for sketches, assemblies, surfacing, rendering, AI, cloud services.
- Windows. Blood's Windows support is experimental.

## Anti-goals

- No telemetry, accounts or network access. The package has no `.Net` capability.
- No GPU requirement for the viewport.

## Approaches considered

| Area | Chosen | Rejected | Why |
|---|---|---|---|
| Kernel | Watertight triangle meshes with a face table (surface kind + lineage tag) | SDF kernel; OCCT through FFI | Meshes are exact for planar parts, cheap on old CPUs, and are what printers consume. |
| Booleans | BSP-tree CSG on convex polygons, then weld, T-junction repair and planar re-meshing | Triangle-triangle intersection with an AABB tree | BSP CSG is short and robust. The cleanup pass keeps meshes manifold and small. |
| Viewport | Software rasterizer (z-buffer + ID buffer) uploaded as one image per frame | `ui.canvas` (128-triangle limit); `gpu` package (has no backend) | Works on any machine, gives picking for free, and is testable without a window. |
| Process model | One process, recipe-based recovery file | Two processes with shared memory | The split existed to contain OCCT crashes. Blood traps are contained by replay plus poisoning. |
| History | Linear feature list, replay with a cached prefix | Dependency graph with partial regeneration | Replay of a cached prefix is simple and fast enough for maker-size models. |

## Architecture

One package, `bendwright`. World is Z-up, millimetres, `f64`.

| Namespace | Role |
|---|---|
| `bw.geo` | `V2`, `V3`, `M4` (affine), `Plane`, `Frame`, `Aabb`. |
| `bw.mesh` | `Solid` (positions, triangles, per-triangle face index, face table), validation, volume, weld, feature edges. |
| `bw.tri2` | 2D polygons: area, containment, ear-clip triangulation with holes, arcs, rounded rectangles. |
| `bw.prim` | Box, cylinder, cone, sphere, torus, extrude, revolve, layered loft. |
| `bw.csg` | Union, subtract, intersect and the cleanup pipeline. |
| `bw.ops` | Fillet and chamfer (edge cutters), shell, push/pull, mirror, patterns, split, hole. |
| `bw.maker` | Gridfinity bin and baseplate, thread, bolt, nut, print check, auto-orient. |
| `bw.expr` | Expression parser and evaluator. |
| `bw.doc` | Document: parameters, profiles, features, regeneration, undo, recovery. |
| `bw.io` | STL, OBJ, 3MF, project file, PNG. |
| `bw.render` | Camera, rasterizer, picking, overlays. |
| `bw.app` | Window, panels, tools, hotkeys. |
| `bw.cli` | Subcommands. |

### Solid and face lineage

`Solid { pos: Vec<V3>, tri: Vec<u32>, tface: Vec<u32>, faces: Vec<Face> }`.
`Face { feat: u32, local: u32, surf: Surf }` where `Surf` is `Plane`, `Cyl` or `Free`.
A face tag `(feat, local)` names the feature that made the face. Later features refer to faces by
tag, and to edges by a pair of tags. Tags survive booleans, so references stay attached after
upstream edits. A tag can resolve to several faces (for example after a pattern); the op then
applies to all of them.

A valid solid is closed (every directed edge has exactly one opposite), has positive volume and has
no degenerate triangles. Every feature result is validated. A failed result marks the feature
broken and keeps the previous state.

### Booleans

1. Convert both solids to convex polygons with planes and face indices.
2. Keep polygons that lie outside the other solid's bounding box without clipping.
3. Clip the rest with arena-based, iterative BSP trees (no recursion).
4. Weld vertices on a spatial hash, then repair T-junctions.
5. Merge coplanar adjacent planar faces. Re-mesh each planar face from its boundary loops and drop
   vertices that touch exactly two planar faces. If a face has a non-simple boundary, keep its
   fragments.
6. Validate.

### Fillet, chamfer, shell

- Fillet and chamfer subtract (convex edge) or add (concave edge) a cutter built along the edge.
  Supported edges: straight edges between planar faces, and circular edges between a plane and a
  cylinder. Other edges are refused with a reason.
- Shell subtracts an inward vertex-offset copy. Open faces are pushed outward so the cavity opens.
  The result is validated; thick walls relative to features can be refused.

### Document

- `Feature { id, name, enabled, op }`. `op` is an enum; numeric parameters are expression strings.
- Regeneration walks the list. Each feature has a signature (its op with evaluated numbers). The
  cached prefix whose signatures match is reused; the rest is replayed. Shapes live in an arena and
  snapshots hold indices.
- Rollback bar: features after the bar are not replayed.
- Undo and redo store the recipe (features, parameters, profiles). Restore, then regenerate.
- Recovery: after each commit the recipe is written atomically to the app data folder. Before a
  commit runs, an in-flight marker names the feature. On start, a leftover marker poisons (disables)
  that feature, so replay cannot crash again.
- Project file `.bwproj`: zip with `manifest.json`, `assets/<hash>.stl` for imports, `thumbnail.png`.

### Viewport and interaction

- Rasterizer: z-buffer, ID buffer (body + face), smooth shading on curved faces, feature edges,
  ground grid, axes, selection and hover tint, gizmo and sketch overlays.
- Dynamic resolution: half resolution while the camera moves, full when still.
- Camera: orbit, pan, zoom to cursor, frame, standard views, perspective or orthographic.
- Selection filters: body, face, edge. Hover highlight. Shift adds.
- Hotkeys follow Blender and Plasticity: G/R/S with X/Y/Z locks and typed values, E extrude or
  push/pull, F fillet, B boolean, Space command search, Delete, Cmd+Z, Cmd+S.
- Sketch mode on the XY plane or on a planar face: rectangle, circle, polygon, slot, with grid and
  point snapping. Overlapping shapes are unioned; nested shapes become holes.

### Print tools

- Printer and material profiles with presets. Usable in expressions (`printer.nozzle`).
- Print check: manifold, bed fit, overhang area against the profile angle, thin walls by ray
  sampling, volume and mass.
- Auto-orient: test face normals as "down" and score overhang area and bed contact.
- Split by plane with optional alignment pins.
- Gridfinity uses the kennetek constants: 42 mm pitch, 7 mm unit, 41.5 mm bins, 3.75 mm corner
  radius, 4.4 mm lip, 6.5 x 2.4 mm magnet holes.

## Build order

1. `geo`, `mesh`, `tri2`, `prim` with tests (volume, manifold).
2. `csg` with tests (exact volumes for boxes, manifold results for curved cases).
3. `ops`, `maker` with tests.
4. `expr`, `doc`, `io` with tests (regen, undo, recovery, STL and 3MF round trips).
5. `render` with a headless test, and `bendwright render` to PNG for visual checks.
6. `cli`.
7. `app`: shell, viewport, selection, tools, sketch mode, timeline, file commands.
8. `blood check`, `blood lint`, `blood build`, sample projects, README, commit.

## Verification

- `blood test` for every namespace.
- CLI smoke runs: Gridfinity bin to 3MF, a sample project rendered to PNG and inspected.
- App: offscreen window frame written to PNG and inspected.

## Left to the builder

Exact panel layout, colours, tessellation tolerances, and which generators beyond Gridfinity fit.
