The program is now named BloodCAD.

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
| Process model | One process, recipe-based recovery file | Two processes with shared memory | The split existed to contain OCCT crashes. A Blood trap ends the process (v0.0.23 has no way to catch one), so the recovery file is the safety net. |
| History | Linear feature list, replay with a cached prefix | Dependency graph with partial regeneration | Replay of a cached prefix is simple and fast enough for maker-size models. |

## Architecture (as built)

One package, `bendwright`, one namespace `bw`. Blood has no imports and a child namespace cannot see
its parent, so every file is `namespace bw` and each module has a name prefix. World is Z-up,
millimetres, `f64`. Review findings from the three design reviews are folded in below.

| Files | Prefix | Role |
|---|---|---|
| `src/kernel/geo.blood` | none | `V2`, `V3`, `M4` (affine), `Frame`, `Aabb`. |
| `src/kernel/mesh.blood` | `Solid.` | Closed triangle mesh, face table, validation, volume, weld, feature edges, point-in-solid. |
| `src/kernel/poly.blood` | `poly_` | 2D polygons: area, containment, triangulation with holes. |
| `src/kernel/prim.blood` | `prim_`, `loop_` | Box, cylinder, cone, sphere, torus, extrude, revolve, loft. |
| `src/kernel/csg.blood` | `csg_` | Union, subtract, intersect. |
| `src/kernel/ops.blood` | `ops_` | Fillet, chamfer, shell, offset, push/pull, hole, mirror, patterns, split. |
| `src/maker/*.blood` | `gf_`, `th_`, `fs_`, `pc_` | Gridfinity, threads, fastener table, print check and auto-orient. |
| `src/doc/expr.blood`, `sketch.blood` | `expr_`, `sk_` | Expressions; sketch shapes, snapping, profiles. |
| `src/doc/doc.blood`, `docops.blood` | `doc_`, `feat_` | Document: steps, named values, replay, undo, project file. |
| `src/io/*.blood` | `stl_`, `obj_`, `tmf_`, `png_` | STL, OBJ, 3MF, PNG. |
| `src/render/*.blood` | `rs_`, `Canvas.`, `Camera.` | Camera, software rasterizer, picking buffer, bitmap font. |
| `src/app/session.blood`, `ses_*.blood` | `ses_`, `Session.` | Tools, selection, sketch mode, viewport drawing. No window code. |
| `src/app/shell.blood` | `shell_` | Window, panels, hotkeys, dialogs, main loop (`ui` package). |
| `src/cli/cli.blood` | `cli_` | Subcommands. |

### Solid and face lineage

`Solid { pos: Vec<V3>, tri: Vec<u64>, tface: Vec<u64>, faces: Vec<Face> }`.
`Face { feat, local, kind (PLANE, CYL, FREE), o, n, r }`. The tag `(feat, local)` names the step
that made the face. Later steps refer to a face by tag plus a hint point (`FRef`), and to an edge by
the two tags of the faces that meet there plus a point (`ERef`). Tags survive booleans. When a tag
matches several faces (after a pattern or a mirror), the hint point picks the nearest.

Two validity levels. `problem()` is strict: every edge is used by exactly two triangles. Primitives
pass it. `closed_problem()` is the level every boolean result must pass: every edge is walked as
often one way as the other, and the volume is positive. It accepts bodies that touch themselves
along an edge, which exact booleans can make.

### Booleans

1. Only triangles near the overlap of the two bounding boxes take part. Triangles outside that box
   are kept or dropped whole. This keeps trees small on large bodies.
2. Each solid gets an arena BSP tree (no recursion) of its nearby triangles, largest flat faces
   first. The other solid's polygons are cut by the tree and classified inside or outside.
   Coplanar pieces are decided by plane identity and tested from both sides.
3. A triangle whose pieces all survive is put back whole.
4. Kept pieces are welded. Where a vertex of one piece lies on an edge of another, the edge gets
   that vertex, so neighbours share every vertex.
5. Pieces are merged per face (flat faces) or per source facet (curved faces), boundary loops are
   chained, vertices that are not corners are removed everywhere at once, and each region is
   triangulated again. Only touched regions are re-meshed.
6. The result must be closed. A point budget stops runaway cases with a plain message.

Tolerances: plane side 1e-8, weld 1e-5, on-edge 2e-5, collinear 1e-6, box margin 0.01 mm.
Tests: fixed cases with exact volumes, and random pairs and chains of boxes, cylinders and spheres
(half of them on a 1 mm lattice to force coplanar faces) that check
`vol(A or B) + vol(A and B) = vol(A) + vol(B)` and that every result is closed.

### Fillet, chamfer, shell

- Fillet and chamfer subtract (convex edge) or add (concave edge) a cutter built along the edge.
  Supported edges: straight edges between flat faces, and circles or arcs between a flat face and a
  cylinder (so the top of a box with rounded corners works all the way round). Other edges are
  refused with a reason.
- Shell subtracts an inward vertex-offset copy. Each vertex moves so that it stays on every moved
  face plane. Open faces are pushed outward so the cavity opens. A wall that is too thick for the
  shape is refused.
- Gridfinity and threads are meshed directly, not built with booleans.

### Document

- `Feature` is one struct for every step kind: `kind`, `op` (new body, add, cut, intersect), target
  `body`, `frame`, `sketch`, expression slots `x`, option `flag`s, `faces`, `edges`, `text`.
  `feat_slots(kind)` and `feat_flags(kind)` describe the slots, so panels are generic.
- Replay walks the list. Each step has a key: a hash chained from the previous key, the step
  (without its name) and its evaluated numbers. A cache maps key to what the step did. An unchanged
  prefix costs nothing; a changed value replays from the first step whose numbers changed.
- A step that fails keeps its error text and is skipped. Later steps still run.
- History marker (`cursor`): steps after it are kept but not replayed.
- Undo and redo store copies of the saved data (steps, values, body properties) and replay.
- A step on a flat face follows that face when the model changes (`doc_frame`).
- Project file `.bwproj`: zip with `manifest.json`, `doc.json`, `assets/<key>.stl` for imports.
- Recovery (simplified after review): the shell writes a recovery copy of the project at most every 10 s after a change
  while there are unsaved changes and offers it at the next start.

### Viewport and interaction

See `docs/app-spec.md` for the full behaviour. In short:

- Software rasterizer: z-buffer, id buffer (body and face), smooth shading on curved faces, feature
  edges, bed grid, hover and selection tint, sketch and tool overlays, bitmap font labels.
- Fast path: draw only when something changed; one pixel per point while moving, full pixel scale
  when still.
- macOS gives no right or middle button, so: left drag orbits, Shift pans, two-finger scroll orbits,
  wheel zooms.
- Tools are live steps: starting a tool adds the step at once, so the preview is the real result.
- The session (`Session`) has no window code and is tested headless. The shell draws the session's
  view-model (`toolbar()`, `panel()`, lists) and forwards input.

### Print tools

- Printer and material presets, saved in the project.
- Print check: closed mesh, bed fit, overhang area against the material's angle, thin walls by ray
  sampling, volume, mass and layer count.
- Auto-orient, drop to bed, split by plane, grow/shrink for fit clearance.
- Holes: clearance, tap drill, heat-set insert, counterbore and countersink presets from the
  fastener table; teardrop holes that print sideways without supports; modelled threads M2 to M12.
- Gridfinity uses the common constants: 42 mm pitch, 7 mm unit, 41.5 mm bins, 3.75 mm corner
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
