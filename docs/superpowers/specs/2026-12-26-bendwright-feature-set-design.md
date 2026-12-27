The program is now named BloodCAD.

# Bendwright: the full feature set

Status: frozen for review.

## Intent

The owner pasted the feature list of the old Bendwright (the C++ / OCCT program) and said: "Ensure we have this feature set".
This design closes every gap between that list and the Blood program, inside the decisions already made:
the kernel is our own mesh kernel in pure Blood, the program is an interactive modeler, there is no cloud.

## Goals

- Every line of the pasted list has a working answer in the app, in the command line, or both.
- Each answer has tests. File formats are checked against other programs on this machine (FreeCAD 1.1.1, Blender, Inkscape).
- Old project files still open.

## Non-goals

- No exact B-rep kernel. Curved faces are triangles inside the program. Import of STEP, IGES and BREP turns faces into triangles at once.
- No assembly joints, no drawings, no CAM.

## Anti-goals

- A new step kind must not break replay of old documents.
- A file from outside (STEP, IGES, BREP, DXF, SVG, airfoil) must never close the program: every reader has size limits and fails with a reason.
- A worker process must not make the simple case slower: a field change on a small part still shows in the same frame.

## Approaches

1. **Mesh answers in pure Blood (chosen).** Each feature of the list gets its mesh form. Exchange formats are written and read by our own code. Fits decision 1 and stays fast.
2. Link OCCT for the exchange formats. Refused: the owner chose a pure Blood kernel and no C++.
3. Leave out what a mesh kernel does badly (STEP, IGES, BREP import, constraints). Refused: the owner asked for the set.

## Gap table

`=` present today. `+` added by this design. The last column is the package that builds it.

| List entry | Today | Answer | Pkg |
|---|---|---|---|
| Extrude (new, union, subtract, intersect) | = | | |
| Extrude with draft | | + slot "Draft angle" on Extrude | K1, W1 |
| Revolve, primitives | = | | |
| Sweep | | + profile along a path sketch, with twist and end scale | K1, W1 |
| Loft, guided loft | | + through 2 or more section sketches; optional guide path | K1, W1 |
| Boundary fill | | + "Fill": the closed space at a clicked point, bounded by bodies (also an enclosed cavity) | K1, W1 |
| Patch | | + "Patch": close every open edge loop of a body (imported meshes) | K1, W1 |
| Boolean, copy, delete | = | | |
| Split | one side | + flag "Keep both sides" | W1 |
| Separate | | + one body per connected part | K1, W1 |
| Sew | | + join bodies whose open edges meet into one closed body | K1, W1 |
| Move, rotate, scale, mirror, pattern | = | | |
| Align | | + align body boxes (min, centre, max per axis) or put face on face | W1 |
| Batch | | + Move, Rotate, Scale, Mirror, Align, Delete, Hide on every selected body | W2 |
| Axis and plane transforms | | + Rotate, Circular pattern, Mirror, Split can use a construction axis or plane | D1, W2 |
| Fillet (with fallbacks), chamfer, shell | = | | |
| Taper | | + "Taper": a body gets narrower along an axis by an angle | K1, W1 |
| Threads: standard | = | | |
| Threads: trapezoidal, square, buttress, rounded | | + thread profile choice on rod, bolt, nut, threaded hole | M1, W1 |
| Push/pull | = | | |
| Move face, scale face, resize cylinder, face tweak, merge faces, defeature, move hole | | + seven direct steps | K2, W1 |
| Construction planes and axes | | + steps Plane and Axis; other steps can follow them | D1, W2 |
| Sketch: lines, circles, polygons | = | | |
| Sketch: arcs, splines, text, offset | | + arc segments in paths, spline shape, text shape, offset of a shape, open paths | S1, W2 |
| Sketch: constraints, dimensions, solver | own sizes only | + constraints between shapes with a numeric solver | S1, W2 |
| Sketch: SVG, DXF, airfoil import | | + readers that give sketch shapes; NACA 4-digit generator | I1, W2 |
| Topological naming | = | | |
| Sheet unfolding to flat patterns | | + "Unfold": flat pattern of a bent sheet body, as a body and as DXF or SVG | U1, W1 |
| One feature list with a rollback bar | = | | |
| Body placements outside the history | | + "Place": a body moves without a replay | D1, W2 |
| Dependency graph, partial regeneration | linear chain | + a step replays only when a body it reads changed | D1 |
| Transactional edits, validation, rollback | partial | + an accepted step that fails or gives an open body is refused and the document stays as it was | D1, W2 |
| Global undo and redo | = | | |
| Bake a body | | + "Bake": the body becomes one stored mesh step | D1, W2 |
| Named parameters with expressions | = | | |
| Profiles in expressions | | + `layer`, `nozzle`, `bed_x`, `bed_y`, `bed_z`, `shrink`, `density`, `fit` read the chosen printer and material | D1 |
| Body name, colour, visibility | = | | |
| Groups | | + a group name per body; the list shows groups | D1, W2 |
| Crash journal, checkpoints, recovery | every 10 s | + the journal is written after each accepted change | D1, W2 |
| Separate geometry process, previews, cancel, watchdog | | + `--worker` process: replay runs outside the window process | G1 |
| Shared-memory mesh transfer, gates | | + meshes come back through a mapped file; a gate test holds "Place" under 1 ms | G1, D1 |
| Project file with thumbnail | no picture | + `thumb.png` in the project file | D1, W2 |
| Import STEP, IGES, BREP | | + readers that tessellate (see limits) | X2 |
| Import STL as solid or reference mesh | solid | + reference bodies: shown, snapped to, not printed, not changed | D1, W2 |
| Import DXF, SVG | | + into a sketch | I1, W2 |
| Export STEP, IGES, BREP, glTF | | + writers | X1 |
| Export STL, 3MF, OBJ | = | | |
| Export DXF, SVG | | + a section of a body, a sketch, or a flat pattern | I1, W1 |
| Viewer | = | + restart of the geometry process | G1 |
| Gridfinity: clearance, depth, pockets with finger holes | | + three options and pocket shapes | M1, W1 |
| Magnet library | | + sizes, fits, pocket step, reference magnet body | M1, W1 |

## Shared rules for every package

- Read `AGENTS.md` first. One namespace `bw`. New top-level names start with the package prefix.
- A new field on a struct that is saved (`Feature`, `SkShape`, `Sketch`, `DocData`, `DocBodyProp`) has the type `Option<...>`. A test proved that a missing `Option` field decodes as `.None`, and that any other missing field fails. So old files open.
- A function that makes a solid returns a solid that passes `is_closed()` (and `problem() == ""` when it is built from rings), or it fails with a sentence a maker understands. Tests assert this.
- Every reader of outside data has a size limit on input bytes, counts and coordinates (finite, inside 1 km), and a test with damaged input. No index arithmetic may trap.
- Curves are flattened to `CHORD_TOL` (0.02 mm).
- No package of wave 1 edits a file of another package. Wave 1 adds library code and tests only: no step kinds, no commands, no window code.

## Wave 1: libraries (parallel, one git worktree each)

### K1. Shapes (`src/kernel/shape.blood`, `shape_tests.blood`; prefix `shp_`)

```
pub struct ShpError { pub msg: str }
pub struct ShpSection { pub ring: Loop2, pub frame: Frame }
pub fn shp_offset_loop(l: Loop2, d: f64) -> Loop2 fails { ShpError }       // d > 0 grows; round joins; fails when the loop closes up or crosses itself
pub fn shp_offset_profile(p: Profile, d: f64) -> Profile fails { ShpError } // holes move the other way
pub fn shp_extrude_draft(p: Profile, f: Frame, z0: f64, z1: f64, draft_deg: f64) -> Solid fails { ShpError }
pub fn shp_sweep(p: Profile, f: Frame, path: [V3], closed: bool, twist_deg: f64, end_scale: f64) -> Solid fails { ShpError }
pub fn shp_loft(sections: [ShpSection]) -> Solid fails { ShpError }
pub fn shp_loft_guided(sections: [ShpSection], guide: [V3]) -> Solid fails { ShpError }
pub fn shp_taper(s: Solid, o: V3, axis: V3, deg: f64) -> Solid fails { ShpError }
pub fn shp_separate(s: Solid) -> Vec<Solid>
pub fn shp_sew(parts: [Solid], tol: f64) -> Solid fails { ShpError }
pub fn shp_patch(s: Solid) -> Solid fails { ShpError }
pub fn shp_open_edges(s: Solid) -> u64
pub fn shp_fill(tools: [Solid], at: V3) -> Solid fails { ShpError }
```

- Sweep: frames along the path that do not twist by themselves (rotation-minimizing); mitre at sharp corners; fails when the path bends tighter than the profile is wide.
- Loft: each section has one loop; loops are resampled to one point count by length, and their start points are lined up to give the least twist. Sections must not cross.
- Guided loft: between the sections, each ring is moved and scaled so that it touches the guide.
- Taper: points move toward or away from the axis by `tan(deg) * height`; fails when a part closes up.
- Fill: the cell at `at`. Inside some tools: their common part minus the other tools. Inside none: the enclosed cavity around `at`, found as (box of all tools) minus (all tools), the connected part that holds `at`; fails when that part reaches the box.
- Tests: volumes against closed forms (drafted box, swept circle = torus section, loft of two squares = frustum), `problem()`, each failure case.

### K2. Direct face edits (`src/kernel/direct.blood`, `direct_tests.blood`; prefix `dir_`)

```
pub struct DirError { pub msg: str }
pub fn dir_move_face(s: Solid, face: u64, d: V3, feat: u64) -> Solid fails { DirError }
pub fn dir_scale_face(s: Solid, face: u64, k: f64, feat: u64) -> Solid fails { DirError }
pub fn dir_resize_cyl(s: Solid, face: u64, r: f64, feat: u64) -> Solid fails { DirError }
pub fn dir_tweak_face(s: Solid, face: u64, edge_a: V3, edge_b: V3, deg: f64, feat: u64) -> Solid fails { DirError }
pub fn dir_merge_faces(s: Solid, faces: [u64]) -> Solid fails { DirError }
pub fn dir_defeature(s: Solid, faces: [u64], feat: u64) -> Solid fails { DirError }
pub fn dir_move_hole(s: Solid, face: u64, d: V3, feat: u64) -> Solid fails { DirError }
```

- Move, scale, tweak: the points of the face move; the faces around it follow. The face table is updated (a neighbour that is no longer flat becomes `FREE`). The result must be closed, keep positive volume and keep every triangle facing out; if not, the step fails with "This change makes the body cross itself".
- Resize cylinder: the points of a `CYL` face move to the new radius; works for a hole and for a boss.
- Merge faces: faces that lie in one plane (or one cylinder) and touch become one face entry; triangles do not change.
- Defeature: the faces are removed and each open loop is closed with a flat cap where the loop is flat, else with the surface of the neighbour extended (a hole in a flat wall, a fillet between two flat faces); fails with a reason on other shapes.
- Move hole: defeature of the hole faces, then the same hole cut again at the new place.

### S1. Sketch geometry (`src/doc/sketch.blood` owned; new `sk_curve.blood` `skc_`, `sk_solve.blood` `sks_`, `sk_text.blood` `skt_`, and tests)

- `SkShape` gets `bulge: Option<Vec<f64>>` (one per point of a path: the arc to the next point, DXF meaning, 0 = line), `open: Option<bool>` (an open path makes no profile; it is a sweep path, a guide or an axis) and `text: Option<str>`.
- New kinds: `SK_SPLINE = 6` (a smooth closed or open curve through `pts`), `SK_TEXT = 7` (`a` position, `r` height, `rot`, `text`; it gives many loops, with holes).
- `sk_profiles`, `sk_segments`, `sk_pick`, `sk_snap`, `sk_bbox`, `sk_move/rotate/scale/mirror`, `sk_dims` handle the new data. New: `sk_open_paths(s: Sketch) -> Vec<Vec<V2>>`, `skc_arc3(a, m, b) -> SkShape` (an open path with one bulge), `skc_offset(sh: SkShape, d: f64) -> Vec<SkShape>`, `skc_fillet(mut sh: SkShape, corner: u64, r: f64) -> bool`.
- Text: a stroke font for ASCII 32..126 written by hand as lines and arcs on a grid; each glyph is thickened through a distance field and traced to loops (outer and holes), so no 2D boolean is needed. `skt_loops(text: str, height: f64, weight: f64) -> Vec<Vec<V2>>`. At most 200 characters.
- Constraints: `Sketch` gets `cons: Option<Vec<SkCon>>`.
  ```
  pub struct SkRef { pub shape: u64, pub part: u64 }      // part: 0..99 point k of the shape, 100.. side k - 100, 1000 the centre, 1001 the radius
  pub struct SkCon { pub id: u64, pub kind: u8, pub a: SkRef, pub b: SkRef, pub value: str }   // value: an expression, "" when not used
  SKC_COINCIDENT, SKC_HORIZONTAL, SKC_VERTICAL, SKC_PARALLEL, SKC_PERPENDICULAR, SKC_EQUAL, SKC_DISTANCE, SKC_ANGLE, SKC_RADIUS, SKC_FIX, SKC_TANGENT, SKC_MIDPOINT, SKC_CONCENTRIC, SKC_ON_LINE
  pub struct SksReport { pub ok: bool, pub free: u64, pub worst: f64, pub failed: Vec<u64> }
  pub fn sks_solve(mut s: Sketch, env: Env, held: SkRef) -> SksReport
  ```
  The solver takes the numbers of every shape as unknowns, each constraint as one or two equations, and runs damped least squares (numeric derivatives, at most 60 rounds, at most 400 unknowns). `held` is the point the user drags (it stays). When it does not converge the sketch is left as it was and `failed` names the constraints. `free` is the count of degrees of freedom left (unknowns minus rank).
- Tests: a rectangle made of a path with horizontal, vertical and distance constraints solves to the sizes; two circles tangent; a clash is reported; text "A8" gives 2 outer loops and 3 holes; spline through 4 points passes through them; offset of a square by 2 has area (w + 4)^2 minus the corner rounding.

### I1. 2D files (`src/io/svg.blood` `svg_`, `dxf.blood` `dxf_`, `airfoil.blood` `af_`, `section.blood` `sec_`, and tests)

```
pub fn svg_import(text: str) -> Vec<Vec<V2>> fails { IoError }     // closed loops in mm, y up; path (M L H V C S Q T A Z), rect, circle, ellipse, polygon, polyline, line, transforms, viewBox, units
pub fn svg_export(loops: [Vec<V2>], marks: [Vec<V2>]) -> str         // loops black, marks (bend lines) red; 1 unit = 1 mm
pub fn dxf_import(text: str) -> Vec<Vec<V2>> fails { IoError }     // LINE, LWPOLYLINE (bulge), POLYLINE, CIRCLE, ARC, ELLIPSE, SPLINE; loose ends within 0.01 mm are joined to loops; $INSUNITS
pub fn dxf_export(loops: [Vec<V2>], marks: [Vec<V2>]) -> str         // R12 ASCII, layers CUT and BEND
pub fn af_naca4(code: str, chord: f64, n: u64) -> Vec<V2> fails { IoError }
pub fn af_dat(text: str, chord: f64) -> Vec<V2> fails { IoError }  // Selig and Lednicer forms
pub fn sec_cut(s: Solid, f: Frame) -> Vec<Vec<V2>>                   // the section of a body in the plane of the frame, as closed loops
pub fn sec_outline(s: Solid, f: Frame) -> Vec<Vec<V2>>               // the shadow of a body along the frame's z
```

Limits: 8 MB of text, 20,000 loops, 200,000 points. Check: Inkscape opens the SVG we write and its own export of the same file reads back with the same area; FreeCAD reads the DXF we write.

### M1. Maker parts (`src/maker/thread.blood`, `gridfinity.blood` owned; new `magnet.blood` `mg_`, and tests)

- Threads: `pub const TH_METRIC, TH_TRAPEZOID, TH_SQUARE, TH_BUTTRESS, TH_ROUND: u8`; `th_rod_of(form: u8, d, pitch, len) -> Solid`, `th_tap_of(form, d, pitch, len, clearance) -> Solid`, `th_nut_of`, `th_bolt_of`; `th_forms() -> Vec<str>`; `th_standard(form: u8, d: f64) -> f64` (the usual pitch: Tr and Rd tables). The old functions stay and call the new ones with `TH_METRIC`. Each form has the standard flank angles (60, 30, 0, 45/3 buttress, 30 round with radii). A test checks that a nut of each form goes on its rod: the two bodies do not cut each other (`csg_intersect` volume under 1 mm3) at the stated clearance.
- Magnets: `mg_table() -> Vec<MgSize>` (6x2, 6x3, 8x2, 8x3, 10x2, 10x3, 10x5, 12x2, 12x3, 12x4), `mg_fits() -> Vec<str>` ("Press", "Snug", "Glue"), `mg_pocket(size: MgSize, fit: u8, frame: Frame, sealed: bool, layer: f64) -> Solid` (the tool to cut: a cylinder with the fit clearance and a small lead-in; `sealed` leaves a roof of 2 layers for a pause-and-insert print), `mg_body(size, frame) -> Solid`.
- Gridfinity: `GfBin` gets `clearance` (per side, default 0.25), `depth` (0 = full; else the cavity depth from the top) and `pockets: Vec<GfPocket>` (`GfPocket { outline: Vec<V2>, depth: f64, finger: f64 }`: an outline in the bin's own millimetres, cut from a solid top; `finger` > 0 adds a round finger scoop of that diameter at the middle of the longest side). `gf_pocket_rect/round/slot` make outlines. The default bin does not change (a test holds its volume).

### U1. Unfold (`src/maker/unfold.blood`, `unfold_tests.blood`; prefix `uf_`)

```
pub struct UfError { pub msg: str }
pub struct UfPattern { pub loops: Vec<Vec<V2>>, pub bends: Vec<Vec<V2>>, pub thickness: f64, pub area: f64 }
pub fn uf_unfold(s: Solid, seed_face: u64, k_factor: f64) -> UfPattern fails { UfError }
pub fn uf_body(p: UfPattern) -> Solid
pub fn uf_net(s: Solid, seed_face: u64) -> Vec<UfPattern>     // paper model: every face, cut into pieces that do not overlap
```

- Sheet mode: the seed is a flat face of a body with one thickness. The side that holds the seed is followed across bends (cylinder faces and sharp folds); thickness faces are found by their width and left out. Flat faces keep their shape; a bend becomes a strip whose length uses the neutral line (`k_factor`, default 0.4). Bend centre lines go to `bends`. Fails with a reason when the side cannot lie flat (a closed tube, a doubly curved face) or when parts would overlap.
- Tests: an L bracket and a U channel made by extrude give the right flat length; a cylinder half shell; the pattern area times thickness is near the body volume; `uf_body` passes `problem()`.

### X1. 3D export (`src/io/gltf.blood` `gltf_`, `step_out.blood` `stpo_`, `iges_out.blood` `igso_`, `brep_out.blood` `brpo_`, and tests)

```
pub struct XPart { pub name: str, pub color: u32, pub solid: Solid }
pub fn gltf_encode(parts: [XPart]) -> Vec<u8>      // binary .glb, one mesh and one material per part, millimetres scaled to metres, Y up
pub fn stpo_encode(parts: [XPart]) -> str          // ISO 10303-21, AP214; one MANIFOLD_SOLID_BREP per part
pub fn igso_encode(parts: [XPart]) -> str          // IGES 5.3; trimmed plane surfaces (144 on 108/190) with a colour
pub fn brpo_encode(parts: [XPart]) -> str          // OpenCascade BREP text, one compound of solids
```

- A flat face of the kernel (`PLANE`) is written as one planar face with its real outline (outer loop and holes, from the face's boundary edges). A cylinder face (`CYL`) is written as a true `CYLINDRICAL_SURFACE` when its outline is two circles and no more; else, and for `FREE` faces, each triangle is one planar face.
- Check with `freecadcmd`: each file loads, the shape `isValid()`, it is a solid, and its volume is within 0.1 % (0.5 % with curved faces) of `Solid.volume()`. Check glTF with Blender (`--background`): same triangle count and box. The check scripts go in `tools/check/` and are run by hand; the unit tests check structure and a round trip where a reader exists.

### X2. 3D import (`src/io/brl.blood` `brl_`, `step_in.blood` `stpi_`, `iges_in.blood` `igsi_`, `brep_in.blood` `brpi_`, and tests)

```
pub struct BrlModel { ... }   // faces, each with a surface and loops of edges; edges with a curve and two end points; shared edges are stored once
pub fn brl_mesh(m: BrlModel, tol: f64) -> Vec<Solid> fails { IoError }   // one solid per closed shell; an open shell comes back as an open mesh
pub fn stpi_decode(text: [u8]) -> BrlModel fails { IoError }
pub fn igsi_decode(text: [u8]) -> BrlModel fails { IoError }
pub fn brpi_decode(text: [u8]) -> BrlModel fails { IoError }
```

- Surfaces: plane, cylinder, cone, sphere, torus, B-spline (rational too), surface of extrusion, surface of revolution. Curves: line, circle, ellipse, B-spline (rational too), polyline.
- Tessellation: each edge is sampled once, so both faces that share it get the same points and the mesh is closed by construction. Each face: its loops are mapped to the surface's own (u, v), triangulated there with `poly_triangulate`, and inner triangles are split until the surface is within `tol`. A seam of a closed surface is handled by cutting the (u, v) domain.
- A face with a surface we cannot read is left out, and the report names its type; the body is then an open mesh and comes in as a reference body.
- Limits: 64 MB of text, 2,000,000 entities, 5,000,000 triangles.
- Test files are made with `freecadcmd` (script in `tools/check/make_samples.py`, results kept small in `tests/data/`): box with hole, filleted box, sphere, torus, cone, lofted solid (B-spline faces), a part with 2 solids. Acceptance: closed, volume within 0.5 % of FreeCAD's value, for STEP, IGES and BREP.
- Order inside the package: `brl` and STEP first, then BREP, then IGES.

### D1. Document core (`src/doc/doc.blood`, `docops.blood` owned; new `doc_graph.blood`, `doc_body.blood`, `doc_journal.blood`, and tests)

- **Partial replay.** The key of a step is the hash of its own data and values and of the tags of the bodies it reads (`feat_reads(f) -> Vec<u64>`: `body`, `tool`, the bodies of `faces` and `edges`; a kind that is not known reads every body). A change to one body no longer replays steps on other bodies. Test: 10 boxes each with a fillet; changing box 3 runs 2 steps, not 14.
- **Optional data.** `Feature` gets `parts: Option<Vec<FeatPart>>` (`FeatPart { frame: Frame, sketch: Sketch }`: more sections, a path, a guide) and `plane: Option<u64>` (the id of a Plane or Axis step that gives the frame). `DocBodyProp` gets `group: Option<str>` and `place: Option<Frame>`. `DocData` gets `refs: Option<Vec<u64>>` (ids of reference bodies). A step whose `x` is shorter than its slot list uses the defaults for the rest.
- **Planes and axes.** `FK_PLANE = 80` (slots Offset, Angle; from a face, from another plane, or from 3 points in `frame`), `FK_AXIS = 81` (through a cylinder face, an edge, or 2 points). They make no body. `doc_frame` follows `plane` when it is set. `Doc.frames() -> Vec<DocFrame>` lists them for the window.
- **Placements.** `Doc.place(id, frame)` sets where a body is shown, printed and exported. It is applied after the replay to the body in `doc.bodies`; steps still read the body where the history made it. No step is replayed. Gate test: placing a body of 100,000 triangles takes under 1 ms (points only; draw data is the session's work).
- **Groups, reference bodies.** `Doc.set_body_group`, `Body.group`, `Body.reference`. A reference body may be open; steps that change it fail with "This is a reference body"; export and print check skip it.
- **Bake.** `Doc.bake(id)`: the body's mesh is stored as an asset; the steps that only this body needs are removed; one Import step with the same id takes their place; later steps keep their references. Undo restores all.
- **Checked accept.** `Doc.try_push(f) -> str` and `Doc.try_replace(id, f) -> str`: the change is made, replayed, and kept only when the step has no error and every body it set is closed; else the document is restored and the reason comes back.
- **Profiles in expressions.** The environment gets `layer`, `nozzle`, `bed_x`, `bed_y`, `bed_z`, `shrink`, `density`, `fit` from the printer and material named in the document. A parameter of the same name wins.
- **Journal.** `doc_journal_write(doc, dir)` writes `doc.json` (to a temporary name, then a rename) and each asset once under its key; `doc_journal_read(dir) -> Doc`; `doc_journal_clear(dir)`. The window calls it after each accepted change, so a crash costs at most the step in work.
- **Thumbnail.** `doc_save_bytes(doc, thumb: [u8])` stores `thumb.png` when it is not empty; `doc_thumb(data: [u8]) -> Vec<u8>` reads it without loading the model.
- `DOC_FORMAT` goes to 2; format 1 files load.

## Wave 2: joining (after wave 1 and the look work are merged; in order)

### W1. Steps and command line (`doc.blood`, `docops.blood`, new `docops_shape.blood`, `cli.blood`)

Step kinds: `FK_SWEEP 12`, `FK_LOFT 13`, `FK_TAPER 26`, `FK_MAGNET 45`, `FK_MAGNET_BODY 46`, `FK_UNFOLD 47`, `FK_THREAD 48` (rod), `FK_MOVE_FACE 60`, `FK_SCALE_FACE 61`, `FK_RESIZE_CYL 62`, `FK_TWEAK_FACE 63`, `FK_MERGE_FACES 64`, `FK_DEFEATURE 65`, `FK_MOVE_HOLE 66`, `FK_SEPARATE 70`, `FK_SEW 71`, `FK_PATCH 72`, `FK_FILL 73`, `FK_ALIGN 74`. Extrude gets "Draft angle"; Split gets "Keep both sides"; Bolt, Nut, Thread hole get the thread form; Gridfinity bin gets clearance, depth and pockets (from the step's sketch). A slot can be a choice: `DocSlotDef` gets `opts: Vec<str>`.

Each step, with its fields (`x`), options (`flag`), what the user picks, and the call it makes:

| Step | Fields | Options | Picks | Call |
|---|---|---|---|---|
| Extrude (changed) | Distance, Draft angle (0, -45..45) | as today | | `shp_extrude_draft` when the angle is not 0 |
| Sweep 12 | Twist (deg), End scale (1) | Closed path | profile sketch = `sketch` + `frame`; path = `parts[0]` (its first open path, or its first closed shape) | `shp_sweep`, then `op` |
| Loft 13 | | | sections = `sketch` + `frame`, then `parts[..]`; a part whose sketch has only an open path is the guide | `shp_loft` or `shp_loft_guided`, then `op` |
| Taper 26 | Angle (deg, -45..45) | | `body`; `frame` gives the axis (default: z through the lowest point) | `shp_taper` |
| Thread rod 48 | Diameter, Pitch (0 = standard), Length | | choice Form | `th_rod_of`, then `op` |
| Bolt, Nut, Thread hole (changed) | as today | | choice Form (default Metric) | `th_bolt_of`, `th_nut_of`, `th_tap_of` |
| Magnet pocket 45 | | Sealed | `body`, a face and a point (`faces[0]`, `frame`); choices Size, Fit | `mg_pocket`, cut from the body |
| Magnet body 46 | | | choice Size; `frame` | `mg_body`; the new body is a reference body |
| Unfold 47 | K factor (0.4, 0..1) | Paper model | `body`, seed face `faces[0]` | `uf_unfold` + `uf_body` (a new body beside the part); the paper model makes one body per piece |
| Move face 60 | X, Y, Z | Along the face normal (then X is the distance) | `body`, `faces[0]` | `dir_move_face` |
| Scale face 61 | Factor (1, 0.05..20) | | `body`, `faces[0]` | `dir_scale_face` |
| Resize cylinder 62 | Diameter | | `body`, `faces[0]` (a cylinder face) | `dir_resize_cyl` |
| Tilt face 63 | Angle (deg) | | `body`, `faces[0]`, the hinge edge `edges[0]` | `dir_tweak_face` |
| Merge faces 64 | | | `body`, `faces[..]` | `dir_merge_faces` |
| Remove feature 65 | | | `body`, `faces[..]` | `dir_defeature` |
| Move hole 66 | X, Y (in the plane of the wall) | | `body`, `faces[0]` (the hole wall) | `dir_move_hole` |
| Separate 70 | | | `body` | `shp_separate`; the largest part keeps the id, the others get ids from the step id |
| Sew 71 | Tolerance (0.01) | | `body`, `tool` | `shp_sew`; `tool` is removed |
| Patch 72 | | | `body` | `shp_patch` |
| Fill 73 | | | the point `frame.o`; the tools are all bodies that show | `shp_fill`, a new body |
| Align 74 | Gap (0) | | `body` moves, `tool` stays; choices X, Y, Z each one of None, Min, Centre, Max, Touch; or `faces[0]` on `faces[1]` | a transform of `body` |
| Split (changed) | Offset | Keep the other side, Keep both sides | as today | `ops_split` twice; the second part is a new body |
| Gridfinity bin (changed) | + Clearance (0.25), Depth (0 = full) | + Finger scoops | pockets = the closed shapes of `sketch` (in the bin's top plane); field Pocket depth | `gf_bin` |

A body id that a step makes beyond its own (`Separate`, `Split` with both sides, `Unfold` paper model) is `DOC_DERIVED + step id * 64 + k` with `DOC_DERIVED = 2^40` and `k < 64`, so it can never equal a step id (step ids stay below `DOC_MAX_ID = 2^32`). The loader accepts body references below `2^47`. A step that would make more than 64 bodies fails with a reason.

Command line: `import FILE -o out.bwproj`; `export` learns `.step .iges .brep .glb .dxf .svg` (2D: `--section z=5` or `--outline`); `unfold FILE --face top -o flat.dxf`; `thread --form trapezoid`; `magnet`; `gridfinity --clearance --depth --pocket rect:60x20x12 --pocket-svg tool.svg --finger 20`; `naca 2412 --chord 100 --span 200 -o wing.stl`; `info` shows groups and reference bodies.

### W2. Window (`src/app/*`)

Tools for every new step with their panels and picks (Loft: pick sketches in order; Sweep: profile then path; Align: two bodies or two faces; direct edits: a face; Fill: a point), the choice control, sketch tools (arc, spline, text, offset, open path, constraint buttons with icons on the sketch, the count of free moves, import SVG, DXF, airfoil), planes and axes shown in the view and in the list, groups in the body list, Place, Bake, reference bodies drawn as a ghost, multi-body actions, import and export of the new formats, the journal, the thumbnail (also shown in a "Recent" list on the start screen).

### G1. Geometry process (`src/app/worker.blood`, `src/doc/wire.blood`, `session.blood`, `shell.blood`)

- `bendwright --worker` reads requests on stdin and answers on stdout. A request is the document (`doc.json` bytes and the keys of new assets). The answer is: errors per step, and for each body its id, tag and mesh; a mesh whose tag the window already has is not sent. Meshes go through a mapped file in the journal folder (`std.os.mmap_ro`), with a plain pipe as the fallback.
- The window sends the document after a change and waits up to 30 ms. A fast replay therefore shows in the same frame. A slow one shows "Working" with the time and a Cancel button; the view, the camera and the panels stay live. Cancel stops the worker process and starts a new one; the document goes back to the last good state.
- Watchdog: a replay that takes more than 60 s is stopped the same way, with a message. A worker that ends by itself (a trap in the kernel) is started again; the step that caused it is refused with "This step stopped the geometry engine. It was not applied." The window never closes because of a kernel fault.
- The in-process replay stays for the command line, the tests and `--no-worker`.
- First task: a spike of `std.sys.spawn_io`, a request and an answer of 10 MB, and the cost per round trip. If the spike fails, the package stops and reports; the window keeps the in-process replay.

## Review answers (binding: where this section and the text above differ, this section wins)

Two reviewers read the frozen design (24 findings). Each one is answered here.

**K1 shapes**
- `loop` is a keyword. The field is `ring`.
- Sweep: section i is the profile in `f`, moved by `path[i] - path[0]` and turned with the path. Draft is exact at `z0` and narrows toward `z1` for a positive angle. Face locals: 0 and 1 are the caps; a side keeps the id of its profile edge.

**K2 direct edits**
- `problem()` has no crossing test. K2 writes its own (`dir_crosses(s) -> bool`, triangle pairs through a grid). An edit fails unless every flat neighbour stays flat and no two triangles cross. Resize cylinder builds the cylinder again with fresh segments.
- Tests: a box top moved 5 mm adds area times 5; defeature of a hole gives the box volume back; a move through the far face fails; resize of a hole changes the volume by the closed form.

**S1 sketch**
- `SkRef { pub shape: u64, pub kind: u8, pub index: u64 }`. `shape` is the place in the list plus 1 (0 = none). `kind`: `SKR_POINT 1`, `SKR_SIDE 2`, `SKR_CENTRE 3`, `SKR_RADIUS 4`. Removing a shape removes its constraints and renumbers the rest. `SKC_*` are 1..14 in the order listed.
- `sk_from_loops(loops: [Vec<V2>]) -> Vec<SkShape> fails { IoError }` turns imported outlines into path shapes inside the sketch limits (a loop is thinned by tolerance to at most `SK_MAX_POINTS`; more than `SK_MAX_SHAPES` loops fail with a reason).

**I1 2D files**
- Tests: SVG and DXF round trips keep the area within 0.1 %; each element type has one test; damaged input fails with a reason; the limits are tested.

**M1 maker**
- `GfBin` does not change and stays `Copy`. New: `pub struct GfOpt { pub clearance: f64, pub depth: f64, pub pockets: Vec<GfPocket> }`, `gf_opt_default()` (0.25, 0.0, none) and `gf_bin_opt(spec: GfBin, opt: GfOpt) -> Solid fails { CsgError }`. `gf_bin` keeps its signature.
- `MgSize { pub name: str, pub d: f64, pub h: f64 }`. Clearance on the diameter: Press 0, Snug 0.15, Glue 0.3. The nut test uses clearance 0.2. `TH_*` are 0..4.

**U1 unfold**
- Flat length of an L with outer legs a and b, thickness t and inside radius r: `(a - t - r) + (b - t - r) + (PI / 2) * (r + k_factor * t)`. The test accepts 0.05 mm.

**X1 3D export**
- IGES writes a manifold solid (entity 186 with 514, 510, 508, 504, 502). If FreeCAD does not load that as a solid, the writer goes back to trimmed faces (144) and the check script sews them first. The report says which form shipped.

**X2 3D import**
- `brl_mesh(m, tol) -> BrlMeshed fails { IoError }` with `BrlMeshed { pub solids: Vec<Solid>, pub skipped: Vec<str> }`.
- When a file has no (u, v) curves, the points are projected to the surface and unwrapped along the loop. A seam edge that is used twice is sampled once. A side that ends in a pole becomes a fan. IGES curves are paired when their ends and middle agree within 0.01 mm. Inner shells stay in their solid (a cavity).
- The samples and `volumes.txt` are already in `tests/data/brep/`.

**D1 document core**
- `doc_save_bytes(doc)` stays. New: `doc_save_bytes_thumb(doc, thumb: [u8])`. A save writes `format: DOC_FORMAT`.
- `fit` in expressions is the constant `DOC_FIT = 0.2`.
- Planes: `doc_frame(f, bodies)` keeps its signature. The replay resolves the frame of a step that has `plane` and runs the step on a copy that holds the resolved frame. `feat_reads` and the step key include the Plane step. `DocFrame { pub id: u64, pub axis: bool, pub frame: Frame }`. Plane and Axis steps make no body (the "every step makes or changes a body" rule excepts them).
- Placements: `Body.solid` stays where the history made it. `Body.place: Frame` holds the placement and `Body.placed() -> Solid` gives the moved copy for export and print check. A pick on a placed body goes through the inverse frame before it is stored. A step that reads two bodies whose placements differ first turns each placement into a Move step (one replay, once).
- Many bodies: `Feature` gets `bodies: Option<Vec<u64>>` (Sew, Fill, Align of several); `feat_reads` counts them.
- Bake: an asset can be a mesh file of our own (`.bwm`: f64 points, triangles and the face table) under a key that is the hash of its content. An Import step of a baked body does not retag, so later face and edge references hold. Bake is refused with a reason when a step of another body reads this body before its last step.
- Reference bodies: a reference import skips the closed check of `try_push`. Patch and Sew may read a reference body; they make a new normal body and leave the reference body as it is.
- The sketch solve in the replay (so a constraint value that uses a parameter follows it) is joined in W1, because it needs S1 and D1.

**W1**
- Move gets "Turn about axis": with `plane` set to an Axis step, Angle turns the body about that axis.

**G1**
- `Doc.regen` stays a blocking call for its callers. With a worker it runs a wait loop inside (draw, camera, Cancel); the panels are locked for that time; one request is in flight; the worker's output is read before each write so the pipes cannot fill.

## Checks

- `blood test`, `blood check`, `blood lint` (no errors) after every merge.
- The fuzz scripts of the validation pass get the new readers (STEP, IGES, BREP, DXF, SVG, airfoil): no trap, no run over 10 s.
- `tools/check/*.py` with FreeCAD, Blender and Inkscape for the writers; results go in the final report with the numbers.
- Screenshots of each new tool in the window.

## Limits we state to the owner

- Imported STEP, IGES and BREP models are triangles. They can be cut, joined, drilled and printed, and their flat and cylinder faces are found again (`infer_faces`), but they are not exact curves.
- STEP, IGES and BREP export writes flat faces exactly and curved faces as cylinders where the shape allows, else as facets.
- The constraint solver is numeric: it handles sketches of up to 400 unknowns.

## Risks

| Risk | Answer |
|---|---|
| Direct edits on a mesh give crossing bodies | Each edit checks the result and fails with a reason; `problem()` in tests |
| B-spline faces with hard trimming do not close | Shared edge samples; a face that fails comes in open and the body becomes a reference body; the report says so |
| Another program refuses our STEP, IGES or BREP | FreeCAD is the judge during the work; a form FreeCAD refuses is changed until it loads |
| The worker makes editing feel slow | 30 ms wait keeps fast edits in the same frame; `--no-worker`; the spike measures the round trip first |
| Nine workers at once overload the machine and timing tests fail | At most 5 at a time; timing tests are run again alone by the lead |
| Merge conflicts | Wave 1 packages own separate files; wave 2 runs in order |
