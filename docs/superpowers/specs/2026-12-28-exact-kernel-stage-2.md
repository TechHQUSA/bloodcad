# Exact kernel, stage 2: build document

*   **Author:** BloodCAD owner, with Claude
*   **Status:** Revised after review. No code of stage 2 exists. Do not build from the text before this revision.
*   **Date:** 2026-12-28. Revised 2026-12-30.
*   **Base:** commit `11036a4` of 2026-12-29. All line numbers are of this commit. The toolchain is Blood 0.0.23. The
    measurements ran on `db7ce2b`. `src/kernel` and `src/io` are the same in both.
*   **Design:** `docs/superpowers/specs/2026-12-27-exact-kernel-design.md`. This text calls it "the design".
    Section 2 lists every point where this document changes it. For stage 2, this document is then the right one.
*   **Revision 2026-12-30:** the four reviews in `docs/handoff/kernel-stage-2-review.md` are applied. Every claim was
    checked against the code of `11036a4` before the edit; the places that changed say (review) where the review asked
    for it. The owner answered Q1 to Q4 on 2026-12-30 (card t_e1d44cc8): the answers stand in 6.1 and in the rows they
    decide. Section 4.2 starts with the first slice.

## How to use this document

You build one work package. Do these steps:

1.  Read `AGENTS.md` and the Blood files that it names.
2.  Read sections 1 and 2.
3.  Read your package in section 4. It names the parts of section 3 that you need.
4.  Write the tests of the package. See them fail.
5.  Build until each line of "Done when" is true.

When your parts use a name that they do not explain, search this document for it.

Three words tell how sure a fact is:

| Word | Meaning |
|---|---|
| (measured) | A program ran on this Mac and gave the number. Appendix A has the rows. |
| (read) | The code of today says so. No program ran for it. |
| (expected) | Not proved. The package that needs it proves it with a test. |

Terms:

| Term | Meaning |
|---|---|
| exact body | A solid that is stored with its true surfaces and curves (`ExBody`). |
| faceted body | A solid that has only its triangles. |
| mesh path | The code of today that makes triangles for a step. |
| tag | The pair (`feat`, `local`) of a face: the id of its step and its number in that step. |
| face table | `Solid.faces`: one entry with a tag for each face of a mesh. |
| use | One edge in one loop of a face, with its direction (`BrlUse`). |
| seam | An edge that one face uses two times, once each way. |
| rim | A loop that goes once around a cylinder, cone, sphere or ring. |
| budget | A number of work units that a function can spend (`mut left: u64`). One unit is about 1 ns. |

--------------------------------------------------------------------------------

## 1. What stage 2 gives

### 1.1 The result

After stage 2, a body that a making tool makes also has its true surfaces.
A body from a STEP, IGES or BREP file keeps the surfaces of the file.
STEP, IGES and BREP export writes these surfaces.
Today a ball, a cone, a ring and a curved revolve go out as many small flat faces. An exact one goes out as one true
surface for each face. (Flat faces, whole cylinders and rounds on straight edges are true surfaces already today.)
The Bodies list shows for each body if it is exact or faceted, and why.

### 1.2 Which tools make exact bodies

The design's table "New code, by stage" stays the one place that says which tool is exact from which stage.
This table adds the cases that the design does not name.

| Tool and case | In stage 2 | Why it stays faceted | Exact from |
|---|---|---|---|
| Box, Cylinder, Cone, Sphere, Ring, as a new body | exact | | 2 |
| Extrude, Revolve, as a new body: one closed shape of lines and arcs, holes allowed, no draft | exact | | 2 |
| Move with the same scale in all directions, turn, Align, Copy | keeps the exact body | | 2 |
| Import of a STEP, IGES or BREP body that passes the rules of 3.6 | exact | | 2 |
| The same making tools with Add, Cut or Intersect | faceted | needs an exact boolean | 4 |
| Extrude or Revolve of several closed shapes | faceted | needs an exact union | 4 |
| Combine | faceted | needs an exact boolean | 4 |
| Sweep, Loft | faceted | the surface tools come later | 3 |
| Round edge, Chamfer, Shell, Grow/Shrink | faceted | needs the blend and offset code | 5 |
| Hole, Push/Pull, Mirror, patterns, Split, Scale face, direct edits, Gridfinity, threads | faceted | built from the tools of stages 2 to 5 | 6 |
| Extrude or Revolve of text | faceted | decision of the design | never |
| Extrude or Revolve with a spline, curve or bridge side | faceted | the mesh path gives each straight piece its own tag | later, not planned |
| Extrude with a draft angle | faceted | the design names no stage | later, not planned |
| Extrude or Revolve of outlines that cross or touch | faceted | the mesh path cuts them with booleans | later, not planned |
| Revolve with an arc whose circle reaches the axis | faceted | the ring would cross itself | later, not planned |
| Move with different scales per axis | faceted | a cylinder becomes a shape that the model does not have | later, not planned |
| Import of STL or 3MF | faceted | the file holds triangles only | never |
| All other steps that change a body | faceted | no exact form | later, not planned |

A body that is faceted stays faceted in later steps. Only a step that makes a new body can give an exact one.

### 1.3 What the user sees

1.  A switch "Exact bodies" in the command list, in the group View. The program keeps it for the next start.
2.  A mark on each row of the Bodies list: a circle for "exact", a hexagon for "faceted".
3.  The tip of the mark, and a click on it, tell the step and the reason. Example:
    `Step Round 1: Round edge has no exact form yet`.
4.  After an export to STEP, IGES or BREP, the message tells how many bodies have true surfaces.
5.  On the command line: `--exact on` or `--exact off`. `bloodcad info` prints the mark of each body.

The switch is off until package P19b. P19b makes it on by default only when every command of 5.1 and 5.2 passes with its recorded pass text (the gate of P19b, step 4).
With the switch off there is no mark, no new message, and each output is byte for byte the output of today.

### 1.4 What stage 2 does not change

*   The picture, the selection, Measure, the print check and the unfold tool use the mesh of today's tools.
*   STL, OBJ, 3MF and GLB files stay byte for byte the same, also with the switch on.
*   A step that cannot be exact gives the same mesh as today. No step fails because its exact form fails.
*   Undo, the steps and the project format stay. An older BloodCAD opens a new project file.

### 1.5 Decision: the mesh on the screen stays the mesh of today's tools

The design makes the mesh of an exact body with the tessellator (`ex_mesh`). The numbers say no for stage 2.

| | A: the design, mesh from the tessellator | B: this plan, mesh from today's tool |
|---|---|---|
| Volume of a mesh against today | up to +5.2 % (sphere, r 1) (measured) | 0 |
| Goal 10 allows | 0.1 % | 0.1 % |
| Sphere r 50, one mesh | 28.3 ms against 0.081 ms (measured) | 0.081 ms |
| Ring 100/25, one mesh | 93 ms, 176,000,000 units (measured) | 0.130 ms |
| Goal 9 allows | 50 ms and, in a drag, 30,000,000 units | the same |
| Cone with a tip, r 50 | 42,448 triangles against 224 (measured) | 224 |
| STL files | each new cylinder, cone, ball and ring changes | none changes |

**Decision: B.** The mesh tool runs as today and its solid is `DocSet.solid`. The exact body is made beside it.
A check (`ex_agree`, 3.4) proves that both are the same shape, and places every face of the mesh on its surface
(review finding 1: a count of faces, volumes or areas alone proves nothing). When it fails, the body is faceted.

Results of B:

*   The tags of the mesh are the same on both paths, because it is the same mesh.
*   A failure of the exact path costs only the mark and the true surfaces. The body on the screen does not change.
*   `ex_mesh` stays as a thin function that the checks use. The first tool without a mesh twin (stage 3) needs it
    for the screen. The slow cases of A.1 must be solved there (risk R2).

Owner answer Q1 (2026-12-30): decision B stands, but the rough mesh of today's tools is no proof of the exact body.
The agreement rule of 3.4 places every face, and a result made under the drag budget is never proof: it carries the
mark of reason 4 until the full budget runs again (D31).

--------------------------------------------------------------------------------

## 2. Differences between the design and the code of today

### 2.1 Points where this plan changes the design

| # | The design says | Why it changes | This plan |
|---|---|---|---|
| D1 | `ex_mesh` makes the mesh of an exact body, with the segment counts of `prim_*` | The tessellator gives other counts and volumes (measured, A.1) | Section 1.5 |
| D2 | `DocStep` gets `faceted: str` | Align changes several bodies in one step, and each has its own state | The text is on `DocSet`, one for each body of a step |
| D3 | `src/kernel/exact.blood` holds the model, the check and the builders | The file would be large, and packages must run at the same time | Three files: `exact.blood`, `ex_make.blood`, `ex_in.blood`. New besides: `doc_exact.blood`, `shell_exact.blood`, `exact_ref.blood` |
| D4 | The shells list the faces in index order | A shell of a file can hold two closed pieces, and today's mesher then gives a wrong mesh without a report (measured, A.4) | Each shell is one connected piece and lists its faces in rising order. All shells together hold each face once. The outer shell is the one with the positive volume |
| D5 | `ex_problem` runs before each use of a body | A move of a checked body is exact, and the window's own process makes it | `ex_xf` of a checked body is not checked again. A test proves it on all cases |
| D6 | A face whose direction is not in the file makes the body faceted | The IGES reader gives no direction for any face. The BREP reader gives the same one for all (read). Owner answer Q3: a direction found from the mesh is unknown, not known | The direction of the file wins where the file names one (STEP), and the mesh must agree with it; a differing sense is faceted (review finding 5). Where the file names none, the face stays faceted (3.6) |
| D7 | One budget for each step | Opening a file and an import check many bodies at once in the window's process | Each body or asset has its own `EX_WORK` budget; no pool is shared, so no mark depends on the order of the bodies (review finding 8) (3.3) |
| D8 | The table of tools does not name Align and Copy | Both keep the shape of a body | Both keep the exact body. Owner answer Q4: yes, and both stay exact within the first slice (4.2) |
| D9 | The tolerance of an import is its largest gap | A check at the same points can then fail by rounding | `tol = max(0.00001, 1.01 * gap)` |
| D10 | At most 20,000 faces and 200,000 control points | Points, curves and edges have no limit, so the bytes of a body have none either | At most 200,000 of each of these three too. A body then takes under 56,000,000 bytes in BRX1 |
| D11 | Nothing on the memory of the cache | The cache keeps up to 400 results | An exact body counts in the cache as 30 triangles for each face and 1 for each control point |
| D12 | Reason 3 is "BODY was already faceted", with the name | The name of a body is not in the step key | The cached text has no name. The list shows the first cause: the step that made the body faceted |
| D13 | A project stores `exact/KEY.brx` | After Open, the reason of a faceted import is lost | A second small entry `exact/KEY.txt` keeps the reason |
| D14 | `ex_sheet_problem` checks an open sheet | Only `xs_sew` (stage 3) uses sheets | Not in stage 2. An open body stays faceted |
| D15 | Each replay takes at most 2 times its baseline | A replay of one primitive takes 0.002 to 0.03 ms, and its exact check 0.02 to 0.46 ms (measured) | A replay under 50 ms passes only with a reproducible measurement (owner answer Q2): the median of `EXC_RUNS` at a load under 8, confirmed by one more run that gives the same verdict. P18b makes this change |
| D16 | The referee writes one STEP file per case | Goal 3 also covers IGES and BREP | It writes all three formats |
| D17 | Each reader runs `ex_problem` before the body is used | The window decodes an answer of the geometry process on the thread that draws. A full check there would stop the picture, for up to 1 s for each body | The wire gets the structure check of `brx_decode` only. The full check runs where a body is made or read from a file, and again before each export (3.3). A body that fails at the export goes out as flat faces, and a note says so |

### 2.2 Points where the code moved or the design left a place out

| # | The code of today (read) | This plan |
|---|---|---|
| D18 | `brl.blood` and `brl_tess.blood` are in `src/kernel/`. `BrlModel` has the new fields `places`, `name`, `main`, `nest` | An `ExBody` has one body, no places, and `nest` is false |
| D19 | A sketch step goes through `DocWay` and the rule of its sketch (`doc.blood` 1050 to 1174) | Only the clean branch at 1139 gives an exact body |
| D20 | Extrude has a draft angle | A draft gives reason 2 |
| D21 | `doc_revolve` drops the arcs of the profile (`pedge_line`) | The step hands over a second profile that keeps them (3.7) |
| D22 | Move has a scale for each axis and "Turn about axis" | The mesh tool hands over the matrix that it used. An uneven scale gives reason 5 |
| D23 | `doc_exec` runs a solved copy of the feature when the sketch has constraints | The seed (3.7) is made from this copy. The exact path reads nothing else of a sketch |
| D24 | `DocStep` also has `note`, `tris` and `work`. The cache can drop a mesh and keep the entry | The exact body goes with its mesh. The text stays |
| D25 | `doc_replay` takes meshes of the last replay by their tag | It takes the exact body the same way |
| D26 | `DocMeshes.exact` means "the face table comes from the file" | The new fields have other names: `forms` and `why` |
| D27 | An assembly stores each body once with a matrix for each place. The meshes are one solid for each place | The normal form is made once for each body and moved to each place |
| D28 | The window moves the meshes of an import before it stores them (`ses_export.blood` 194; review readiness corrected 190) | The exact bodies move with them |
| D29 | The window itself runs new primitives, new imports, Move, Copy and Delete (`geo_runs_here`) | The exact code runs in the window's process too. It must not stop the program |
| D30 | `GeoReq` does not know of a drag. `geo_sig` takes `DocData` | Two new fields in `GeoReq`. `geo_look` mixes the switch into the signature |
| D31 | A drag shows older answers from the cache (`geo_show_older`) | A result with a used-up drag budget is marked `rough`. It stays during the drag and leaves the cache when the hand goes up (3.12) |
| D32 | Esc goes back to the last good state (`geo_hold`, `geo_go_back`) | That state holds the switch too |
| D33 | `ses_load` puts a new `Doc` in place of the old one | It carries the switch over |
| D34 | The recovery journal has a rule for the end of its mesh list, and it removes only `.bwm` files | The new fields hold no list and no bracket. The sweep learns `.brx` |
| D35 | `Doc.bake` stores a body as an import. `doc_add_exact` gives an existing asset when the mesh is the same | Both put the exact body into that asset |
| D36 | `xlim_check` counts triangles | An exact body counts by its faces and control points |
| D37 | The STEP writer has one fixed uncertainty, `1.E-07` | The largest tolerance of the exact bodies, when there is one |
| D38 | `thm_settings_save` keeps the other settings already | Only a new field and two functions |
| D39 | There is no panel for settings: each is a command with a scenario in `tools/check/pass` | Command 136. The GPU design uses 135 |
| D40 | `main.blood` chooses by the first word. `cli_run` has no `Env` | `main` takes `--exact` out of the words and reads the setting |
| D41 | `exact_check.blood` exists, with four modes and the curves group | The new groups go into `exact_ref.blood` |
| D42 | Today: 1,518 tests, 164 commands, `shell.blood` with 3,435 lines (design: 707 tests, 3,100 lines) | The numbers of the site change in P19b |
| D43 | The design names `geo_ui.blood` for stage 2 | No change is needed there |
| D44 | The design does not name these files: `geo_check`, `x_limit`, `session`, `ses_cmds`, `shell_trace`, `main` | Section 3.2 lists every file |
| D58 | When the geometry process ends at a step, that step goes off (`geo_lost`) | The process says when the exact part of a step starts. A fault there turns the switch off, not the step (3.12) |
| D59 | A replay stops starting steps after 60 s (`DOC_REPLAY_MS`). The later steps get an error | The time of the exact parts does not count. Else a project could get an error only because the switch is on |
| D60 | A fault in the window's own process ends the program. The next start offers the same project again | The window writes a marker file that names the step whose exact part runs (review finding 3). The next start keeps the switch on and blocks the exact part of that one step only (3.15). Else the same fault could end the program again and again |
| D61 | The undo rules changed. Esc gives back the whole undo and redo lists (`GeoList`). Undo and Redo compare the steps with the text of the file (`Doc.mark_file`). Printer and material are a setting without an undo point (`Doc.set_profile`) | All of this works on `DocData`, which holds no exact body and no switch. So the lists and the mark "not saved" work as today. After Undo and Redo the exact bodies come from the cache by their key. `Doc.set_exact` makes no undo point and leaves `dirty`, `file` and `file_redo` alone. `good_exact` stands beside `good_dirty` |
| D62 | A project file ends in `.bloodcad` or in the old `.bwproj`. `doc_is_project` decides (`doc_import.blood` 60) | No new test of an ending. The calls of today stay. `dex_open_as` gets only paths that passed one of them. Both endings have the same entries, so both keep exact forms. P16b tests it |
| D63 | A project that leaves out sizes opens with standard values and a sentence (`Doc.mended`) | `dex_open_as` keeps `mended`, and the lines of `cli.blood` that show it stay |

### 2.3 Points that the measurements showed

| # | Found (measured) | This plan |
|---|---|---|
| D45 | `brl_surf_uv` always gives a value, also when the search failed. A search on a B-spline surface that starts in the middle of the knots lost 1,224 of the points of the sample loops | The search follows the loop: the last sample is the start for the next one. Only the first start comes from a grid. The code tests the way back to the point. With this rule 0 points were lost |
| D46 | Loops in FreeCAD's STEP and BREP files are often not head to tail | The import orders them with `brl_chain` |
| D47 | FreeCAD writes balls and rings of plain IGES files as revolution surfaces. This is so in 4 of the 8 faceted samples | Faceted, by decision 4 of the design |
| D48 | A face of another program can have two rims and no seam | The import adds the seam. A face with one rim alone stays faceted: today's mesher leaves it out |
| D49 | **Fault of today:** a ring face whose rims go around the tube (a pipe bend without a seam) gets a wrong mesh, and `problem()` is "" (A.7) | Such a face stays faceted. The repair changes imported meshes and is a separate task |
| D50 | Our own IGES reader does not know type 104, so it leaves such a face out (read). OpenCascade reads type 104 wrongly in two cases: a whole ellipse that does not start on its large axis (volume 7.7 % too small), and an arc whose x axis is the short one (1.8 % too small) | Each ellipse that is not a circle goes out as a rational curve of type 126. The writer has no type 104 at all |
| D51 | `Volume` of FreeCAD is not reliable in two cases: an ellipse of type 126 (up to 0.033 % off) and a rational B-spline face (0.8 % off in STEP and IGES, 0.03 % in BREP). The volume of its fine mesh is right in all of them | The referee compares the mesh volume for these cases (3.17) |
| D52 | FreeCAD 1.1.1 is installed. The files of the referee can also be written without it | Without FreeCAD the status says "not measured", never "passed" |
| D53 | Files hold left-handed frames (10 surfaces of `box_fillet.brep`). A mirror makes them too | Each frame of an `ExBody` is right-handed. A left-handed one gets `y = -y`, and the sense of its faces changes (3.4) |
| D54 | A loop through the tip of a cone or the pole of a ball fits both directions of its face | Each loop must close in (u, v). That leaves one direction (3.6) |
| D55 | A loop through a pole goes once around in u, but it is not a rim | Its winding counts as 0 (3.6) |
| D56 | 32 pieces for a curve in (u, v) are too few on a rational tube (3.3e-5 mm) | The BREP writer doubles the pieces until the error is under 0.000005 mm, at most 256 (3.13) |
| D57 | **Fault of today, with loss of work:** the zip package reads no entry over 67,108,864 bytes and no file with more than 134,217,728 bytes in all entries together. The program saves such a project without a message. After that it cannot open it: "This is not a BloodCAD project file" (A.10). The base commit has no test of the size either (read) | The repair is a separate task and comes first. Stage 2 must not make it worse: a save adds an exact entry only while the file stays inside both limits (3.10) |

--------------------------------------------------------------------------------

## 3. The types and functions, by file

### 3.1 How one step runs

```
 step: feature f, values v
   |
   v
 doc_exec_kind: the mesh tool of today ---------> DocSet.solid  (picture, STL, 3MF, checks: as today)
   |    when step.want it also leaves
   |      step.seed    Extrude, Revolve: the profile with its arcs, and the frame
   |      step.moved   Move, Align, Import: the matrix that moved each body of the step
   v
 dex_finish     (only when step.want)
   1  the tool has no exact form? --------------> faceted, reason 2
   2  the body that it changes is faceted? -----> faceted, reason 3
   3  make the exact body:
        a primitive            exm_* from the values
        Extrude, Revolve       exm_extrude, exm_revolve from the seed
        Move, Align, Import    ex_xf of the stored exact body with the matrix
        Copy                   the same exact body
   4  ex_check (made bodies only): work used up > faceted, reason 4;  another fault > reason 5
   5  ex_agree or ex_beside against the mesh ---> faceted, reason 5
   v
 DocSet.exact = Some(body)  -->  cache  -->  Body.exact  -->  STEP, IGES, BREP (after a last ex_check)
                                   |
                                   +-->  BRX1 bytes  -->  answer of the geometry process
                                                          exact/KEY.brx in the project file
                                                          the recovery folder
```

Rules that hold everywhere:

1.  The mesh tool does not know of the exact body. Its solid is the same with the switch on and off.
2.  Nothing in `dex_finish` fails the step. A failure sets `DocSet.faceted` and nothing else.
3.  With the switch on and after a complete replay, each body has either `exact` or a text in `faceted`, never both and
    never neither. While a replay waits, an old body on the screen can have neither.
4.  With the switch off, no new code runs in a replay, and both fields stay empty.

### 3.2 Every file

New files:

| File | Prefix | Holds | Package |
|---|---|---|---|
| `src/kernel/exact.blood` | `ex_` | `ExBody`, measure, check, move, agreement, `ex_mesh` (3.4) | P1, P2 |
| `src/kernel/ex_make.blood` | `exm_` | The builders: box to revolve (3.5) | P4 |
| `src/io/ex_in.blood` | `exi_` | A body of a file into the normal form (3.6) | P10 |
| `src/doc/sk_exact.blood` | `ske_` | A profile into sides with true arcs (3.7) | P5 |
| `src/io/brx.blood` | `brx_` | The BRX1 bytes (3.8) | P6 |
| `src/doc/doc_exact.blood` | `dex_` | `dex_finish`, the reasons, the asset forms, the switch (3.9) | P11a |
| `src/app/shell_exact.blood` | `exs_` | `--exact`, the setting, the mark, its tip (3.15, 3.16) | P16a, P16b, P17 |
| `src/app/exact_ref.blood` | `exr_` | The new groups of `--exact-check` (3.17) | P18a, P18b |
| `tools/check/exact_ref.py` | | The referee in FreeCAD (3.17) | P18a |
| `tools/check/exact_suite.sh` | | The test suite with the switch on, and with forced failure (3.17) | P18b |

Changed files. "Line" is where the code stands at the base commit.

| File | What changes (line) | Why | Package |
|---|---|---|---|
| `src/kernel/brl_tess.blood` | `brl_chain` (210) gets `pub` | The import orders loops with it | P10 |
| `src/io/gltf.blood` | `XPart` (5): new field `exact` | The writers get the exact body | P3 |
| `src/io/tmf.blood` | `TmfPart` (5): new fields `exact`, `faceted` | The window and the command line collect parts in it | P3 |
| `src/io/step_out.blood` | `stpo_part` (984), `stpo_encode` (1073); new `stpx_*` | True surfaces in STEP | P7 |
| `src/io/brep_out.blood` | `brpo_encode` (235); new `brpx_*` | True surfaces in BREP | P8 |
| `src/io/iges_out.blood` | `igso_part` (115), `igso_encode` (240); new `igsx_*` | True surfaces in IGES | P9 |
| `src/io/x_limit.blood` | new `xlim_parts`, `XlimSeen` | The last check, and the size limit with exact bodies | P15 |
| `src/doc/doc.blood` | the types (460 to 513), `Doc` (525), `Doc.new` (586) | New fields (3.10) | P3 |
| | `doc_sketch_solid` (1133), `doc_revolve` (1238); new `DocTurn`, `doc_turn_*`, `doc_seed` | The seed of Extrude and Revolve | P5 |
| | `doc_exec_kind` (1689): Import and Move leave their matrix | The exact path needs the same matrix | P11a |
| | `doc_step_tris` (1996, loses its `priv`), `doc_cache_strip` (2013), `doc_walk_fetch` (2025), `doc_walk` (2159), `doc_walk_whole` (2550), `doc_replay` (2567); new `doc_drop_rough`, `doc_walk_rough` | The cache and the replay keep the exact body with its mesh | P11b |
| | `doc_save_bytes_thumb` (2670), `doc_read_bytes` (2733) | `exact/KEY.brx` and `exact/KEY.txt` | P12b |
| `src/doc/doc_body.blood` | `Doc.bake` (465) | A baked body keeps its exact body | P12a |
| | new `Body.placed_exact` beside `Body.placed` (96) | Export | P15 |
| `src/doc/docops_shape.blood` | `dsh_align` (789) | It leaves the matrix of each body | P11a |
| `src/doc/doc_import.blood` | `DocMeshes` (38): new fields `forms`, `why` | They carry the exact bodies of a file | P3 |
| | `doc_mesh_model` (229), `doc_read_meshes_at` (281), `doc_add_exact` (313), `DocMeshes.join_all` (337), `Doc.import_meshes` (418), `Doc.import_file_at` (515); new `doc_read_meshes_in`, `doc_model_forms`, `DocMeshes.shift` | Import keeps the exact body | P12a |
| `src/doc/doc_journal.blood` | `DocJournalMesh` (96), `DocJournalJob` (134), `doc_journal_snap_of` (139), `doc_journal_put_most` (164), `doc_journal_sweep` (192), `doc_journal_open` (321); new `doc_journal_exact_name` | Recovery keeps the exact body | P14 |
| `src/app/geo_wire.blood` | `GeoReq` (191): new fields | The request holds the drag and the switch | P3 |
| | `geo_req_encode`, `geo_req_decode`, `geo_req_of`, `geo_asset_encode`, `geo_asset_decode`, `geo_ans_encode`, `geo_ans_decode`, `geo_take` | The wire (3.12) | P13a |
| `src/app/geo_worker.blood` | `GeoWork` (6), `geo_work_shown` (27), `geo_work_run` (35), `geo_test_hook` (179), `geo_same` (310) | The process makes exact bodies | P13a |
| `src/app/geo_link.blood` | `GeoLink` (26), `geo_link_new` (77), `geo_listen` (232), `geo_ask` (266), `geo_stamp` (287), `geo_look` (289), `geo_apply` (299), `geo_lost` (334), `geo_pump` (374); new `geo_refine` | Drag, switch, rough results, a fault in the exact part | P13b |
| `src/app/geo_doc.blood` | `GeoDoc` (17): new fields | Esc and rough results | P3 |
| | `geo_hold` (121), `geo_go_back` (288); new `Doc.set_exact` | The switch is part of the state that Esc restores | P13b |
| `src/app/geo_check.blood` | one more case | The exact body goes through a real child process | P13a, P13b |
| `src/app/session.blood` | new `CMD_EXACT` (beside 102) | The command | P16a |
| `src/app/ses_cmds.blood` | `ses_parts` (868) | Export | P15 |
| | the command table (158), `ses_do` (490), `ses_load` (816) | The command; a new project keeps the switch | P16a |
| `src/app/ses_export.blood` | `Session.import_file` (145), `ses_import_all` (166) | Import | P12a |
| | `ses_export_data` (107); new `ses_export_told` | Export and its message | P15 |
| `src/app/theme.blood` | `ThmSettings` (225), `thm_settings_read` (243); new `thm_exact_load`, `thm_exact_save`, `THM_EXACT_DEFAULT` | The setting | P16a; P19b changes the constant |
| `src/app/shell.blood` | `shell_export` (2782) | The message after an export | P15 |
| | `shell_shot` (3171), `shell_live` (3285), `app_run` (3429) | The setting and `--exact` | P16a |
| | `ShellBodyRow` (8), `ShellMsg` (214), `shell_sync_lists` (317), the message handler (812), `shell_draw_bodies` (1456), `shell_hover_tip` (2442) | The mark | P17 |
| `src/app/shell_trace.blood` | `ShtModes` (119), `ShtBody` (91) and the two places that fill them | The pass over the commands sees the switch and the mark | P16a, P17 |
| `src/cli/cli.blood` | `cli_doc_parts` (146), `cli_write_model` (320) | Export | P15 |
| | `cli_run` (1281), `cli_exec` (1270), `cli_dispatch` (1235), `cli_help` (23), and the functions that 3.15 names | `--exact` | P16b |
| `src/main.blood` | the whole file (28 lines) | `--exact` and the setting | P16a, P16b |
| `src/app/exact_check.blood` | `exc_run` (995), `exc_check_old` (395), `exc_time` (301) | It calls the new groups, and runs the fixed set with the switch off and on | P18a, P18b |
| `tools/check/README.txt` | one section | How to run the referee | P18a, P18b |
| `tools/check/pass/view.txt` | the scenario of command 136 | Each command has one | P16a |
| `docs/click-through.md` | generated | The pass writes it | P19b |
| `docs/exact-status.md`, `docs/app-spec.md`, `docs/roadmap.md`, `README.md`, `AGENTS.md`, `site/index.html` | text and numbers | 4.3, P19b | P19b |

New tests go beside the code. The modules `geo_*`, `doc.blood`, `theme.blood` and `shell.blood` have files for tests
(`src/app/geo_tests.blood`, `src/doc/doc_core_tests.blood`, `src/app/theme_tests.blood`, `src/app/shell_tests.blood`). A
package that changes one of these modules may add tests there.

No change: `geo_ui.blood`, `package.blood`, all readers (`step_in`, `iges_in`, `brep_in`), `brl.blood`, `nurbs.blood`,
`prim.blood`, `mesh.blood`, all other tools.

### 3.3 Numbers: tolerances, limits, budgets

Constants of `exact.blood`:

| Name | Value | Meaning |
|---|---|---|
| `EX_TOL` | 0.00001 mm | The tolerance of a body that the program makes |
| `EX_MAX_TOL` | 0.01 mm | An import with larger gaps is faceted |
| `EX_MAX_FACES` | 20,000 | Faces of one body |
| `EX_MAX_POLES` | 200,000 | Control points of all curves and surfaces of one body |
| `EX_MAX_EDGES` | 200,000 | Points, curves and edges of one body: this many of each |
| `EX_WORK` | 1,000,000,000 | The budget of one step, and of one body of a file (about 1 s) |
| `EX_WORK_DRAG` | 30,000,000 | The budget of one step during a drag (about 30 ms) |
| ~~`EX_WORK_FILE`~~ | dropped in the revision | Review finding 8: a shared pool gave order-dependent marks. Each body or asset has its own `EX_WORK` |

Other constants: `BRX_MAX_BYTES` 67,108,864 (`brx.blood`): one block of bytes. The zip package reads no larger entry.
A body within the limits above takes under 56,000,000 bytes (counted from the table of 3.8), so its bytes fit.
`DOC_FILE_MOST` 134,217,728 (`doc.blood`): all entries of a project file together, unpacked (D57).
`DEX_WHY_MAX` 400 bytes (`doc_exact.blood`): one stored reason.

Rules for tolerances:

1.  A body that the program makes has `tol = EX_TOL`.
2.  An imported body has `tol = max(EX_TOL, 1.01 * gap)`. `gap` comes from `ex_gap`.
3.  A move with the scale `k` gives `tol = max(EX_TOL, k * tol)`. Above `EX_MAX_TOL` it fails with reason 5.
4.  The STEP writer declares the largest tolerance of the exact parts, at least 0.0000001 mm.

Budgets. `left` starts with the number in the table and goes down. At 0 the work stops. No budget is shared between
bodies (review finding 8), so one body costs at most about 1 s. The loops that walk many bodies (an import, an opened
project, an export) take the stop callback of the window and ask it between two bodies (review finding 6): when the
stop comes, the bodies that are left keep today's mesh and get no mark in this run.

| Work | Budget | When it is used up |
|---|---|---|
| One step in a replay | `Doc.ex_work`: `EX_WORK`, or `EX_WORK_DRAG` in the geometry process during a drag | reason 4 |
| One import of a file | `EX_WORK` for each body, on its own | that body gets reason 4; the order of the bodies changes no mark (review finding 8) |
| Opening a project, or a request to the geometry process with new assets (`dex_take_forms`) | `EX_WORK` for each asset, on its own | reason 4 for that asset. The stored bytes stay in the project |
| One export (`xlim_parts`) | `EX_WORK` for each body, on its own | that body goes out as flat faces, and the message says so |

How work is counted: a function spends `brl_curve_cost(c)` for each point of a curve and `brl_surf_cost(s, [])` for each
point of a surface, as the tessellator does. Each other step of a loop costs 10. `ex_spend` fails when nothing is left.
P18b prints how many nanoseconds one unit takes on this Mac. The aim is 0.5 to 2.

Where the full check `ex_check` runs:

1.  After each builder and after the import rule, in the process that made the body.
2.  When the bytes of an asset become an exact body (`dex_take_forms`): an opened project, a recovery folder, and an
    asset that the geometry process gets.
3.  Right before an export.

An answer of the geometry process gets only the structure check of `brx_decode` (3.8). The window decodes it on the
thread that draws. In stage 2 the window uses such a body for its mark, for `ex_xf` and for the export. The first two
cannot trap after the structure check, and the third runs `ex_check` first. **A later stage that computes with the
surfaces of such a body must run `ex_check` first.**

### 3.4 `src/kernel/exact.blood`: the body, its measure, its check, its moves

Types:

```blood
/// The step that made a face and its number in that step: the same pair as in the face table of the mesh.
@derive(Copy)
pub struct ExTag { pub feat: u64, pub local: u64 }

/// One solid with its true surfaces. `m` holds this body and nothing else.
/// Face `i` of `m` is entry `i` of the face table of its mesh.
pub struct ExBody { pub m: BrlModel, pub tags: Vec<ExTag>, pub tol: f64 }

/// Why an exact function stopped. `spent`: the budget was used up (reason 4). Else reason 5.
pub struct ExError { pub msg: str, pub spent: bool = false }

/// Volume and area of the body, then for each face its area and the length of its edges, and the volume of each shell.
pub struct ExSize { pub vol: f64, pub area: f64, pub face: Vec<f64>, pub len: Vec<f64>, pub shell: Vec<f64> }

/// One sample on a loop: use `at`, parameter `t` of its edge, the point, its derivative along the use, its (u, v),
/// and its weight in an integral along the loop (0 for even steps).
@derive(Copy)
pub struct ExSpot { pub at: u64, pub t: f64, pub p: V3, pub dp: V3, pub uv: V2, pub w: f64 }

/// Use `at` starts at a pole of a ball or at the tip of a cone. There u goes from `u0` to `u1` at the height `v`.
@derive(Copy)
pub struct ExPole { pub at: u64, pub u0: f64, pub u1: f64, pub v: f64 }

/// A loop in (u, v). `turn_u`, `turn_v`: how far u and v are from their first values after one whole way around.
/// Both are 0 for a loop that closes in (u, v). One of them is a whole period for a rim.
pub struct ExWay { pub spot: Vec<ExSpot>, pub pole: Vec<ExPole>, pub turn_u: f64, pub turn_v: f64 }
```

Functions:

```blood
pub fn ex_spend(mut left: u64, n: u64) fails { ExError }                                  // P1
pub fn ex_follow(m: BrlModel, f: u64, l: u64, n: u64, mut left: u64) -> ExWay fails { ExError }
pub fn ex_measure(b: ExBody, mut left: u64) -> ExSize fails { ExError }
pub fn ex_volume(b: ExBody) -> f64                                                        // 0.0 when ex_measure fails
pub fn ex_area(b: ExBody) -> f64
pub fn ex_outer(b: ExBody) -> u64
pub fn ex_cost(b: ExBody) -> u64
pub fn ex_chord(r: f64) -> f64
pub fn ex_shape_problem(b: ExBody) -> str                                                 // rules 1 to 9, "" when they hold

pub fn ex_check(b: ExBody, mut left: u64) -> ExSize fails { ExError }                     // P2
pub fn ex_problem(b: ExBody) -> str
pub fn ex_gap(b: ExBody, mut left: u64) -> f64 fails { ExError }
pub fn ex_pieces(m: BrlModel) -> Vec<Vec<u64>>
pub fn ex_turn_loops(mut m: BrlModel, f: u64)
pub fn ex_right(mut m: BrlModel)
pub fn ex_scale_of(by: M4) -> Option<f64>
pub fn ex_inverse(by: M4) -> Option<M4>
pub fn ex_xf(b: ExBody, by: M4) -> ExBody fails { ExError }
pub fn ex_flip(mut b: ExBody)
pub fn ex_beside(b: ExBody, s: Solid, more: f64) -> str
pub fn ex_agree(b: ExBody, size: ExSize, s: Solid, h: Option<f64>) -> str
pub fn ex_mesh(b: ExBody, chord: f64, mut left: u64) -> Solid fails { ExError }
```

*   `ex_spend` takes `n` from `left`. When `left` is smaller, it sets `left` to 0 and fails with `spent: true`.
*   `ex_shape_problem` tests rules 1 to 9 of the normal form and gives the text of the first that fails. It takes no
    budget, because it only counts. `ex_check` calls it first. `brx_decode` (3.8) calls it too.
*   `ex_problem` runs `ex_check` with `EX_WORK` and gives "" or the message.
*   `ex_cost` is 30 for each face and 1 for each control point.
*   `ex_chord(r)` is the height of the chords that the tools of today use on a circle:
    `r * (1 - cos(PI / circle_segments(r, CHORD_TOL)))`.

#### The normal form

Each `ExBody` fulfils these rules. `ex_check` tests them in this order and stops at the first that fails. N counts
from 1.

| # | Rule | Message |
|---|---|---|
| 1 | At least one face. At most `EX_MAX_FACES` faces and as many surfaces, `EX_MAX_POLES` control points, `EX_MAX_EDGES` points, curves and edges | `the body has no face`, `the body has N faces, the limit is 20000` (the same with `surfaces`, `control points`, `points`, `curves`, `edges`) |
| 2 | One tag for each face. `tol` lies in `EX_TOL..EX_MAX_TOL` | `the tags do not fit the faces`, `the tolerance is out of range` |
| 3 | `brl_model_check` passes | its text |
| 4 | The axes of each surface that is no B-spline have length 1, are square within 1e-9, and are right-handed | `surface N has a wrong frame` |
| 5 | One body, no `places`, `nest` false. Each face is in exactly one shell. Each shell lists its faces in rising order | `the body is not one solid`, `the shells do not fit the faces` |
| 6 | `sense` is 1 or 2. The surface kind is PLANE, CYL, CONE, SPHERE, TORUS or BSURF. Each face has a loop, and no loop is empty | `face N has no direction`, `face N has a surface of a kind that is not exact`, `face N has an empty loop` |
| 7 | An edge is straight (`curve: NONE`) or its curve is LINE, ELLIPSE or BSPLINE. The two axes of an ELLIPSE are square: `absf(x . y) <= 1e-9 * len(x) * len(y)` | `edge N has a curve of a kind that is not exact` |
| 8 | Each edge has exactly two uses, one each way | `edge N is not used once each way` |
| 9 | Each loop is head to tail and closes | `a loop of face N does not close` |
| 10 | The curve of each edge ends at the points `a` and `b` within `tol` | `edge N does not end at its points` |
| 11 | Each point of each use at k/8, k = 0 to 8, lies on the surface within `tol` | `an edge of face N does not lie on its surface` |
| 12 | Each shell is one connected piece (faces that share an edge) | `a shell is not in one piece` |
| 13 | Each loop closes in (u, v): `turn_u` and `turn_v` are under 0.000001 | `a loop of face N does not close in (u, v)` |
| 14 | The integral of u dv along loop 0 is above 0 for sense 1 and under 0 for sense 2. All other loops have the other sign | `a loop of face N runs the wrong way` |
| 15 | Exactly one shell has a volume above 0. All others are hollows with a volume under 0 | `the body has no outside`, `the body has more than one outside` |

In words, for rule 14: seen from outside the body, each loop keeps its face on the left.

`ex_check` gives the sizes that it measured for rules 14 and 15, so nobody measures twice. `ex_gap` gives the largest
distance that rules 10 and 11 find. It needs rules 3 to 9 and does not look at `tol`. The import calls it before `tol`
is known.

Seams are explicit. A cylinder, cone, ball or ring that goes all the way round has one seam edge that its loop uses two
times. A whole ball has one loop: the seam up and down. A whole ring has one loop: around, along the tube, back around,
back along the tube. A pole of a ball and the tip of a cone are points where the loop passes. There is no edge of
length 0.

Own edges have `t0 < t1`. An edge from a file can have `t1 < t0`. It still starts at `a` with `t0`.

#### (u, v) along a loop: `ex_follow`

All exact code gets (u, v) from this one function: measure, checks, rims, the BREP writer and the projection test.
The base form of `brl_surf_uv` is not enough, because it does not follow a loop over the seam or through a pole (D45).

1.  **Samples.** `n > 0`: `n + 1` even samples on each use, with both ends. `n == 0`: the Gauss points of pieces:

    | Edge | Pieces |
    |---|---|
    | straight | 1. On a B-spline surface 8 |
    | ellipse | `ceil(sweep / (PI / 8))` |
    | B-spline | each knot span between the two ends. Two for each span when the curve or the surface has weights. At least 4 in all (expected: this guards a closed curve with one span) |

    Each piece has 5 Gauss points. On 0..1: x = 0.046910077030668, 0.2307653449471584, 0.5, 0.7692346550528415,
    0.953089922969332; weights 0.1184634425280945, 0.2393143352496832, 0.2844444444444444, 0.2393143352496832,
    0.1184634425280945. `w` of a sample is its weight times the width of the piece. A reversed use runs from `t1` to
    `t0`, so its widths are negative. `dp` is always the derivative by `t`.
2.  **Point.** A straight edge: `a + (b - a) t`. Else `nb_curve_d(curve, t, 1)`.
3.  **(u, v).** For all kinds but BSURF: `brl_surf_uv(s, [], p, last)`. For BSURF, in this order:
    1.  With a last sample: `brl_surf_uv(s, [], p, last)`. Take it when the surface point there is within 0.00001 mm of
        `p`.
    2.  With a last sample: `nb_nearest_surf(s, [], p, last, mut left)`. Take it when it converged within 0.01 mm of `p`
        (expected: this is for files with gaps).
    3.  `nb_nearest_surf` from the best point of a grid. The grid has the ends and the middle of each knot span, at most
        64 marks each way (`all[i * (len - 1) / 63]`). Take it when it converged.
    4.  Else fail: `the search on face N did not end`.
4.  **Periods.** Move u by whole periods (`brl_surf_pu`) to the value nearest to the last sample:
    `x + floor((to - x) / per + 0.5) * per`. The same for v with `brl_surf_pv`.
5.  **Poles.** Only SPHERE and CONE have them. A vertex is a pole when `brl_surf_pole(s, p, uv) != 0`. Its kind is 1
    when v is largest there (ball: `(p - o) . z > 0`; cone: `r2 < 0`), else 2. When a use starts at a pole, u does not
    go to the nearest value. It **grows** when `(kind == 2) == (sense == 1)`, else it **falls**:

    ```
    d = u - last_u, moved by whole turns into 0..TAU;  if d < 0.000001 { d = d + TAU }
    grows:  u = last_u + d            falls:  u = last_u + d - TAU,  and last_u - TAU when d is TAU
    ```

    Push an `ExPole` with `u0 = last_u`, `u1 = u` and the v of the pole. With even samples, a sample on the pole itself
    has no angle: it gets the u of the next sample on the same use, or of the sample before it at the end of a use. A
    vertex of a BSURF face with `brl_surf_pole != 0` fails: `face N has a pole` (reason 5; not measured).
6.  **Guard.** A step of more than a quarter of a period without a pole vertex fails:
    `a loop of face N passes too near a pole`. The largest step of all measured bodies was 0.018 of a period.
7.  **The way back.** One more step goes from the last sample to the first one, with rules 4 and 5. `turn_u` and
    `turn_v` are the differences to the first values.

The directions of rules 5 and 7 depend on `m.faces[f].sense`. To test a loop in the other direction, turn its uses over
and call the function again.

#### Volume and area: `ex_measure`

A loop integral gives both. `c` is the centre of the box of the points. With `o = s.o - c`: `ox = o . x`, `oy = o . y`,
`oz = o . z`, and `k = ox * sin u - oy * cos u`.

`volume = sum over all faces and loops of (integral of G dv) / 3`.
`area of a face = |sum over its loops of (integral of H dv)|`.

| Surface | G(u, v) | H(u, v) |
|---|---|---|
| plane | `oz * u` | `u` |
| cylinder | `r * (k + r * u)` | `r * u` |
| cone, `R = r + v * r2` | `R * (k + (R - r2 * (oz + v)) * u)` | `R * sqrt(1 + r2 * r2) * u` |
| ball | `r * r * cos v * (cos v * k + (sin v * oz + r) * u)` | `r * r * cos v * u` |
| ring, `R = r + r2 * cos v` | `R * r2 * (cos v * k + (sin v * oz + r * cos v + r2) * u)` | `R * r2 * u` |
| B-spline | integral over u, from the start of u to u, of `(S - c) . (Su x Sv)` | the same of `len(Su x Sv)` |

`integral of G dv = sum over the samples of G(uv) * (dv/dt) * w`, with:

| Surface | dv/dt |
|---|---|
| plane | `dp . y` |
| cylinder, cone | `dp . z` |
| ball, ring | `(q * dz - z * dr) / (q * q + z * z)`. `z = (p - s.o) . z`, `dz = dp . z`, `rho` = distance to the axis, `dr = ((x) (dp . x) + (y) (dp . y)) / rho` with x and y of `p - s.o` in the frame (0 when `rho < 1e-300`), `q = rho` for a ball and `rho - r` for a ring |
| B-spline | `(a * (dp . Sv) - b * (dp . Su)) / (a * e - b * b)`, with `a = Su . Su`, `b = Su . Sv`, `e = Sv . Sv` |

The signs need no other rule: the loops of a face with sense 2 run the other way. The integral of u dv for rule 14 comes
from the same samples. The length of the edges of a face is the sum of `len(dp) * absf(w)`.

The integral over u of a B-spline surface is the slow part. Do it like this (measured, A.9):

1.  Once for each face: 5 Gauss nodes in each knot span of u. With weights: two pieces of 5. Keep the `udeg + 1` basis
    functions (`brl_basis`) and their derivatives at each node.
2.  For each sample (u, v): fold v into its range with `brl_fold`. Reduce the control points along v once: for each row
    `i`, `A_i = sum N_j(v) P_ij` and `B_i = sum N_j'(v) P_ij`. With weights take `w_ij * P_ij` and keep the sums of the
    weights too.
3.  At the kept nodes of the spans below u: `S = sum N_i A_i`, `Su = sum N_i' A_i`, `Sv = sum N_i B_i`. In the span of u
    take 5 new nodes between its start and u.
4.  On a surface that closes in u, the followed u can lie outside the first period.
    `turns = floor((u - start) / period)`. Add `turns` times the sum over all spans, and go on with
    `u - turns * period`.
5.  With weights: `S = A / W`, `Su = (Au - Wu * S) / W`, `Sv = (B - Wv * S) / W`.

The derivative of basis function `r` of degree `p` in span `k`, with `i = k + r - p` and
`low = brl_basis(knots, p - 1, k, t)`: `p * (low[r - 1] / (t[i + p] - t[i]) - low[r] / (t[i + p + 1] - t[i + 1]))`. A
term without an entry in `low`, or with a denominator of 0, is 0.

`ex_outer(b)`: 0 when there is one shell. Else the shell with a volume above 0, by `ex_measure` with `EX_WORK`.

#### Moves

`ex_scale_of(by)`: the three columns of the matrix have the same length `k`, and are square to each other, within 1e-9
of `k` and `k * k`. Else `.None`. `ex_inverse(by)`: the turned-over 3 by 3 part divided by `k * k`, and the shift that
belongs to it.

`ex_xf(b, by)`:

1.  No scale from `ex_scale_of`: fail `the scale is not the same in all directions`.
2.  Move each point with `by.point`, each curve with `brl_curve_xf`, each surface with `brl_surf_xf`.
3.  When `by.det() < 0`: turn the loops of every face over (`ex_turn_loops`), and set `sense = 3 - sense`.
4.  `ex_right`.
5.  Set `tol` by rule 3 of 3.3. Above `EX_MAX_TOL`: fail `the scale makes the gaps larger than 0.01 mm`.
6.  `brl_model_check`. Its error is the error here (a coordinate beyond 1 km).

`ex_right(mut m)`: each surface that is no B-spline and whose frame is left-handed (`x.cross(y).dot(z) < 0`) gets
`y = -y`. Each face on that surface gets `sense = 3 - sense`. The loops stay. `ex_turn_loops(mut m, f)`: the uses of
each loop of face `f` in the opposite order, each with `rev` turned over. `ex_flip(mut b)` turns the body inside out:
`ex_turn_loops` for every face, and `sense = 3 - sense`.

`ex_pieces(m)`: the connected pieces, each a rising list of faces, in the order of their lowest face. Two faces belong
together when they share an edge.

`ex_xf` of a body that passed `ex_check` is not checked again (D5). A test does the check for all cases (P2).

#### Agreement with the mesh

`ex_beside(b, s, more)` gives "" when both hold:

1.  `s.faces.len()` is the number of faces of `b`. Else `the mesh has A faces and the exact body has B`.
2.  Each point of `b.m.points` lies in `s.bbox()` grown by `0.01 + more`. Else `a corner lies outside the mesh`.
    `more` scales with the place: a caller passes a chord height times the scale of the move (3.9, 3.11), never
    `solid.bbox().diag()` (review findings 1 and 7: the old diagonal growth failed a far and scaled part).

`ex_agree(b, size, s, h)` gives "" when `ex_beside` does and all three limits hold. `A` = exact area of a face, `L` =
length of its edges, from `size`. The mesh area of face `i` is the sum of `s.tri_area(t)` over the triangles with
`s.tface[t] == i`.

3.  **Placement** (review finding 1: counts, volumes and areas do not see where a face stands; a shifted ball, a
    tilted ring, a mirrored L and swapped Align matrices pass them). Every vertex of every triangle of mesh face `i`
    lies on surface `i` of `b`, within the height `hf` of that face (table below). The distance from a point to a
    surface is the least distance to the surface, found as in rule 11 of `ex_check`. Else
    `a point of the mesh does not lie on its surface`.

| | A body of a tool (`h` is `.None`) | An imported body (`h` = the tolerance of its mesh) |
|---|---|---|
| `more` for `ex_beside` | 0 | `3 * h` |
| height `hf` of a face | plane 0; cylinder `ex_chord(r)`; ball `2 * ex_chord(r)`; ring `ex_chord(r + r2) + ex_chord(r2)`; cone `ex_chord` of the largest radius of its points | plane 0; all others `h` |
| volume: difference at most | `2 * sum(A * hf) + 0.000001 * volume` | the same |
| area of each face: difference at most | `0.05 * A + (hf + he) * L`. `he` = the largest `ex_chord` of the circles on its border | `0.1 * A + 2 * h * L` |

The texts are `a point of the mesh does not lie on its surface`, `the volume does not fit the mesh` and `the area of
face N does not fit the mesh`. These limits find a wrong face, a missing hole, a wrong side or a wrong place. They do
not measure exactness: that is the work of goal 1 and of the referee, and the referee compares the bounding box and
the centre of mass as well (3.17). On 4,200 good bodies the old limits used at most 0.40 of one (measured, A.5); the
placement rule is new in this revision, and P2 measures its use (expected).

`ex_mesh(b, chord, mut left)`: `brl_mesh_in(b.m, chord, mut left)`. It fails unless there is exactly one solid and no
face is left out. Then it sorts the face table so that entry `i` is face `i` (the tessellator uses the order of the
shells), puts the tags of `b` in, and checks `problem() == ""`. In stage 2 only tests and `--exact-check` use it.

### 3.5 `src/kernel/ex_make.blood`: the builders

```blood
/// One side of an outline: the line from `p` to the start of the next side (`r` is 0), or the arc about `c` that starts
/// at `p`, at the angle `a0`, and turns by `sw` (radians, counter-clockwise is above 0). `id` is the `PEdge.id` of the side.
/// An outline with one side is a whole circle.
@derive(Copy)
pub struct ExSide { pub id: u64, pub p: V2, pub r: f64, pub c: V2, pub a0: f64, pub sw: f64 }

pub fn exm_box(lo: V3, hi: V3, f: Frame) -> ExBody
pub fn exm_cylinder(f: Frame, r: f64, h: f64) -> ExBody
pub fn exm_cone(f: Frame, r0: f64, r1: f64, h: f64) -> ExBody
pub fn exm_sphere(c: V3, r: f64) -> ExBody
pub fn exm_ring(f: Frame, big: f64, small: f64) -> ExBody
pub fn exm_extrude(loops: Vec<Vec<ExSide>>, f: Frame, z0: f64, z1: f64, mut left: u64) -> ExBody fails { ExError }
pub fn exm_revolve(loops: Vec<Vec<ExSide>>, f: Frame, turn: f64, mut left: u64) -> ExBody fails { ExError }
```

The arguments mean the same as in `prim_*`. The builders set `feat` to 0 and `local` to the number that the mesh tool
gives. They do not run `ex_check`: the caller does. Each builder ends with `ex_pieces`: one shell for each piece (D4).

Faces and tags, in the order of the face table of the mesh (measured, A.5 and A.10):

| Builder | Faces in order | `local` |
|---|---|---|
| box | -X, +X, -Y, +Y, -Z, +Z | 0 to 5 |
| cylinder | bottom, top, side | 0, 1, 2 |
| cone | bottom, side, top. A radius of at most 1e-9 gives no flat face there | bottom 0, side 2, top 1 |
| ball, ring | the one face | 0 |
| extrude | bottom, top, then the sides in the order of the outlines | bottom 0, top 1, a side has its `id` |
| revolve | the sides in the order of the outlines, then the two flat ends when the turn is not full | a side has its `id`, first end 0, second end 1 |

General rules:

1.  An edge of a line has `curve: NONE`, `t0 = 0`, `t1 = 1`.
2.  An edge of an arc in the plane (o, x, y) has `t0 < t1`. For `sw > 0`: the curve is `brl_ellipse(c, x * r, y * r)`
    from `a0` to `a0 + sw`. For `sw < 0`: it is `brl_ellipse(c, x * r, -y * r)` from `-a0` to `-a0 - sw`.
3.  A plane is `brl_surf_frame(BRL_PLANE, o, x, y, x.cross(y), 0, 0)`. Its normal is the outside, and its sense is 1.
4.  `f.at(a, b, h)` is `o + a x + b y + h z`.
5.  Extrude and Revolve first spend 100 for each side and compare the number of faces with `EX_MAX_FACES`. A body over a
    limit fails with the text of rule 1 of 3.4. The five primitives have no limit to test, so they cannot fail. The box
    uses the private core of the extrude, without a budget.

**Cylinder and cone.** Point 0 is `f.at(r0, 0, 0)`, point 1 is `f.at(r1, 0, h)`. Two circles (t from 0 to TAU) and the
seam (a line from 0 to 1). The loop of the side is: bottom circle, seam, top circle reversed, seam reversed. At a tip
the circle is left out. The side is a cylinder with radius `r0` when `absf(r0 - r1) < 1e-9`, else a cone with origin
`f.o`, radius `r0` and `r2 = (r1 - r0) / h`. The bottom plane has x = `f.x`, y = `-f.y`, and its loop is the bottom
circle reversed. The top plane has x = `f.x`, y = `f.y`, and its loop is the top circle.

**Ball.** World axes, as `prim_sphere`. Point 0 is the south pole, point 1 the north pole. One edge: the half circle
`brl_ellipse(c, x * r, z * r)` with t from `-PI/2` to `PI/2`. The loop is this edge, then the same edge reversed.

**Ring.** One point `f.at(big + small, 0, 0)`. Edge 0 is the circle around the axis with radius `big + small`. Edge 1 is
the circle of the tube, `brl_ellipse(f.at(big, 0, 0), x * small, z * small)`. The loop is 0, 1, 0 reversed, 1 reversed.

**Extrude.** `lo`, `hi` are the smaller and the larger of `z0` and `z1`. The first outline runs counter-clockwise, the
holes clockwise, as `sk_profiles_by` gives them.

1.  For each point of an outline: a point at `lo`, a point at `hi`, and a straight edge up between them.
2.  For each side `i` with the next side `j`: an edge at the bottom and one at the top. The loop of its face is: bottom
    edge, up at `j`, top edge reversed, up at `i` reversed.
3.  A line gives a plane with origin at the bottom of `p`, x along the side, and y = `f.z`. An arc gives a cylinder with
    origin `f.at(c.x, c.y, lo)`, the axes of `f` and the radius `r`; sense 1 when `sw > 0`, else 2.
4.  The bottom face has x = `f.x`, y = `-f.y`. Its loops are the bottom edges in the opposite order, each reversed. The
    top face has x = `f.x`, y = `f.y`. Its loops are the top edges as they run.

**Box.** An extrude of the four lines (lo.x, lo.y), (hi.x, lo.y), (hi.x, hi.y), (lo.x, hi.y) from `lo.z` to `hi.z`. Then
take the faces in the order 5, 3, 2, 4, 0, 1 of the extrude.

**Revolve.** A point of an outline is (radius, height) about `f.z`. `turn` is in radians; from `TAU - 0.000001` it is a
full turn. `x1 = f.x * cos(turn) + f.y * sin(turn)`. "On the axis" means `absf(radius) < 1e-9`.

1.  For each point: a point at angle 0, `f.at(radius, 0, height)`. For a part turn and a point off the axis also one at
    the end angle, `f.o + x1 * radius + f.z * height`. Else both are the same point.
2.  For each point off the axis: a circle edge `brl_ellipse(f.at(0, 0, height), f.x * radius, f.y * radius)` with t from
    0 to `turn`.
3.  For each side: an edge at angle 0 in the plane (f.o, f.x, f.z). For a part turn also one at the end angle in the
    plane (f.o, x1, f.z). For a full turn it is the same edge: the seam.
4.  The loop of the face of side `i` to `j`: circle `i`, side at the end angle, circle `j` reversed, side at angle 0
    reversed. A circle on the axis is left out.
5.  A flat side (both heights equal within 1e-9) in a full turn is a plane with one loop for each circle and no seam.
    The larger circle comes first. Circle `i` runs forward, circle `j` reversed.
6.  A side with both ends on the axis gives no face. In a part turn it is one edge that both flat ends use.
7.  The flat end at angle 0 (local 0) has x = `f.x`, y = `f.z`, and the outline as it runs. The flat end at the end
    angle (local 1) has x = `-x1`, y = `f.z`, and the outline in the opposite order, each edge reversed.

| Side from a to b | Surface | sense |
|---|---|---|
| flat | plane at the height of a; x = `f.x`; y = `-f.y` when `b.radius > a.radius`, else `f.y` | 1 |
| radius equal within 1e-9 | cylinder, origin at the height of a | 1 when b is higher than a, else 2 |
| any other line | cone, origin at the height of the end with the larger radius, r = that radius, `r2 = (b.radius - a.radius) / (b.height - a.height)` | 1 when b is higher than a, else 2 |
| arc with its centre on the axis | ball, origin `f.at(0, 0, c.height)` | 1 when `sw > 0`, else 2 |
| any other arc | ring, origin `f.at(0, 0, c.height)`, r = the radius of c, r2 = the radius of the arc | 1 when `sw > 0`, else 2 |

Cases that fail, all with reason 5:

| Case | Message |
|---|---|
| An arc with its centre off the axis whose circle reaches the axis: `c.radius < r + 0.0001` | `an arc reaches the turning axis` |
| A point with a radius from 1e-9 to 0.0001 mm | `a point is too near the turning axis` |
| Two neighbour points closer than 1e-9 mm | `the outline has a side without a length` |

When the volume of the finished revolve is under 0, call `ex_flip` once. `doc_revolve` does the same with its mesh.

### 3.6 `src/io/ex_in.blood`: a body of a file becomes exact

```blood
/// The exact body of body `body` of the model `m`, in the coordinates of the model. `mesh` is its accepted mesh in the same
/// coordinates, `face[i]` the face of `m` behind entry `i` of its face table, `chord` the tolerance of the mesh. The faces of
/// the result are in the order of the face table. Its tags have `feat` 0 and the `local` of the table.
pub fn exi_body(m: BrlModel, body: u64, mesh: Solid, face: [u64], chord: f64, mut left: u64) -> ExBody fails { ExError }
```

The caller gives only a mesh that is closed and has no left-out face. Steps, in this order. Each "fail" makes the body
faceted with reason 5 and this text. `face N` counts from 1 in the order of the face table.

1.  **Alone.** `brl_body_alone(m, body, M4.identity())` gives the body with new numbers in the order of its shells. That
    is the order of their first use in `m.bodies[body].shells`. Put its faces into the order of the face table: face
    `face[i]` of `m` becomes face `i`. A face of the body that is not in the table fails: `a face has no triangles`. A
    face that the shells name two times fails: `the file uses a face twice`.
2.  **Kinds.** An EXTRUDE surface fails: `the file holds an extrusion surface`. A REVOLVE surface:
    `the file holds a revolution surface`. A POLYLINE curve: `the file holds a polyline`. Then `ex_right`, and the
    limits of 3.3.
3.  **Whole balls and rings.** A face without a use gets the loop of 3.5: a BALL one half circle, a RING two circles,
    both on the frame of its surface. Any other kind fails: `face N has no border`.
4.  **Order.** Each loop goes head to tail with `brl_chain`. An empty answer fails: `a loop of face N does not close`.
5.  **Side.** Owner answer Q3: a direction found from the mesh is *unknown*, not known (review finding 5). Where the
    file names a direction for the face (a STEP face with its own sense), that direction wins, and the mesh must agree
    with it: take the largest triangle of the face, its normal is `mesh.tri_normal(t)`, and at the (u, v) of its
    middle the file's sense is right when the normal and `Su x Sv` have a scalar product above 0, wrong when it is
    under 0. A differing sense fails `the side of face N does not fit the file`: some meshes are wrong in silence
    (D49). Where the file names none, or one and the same for all faces (IGES, BREP), the face fails
    `face N has no direction in the file`, and the body with it. A BSURF finds (u, v) with the grid start of 3.4; no
    answer, or 0, fails `the side of face N is not clear`. Review finding 5 also asks for samples from a second
    kernel: before goal 3 is measured, `tests/data/brep` gains files written by another program than FreeCAD
    (expected: the owner provides them; P10 counts them, and the pass number of goal 3 follows).
6.  **Rims** (below).
7.  **Direction of each loop, one by one.** For the loop as it runs and turned over: `ex_follow(.., 0, ..)`, the
    integral of u dv, and whether it closes in (u, v) (rule 13 of 3.4). The loop with the largest integral of a
    direction that closes is the outer one. It must have the sign of the sense, all others the opposite sign. A loop
    that closes in one direction only (a loop through a pole) takes that direction. None: fail
    `a loop of face N does not close in (u, v)`. Put the outer loop first.
8.  **Shells.** `ex_pieces`: one shell for each connected piece.
9.  **Neighbours.** Each edge has two uses, one each way. Else fail: `the faces do not agree on a side`. No face is
    turned over here: step 5 is right, or the body stays faceted.
10. **Tolerance.** `ex_gap`, then rule 2 of 3.3. A gap over `EX_MAX_TOL` fails:
    `the gaps in the file are larger than 0.01 mm`.
11. **Check.** `ex_check`, then `ex_agree(b, size, mesh, .Some(chord))`.

**Rims.** A face of another program can go all the way round without a seam. Its two rims are then two loops. Step 6
joins them:

1.  Look only at CYL, CONE, SPHERE and TORUS faces, and at a BSURF that closes in u or v. The number of turns of a loop
    is `round(turn_u / period)` from `ex_follow`. A loop with a vertex at a pole or a tip counts as 0. All loops 0:
    nothing to do.
2.  These cases fail:

    | Case | Message |
    |---|---|
    | A closed BSURF with a rim | `face N goes round without a seam` |
    | A ring with a rim around its tube (`turn_v` is a period) | `face N goes round its tube without a seam` |
    | A loop with 2 turns or more | `a loop of face N goes round more than once` |
    | Not exactly one loop with +1 and one with -1 | `face N has one rim alone` |

    The ring case must fail: today's mesher makes a wrong mesh there and says nothing (D49, A.7).
3.  With sense 1 the loop with +1 is `up` and the loop with -1 is `down`. With sense 2 it is the opposite.
4.  The seam starts at the first vertex A of `up`, at its angle uA. On `down`, find the same angle:
    1.  A vertex of `down` with `absf(angle difference) * max(r, 0.001) < 0.00001` is the point B.
    2.  Else cut an edge of `down` there. Look at 64 even parts of each edge. In the right part the sign of the angle
        difference changes, and its two values are less than half a period apart. Halve that part 60 times. The point
        there becomes B, a new point.
    3.  The cut edge `e` (t0 to t1) becomes `e` (t0 to t) and a new edge `g` (t to t1) on the same curve. In every face
        a forward use of `e` becomes `e, g`. A reversed use becomes `g` reversed, `e` reversed.
5.  B must be higher in v than A. On a ring add TAU to the v of B when it is not. Else fail:
    `the rims of face N are in the wrong order`.
6.  The seam edge from A to B: a line on CYL and CONE. On a ball: `brl_ellipse(o, er * r, z * r)` with t from the v of A
    to the v of B, and `er = x * cos uA + y * sin uA`. On a ring: `brl_ellipse(o + er * r, er * r2, z * r2)` with t from
    v to v.
7.  The new loop is: the uses of `up` from A, the seam, the uses of `down` from B, the seam reversed. All other loops
    stay.
8.  Try this with the loops as they are. When it fails, turn all loops of the face over and try once more. The text of
    the second try is the reason.

These rules gave 34 of 34 samples and 30 of 30 faces without a seam right when the mesh chose the direction (measured,
A.4 and A.7). With owner answer Q3 the mesh only confirms the file: only the STEP samples keep their direction, so
goal 3 counts 11 of the 42 (5.2, P10).

### 3.7 `src/doc/sk_exact.blood` and the seed in `doc.blood`: Extrude and Revolve

```blood
/// The sides of an outline: one for each line, one for each arc or circle. In the order in which the mesh tool first meets
/// their ids.
pub fn ske_sides(l: Loop2) -> Vec<ExSide>
pub fn ske_all(p: Profile) -> Vec<Vec<ExSide>>
/// "" when each side of the profile is a line or an arc. Else what it is: "a spline", "a curve", "a bridge".
pub fn ske_why(s: Sketch, p: Profile) -> str
```

The mesh path cuts an arc into short lines, but each short edge keeps its `PEdge`: the id, the centre and the radius.
`ske_sides` puts them together again:

1.  Start at edge 0. While the edge before the start has the id of edge 0 and is an arc, go one back. When this goes all
    the way round, the outline is a whole circle: start at 0.
2.  An edge that is no arc is one side: `id`, `p`, and 0 for all else.
3.  A run of arc edges with the same id is one side: `p` is its first point, `r` and `c` come from the `PEdge`,
    `a0 = atan2(p - c)`, and `sw` is the sum of the signed steps `atan2(cross, dot)` between neighbour points around
    `c`.

`ske_why` asks `sk_edge_shape(s, id)` for the shape of each edge and looks at its kind: SK_SPLINE, SK_CURVE, SK_BRIDGE.

New types in `doc.blood`:

```blood
/// What the exact path needs from a sketch step: the outline with its arcs in the coordinates of `f`, and the two heights
/// (Extrude) or the turn in radians (Revolve). `turn` is 0 for an Extrude.
pub struct DocSeed { pub p: Profile, pub f: Frame, pub z0: f64, pub z1: f64, pub turn: f64 }

/// How a Revolve lays one profile about its axis. `rf.z` is the axis.
@derive(Copy)
priv struct DocTurn { rf: Frame, about_x: bool, far_side: bool, down: bool, turned: bool }
```

New private functions in `doc.blood`:

```blood
priv fn doc_turn_of(f: Feature, v: [f64], fr: Frame, p: Profile) -> DocTurn
priv fn doc_turn_pt(t: DocTurn, q: V2) -> V2                    // a sketch point as (radius, height), the radius not cut at 0
priv fn doc_turn_ix(t: DocTurn, n: u64, k: u64) -> (u64, u64)   // the point and the edge of the sketch at place k
priv fn doc_seed(f: Feature, v: [f64], bodies: [Body], way: DocWay, mut step: DocStep)
```

**`doc_revolve` first.** Take the code of lines 1245 to 1293 that finds `up`, `out_x`, `along`, `side`, `rf` and
`turned` into `doc_turn_of`, `doc_turn_pt` and `doc_turn_ix`. Keep the arithmetic in the same order, so that no bit of a
mesh changes. `doc_revolve` calls them. The test for a radius under -0.000001 and `maxf(rad, 0.0)` stay in
`doc_revolve`.

**`doc_seed`** runs in the clean branch of `doc_sketch_solid` (1139), after `doc_way_solid` worked, only when
`step.want` and the kind is not Sweep. It never fails the step. The first case that applies sets `step.why` and leaves
no seed:

| Case | `step.why` |
|---|---|
| `f.op` is not New | "" (`dex_why` has the words, 3.9) |
| `doc_has_text(f.sketch)` | `TOOL of text has no exact form` |
| more than one closed shape: `way.profs.len() > 1` | `TOOL of several shapes has no exact form yet` |
| Extrude with a draft: `absf(v[1]) > 0.000000001` | `Extrude with a draft angle has no exact form yet` |
| `ske_why` is not "" | `TOOL of a spline has no exact form yet` (or `a curve`, `a bridge`) |

TOOL is `Extrude` or `Revolve`. All other branches of `doc_sketch_solid` set
`TOOL of outlines that touch or cross has no exact form yet`, also when the mesh is good.

Else it sets `step.seed`:

*   Extrude: `p = way.profs[0]`, `f = doc_frame(f, bodies)`, `(z0, z1) = doc_extrude_span(f, v, bodies)`, `turn = 0`.
*   Revolve: `t = doc_turn_of(..)`. For each outline, for `k` in 0..n: `(pi, ei) = doc_turn_ix(t, n, k)`; the point
    `doc_turn_pt(t, pts[pi])` with its radius cut at 0; the edge
    `PEdge { c: doc_turn_pt(t, edges[ei].c), ..edges[ei] }`. The centre is not cut. Then `f = t.rf`, `z0 = z1 = 0`,
    `turn = deg(absf(v[0]))`.

`dex_finish` calls `exm_extrude(ske_all(seed.p), seed.f, seed.z0, seed.z1, mut left)` or
`exm_revolve(ske_all(seed.p), seed.f, seed.turn, mut left)`.

The signatures of `doc_way_solid`, `doc_extrude` and `doc_revolve` stay: tests call them. `dsh_exec` calls
`doc_sketch_solid` for Sweep (`docops_shape.blood` 832). There `step.seed` stays empty.

### 3.8 `src/io/brx.blood`: the BRX1 bytes

```blood
pub struct BrxBad { pub msg: str }
pub const BRX_MAX_BYTES: u64 = 67108864

pub fn brx_encode(b: ExBody) -> Vec<u8>
pub fn brx_decode(data: [u8]) -> ExBody fails { BrxBad }
```

All numbers are little endian. A float is its 64 bits (`std.f64.to_bits`), so each value comes back bit for bit. "count"
is a u64. The third column is the least number of bytes that one item takes.

| Field | Content | Least |
|---|---|---|
| mark | the 4 bytes `BRX1` | |
| tol | f64 | |
| points | count, then 3 f64 each | 24 |
| curves | count, then each: kind u8, closed u8, `o` `x` `y` as 9 f64, degree u64, knots (count, f64 each), poles (count, 3 f64 each), weights (count, f64 each) | 106 |
| surfaces | count, then each: kind u8, `o` `x` `y` `z` as 12 f64, r, r2, udeg, vdeg, nu, nv, uknots (count, f64 each), vknots (count, f64 each), cps (count, 3 f64 each), w (count, f64 each), uclosed u8, vclosed u8, curve u64, t0, t1 | 203 |
| edges | count, then each: curve u64, t0, t1, a u64, b u64 | 40 |
| faces | count, then each: surf u64, sense u8, loops: count, then each: count, then each use: edge u64, rev u8 | 17; a loop 8; a use 9 |
| shells | count, then each: count, then face u64 each | 8; a face 8 |
| tags | one for each face, without a count: feat u64, local u64 | 16 |

Weights with the count 0 mean "all 1". `curve` of an edge can be `NONE`.

`brx_decode` treats its bytes as untrusted. In this order:

1.  More than `BRX_MAX_BYTES`, or a wrong mark: fail `this is not an exact body`.
2.  Before each list: `count * least <= bytes that are left`, and `count` under the limit of 3.3 (points, curves and
    edges `EX_MAX_EDGES`; faces, surfaces and shells `EX_MAX_FACES`; poles `EX_MAX_POLES`; uses `2 * EX_MAX_EDGES` in
    all). Only then allocate. Else fail `the exact body is damaged`. Compare with a division, so that no product
    overflows.
3.  A `rev`, `closed`, `uclosed` or `vclosed` that is not 0 or 1 fails. So does a byte after the last tag.
4.  Then `ex_shape_problem`: rules 1 to 9 of 3.4, with their texts.

After step 4 no function of this document traps on the body, and the tessellator does not either. The rules that need
geometry (10 to 15) are not checked here. `dex_take_forms` and `xlim_parts` run `ex_check` for them.

### 3.9 `src/doc/doc_exact.blood`: the exact path of a step

```blood
/// The text of a result whose input body has no exact body. The replay puts the first cause in its place (3.10).
pub const DEX_WAS: str = "The body was already faceted"
/// Why there is no exact form when the budget was used up.
pub const DEX_LONG: str = "the work limit was reached"
pub const DEX_WHY_MAX: u64 = 400
/// `beat` gets the id of a step with this bit when the exact part of the step starts.
pub const DEX_PART: u64 = 9223372036854775808

pub fn dex_finish(f: Feature, v: [f64], bodies: [Body], assets: [DocAsset], mut step: DocStep)
pub fn dex_tool(kind: u64) -> str
pub fn dex_why(f: Feature) -> str
pub fn dex_cause(had: str, why: str, first: str, step: str) -> str
pub fn dex_key(key: u64, f: Feature, assets: [DocAsset]) -> u64

pub fn dex_plain(text: str) -> str
pub fn dex_stamp(brx: [u8], why: str) -> u64
pub fn dex_asset_form(mut a: DocAsset, move brx: Vec<u8>, why: str)
pub fn dex_asset_body(mut a: DocAsset, form: Option<ExBody>, why: str)
pub fn dex_take_forms(mut doc: Doc, beat: (u64) -> bool from { beat }) -> bool
pub fn dex_switch(mut doc: Doc, on: bool)
pub fn dex_open_as(path: str, on: bool) -> Doc needs { std.sys.Fs } fails { DocError }
```

#### `dex_finish`: the exact body beside the mesh

`doc_walk` calls it after the mesh tool, with the feature that `doc_exec` got, and only when `step.want` and the step
has no error (3.10). It never fails. It reads no sketch: the seed came from the sketch that ran, also when constraints
moved it.

1.  Take `seed`, `moved` and `why` out of the step (`std.mem.replace`), so that the cache does not hold them.
2.  `let left = step.ex_work`. All results of the step share it.
3.  For each entry `k` of `step.set`, the first line that applies:

    | Case | Result |
    |---|---|
    | `dex_why(f)` is not "" | `faceted` = this text (reason 2) |
    | the `why` that `doc_seed` left is not "" | `faceted` = this text (reason 2) |
    | the body can be made (below) | `exact = .Some(body)`, `faceted = ""` |
    | it failed with the text `DEX_WAS` | `faceted = DEX_WAS` (reason 3) |
    | it failed with `spent` | `faceted = "TOOL took too long as exact"` (reason 4). `step.rough = true` when `step.ex_work` is above 0 and at most `EX_WORK_DRAG` |
    | it failed with another text | `faceted = "TOOL could not do this exactly: TEXT"` (reason 5) |

4.  Each stored text goes through `dex_plain`.

To make the body, first `ex_spend(mut left, 100)`. So a budget of 0 always gives reason 4. Then by kind:

| Step | The exact body | Then |
|---|---|---|
| Box | `exm_box(v3(-v0/2, -v1/2, 0), v3(v0/2, v1/2, v2), doc_frame(f, bodies))` | A |
| Cylinder | `exm_cylinder(frame, v0/2, v1)` | A |
| Cone | `exm_cone(frame, v0/2, v1/2, v2)` | A |
| Sphere | `exm_sphere(frame.at(0, 0, v0/2), v0/2)` | A |
| Ring | `exm_ring(Frame { o: frame.at(0, 0, v1/2), ..frame }, v0/2, v1/2)` | A |
| Extrude, Revolve | `exm_extrude` or `exm_revolve` of `ske_all(seed.p)`. No seed: fail `the outline is missing` | A |
| Import | the exact body of the asset (below), `ex_xf(form, moved[0])` | B |
| Move, Align | the body in `bodies` with the id `step.set[k].id`. No exact body: fail `DEX_WAS`. Else `ex_xf(it, moved[k])` | B |
| Copy | the body `f.body`. No exact body: fail `DEX_WAS`. Else a clone | B |

*   **A, a body that was made:** compare the `local` of tag `i` with entry `i` of the face table of `step.set[k].solid`.
    A difference fails: `the faces are in another order`. Take `feat` and `local` from the table. Then
    `let size = ex_check(b, mut left)?`, and `ex_agree(b, size, solid, .None)` must give "".
*   **B, a body that was moved:** the same comparison and the same tags. `ex_xf` spends `ex_cost(b)`. Then
    `let size = ex_measure(b, mut left)?` and `ex_agree(b, size, solid, .None)` must give "" (review finding 1: the
    old `ex_beside` with the diagonal of the box is gone; the placement rule places the moved body too, because the
    heights scale with the move). A test compares both boxes and the centre of mass for all kinds of moves, and
    refuses swapped Align matrices (P11a).

So the tags are equal on both paths, because both read the same face table.

An Import takes the first line that applies:

| The asset of the step | Result |
|---|---|
| not `baked` (STL, 3MF) | reason 5, `the file holds triangles only` |
| `exact` is there | the exact body |
| `bad` or `why` is `DEX_LONG` | reason 4 |
| `bad` is not "" | reason 5 with `bad` |
| the key is `bake-` and 16 hex digits, and `why` is not "" | `the baked body was faceted (WHY)`, without "Import could not .." |
| `why` is not "" | reason 5 with `why` |
| the key is `bake-` and 16 hex digits | reason 5, `the project has no exact form of this baked body` |
| else | reason 5, `the project has no exact form of this file. Import it again` |

`dex_tool(kind)` is `feat_title(kind)`, and `Import` for an Import step.

`dex_why(f)`: "" for the kinds of the table above when `f.op` is New, and always for Move, Align and Copy. For the same
kinds with another operation: `TOOL with Add has no exact form yet` (or `Cut`, `Intersect`). For all other kinds:
`TOOL has no exact form yet`.

`dex_cause(had, why, first, step)` finds the first cause:

| Case | Text of the body |
|---|---|
| `why` is "" | "" (the body is exact) |
| `had` is not "" | `had`: the body was faceted before this step |
| `why` is `DEX_WAS` and `first` is not "" | `first` (a Copy of a faceted body) |
| else | `Step NAME: WHY` |

`dex_key(key, f, assets)`: `doc_mix(key, 90210)`. For an Import step also `doc_mix` of the `bstamp` of its asset.
Never 0. It does not look at `exact` or `bad`: the window and the geometry process must get the same key.

#### The exact body of a stored mesh

`DocAsset.brx` holds the BRX1 bytes. They are what the project, the recovery folder and the wire carry. `DocAsset.exact`
is the decoded body, only while the switch is on.

*   `dex_plain(text)`: one line. It drops control characters, `[`, `]`, `"` and `\`, and cuts at `DEX_WHY_MAX` bytes at
    a whole character.
*   `dex_stamp(brx, why)`: 0 when both are empty, else a hash of both that is never 0.
*   `dex_asset_form(a, brx, why)` sets `brx`, `why` (through `dex_plain`) and `bstamp`, and clears `exact` and `bad`. An
    asset has bytes or a `why`, never both: with bytes the text is dropped. Bytes over `BRX_MAX_BYTES` are dropped too,
    with the reason `the exact form is too large to store`.
*   `dex_asset_body(a, form, why)`: `dex_asset_form` with `brx_encode(form)`, or with the text when there is no form.
    Then `a.exact = form`. An asset that has bytes already stays as it is.
*   `dex_take_forms(doc, beat)` does nothing when `doc.exact` is false. Else, for each asset with bytes, without `exact`
    and with an empty `bad`: call `beat(DEX_PART)`, and give false when it gives false. `brx_decode`; the tags must be
    equal to the face table of the mesh; `ex_check` with `EX_WORK` for each asset on its own (0 when `doc.ex_work` is
    0); then `ex_agree(b, size, a.solid, .None)` with its `size` from that check (review findings 1 and 8: no diagonal
    growth, no shared pool). When all pass,
    `a.exact = .Some(b)`. Else `a.bad` says why: `DEX_LONG`, or `the stored exact form is damaged`, or
    `the stored exact form does not fit the mesh`.
*   `dex_switch(doc, on)` sets `doc.exact` and clears every `bad`. On: `dex_take_forms`. Off: it drops every `exact`. It
    does not replay.
*   `dex_open_as(path, on)` is for the command line. It reads the file with the text of `doc_load`
    (`Could not read PATH`; `doc_open` has another text). Then `doc_read_bytes`, `dex_switch(mut doc, on)` and `regen`.
    With `on` false it gives the same as `doc_load`.

`dex_take_forms` runs at the end of `doc_read_bytes` and of `doc_journal_open`, in `dex_switch`, and at the start of
each request to the geometry process.

### 3.10 `src/doc/doc.blood`: fields, cache, replay, project file

#### New fields (P3)

All but the two of `Doc` have defaults, so the literals of today still compile. `Doc.new` is the only literal of `Doc`.

```blood
pub struct Body { .., pub exact: Option<ExBody> = .None, pub faceted: str = "" }
pub struct DocSet { pub id: u64, pub solid: Solid, pub exact: Option<ExBody> = .None, pub faceted: str = "" }
pub struct DocStep { .., pub rough: bool = false, pub want: bool = false, pub ex_work: u64 = EX_WORK,
    pub seed: Option<DocSeed> = .None, pub moved: Vec<M4> = [], pub why: str = "" }
pub struct DocAsset { .., pub brx: Vec<u8> = [], pub why: str = "", pub bstamp: u64 = 0,
    pub exact: Option<ExBody> = .None, pub bad: str = "" }
pub struct Doc { .., pub exact: bool, pub ex_work: u64 }               // `Doc.new` sets both from the constants below

/// The switch and the budget of a new document. The test suite runs with other values here (3.17).
pub const DOC_EXACT_START: bool = false
pub const DOC_EX_WORK_START: u64 = EX_WORK
```

| Field | Meaning |
|---|---|
| `Body.faceted`, `DocSet.faceted` | Why there is no exact body. On a `Body` with its step: `Step NAME: ..` |
| `DocStep.want`, `ex_work` | Set before the step runs: the switch, and the budget |
| `DocStep.seed`, `moved`, `why` | From the mesh tool to `dex_finish`. `moved` has one matrix for each entry of `set` |
| `DocStep.rough` | A drag budget was used up. The result leaves the cache when the drag ends (3.12) |
| `DocAsset.bstamp` | `dex_stamp(brx, why)`, 0 for none |
| `DocAsset.bad` | Why the bytes gave no body. It is not saved |

`DocSeed` (3.7) stands in `doc.blood` from P3 on.

#### The mesh tools leave their matrix (P11a)

With `step.want`, and in the order of `step.set`:

*   Import (1794): `let m = fr.matrix().mul(M4.scale(..))`, `s.transform(m)`, `step.moved.push(m)`.
*   Move (block at 1822, its `DocSet` push at 1839 — review readiness corrected 1818, which is Combine):
    `step.moved.push(m)` before the `DocSet`.
*   `dsh_align` (`docops_shape.blood` 789): `step.moved.push(M4.translate(d).mul(mate))`. `mate` is the matrix of
    `dsh_mate` for the first body with two faces, else the identity.

#### The replay (P11b)

In `doc_walk`, in this order:

1.  After `let key = doc_step_key(..)`: when `doc.exact` and the step is no Plane, Axis or Curve,
    `key = dex_key(key, f, doc.assets)`. With the switch off the keys are those of today. Review finding 4 noted that
    the switch in the key makes a toggle rerun every mesh tool. That cost is kept and now written down: the marks
    differ with the switch, and the exact parts need the seed and matrix of a fresh run, so one full replay per toggle
    is the price of this design. It is bounded like any edit (D59), and P18b measures one toggle of the demo
    (expected: at most one extra replay). The mesh itself never depends on the switch (decision B, 1.5).
2.  After `let st = DocStep.new()`: `st.want = doc.exact`, `st.ex_work = doc.ex_work`.
3.  After `doc_step_limit` and the lines that clear a failed step: when `st.want`, `st.err == ""` and `st.set` is not
    empty, run `dex_finish(g, vals, w.bodies, doc.assets, mut st)`. `g` is the feature that `doc_exec` got: with the
    frame of its plane. For a tool with an exact form (`dex_why(g) == ""`) first call `beat(fid | DEX_PART)`. When it
    gives false: `w.stop = true` and `return w`, as before a step. The time goes into `step_ms`. It does not count for
    `doc.replay_ms`: add it to a local copy of `t0` (D59).
4.  After that: when one entry of `st.set` has the text `DEX_WAS` and `doc_walk_rough(doc, w, rb)`, set `st.rough`.
    `doc_walk_rough` is true when the cache entry of a body that the step reads is rough. Without this rule a Copy of a
    rough body would stay faceted after the drag, because its key does not change. Results that do not need the exact
    body stay in the cache.
5.  Where the walk reads `ids` and `tris` from the entry, it also reads the texts of the set. **Before** it drops the
    bodies of `dels`, it takes `first`: the text of the first body of `rb` that has one.
6.  For each result: `w.bodies[at].exact = .None` where the walk empties the mesh of an old body. Then, for old and new
    bodies: `faceted = dex_cause(had, why, first, name)` (3.9). `had` is the text that an old body had, "" for a new
    one. `name` is the name of the step, or `feat_title(kind)` when it has none.

The other functions of the cache:

*   `doc_walk_fetch`, `doc_replay` (where it takes a mesh from the last replay) and `doc_cache_strip` handle `exact`
    together with the mesh. An entry that loses its mesh keeps `faceted`.
*   `doc_step_tris` adds `ex_cost` of each exact body, and `doc_cache_strip` takes the same number off. `DocStep.tris`,
    `w.tris` and the triangle budget count triangles only, as today.
*   `doc_replay` and `doc_walk_whole` take a mesh of the last replay only when its state fits too:
    `!doc.exact || old[o].exact.is_some() == (w.bodies[b].faceted == "")`. A rough result has the same key as the full
    one.
*   `pub fn doc_drop_rough(mut doc: Doc) -> bool` removes all rough entries and their part of `cache_tris`. True when
    there was one.

#### The project file (P12b)

`doc_save_bytes_thumb` writes all entries of today first. Then, for each asset that a step uses:

1.  With bytes: the entry `exact/KEY.brx`, `.Deflated`. KEY is `doc_asset_key(key)`, as for the mesh.
2.  With a `why`: the entry `exact/KEY.txt` with this one line.
3.  An entry `.brx` is written only while the sum of `uncompressed_size` of all entries stays at most `DOC_FILE_MOST`.
    Else `exact/KEY.txt` goes with `the exact form does not fit into the project file`. So an exact form never makes a
    project unreadable (D57).

With the switch off, the bytes and texts that a project has are written again as they are.

`doc_read_bytes` reads them in a second pass over the entries, after all meshes. For `exact/KEY.brx` and `exact/KEY.txt`
with a KEY that is an asset of the document and has nothing yet: check the declared size (`BRX_MAX_BYTES`,
`DEX_WHY_MAX`) before unpacking, then `dex_asset_form`. An entry that cannot be unpacked, is too large, or is no UTF-8
gives the reason `the stored exact form is damaged`. **It never stops the opening of the project.** Last:
`dex_take_forms(mut doc) { _ => true }`.

An older BloodCAD reads only entries under `assets/` (read). It opens the file and drops the exact forms when it saves.

### 3.11 Import, bake and recovery

#### Import: `src/doc/doc_import.blood` (P12a, the fields in P3)

```blood
pub struct DocMeshes { .., pub forms: Vec<Option<ExBody>> = [], pub why: Vec<str> = [] }

pub fn doc_read_meshes_in(path: str, data: [u8], tol: Option<f64>, exact: bool) -> DocMeshes fails { DocError }
pub fn DocMeshes.shift(mut m: DocMeshes, by: M4)
priv fn doc_model_forms(m: BrlModel, got: BrlMeshed, chord: f64, mut out: DocMeshes)
priv fn doc_add_exact(mut doc: Doc, name: str, move solid: Solid, form: Option<ExBody>, why: str) -> str
```

`forms` and `why` have one entry for each solid, or both lists are empty. They are empty with the switch off, and for
STL and 3MF. An entry has a form or a text, never both.

Who asks for the exact bodies:

| Function | It calls |
|---|---|
| `doc_read_meshes`, `doc_read_meshes_at` | `doc_read_meshes_in(.., false)`. Their signatures stay |
| `Doc.import_file_at` (the command line) | `doc_read_meshes_in(path, data, tol, doc.exact)` |
| `Session.import_file` | `doc_read_meshes_in(path, data, .None, s.doc.exact)` |
| `cli_load_parts`, for a file that is no project (P16b) | `doc_read_meshes_in(path, data, .None, on)` |

`doc_mesh_model` gets the parameter `exact: bool`. When it is true, it calls `doc_model_forms(model, got, at, mut out)`
after it set `out.cut` and `out.names`, and before the solids leave `got`. `at` is the tolerance of the meshes.

`doc_model_forms`:

1.  When the file has more bodies than one import takes (`DOC_IN_MAX`, or `DOC_IN_PARTS` for an assembly), the import
    joins them. Each entry then gets `several bodies of the file are joined`, and nothing is computed.
2.  Each body has its own budget of `EX_WORK`; the order of the bodies changes no mark (review finding 8).
3.  For solid `k` that is not empty, the first line that applies gives the text:

    | Case | `why` |
    |---|---|
    | `out.cut[k] > 0` | `a face of the file is left out` |
    | the solid is not closed | `the body is not closed` |
    | its faces belong to two bodies of the file (`nest`) | `the body is made of several bodies of the file` |
    | the place has no even scale (`ex_scale_of`) | `the place has another scale in each direction` |
    | no budget is left | `DEX_LONG` |
    | `exi_body` failed with `spent` | `DEX_LONG` |
    | `exi_body`, `ex_xf` or `ex_beside` failed | their text |

4.  **Without places:** entry `i` of the face table is face `local` of the model. The body is the one whose shells hold
    these faces.
5.  **With places:** `p = got.place[k]`, the body is `m.places[p].body`, the matrix is `by = m.places[p].m`, and entry
    `i` is face `local % m.faces.len()`.
6.  Each body of the file is converted one time, in its own coordinates. Take the first solid of the body and move a
    copy back with `ex_inverse(by)`. Then `exi_body(m, body, copy, face, chord * maxf(1.0, 1.0 / scale), mut left)`. A
    failure counts for all places.
7.  For each place: `ex_xf(form, by)`. Review finding 7: every place stores its own solid with its own face table, so
    the tags of a place come from the table of **that place's solid**, not from the table of the model. Before using
    them, compare the two tables: the same number of faces, and face `local` of one is the face that the place matrix
    sends to face `local` of the other. A table that does not compare fails: `the places do not agree on their faces`.
    Then `let size = ex_measure(form, mut left)?` and `ex_agree(form, size, solid, .None)` (review findings 1 and 7:
    the old `ex_beside(form, solid, 3.0 * chord)` failed a far and scaled part; the margin now scales with the place,
    and the placement rule is the per-vertex one).
8.  A place beyond 1 km stands without its matrix (`got.far > 0`). When step 7 fails and `got.far > 0`, try it once more
    with the identity. The budget does not count this.

Review readiness: `doc_model_forms` gives a false reason on the command line path. `cli_load_parts` calls
`doc_read_meshes_in(.., on)` directly, where bodies are not joined and places come from the file; a reason that
belongs to the window join must not fire there. P12a tests a direct CLI import and export of a plain single-body
file: the body is exact, and no joined or cut text appears.

The other functions:

*   `DocMeshes.shift(by)` moves each solid and each form (`ex_xf`). A form that fails goes, and its text comes into
    `why`. `ses_import_all` calls it in place of its loop (`ses_export.blood` 194; review readiness corrected 190).
*   `DocMeshes.join_all`: when `forms` is not empty, each new solid gets no form and the text
    `several bodies of the file are joined`.
*   `Doc.import_meshes` drops the empty solids from `forms` and `why` as it does from `names`. It hands both to
    `doc_add_exact`.
*   `doc_add_exact` finds or makes the asset as today. When there is a form or a text, it calls `dex_asset_body` on it.
    This is also done for an asset that the project had already. So an import of the same file again repairs a project
    from before stage 2.

#### Bake: `src/doc/doc_body.blood` (P12a)

`Doc.bake` stores the mesh of the body as an asset. When `doc.exact` is true, it calls
`dex_asset_body(mut asset, doc.bodies[bi].exact, doc.bodies[bi].faceted)` on the new asset, or on the one with the same
key (`held`). The tags stay those of the old steps, as in the mesh.

#### Recovery: `src/doc/doc_journal.blood` (P14)

```blood
@derive(std.Json)
pub struct DocJournalMesh { pub key: str, pub stamp: u64, pub baked: bool,
    @std.Json(omit_empty) pub exact: Option<u64> = .None      // `DocAsset.bstamp` when the asset has bytes
    @std.Json(omit_empty) pub why: str = "" }
pub struct DocJournalJob { .., pub brx: Vec<Vec<u8>> = [] }   // empty: the file is there, or there is none
priv fn doc_journal_exact_name(m: DocJournalMesh) -> str      // "e${hash of the key}-${hex of the stamp}.brx"
```

1.  `doc_journal_snap_of` fills `exact`, `why` and `brx` for each mesh that a step uses. It copies the bytes only when
    the file is not there.
2.  `doc_journal_put_most` writes the missing files with `doc_journal_put`, right after the mesh. It puts their names
    into `live`.
3.  `doc_journal_sweep` also removes `.brx` and `.brx.tmp` files that `live` does not name.
4.  `doc_journal_open` reads the file with the limit `BRX_MAX_BYTES`, compares `dex_stamp(bytes, "")` with the stored
    number, and calls `dex_asset_form`. A file that is missing, too large or damaged gives the reason
    `the stored exact form is damaged`. It adds no line to `lost`, because the mesh came back. At the end:
    `dex_take_forms(mut doc) { _ => true }`.

`doc_journal_end` finds the end of the mesh list by its first `]`. A `why` holds no bracket and no quote, because
`dex_plain` drops them. With the switch off and no exact form in the project, `doc.json` is byte for byte that of today.
An older BloodCAD ignores the new fields (measured for derived JSON) and leaves the `.brx` files where they are.

### 3.12 The geometry process: `geo_wire`, `geo_worker`, `geo_link`, `geo_doc` (P13a, P13b; the fields in P3)

#### The messages

| Message | New content |
|---|---|
| Request | two numbers after `frames`: `drag` and `exact`, read with `geo_small(.., 1)` |
| Asset | key, baked, **length of the mesh**, mesh, **`why`**, **length of the BRX1 bytes**, **the bytes**. Today the mesh goes to the end of the message |
| Answer, each step | one number `rough` after `tris`. The least size of a step is 56 bytes (today 48) |
| Answer, each body | after the mesh: the text `faceted`, the length of the BRX1 bytes, the bytes. The least size is 32 bytes (today 16). An empty mesh has these two fields too |
| Heartbeat of a step | `id \| DEX_PART` when the exact part of the step starts |

Both programs come from one build, so the messages need no version.

```blood
pub struct GeoReq { .., pub drag: bool = false, pub exact: bool = false }
pub struct GeoDoc { .., pub good_exact: bool = false, pub rough: bool = false }
priv struct GeoShown { solid: Solid, exact: Option<ExBody> }                    // geo_worker.blood
pub struct GeoWork { .., pub drag_work: u64 = EX_WORK_DRAG }                    // geo_worker.blood; a test sets it to 1,000
```

`geo_ans_decode` refuses the answer (`GeoBad`) only when the message itself is broken:

*   `faceted` is longer than `DEX_WHY_MAX`, or the bytes are more than `BRX_MAX_BYTES`;
*   there are bytes and the mesh is empty, or bytes and a text.

Review finding 2: bad BRX bytes must not kill the step. When `brx_decode` fails for one body, or its tags do not fit
the face table of the mesh, the answer keeps that body: the mesh stays, the bytes are dropped, and the body takes the
text `the stored exact form is damaged` (reason 5). No step goes off because of its exact bytes, and `geo_pump` never
sees a `GeoBad` from them.

`geo_asset_decode` does not decode the bytes. It gives them to `dex_asset_form`. They can come from a damaged project
file, and that must not stop the process: `dex_take_forms` finds it and sets `bad`.

`geo_ans_encode` sends the text `the exact form is too large to store` in place of a body with more than
`BRX_MAX_BYTES`. (It cannot happen within the limits of 3.3.)

`geo_req_of(doc, n, base)` keeps its signature and fills `exact`. `geo_asset_encode(a)` keeps its signature too.

`geo_take`: a body of the answer without a mesh takes the mesh of the old entry, as today. When the old entry has one,
`exact` and `faceted` come from there too, and `rough` stays true when the old entry was rough. It counts with
`doc_step_tris` in place of its own sum. When a step of the answer is rough, it sets `doc.geo.rough`.

#### The process

At the start of `geo_work_run`, after `w.doc.d = r.doc.clone()`:

```blood
w.doc.ex_work = if DOC_EX_WORK_START == 0 { 0 } else if r.drag { w.drag_work } else { EX_WORK }
if !r.drag { let _ = doc_drop_rough(mut w.doc) }
if r.exact != w.doc.exact {
    if r.exact { w.doc.exact = true } else { dex_switch(mut w.doc, false) }
}
if !dex_take_forms(mut w.doc, beat) { return .None }
```

`geo_work_shown` gives `GeoShown` for each body. The step `one` that goes into the answer copies `rough`, and for each
body the text and the exact body of the shown one.

`geo_same` (the function that the checks use) also compares `faceted` and the bytes `brx_encode(exact)` of each body.
`geo_test_hook` learns the word `trap-exact:NAME`: a fault when the id is `id of NAME | DEX_PART`.

#### The window

```blood
pub linear struct GeoLink { .., pub sent_exact: bool, pub in_exact: bool }      // `geo_link_new` sets both to false
priv fn geo_refine(mut s: Session)
```

*   `geo_stamp(a)` keeps its signature. It mixes in `bstamp` when it is not 0, so a new exact form goes to the process.
*   `geo_look` mixes `s.doc.exact` into the signature when it is true.
*   `geo_ask` sets `drag = geo_dragging(s)` in the request, and `l.sent_exact = s.doc.exact`.
*   `geo_apply`: the branch that shows an older answer (`geo_show_older`) also needs `l.sent_exact == s.doc.exact`. With
    another switch the keys of the cache are others, and the picture would lose bodies.
*   `geo_listen`: a heartbeat with the bit `DEX_PART` sets `l.in_exact = true`, one without it sets false. `l.step` gets
    the id without the bit.
*   `geo_refine`: when `s.doc.geo.rough` and not `geo_dragging(s)`: clear the flag and call
    `doc_drop_rough(mut s.doc)`. When it dropped an entry and no replay waits, call `s.doc.regen()`. `geo_pump` calls it
    first, after its test of `away`. `geo_apply` calls it last. So a result of the drag budget is used during the drag,
    and is made again with the full budget after it.
*   The steps that the window runs itself always have the full budget. A drag of a new primitive costs at most 0.5 ms
    there (measured: 0.02 to 0.46 ms for the check of one primitive).

**A fault in the exact part.** `geo_lost` looks first at `l.in_exact`. When it is true and `s.doc.exact`:

1.  `geo_drop(mut l)`, `l.in_exact = false`, `l.falls = 0`.
2.  `s.doc.set_exact(false)`. The setting follows it (3.15), so the next start does not fall into the same fault.
3.  Say `NAME stopped the geometry engine while its exact body was made. "Exact bodies" is off now.` NAME is
    `ses_step_title`. Without a known step:
    `The geometry engine stopped at an exact body of a file. "Exact bodies" is off now.`
4.  `ses_sync(mut s)` and return. No step goes off.

A fault in the mesh tool is handled as today. A fault in the exact code of the window's own process ends the program.
Review finding 3: before the exact part of every step that the window runs itself, the window writes the marker file
`exact-run-NAME` into the recovery folder, where NAME is the step title, and removes it after the step. When the
program ends badly, a marker that is left names the step that trapped. Recovery brings the work back, and `exs_marker`
at the next start blocks that one step (3.15); the switch stays on (risk R5).

#### The switch in the document: `geo_doc.blood`

```blood
/// Exact bodies on or off: a setting of the program, so without an undo point and without a dirty mark. The steps
/// run again. False when it is the same choice.
pub fn Doc.set_exact(mut doc: Doc, on: bool) -> bool
```

It calls `geo_begin`, `dex_switch(mut doc, on)` and `doc.regen()`, like `Doc.set_profile`. `geo_hold` stores `doc.exact`
in `good_exact`. `geo_go_back` calls `dex_switch(mut doc, doc.geo.good_exact)` before its `regen` when the two are not
equal. So Esc during the first exact replay turns the switch back.

### 3.13 The three writers: `step_out.blood` (P7), `brep_out.blood` (P8), `iges_out.blood` (P9)

`XPart` (`gltf.blood`) gets `pub exact: Option<ExBody> = .None`. The signatures `stpo_encode(parts)`,
`brpo_encode(parts)` and `igso_encode(parts)` stay. For a part with an exact body the writer uses it and does not look
at the mesh. For all other parts it runs the code of today. A file without an exact part is byte for byte that of today.

The new code stands in the file of its writer, because the types `StpoFile`, `BrpoFile` and `IgsoFile` are `priv`. Each
writer gives a body its own entities: no surface, curve or point is shared between two bodies.

All rules below come from a writer that FreeCAD read without a fault (measured: 117 of 117 files, A.10).

Words of this section, for an edge with `t1 < t0`: it is **turned**. A circle is an ELLIPSE whose two axis lengths
differ by at most `1e-9 * max(1, r)`. The hollows of a body are its shells without the outer one (`ex_outer`).

#### Surfaces

`o`, `x`, `y`, `z`, `r`, `r2` are the fields of `BrlSurf`. All frames are right-handed (rule 4 of 3.4).

| Kind | STEP | BREP: one line | IGES, form 1 |
|---|---|---|---|
| plane | `PLANE('',#ax)` | `1 o z x y` | 190: `o, n, x` |
| cylinder | `CYLINDRICAL_SURFACE('',#ax,r)` | `2 o z x y r` | 192: `o, n, r, x` |
| cone | `CONICAL_SURFACE('',#ax,r,w)`, `w = atan(absf(r2))` in radians | `3 o z x y r w`, `w = atan(r2)` with its sign | 194: `o, n, r, w, x`, `w = atan(absf(r2))` in degrees |
| ball | `SPHERICAL_SURFACE('',#ax,r)` | `4 o z x y r` | 196: `o, r, n, x` |
| ring | `TOROIDAL_SURFACE('',#ax,r,r2)` | `5 o z x y r r2` | 198: `o, n, r, r2, x` |

*   STEP: `#ax` is `AXIS2_PLACEMENT_3D` of `o`, `z`, `x`. IGES: `o` is a point (116), `n` and `x` are directions (123),
    and `n` is `z`.
*   A cone with `r2 < 0` gets `-z` in place of `z`, in STEP and in IGES. BREP keeps `z`.
*   The direction `y` does not go into STEP and IGES. Both programs make it from `z` and `x`.

A B-spline surface:

*   **STEP.** Without weights:
    `B_SPLINE_SURFACE_WITH_KNOTS('',udeg,vdeg,(rows),.UNSPECIFIED.,UC,VC,.F.,(u counts),(v counts),(u values),(v values),.UNSPECIFIED.)`.
    A row holds the points of one u index. `UC` and `VC` are `.T.` for a closed direction, else `.F.`. With weights, one
    entity:

    ```
    (BOUNDED_SURFACE() B_SPLINE_SURFACE(udeg,vdeg,(rows),.UNSPECIFIED.,UC,VC,.F.)
     B_SPLINE_SURFACE_WITH_KNOTS((u counts),(v counts),(u values),(v values),.UNSPECIFIED.)
     GEOMETRIC_REPRESENTATION_ITEM() RATIONAL_B_SPLINE_SURFACE((rows of weights)) REPRESENTATION_ITEM('') SURFACE())
    ```
*   **BREP.** `9 W W 0 0 udeg vdeg nu nv KU KV ` and then the points by u rows, each with its weight when there are
    weights. `W` is 1 with weights, else 0. `KU` and `KV` are the numbers of different knots. Then one line with
    `value count` for each different u knot, and one for v.
*   **IGES.** 128, form 0: `nu-1, nv-1, udeg, vdeg, UC, VC, P, 0, 0`, all u knots, all v knots, the weights, the points,
    then the four range values `uknots[udeg], uknots[nu], vknots[vdeg], vknots[nv]`. `UC`, `VC` are 1 for a closed
    direction. `P` is 1 without weights. Then each weight is `1.`. Weights and points run with the u index fastest.

#### Curves

| Curve | STEP | BREP: one line, and its range | IGES |
|---|---|---|---|
| straight (`NONE`, LINE) | `LINE('',#a,#v)`; `#v` is a `VECTOR` of the unit direction from `a` to `b` and `1.` | `1 a d`, 0 to the length. Turned: from `b` to `a` | 110: `a, b` |
| circle | `CIRCLE('',#ax,r)`, axis `c.o`, `c.x cross c.y`, `c.x` | `2 c n x y r`. The range is `t0..t1`, smaller number first | 100 with a matrix 124 |
| other ellipse | `ELLIPSE('',#ax,len(c.x),len(c.y))`, the same axis, also when the second length is the larger one | `3 c n X Y R r`, the larger axis first | 126 with weights |
| B-spline | `B_SPLINE_CURVE_WITH_KNOTS('',deg,(points),.UNSPECIFIED.,C,.F.,(counts),(values),.UNSPECIFIED.)` | `7 W 0  deg N K  `, the points (each with its weight), a line of `value count` | 126 |

*   **STEP, weights:** one entity
    `(BOUNDED_CURVE() B_SPLINE_CURVE(deg,(points),.UNSPECIFIED.,C,.F.) B_SPLINE_CURVE_WITH_KNOTS((counts),(values),.UNSPECIFIED.) CURVE() GEOMETRIC_REPRESENTATION_ITEM() RATIONAL_B_SPLINE_CURVE((weights)) REPRESENTATION_ITEM(''))`.
*   **BREP, other ellipse with `len(c.y) > len(c.x)`:** `X` is the unit vector of `c.y`, `Y` is the one of `-c.x`, and
    both ends of the range go down by `PI / 2`.
*   **IGES, circle:** the arc runs counter-clockwise in its own plane. `x` = unit vector from the centre to point `a`.
    `z` = unit vector of `c.x cross c.y`, negated when the edge is turned. `y = z cross x`. The matrix 124 has the rows
    `x_k, y_k, z_k, o_k` for k = 0, 1, 2. The parameters of 100 are `0, 0, 0, r, 0, r cos s, r sin s` with
    `s = absf(t1 - t0)`. For a whole circle the end is the start: `r, 0`.
*   **IGES, other ellipse:** `nb_from_arc(c.o, c.x, c.y, t0, t1 - t0)` gives a curve that runs from `a` to `b`. It goes
    out as 126 with the range 0 to its last knot. There is no type 104 (D50). Make all these curves before the first
    entity of the part. When one fails, the part goes out as flat faces.
*   **IGES, 126:** form 0: `N-1, deg, 0, 0, P, 0`, the knots, the weights (`1.` without), the points, the smaller and
    the larger range value, `0, 0, 1`.

#### STEP: `stpx_`

```blood
priv fn stpx_num(x: f64) -> str                       // 15 decimals, no zeros at the end, always a point; "0." under 1e-14
priv fn stpx_curve(mut f: StpoFile, c: BrlCurve) -> u64
priv fn stpx_surf(mut f: StpoFile, s: BrlSurf) -> u64
priv fn stpx_body(mut f: StpoFile, b: ExBody, name: str) -> u64    // the number of the solid
```

`stpo_part` starts with: a part with an exact body gives `[stpx_body(mut f, b, stpo_text(part.name))]`. `stpo_encode`
keeps its products, colours and styles. `stpo_num` and `StpoFile.point` stay: they have 14 decimals, and today's bodies
use them. Points and directions of an exact body use `stpx_num`, so they need their own `stpx_point`, `stpx_dir` and
`stpx_axis`.

1.  One `VERTEX_POINT` for each point.
2.  One `EDGE_CURVE('',#a,#b,#curve,S)` for each edge. `S` is `.T.` for a straight edge and for `t1 > t0`, else `.F.`.
3.  For each face, each loop: one `ORIENTED_EDGE('',*,*,#e,D)` for each use as they run, `D` = `.F.` for a reversed use.
    Then `EDGE_LOOP`, then `FACE_OUTER_BOUND` for loop 0 and `FACE_BOUND` for all others, with `.T.`. A seam edge stands
    two times in its loop. A whole ball has its seam loop. There is no `VERTEX_LOOP`.
4.  `ADVANCED_FACE('',(bounds),#surface,S)`. `S` is `.T.` for sense 1 and `.F.` for sense 2.
5.  One `CLOSED_SHELL` for each shell. One shell: `MANIFOLD_SOLID_BREP`. More: `BREP_WITH_VOIDS(name,#outer,(..))` with
    `ORIENTED_CLOSED_SHELL('',*,#s,.T.)` for each hollow. Its flag is `.T.`, because the faces of a hollow in an
    `ExBody` point into the hollow already. (The facet code of today turns them over and writes `.F.`.)
6.  The uncertainty of the file: `1.E-07` when no part is exact. `1.E-05` when the largest `tol` is `EX_TOL`. Else
    `stpx_num(tol)`.

#### BREP: `brpx_`

```blood
/// Samples of one use of an edge, in the order of its parameter from the smaller to the larger one.
priv struct BrpxUse { uv: Vec<V2> }
/// An exact body with its curves in (u, v): by face, loop and use, and the poles that the loops pass.
priv struct BrpxBody { b: ExBody, n: u64, uses: Vec<Vec<Vec<BrpxUse>>>, poles: Vec<Vec<Vec<ExPole>>> }
priv fn brpx_ready(b: ExBody, mut left: u64) -> Option<BrpxBody>
priv fn brpx_curve2(mut f: BrpoFile, x: BrpxBody, face: u64, l: u64, k: u64) -> u64
priv fn brpx_part(mut f: BrpoFile, x: BrpxBody, mut solids: Vec<u64>)
/// True when each curve in (u, v) lies within 0.000005 mm of its edge. `xlim_parts` asks before a BREP export.
pub fn brpx_fits(b: ExBody, mut left: u64) -> bool
```

`brpo_encode` keeps the order of the parts. For an exact part it calls `brpx_ready` with `EX_WORK`. `.None`: the part
goes out as flat faces. It adds to `total`, before anything is written: the points, edges, loops, faces and shells, 1
for the solid, and 1 for each pole. All numbers use `brpo_num`. `TOL` is `brpo_num(b.tol)`.

`brpx_ready` samples each loop with `ex_follow(m, f, l, n, ..)`. It starts with `n = 32` pieces and doubles `n` for the
whole body until the middle of each piece fits. At `n = 256` without a fit it gives `.None`.

**The records.** Each shape gets its number from `f.begin()`. `R(x, +)` is `brpo_ref`.

| Shape | Text |
|---|---|
| vertex | `Ve\nTOL\nx y z\n0 0\n\n0101101\n*\n` |
| edge | `Ed\n TOL 1 1 0\n`, `1  CURVE 0 first last\n`, one line for each face (below), `0\n\n0101000\n`, `R(start, +)`, `R(end, -)`, `*\n` |
| edge at a pole | `Ed\n TOL 1 1 1\n`, `2  PC SURF 0 0 length\n`, `0\n\n0101000\n`, `R(pole, +)`, `R(pole, -)`, `*\n` |
| wire | `Wi\n\n0101100\n`, the references, `*\n` |
| face | `Fa\n0  TOL SURF 0\n\n0101000\n`, `R(wire, +)` for each loop, `*\n` |
| shell | `Sh\n\n0101100\n`, for each face `+` for sense 1 and `-` for sense 2, `*\n` |
| solid | `So\n\n1100000\n`, `R(shell, +)` with the outer shell first, `*\n` |

1.  **Edge.** `first` and `last` are the range of the 3D curve. A turned edge runs from `b` to `a`: its start is `b`.
2.  **The line for a face.** One use: `2 PC SURF 0 first last`. Two uses (a seam): `3 PC1 PC2CN SURF 0 first last`. For
    each use: `back = (rev != turned) != (sense == 2)`. `PC1` is the curve of the use with `back == false`, `PC2` the
    one with `back == true`.
3.  **Wire.** The uses as they run. The sign of a use is `+` when `rev == turned`. The edge of a pole stands directly
    before the use that starts there (`ExPole.at`). For the first use it stands at the end of the wire. Its sign is `+`
    when `u1 > u0`. For a face with sense 2 write the whole list backwards, with every sign changed.
4.  **Pole.** Its curve in (u, v) is the line from the smaller of `u0` and `u1`, with the direction (1, 0).
    `length = absf(u1 - u0)`.

**The curve in (u, v): `brpx_curve2`.** OpenCascade counts v of a cone along its slant. So each v of a cone is
multiplied by `sqrt(1 + r2 * r2)` first. The first line that applies:

| Case | Record |
|---|---|
| The surface is no B-spline, the samples lie even on a straight line (within 1e-10, relative above 1), and the length of the line is `last - first` within 1e-8 | `1 u0 v0 du dv`: the point for the parameter 0, and the unit direction |
| a circle on a plane | `2 c X Y r`. Each vector `d` becomes `d . x`, `d . y` in the frame of the plane |
| another ellipse on a plane | `3 c X Y R r`, the larger axis first, as in space |
| else | cubic pieces: `7 0 0  3 (2n+2) (n+1)  `, the poles, then a line with the knots and the counts 4, 2, .., 2, 4 |

The cubic pieces have the parameter of the 3D curve. `p_i` is the sample at the knot `s_i`, `d_i` its slope,
`w = s_(i+1) - s_i`. The poles are `p_0`, then `p_i + d_i * w / 3` and `p_(i+1) - d_(i+1) * w / 3` for each piece, then
`p_n`. With `a = Su . Su`, `b = Su . Sv`, `e = Sv . Sv` and the derivative `dp` of the 3D curve:
`d = ((e * dp . Su - b * dp . Sv), (a * dp . Sv - b * dp . Su)) / (a * e - b * b)`, and 0 when the divisor is under
1e-300. The middle of a piece is `(p_i + p_(i+1)) / 2 + (d_i - d_(i+1)) * w / 8`. The surface point there must lie
within 0.000005 mm of the curve.

#### IGES: `igsx_`

```blood
priv fn igsx_real(x: f64) -> str                      // the rule of stpx_num; own code, so that P7 and P9 can run together
priv fn igsx_curve(mut f: IgsoFile, m: BrlModel, e: BrlEdge, arc: Option<BrlCurve>) -> u64
priv fn igsx_surf(mut f: IgsoFile, s: BrlSurf) -> u64
priv fn igsx_body(mut f: IgsoFile, part: XPart, b: ExBody, at: u64) -> bool     // false: nothing was written
```

`igso_part` starts with: a part with an exact body for which `igsx_body` gives true is done. Colour (314), label (406)
and the status fields are those of today: the faces and the solid have the colour, the solid has the label. Numbers have
15 decimals (`igsx_real`).

1.  The vertex list 502 (form 1) and the edge list 504 (form 1): `curve, list, start, list, end`. A turned B-spline edge
    names `b` first: a curve 126 keeps its own direction.
2.  For each face the surface, then one loop 508 (form 1) for each loop. `same` is `sense == 1`. The loops run
    counter-clockwise about the normal of the surface. So for `same` the uses go as they run, else backwards.
3.  One entry `0, edge list, index, flag, 0` for each use. `flag` is 1 when `fwd != (turned && the curve is a BSPLINE)`
    is true, else 0, with `fwd = (rev != same)`.
4.  A use that starts, in the written direction, at a pole of a ball or at a tip gets one more entry before it:
    `1, vertex list, index, 0, 0`.
5.  Face 510 (form 1): `surface, number of loops, 1, loops`. Loop 0 is the outer one.
6.  Shell 514 (form 1): the faces, each with a flag. Outer shell: 1 for `same`, else 0. A hollow: the opposite, as in
    the writer of today.
7.  Solid 186: `outer shell, 1, number of hollows, (hollow, 0).., 0, 1, label`.

### 3.14 Export: who calls the writers (P15, the fields in P3)

```blood
pub struct TmfPart { .., pub exact: Option<ExBody> = .None, pub faceted: str = "" }      // tmf.blood
pub struct XPart { .., pub exact: Option<ExBody> = .None }                                // gltf.blood

// doc_body.blood
/// The exact body where the body is shown. `.None`: `why` says the reason, "" when the switch is off.
pub fn Body.placed_exact(b: Body, mut why: str) -> Option<ExBody>

// x_limit.blood
/// What the last look before a STEP, IGES or BREP file found: exact parts that go out exact, exact parts that go out as
/// flat faces, and why the first of those does.
pub struct XlimSeen { pub exact: u64, pub dropped: u64, pub why: str }
pub fn xlim_parts(mut parts: Vec<XPart>, name: str) -> XlimSeen fails { IoError }
/// "3 of 4 bodies have true surfaces", and what became of the dropped ones.
pub fn xlim_told(seen: XlimSeen, of: u64) -> str

// ses_export.blood
pub struct SesFile { pub data: Vec<u8>, pub note: str }
pub fn ses_export_told(s: Session, cmd: u64) -> SesFile fails { IoError }
```

*   `placed_exact` gives `ex_xf(exact, place.matrix())` for a placed body, else a copy. `why` is `faceted`, or the text
    of `ex_xf`.
*   `ses_parts` and `cli_doc_parts` fill `exact` and `faceted` from it. Review readiness: more than two places make an
    `XPart` (the review counted three; the code of `11036a4` has five outside tests: `ses_export.blood` 128,
    `cli.blood` 339 and 356, `exact_check.blood` 223, `doc_import.blood` 630; main has since moved ses_export and cli
    down by a few lines, so grep and do not trust the numbers). P15 greps `XPart {` at its start, lists
    every place in its hand-back, and copies `exact` where a STEP, IGES or BREP file goes out. `exc_bodies` (223) must
    not, so the recorded STEP hashes stay those of the triangles. STL, OBJ, 3MF and GLB ignore both fields.
*   `ses_export_data(s, cmd)` stays and gives `ses_export_told(s, cmd)?.data`.

`xlim_parts(parts, name)`, with `name` = `STEP`, `IGES` or `BREP`:

1.  **Count.** The limits of the formats count triangles (read). An exact body has no triangles, so it counts
    `ex_cost(b)` — 30 for each face and 1 for each control point (D11, D36) — against the same number that its
    triangles would have used (review readiness: P15 did not say how true faces count against the triangle limit).
    A part without an exact form counts its triangles. While the sum is over the limit of the format, drop the form of
    the part whose own count is the most above its number of triangles (`the file would be too large`). So a model
    that can be exported today can still be exported.
2.  When the sum is still over the limit: without an exact form left, `xlim_check` with its text of today. Else the same
    text with `N triangles and true faces`.
3.  **Check.** `ex_check` on each form with its own `EX_WORK`; the loop asks its stop callback between two bodies
    (review findings 6 and 8). For `BREP` also
    `brpx_fits`. A form that fails is dropped. `why` is the text of the check, `DEX_LONG`, or
    `a curve does not fit in (u, v)`.
4.  Steps 1 and 2 once more when step 3 dropped a form.

A dropped form means `parts[i].exact = .None`: this body goes out as today.

`xlim_told`: `3 of 4 bodies have true surfaces`. With dropped forms also `. 1 exact body went out as flat faces: WHY`.
The callers show it only when a part has an exact form or a `faceted` text, that is, with the switch on:

| Caller | Text |
|---|---|
| `shell_export` | `Saved NAME. 3 of 4 bodies have true surfaces` |
| `cli_write_model` | `Wrote PATH`, then the line `3 of 4 bodies have true surfaces` |

`cli_write_model` looks with `stpo_brep(..).ok` only at the parts that have no exact form after `xlim_parts`. Its notes
on open bodies stay.

### 3.15 The switch (P16a, P16b)

#### The setting: `theme.blood`

```blood
pub struct ThmSettings { ..,
    /// Exact bodies are made. None = never changed.
    @std.Json(omit_empty)
    pub exact: Option<bool> }
pub const THM_EXACT_DEFAULT: bool = false                                  // P19b makes it true
pub fn thm_exact_load(dir: str) -> bool needs { std.sys.Fs }               // the value, or the default
pub fn thm_exact_save(dir: str, on: bool) needs { std.sys.Fs }
```

`thm_settings_read` gets the line `exact: thm_settings_flag(text, "exact")`. The other settings stay when one is saved,
as today.

#### The command: `session.blood`, `ses_cmds.blood`

*   `pub const CMD_EXACT: u64 = 136`. Table: `t.push(ses_plain(CMD_EXACT, "Exact bodies", "View", "", ""))` beside
    `CMD_FPS`.
*   `ses_do` handles it directly after `CMD_FPS`, before Photo mode and the sketch: `s.doc.set_exact(!s.doc.exact)`.
    When this is true: `ses_base_again(mut s)` and `s.view_dirty = true`, as `ses_set_profile` does. Then say
    `Exact bodies on` or `Exact bodies off`. An open tool and an open sketch stay open.
*   `ses_load` keeps the switch and the budget of the old document. After `s.doc.geo.ask = ask`: `s.doc.ex_work = work`,
    `dex_switch(mut s.doc, on)`, then `regen` as today.

#### Start and keep: `shell_exact.blood`, `shell.blood`

```blood
/// P16b. `--exact on` or `--exact off` taken out of the words, wherever it stands. `err` is a text for a person, "" = good.
pub struct ExsArgs { pub rest: Vec<str>, pub on: Option<bool>, pub err: str }
pub fn exs_args(args: [str]) -> ExsArgs

/// Gives the session the choice of the command line, else of the last run. Returns it.
pub fn exs_load(mut s: Session, dir: str, on: Option<bool>) -> bool needs { std.sys.Fs }
/// Saves the choice when it is not `saved` any more.
pub fn exs_keep(s: Session, dir: str, mut saved: bool) needs { std.sys.Fs }
/// Review finding 3: block the one step that trapped, not the whole switch. `left` is the recovery folder of a window
/// that did not end well, "" = none. It reads the markers `exact-run-*` that are left, blocks the exact part of each
/// step they name for this run, and removes them. It gives the number of blocked steps.
pub fn exs_marker(mut s: Session, left: str) -> u64
/// The window writes this marker before the exact part of a step it runs itself, and removes it after (3.12).
pub fn exs_run_mark(dir: str, name: str, on: bool) needs { std.sys.Fs }
pub const EXS_TRAP_WHY: str = "the exact part trapped the program before"
```

`shell_live(file, own, on)`:

1.  `let exact = exs_load(mut s.ses, dir, on)` beside `fps_load`. It calls `dex_switch` on the empty document.
2.  `let blocked = exs_marker(mut s.ses, journals.left)` right after `shell_journals(dir)` (3306), so before a
    project opens. The switch stays as it is (D60, review finding 3). When a project opens and a marker names one of
    its steps, that step runs its mesh tool only and takes `faceted = EXS_TRAP_WHY` (reason 5); `Session.block_exact`
    holds the name for this run, and `dex_finish` checks it first. After `shell_offer_left`:
    `if blocked > 0 { s.ses.say("Some steps skipped their exact part after the last fault.") }`.
3.  `exs_keep(s.ses, dir, mut exact)` beside `fps_keep`, in each turn. It compares `s.doc.exact` with `saved`. So the
    setting also follows a switch that a fault or Esc turned off. A value from `--exact` is stored only after the person
    changes it.

`shell_shot(args, on)` never reads the settings: `dex_switch(mut s.ses.doc, on ?? THM_EXACT_DEFAULT)` before `--demo`
opens its model. `app_run(args, on: Option<bool>)` hands `on` to both.

#### `main.blood` and the command line (P16b)

`main` keeps `--geo-worker` as its first test. Then:

```blood
let got = exs_args(std.os.args())
if got.err != "" {
    std.sys.Stdio.eprintln(got.err)
    return 2u8
}
let args = got.rest.clone()
```

All later tests use `args`. `exs_args` gives an error for `--exact` without a word, with another word than `on` or
`off`, or two times: `Use --exact on or --exact off`. With `--geo-check`, `--exact-check` or `--photo-bench` as the
first word it gives `--exact does not go with ${args[0]}`: these runs set the switch themselves.

The command line gets `got.on ?? thm_exact_load(shell_recovery_dir())` as `on: bool`:

| Function | Change |
|---|---|
| `cli_run(args, on)` | It calls `cli_exec_with` |
| new `cli_exec_with(args, on, mut out)` | The body of today's `cli_exec` |
| `cli_exec(args, mut out)` | `cli_exec_with(args, DOC_EXACT_START, mut out)`. All tests of today call it |
| `cli_dispatch(args, on, mut out)` | It hands `on` to the commands below |
| `cli_load_parts`, `cli_load_shown` | `on` as a new parameter. A project opens with `dex_open_as(path, on)`, another file with `doc_read_meshes_in(.., on)`, which fills `exact` and `faceted` of each part. The tests of the ending and the note of `doc.mended` stay |
| `cli_load(path)` | `on` is false |
| `cli_cmd_info`, `cli_cmd_export` | They load with `on`. `info` opens a project with `dex_open_as` |
| `cli_cmd_import` | `let doc = Doc.new()`, `doc.exact = on`, then `import_file_at` |
| `cli_make(f, to, on, mut out)` and its callers `cli_cmd_gridfinity`, `cli_cmd_thread`, `cli_cmd_rod`, `cli_cmd_naca`, `cli_cmd_box`; also `cli_cmd_magnet` | `doc.exact = on` before the first step. `cli_make_doc` needs no new parameter |
| `unfold`, `render`, `check`, `set`, the lists, the flat drawings | No change. They load with `on` false |

`set` saves a project with the switch off. The exact forms of its imports stay in the file (3.10).

`info` with the switch on adds to the line of each body `, exact`, or `, faceted: WHY`.
`cli_help` gets, after `bloodcad version`:

```
      --exact on|off                  with any command: make true surfaces for STEP, IGES
                                      and BREP, or not. Without it the setting of the
                                      window counts
```

`shell_trace.blood`: `ShtModes` gets `exact: bool` (`s.ses.doc.exact`).

`tools/check/pass/view.txt` gets this block before `== 148`:

```
== 136 Exact bodies
kind = mode
base = {box}
want = modes.exact and "Exact bodies on" in said
back = not modes.exact and "Exact bodies off" in said
-- the model does not change | {box},look,136,look | L[-1].doc.bodies[0].shape == L[-3].doc.bodies[0].shape
-- in a sketch | {sk},60,pull:-:-10:-10:0:10:10:0,136,look | sketch.shapes == 1 and modes.exact
-- while a tool is open | {box},11,set:Height:5,136,look | line.live and modes.exact
```

Read the head of `view.txt` for the words of a condition, and correct the three lines when a name is another one there.

### 3.16 The mark in the Bodies list (P17)

```blood
// shell.blood: two new fields, and one message
pub struct ShellBodyRow { .., pub mark: u8 = 0, pub why: str = "" }          // 0 none, 1 exact, 2 faceted
ShellMsg.BodyExact { id: u64 }

// shell_exact.blood
pub fn exs_mark(b: Body, on: bool) -> u8
pub fn exs_mark_id(id: u64) -> ui.Id           // btn_id(shell_right_id().child("bodies").child("b").index(id), "exact", 0)
pub fn exs_text(row: ShellBodyRow) -> str      // "Exact body", or "Faceted: Step Round 1: Round edge has no exact form yet"
pub fn exs_draw(mut v: ui.View<ShellMsg>, row: ShellBodyRow, th: Theme)
pub fn exs_tip_text(row: ShellBodyRow) -> str
```

1.  `exs_mark`: 0 with the switch off. 1 with an exact body. 2 with a text in `faceted`. Else 0: a replay waits and the
    body is of an older state.
2.  `shell_sync_lists` fills `mark` and `why`.
3.  `shell_draw_bodies` calls `exs_draw` after the marks "placed" and "ref", so after the handler of the name. It is a
    button (`btn_at`) of 18 by 22 points without padding. Its picture is the symbol `circle` (exact) or `hexagon`
    (faceted), 11 points, in the colour `dim`, or `faint` for a hidden body. Its spoken name is `exs_text`.
4.  With a mark the name gets 24 points less: 176 in place of 200, 132 in place of 156. A text is cut there as today.
5.  `BodyExact { id }`: `shell_flush`, `shell_note(mut s, "exact $id")`, and say `exs_text` of the row in full.
6.  `shell_hover_tip` gets a loop over `s.view.bodies` like the other tips: at `exs_mark_id(row.id)` the tip
    `exs_tip_text(row)`, at `r.x` and `r.y - 32`. The tip has one line, so the text is cut after 110 characters with
    `…`. A click shows all of it.
7.  `ShtBody` (trace) gets `exact: str`: "", `exact`, or `faceted: WHY`.

The marks come only with the switch on, so the pictures and the traces of today stay as they are until P19b.

### 3.17 The check programs (P18a, P18b)

#### `src/app/exact_ref.blood` and `exact_check.blood`

`--exact-check FOLDER` runs the speed and the curves group as today, and then `exr_run(dir, mut bad)`.
`--exact-check FOLDER --old` compares the fixed set two times: with the switch off, and with it on. Both must give the
recorded STL hash, STEP hash and volume of each body. (`exc_bodies` makes its `XPart` without an exact form, so the STEP
hash is that of the triangles.) The other modes stay. No group writes into `tools/check`: a baseline of a new group is
the same case with the switch off, in the same run. `exc_time(project, src, parts, on)` gets the switch as a new
parameter. The functions that `exact_ref.blood` calls lose their `priv`: `exc_fail`, `exc_write`, `exc_read`,
`exc_name`, `exc_median`, `exc_examples`, `exc_doc_problem`, and the constants `EXC_DIR`, `EXC_PROJECTS`, `EXC_RUNS`.
Owner answer Q2: P18b changes `exc_slow` (320) to use `maxf(2.0 * base.replay_ms, 50.0)` for a whole replay, and the
50 ms floor passes only with a reproducible measurement: the median over `EXC_RUNS` at a load under 8, confirmed by one
more run that gives the same verdict (review readiness: this change belonged to no package).

```blood
pub fn exr_run(dir: str, mut bad: u64) needs { std.sys.Fs, std.sys.Stdio } fails { DocError }

/// One body for the referee.
struct ExrCase { group: str, name: str, b: ExBody, solid: Solid, fine: bool }
```

The 16 **shapes**, each made by a real step in a new `Doc` with the switch on. All stand on a tilted plane, so that no
number is round: origin (5, -7, 3), normal (0.3, 0.5, 0.8).

| Shape | Step and sizes in mm | Faces | Volume mm3 |
|---|---|---|---|
| box | Box 40 x 30 x 20 | 6 | 24000 |
| cylinder | Cylinder, diameter 20, height 25 | 3 | 7853.981633974483 |
| cone, cone_up | Cone, height 25, diameter 20 to 8, and 8 to 20 | 3 | 4084.0704496667313 |
| tip, tip_down | Cone, height 25, diameter 20 to 0, and 0 to 20 | 2 | 2617.993877991494 |
| sphere | Sphere, diameter 30 | 1 | 14137.166941154068 |
| ring | Ring, diameter 40, tube 10 | 1 | 9869.604401089358 |
| slot | Extrude by 6: a slot between (0, 0) and (20, 0), radius 5 | 6 | 1671.238898038469 |
| extrude_holes | Extrude from -4 to 9: a rounded rectangle (0, 0) to (40, 30), corners 5; a round hole of radius 4 at (12, 15); a square hole (20, 10) to (30, 20) | 15 | 13367.566340470006 |
| rev_full, rev_100deg, rev_300deg | Revolve by 360, 100, 300 degrees: outline 1 | 9, 11, 11 | 42375.70615145145, 11771.029486514293, 35313.08845954288 |
| rev_axis, rev_axis_90, rev_axis_270 | Revolve by 360, 90, 270 degrees: outline 2 | 3, 5, 5 | 4155.279883148101, 1038.8199707870253, 3116.459912361076 |

Both outlines are (radius, height):

*   Outline 1: (10, 0), (25, 0), (30, 8), (30, 15), an arc about (25, 15) with radius 5 to (25, 20), (23, 20), a
    clockwise arc about (20, 20) with radius 3 to (17, 20), (10, 20), and back. It has a round hole of radius 2 about
    (20, 9).
*   Outline 2: (0, -10), (8, 0), (8, 12), an arc about (0, 12) with radius 8 to (0, 20), and back along the axis.

The volumes come from two separate programs with different formulas. They agree to 14 digits.

The groups of `exr_run`. Each prints its numbers and calls `exc_fail` for a fault:

| Group | What it does | Pass |
|---|---|---|
| primitives | `ex_volume` of the 16 shapes in 10 sizes each (0.5 to 500 mm) against the formula. For the Revolves: the rule of Pappus, side by side | within 1e-6 (goal 1) |
| export | Writes the referee files of the 16 shapes: as made, and after Move with a turn and the scale 1.5. Three formats each. Also each shape read again by our own readers | same face count, volume within 1e-5, centre of mass and bounding box as recorded (review finding 1) (goal 2) |
| hard shapes | Referee files of bodies that no tool of stage 2 makes (below), and of their mirror images | the same |
| import | The 42 files of `tests/data/brep` and the samples from a second kernel: the STEP files whose faces the file gives a direction for are exact (11 by the review's count under owner answer Q3); the rest are faceted with a reason: decision 4 (A.2) or `face N has no direction in the file`. The exact ones go out again in three formats and come back | the counted split, same face count, volume within 1e-5 (goal 3) |
| projection | For each face of all bodies above: `ex_follow` with `n = 31` (32 points on each edge) and the distance from the surface point at (u, v) to the edge. A search without an end makes the face fail | at least 99 % of the faces under `tol` |
| three ways | Below | no difference |
| share | The 204 old projects and the demo with the switch on: bodies, exact bodies, and the count of each reason | each body has a mark (goal 8). The share is reported |
| speed | Below | goal 9 |

**Hard shapes** (`fine` is true: FreeCAD's `Volume` is not reliable for them, D51). They are built in the code as
`BrlModel`:

*   A cylinder of radius 5 about z, cut by the plane `z = 10 + x / 2`, with the seam at 0, 90 degrees and 1.0 rad.
    Volume 785.398163. Three faces.
*   The half of it with `y > 0`. Volume 392.699082. Four faces.
*   The same half with the axes of its ellipse named the other way, so that y is the longer one. Once with `t0 < t1` and
    once with `t1 < t0`.
*   A tube and a horn whose side is one closed rational B-spline surface, degree 2 by 1, 9 by 2 control points, weights
    1 and `sqrt(0.5)` in turn: r 10, h 25, and r 10 to 4, h 25. The tube once with its seam at another angle.

**Three ways.** Projects 001 to 020 of the fixed set, and 6 projects made in the code with the steps that the fixed set
does not have: Cone and Ring; Revolve, full and 200 degrees; Move with a turn and a scale; Align; Copy; Import of
`box_hole.step` with a Cut after it. Each is replayed with an empty cache: (a) switch off, (b) switch on, (c) switch on
with `ex_work = 0`. Compare, body by body:

1.  `doc_solid_stamp`, the volume, `problem()` and `closed_problem()` are the same in all three.
2.  The face tables are the same: `feat` and `local` of each entry.
3.  In (b): each body has an exact body or a text, never both. Tag `i` of the exact body is entry `i` of the face table.
    `ex_check` passes.
4.  In (c): no body is exact, and each reason is a reason 2, 3 or 4.

**Speed.** `EXC_RUNS` replays each, median, switch on against switch off in the same run:

1.  The 16 shapes, and each with a Move after it. The export of each in three formats. The four examples and the demo.
    Pass: at most 2 times, or under 50 ms with a reproducible measurement (owner answer Q2): one more run gives the same verdict.
2.  The 16 shapes with `ex_work = EX_WORK_DRAG`. Pass: each step at most 2 times or 50 ms, and none is rough.
3.  An Extrude of a plate with 100 round holes. Pass as in 1.
4.  A used-up budget: a Box and an Extrude with `ex_work = 1,000`. Both get reason 4 and today's mesh. A second replay
    runs no step (`regen_ran` is 0).
5.  The whole budget: `ex_check` of the body of `loft.step` (5 B-spline faces) again and again with one
    `left = EX_WORK`, until it fails with `spent`. The same with the plate of 3. It prints both times and the
    nanoseconds for each unit. Pass: at most 3 s each (the aim is 0.5 to 2 s).

The last lines are `RESULT exact-check: N failed` as today, and before it one line for each group:
`GROUP: PASSED of ALL, worst NUMBER`.

#### The files for FreeCAD: `tools/check/exact_ref.py`

`exr_run` writes `FOLDER/ref/NAME.step`, `.igs`, `.brep` and `FOLDER/ref/expect.txt`. It removes no file: it writes the
same names each time. One line of `expect.txt` for each file, with tabs:

```
group  name  file  solids  faces  volume  area  com  bbox  how
```

`how` is `volume` or `mesh`. `com` is the centre of mass as three numbers with commas; `bbox` is the bounding box as
six (`x0,y0,z0,x1,y1,z1`). Review finding 1: the referee places each body, it does not only measure it. The script:

1.  Takes the folder from `sys.argv[-1]` and reads `ref/expect.txt`. A folder without this file: it prints what to run
    first and ends with 2.
2.  For each line: `shape = Part.Shape()`, `shape.read(path)`. It fails when the file is missing or older than
    `expect.txt` by more than an hour, `shape.isValid()` is false, the number of solids or faces is another one, or a
    solid is not closed.
3.  `how` = `volume`: `abs(shape.Volume - volume) <= 0.00001 * volume`. `how` = `mesh`: the volume of
    `shape.tessellate(0.01)` lies within `area * 0.01` mm3 of `volume`. Do not use 0.001: one run did not end in 3
    minutes (measured). It also compares `shape.CenterOfMass` with `com` and `shape.BoundBox` with `bbox`, each
    within 0.00001 of the largest side of the box.
4.  Prints `PASS` or `FAIL` for each file with the numbers and the reason. Then the pass rate of each group. Then
    `RESULT exact-ref: N failed`.
5.  Calls `sys.stdout.flush()` and `sys.exit(1 if bad else 0)`. Without the flush the text is lost (A.8).

It reads files only and changes no setting of FreeCAD. Python has no module to install: `os`, `sys` and `Part` come with
FreeCAD.

#### The suite three ways: `tools/check/exact_suite.sh`

```sh
tools/check/exact_suite.sh on|fail COPY        # COPY: a new folder outside the project, for a copy of HEAD
```

1.  Stop when `git status --porcelain` lists a changed `.blood` file: the copy holds only what is committed.
2.  `git worktree add --detach COPY HEAD`. Stop when the folder exists.
3.  In the copy, with `sed`: `DOC_EXACT_START` becomes `true`. For `fail` also `DOC_EX_WORK_START` becomes `0`. Test
    with `grep` that each line changed.
4.  In the copy: `blood test --timeout 240`. Keep its exit code.
5.  `git worktree remove --force COPY`. No `rm -rf`. When the script stops before this step, it prints the command to
    run by hand.

A test that compares bytes or messages of today can fail in these two runs for a good reason: for example a STEP file
that now has true surfaces. Such a test then sets the switch itself: `doc.exact = false` before its first step, or a
call of `cli_exec_with(.., false, ..)`. P19a may add this one line to any test file, with a comment that says why. How
many tests need it is not known (expected: under 40). A test that fails for another reason shows a fault. Do not change
it.

### 3.18 All reasons in one table

The text of a body in the list is `Step NAME: TEXT`. The rules are in 3.9 and 3.10.

| Reason of the design | Text | Set by |
|---|---|---|
| 1, switch off | no text and no mark | |
| 2, no exact form yet | `TOOL has no exact form yet`; `TOOL with Add has no exact form yet` (Cut, Intersect) | `dex_why` |
| 2 | `TOOL of text has no exact form`; `TOOL of several shapes ..`, `Extrude with a draft angle ..`, `TOOL of a spline ..` (a curve, a bridge), `TOOL of outlines that touch or cross ..`, each with `has no exact form yet` | `doc_seed` |
| 3, already faceted | the text of the first cause | `dex_cause` |
| 4, took too long | `TOOL took too long as exact` | `ExError.spent`, `DEX_LONG` |
| 5, could not | `TOOL could not do this exactly: WHY` | below |
| 5, a baked body | `the baked body was faceted (WHY)` | `dex_finish` |

`WHY` of reason 5:

| Where | Texts |
|---|---|
| `ex_check` (3.4) | the messages of rules 1 to 15; `a loop of face N passes too near a pole`; `face N has a pole`; `the search on face N did not end` |
| `ex_xf` | `the scale is not the same in all directions`; `the scale makes the gaps larger than 0.01 mm`; a text of `brl_model_check` |
| `ex_beside`, `ex_agree` | `the mesh has A faces and the exact body has B`; `a corner lies outside the mesh`; `a point of the mesh does not lie on its surface`; `the volume does not fit the mesh`; `the area of face N does not fit the mesh` |
| builders (3.5) | `an arc reaches the turning axis`; `a point is too near the turning axis`; `the outline has a side without a length` |
| import (3.6) | the texts of its steps and of the rim table |
| `dex_finish` | `the faces are in another order`; `the outline is missing` |
| an asset (3.9, 3.11) | `the file holds triangles only`; `a face of the file is left out`; `the body is not closed`; `the body is made of several bodies of the file`; `several bodies of the file are joined`; `the place has another scale in each direction`; `the places do not agree on their faces`; `the exact form is too large to store`; `the exact form does not fit into the project file`; `the stored exact form is damaged`; `the stored exact form does not fit the mesh`; `the project has no exact form of this file. Import it again`; `the project has no exact form of this baked body` |

An export has its own texts (3.14). They do not change the mark of a body.

--------------------------------------------------------------------------------

## 4. Work packages

### 4.1 Rules for each package

1.  Work in an own git worktree on an own branch, cut from the newest commit of `main` that has the packages you need.
    The project is local: there is no remote and no push.
2.  `export PATH="$HOME/.blood/toolchains/v0.0.23:$PATH"`. The default of the machine is another version.
3.  First write the functions of section 3 as stubs that give 0, "" or an empty list. Then write the tests. Run them.
    Each new test must fail by its own `assert`. Then write the code. **Exception (review readiness):** a pin test
    records behaviour of today and passes at once by design (P5 test 1, P7 test 1, P12b test 5). Write it, run it once
    against the untouched tree, and copy in its numbers; it need not fail first.
4.  The name of each new test starts with `exact2:`. So `blood test -k "exact2"` runs all tests of stage 2.
5.  Change only the files of the package. New tests go beside the code, or into the test file of the module (3.2).
6.  With the switch off, each output stays byte for byte. No test of today changes, except where the package says so.
7.  A trap ends the program: a wrong index, a division of whole numbers by 0, an overflow. Code that reads a file, a
    message or an entry of a project tests each number before it uses it.
8.  Do not change a limit, a tolerance or a pass number to make a test pass. Report the number that you measured.
9.  When the code of today differs from this text, do the smallest change that keeps the rules of 3.1. Write the
    difference into your hand-back.
10. Never use `--record`, `--record-curves`, `rm -rf` or `blood pkg`. Do not write into `tools/check/old`,
    `tools/check/*.json`, `tools/check/exact_old.txt` or `~/.bloodcad`. Do not change `package.blood`.
11. Run one build or one suite at a time. A time counts only at a 1-minute load under 8.
12. The end of each package: the commands of 5.1 pass. Then one short commit series.
13. Readiness (review): `doc_exec`, `doc_asset` and `doc_step_key` are `priv` in `doc.blood`, and `doc_mesh_model` is
    `priv` in `doc_import.blood` (read at `11036a4`). A package whose tests need one of them lifts exactly that
    function to `pub` in its own commit, says so in its hand-back, and changes nothing else of it: P11a for `doc_exec`
    and `doc_asset`, P11b for `doc_step_key`, P12a for `doc_mesh_model`. Test bodies that do not exist at a step are
    built by helpers named in that package's tests; P1 puts the hard-shape builders of 3.17 into a `pub` test section
    of `exact.blood` that P4, P6 and P10 reuse.

The coordinator reads the diff of each package before the merge. Packages of one step merge one after another. After
each merge: `blood check` and the whole suite.

### 4.2 Order

**The first slice (review scope, owner 2026-12-30).** Ship in this order, as one slice: P1, P2, P3, P4, P7, the
primitive rows of P11a (Box to Ring, and Move, Align and Copy per owner answer Q4), P11b, the STEP part of P15
(`xlim_parts` for STEP, `ses_export_told`, the note of `shell_export` and `cli_write_model`), and `--exact` (the
P16b subset: `exs_args`, `main`, the `cli_*` plumbing, `info`). `cli_make` replays in-process (review scope note), so
the slice needs no wire, no journal and no import. The first proof bodies are a sphere and a cone: box and cylinder
are true surfaces already today (1.1). Later slices add the rough results in a drag (D31 machinery), the import of
hard shapes (P10, P12a), `ex_mesh` on the screen and bake; they wait for their slice. Review reuse pointers:
`brl_tess.blood` lines 301 to 564 at `11036a4` (`brl_corner_uv` to `brl_join_winding`, read) are the model for
following a loop in (u, v) — `ex_follow` reuses their rules, not their code, which is `priv`; the BRX curve bytes
follow the kinds and order of `geo_put_curve`/`geo_curve` (`geo_wire.blood` 279 and 294, `priv`). The review also asks
to split this document into a core, one file per cluster and the appendix apart; that happens when implementation
starts, so each package reads one file. It changes no rule here, and the section numbers stay.

| Step | Packages that can run at the same time | Each needs |
|---|---|---|
| 1 | P1 the body and its measure | nothing |
| 2 | P2 check, move, agreement; P3 fields; P6 the BRX1 bytes | P1 |
| 3 | P4 builders; P10 a body of a file | P2 |
| 4 | P5 sketch sides and seeds; P7 STEP; P8 BREP; P9 IGES | P3, P4 |
| 5 | P11a the exact path of one step | P5, P6 |
| 6 | P11b the replay | P11a |
| 7 | P12a import and bake; P12b the project file; P13a the wire and the process; P14 recovery | P11b. P12a also P10 |
| 8 | P13b the window side; P15 export | P13b: P13a. P15: P7, P8, P9, P12a |
| 9 | P16a the switch in the window; P18a the referee | P16a: P12b, P13b, P14, P15. P18a: P12b, P15 |
| 10 | P16b the command line; P18b old projects, share, speed | P16b: P16a. P18b: P18a |
| 11 | P17 the mark | P16b |
| 12 | P19a the suite with the switch on, and with forced failure | all before |
| 13 | P19b the numbers, the documents, on by default | P19a |

P12b, P13a and P14 run beside P12a, which gives an import its exact form. Their tests do not wait for it: they put the
exact form of a stored mesh into its asset with `dex_asset_body`.

The packages of one step share no file. These files are the reason why other packages must wait for each other:

| File | Packages, in this order |
|---|---|
| `exact.blood` | P1, P2 |
| `doc.blood` | P3, P5, P11a, P11b, P12b |
| `doc_import.blood` | P3, P12a |
| `doc_body.blood`, `ses_export.blood` | P12a, P15 |
| `geo_wire.blood` | P3, P13a |
| `geo_doc.blood` | P3, P13b |
| `geo_check.blood`, `geo_tests.blood` | P13a, P13b |
| `ses_cmds.blood` | P15, P16a |
| `cli.blood` | P15, P16b |
| `shell.blood` | P15, P16a, P17 |
| `shell_trace.blood` | P16a, P17 |
| `shell_exact.blood` | P16a, P16b, P17 |
| `main.blood` | P16a, P16b |
| `exact_ref.blood`, `exact_check.blood` | P18a, P18b |
| `theme.blood`, `view.txt` | P16a, P19b |

P16a and P17 change `shell.blood`, `session.blood` and `theme.blood`. The designs of the GPU view and of the quiet
layout change the same files. Do not run them at the same time (risk R9).

Until P16a nobody can turn the switch on, except a test. So each package can go to `main` when it is done.

### 4.3 The packages

Each package has: the files, the parts to read, the tests to write first, "Done when", and what it must not touch. "Done
when" always includes the commands of 5.1 and rule 6 of 4.1.

#### P1: the body and its measure

*   **Files:** new `src/kernel/exact.blood`.
*   **Read:** 3.3. 3.4 up to the end of "Volume and area: `ex_measure`". For the test bodies: the general rules and the
    five primitives in 3.5, and "Hard shapes" in 3.17.
*   **Build:** the types, the limits, `ex_spend`, `ex_shape_problem`, `ex_follow`, `ex_measure`, `ex_volume`, `ex_area`,
    `ex_outer`, `ex_cost`, `ex_chord`.
*   **Tests first.** The test part of the file makes the bodies by hand, as `BrlModel` after the rules of 3.5 (the
    builders come in P4). They stand on the frame with the origin (5, -7, 3) and the normal (0.3, 0.5, 0.8):

    | Body | Volume mm3 | Area mm2 |
    |---|---|---|
    | box 40 x 30 x 20 | 24000 | 5200 |
    | cylinder r 10, h 25 | 7853.981633974483 | 2199.114857512855 |
    | cone r 10 to 4, h 25 | 4084.0704496667313 | 1495.2061005931291 |
    | cone with a tip, r 10 to 0, h 25 | 2617.993877991494 | 1160.058975182182 |
    | ball r 15 | 14137.166941154068 | 2827.4333882308138 |
    | ring 20 / 5 | 9869.604401089358 | 3947.8417604357437 |
    | the box with a hollow 10 x 10 x 10 in its middle | 23000 | 5800 |
    | the cylinder with a rational B-spline side (3.17, hard shapes) | 7853.98, within 1e-6 relative | |

    1.  Volume and area are within 1e-10 relative of these numbers (measured: 15 digits).
    2.  `ex_shape_problem` is "" for each body. For each of the rules 1 to 9 one damaged copy gives the text of this
        rule.
    3.  `ex_follow`: each loop closes. The tip cone has one `ExPole` and the ball has two, each with `absf(u1 - u0)` =
        `TAU`. A loop that is only the top circle of the cylinder has `absf(turn_u)` = `TAU`.
    4.  On the B-spline side the surface point at each (u, v) lies within 1e-9 mm of the point of the edge.
    5.  With `left = 1000`, `ex_measure` fails with `spent`, and `left` is 0.
*   **Done when** these tests pass.
*   **Do not touch** any other file. Do not change `brl.blood` or `nurbs.blood`.

#### P2: check, move, agreement

*   **Files:** `src/kernel/exact.blood`.
*   **Read:** 3.3 and all of 3.4.
*   **Build:** the functions under the mark `P2` in the list of 3.4.
*   **Tests first:**
    1.  `ex_problem` is "" for the bodies of P1. For each of the rules 10 to 15 one damaged copy gives its text: an edge
        end moved by 0.001 mm; a radius of the side changed by 0.001 mm; two boxes in one shell; a cylinder without its
        seam uses; all loops of one face turned over; a hollow without its outer shell.
    2.  `ex_xf` with a turn and a shift, with the scale 1.5, and with a mirror: `ex_problem` is "", and the volume
        changes by `k * k * k` within 1e-12. `tol` follows rule 3 of 3.3.
    3.  `ex_xf` fails with its text for the scales (1, 1, 2), and for a shift by 2 km.
    4.  A body with a left-handed frame passes `ex_problem` after `ex_right`, with the same volume.
    5.  `ex_agree` gives "" for box, cylinder, cone, ball and ring against the mesh of `prim_*`. It gives a text for:
        the radius 2 % larger, a box in place of a cylinder, a missing hole, `ex_flip` of the body, and — review
        finding 1 — a ball shifted 1 mm inside the box of the mesh, a ring tilted by 10 degrees, an L mirrored in
        place, and two bodies whose Align matrices are swapped. These four keep face count, volume and areas; only
        the placement rule sees them.
    6.  `ex_mesh` of a box, a cylinder and a ball at 0.02 mm: closed, `problem()` is "", and entry `i` of its face table
        has tag `i`.
    7.  `ex_check` with `left = 1000` fails with `spent`.
*   **Done when** these tests pass.
*   **Do not touch** any other file.

#### P3: fields that carry the exact body

*   **Files:** `src/doc/doc.blood`, `src/doc/doc_import.blood`, `src/io/tmf.blood`, `src/io/gltf.blood`,
    `src/app/geo_wire.blood`, `src/app/geo_doc.blood`.
*   **Read:** "New fields" in 3.10. `DocSeed` in 3.7. `DocMeshes` in 3.11. `GeoReq` and `GeoDoc` in 3.12. `TmfPart` and
    `XPart` in 3.14. `DOC_FILE_MOST` in 3.3.
*   **Build:** only the fields, the struct `DocSeed`, and the constants `DOC_EXACT_START`, `DOC_EX_WORK_START`,
    `DOC_FILE_MOST`. No function reads or writes a field, except `Doc.new`. The fields of `GeoLink` come in P13b.
*   **Tests first:** `Doc.new()` has `exact == DOC_EXACT_START` and `ex_work == DOC_EX_WORK_START`. After a replay of a
    Box and an Extrude, `exact` is `.None` and `faceted` is "" on each `Body`.
*   **Done when** the whole suite passes without a change of an old test, `--exact-check FOLDER --old` has 0 failures,
    and `--geo-check FOLDER` has 0 FAIL.
*   **Do not touch** any function besides `Doc.new`. Do not change a message, a file format or a cache key.

#### P4: the builders

*   **Files:** new `src/kernel/ex_make.blood`.
*   **Read:** 3.3 and 3.5. In 3.4: the normal form, "Moves" (`ex_flip`, `ex_pieces`) and "Agreement with the mesh". The
    table of the 16 shapes in 3.17.
*   **Tests first:**
    1.  The 16 shapes of 3.17: `ex_problem` is "", and volume and area are within 1e-10 relative of the formula. Plate
        with holes: 13367.566340470006 mm3. Slot: 1671.238898038469 mm3. Use the rule of Pappus for each side of a
        Revolve.
    2.  The number of the faces, their order and each `local` are those of the face table of `prim_box`,
        `prim_cylinder`, `prim_cone`, `prim_sphere`, `prim_torus`, `prim_extrude` and `prim_revolve` for the same
        arguments. `ex_agree(b, size, mesh, .None)` is "".
    3.  200 primitives with sizes from 0.05 to 2,000 mm, and 300 outlines of the kinds in A.5 as Extrude and as Revolve,
        from a fixed seed: tests 1 and 2 hold for each (measured for 4,200).
    4.  Each case of the table "Cases that fail" gives its text.
    5.  A profile with 20,000 sides fails with the text of rule 1 of 3.4 and spends under 3,000,000 units.
*   **Done when** these tests pass.
*   **Do not touch** `prim.blood`. When a face order differs, the builder is wrong, not `prim_*`.

#### P5: sketch sides and seeds

*   **Files:** new `src/doc/sk_exact.blood`; `src/doc/doc.blood`; tests in `src/doc/doc_core_tests.blood`.
*   **Read:** 3.7. "New fields" in 3.10. The signatures in 3.4 and 3.5. The code of `doc_sketch_solid` and `doc_revolve`
    with the functions that they call.
*   **Tests first:**
    1.  **Before you change a line of `doc_revolve`:** a test with `doc_solid_stamp` of 24 revolves of today: both axes,
        outline on both sides, both directions of the axis, outline drawn both ways, full and 200 degrees, one with a
        hole. Write the numbers of today into the test. They must stay.
    2.  `ske_sides`: a circle gives one side with `absf(sw)` = `TAU`. A rounded rectangle gives 8 sides. An arc that
        runs clockwise has `sw` under 0. The ids are those of the `PEdge`s, in the order in which they come first.
    3.  Each row of the table of `doc_seed` leaves its text and no seed.
    4.  With `want`, an Extrude and all 24 Revolves leave a seed. The body from the seed passes `ex_check`, and
        `ex_agree` with the mesh of the step.
    5.  Without `want`, `seed` and `why` stay empty.
*   **Done when** these tests pass, and `--exact-check FOLDER --old` has 0 failures.
*   **Do not touch** the arithmetic of `doc_revolve`: its lines move into functions, in the same order.

#### P6: the BRX1 bytes

*   **Files:** new `src/io/brx.blood`.
*   **Read:** 3.3 and 3.8. In 3.4: the types and the normal form.
*   **Tests first:**
    1.  Bytes to body to bytes gives the same bytes, for a box, a ball, a ring and a body with a rational B-spline face.
        Also with the numbers -0.0, 1e-300 and 0.1 in a point.
    2.  Each shorter piece of the bytes of the box fails. No call traps.
    3.  20,000 bytes changed one by one, from a fixed seed: each result fails, or `ex_shape_problem` is "" and
        `ex_measure` gives an answer or an error. No call traps.
    4.  The count 2^63 in the place of each list fails, and nothing large is allocated.
    5.  One byte more at the end fails. A wrong mark fails.
*   **Done when** these tests pass.
*   **Do not touch** any other file.

#### P7, P8, P9: the writers for STEP, BREP and IGES

Three packages of the same form. They share no file.

| | P7 STEP | P8 BREP | P9 IGES |
|---|---|---|---|
| **File** | `src/io/step_out.blood` | `src/io/brep_out.blood` | `src/io/iges_out.blood` |
| **Read in 3.13** | the start, Surfaces, Curves, STEP | the start, Surfaces, Curves, BREP | the start, Surfaces, Curves, IGES |
| **Entry** | `stpo_encode` | `brpo_encode`, `brpx_fits` | `igso_encode` |

*   **Read** also 3.3, in 3.4 the normal form and `ex_follow`, and in 3.17 the 16 shapes and the hard shapes.
*   **Tests first:**
    1.  A file of a box and a cylinder without an exact body has the bytes of today. Write a hash of today's bytes into
        the test before you change the writer.
    2.  For the 16 shapes of P4, for their copies moved with a turn and the scale 1.5, and for the hard shapes of 3.17
        with their mirror images: the file has one face for each face of the body, the right kind of surface for each,
        and one solid. A ball has one face, a ring one face, a cylinder three.
    3.  A body with a hollow goes out as one solid with one hollow.
    4.  A file with one exact and one faceted part has both, each with its name and its colour.
    5.  Our own reader reads each file. The model has one body and the same number of faces. `brl_mesh` of it is closed,
        and its volume is within 2 % of `ex_volume`.
    6.  P8 only: `brpx_fits` is true for all of them. The tube needs more than 32 pieces. With `left = 1000` it is
        false.
    7.  A test `exact2: writes the STEP files` (`BREP`, `IGES`) writes all files into `out/exact2`. It runs with
        `provide { std.sys.Host }`.
*   **Then by hand:** FreeCAD reads the files of test 7 with the script below. Each file gives `True`, and the face
    count of the body. `Volume` is within 1e-5 relative, except for the shapes of D51.

    ```python
    # out/exact2/look.py, not committed:  /Applications/FreeCAD-1.1.1.app/Contents/Resources/bin/freecadcmd out/exact2/look.py out/exact2
    import os, sys, Part
    bad = 0
    for name in sorted(os.listdir(sys.argv[-1])):
        if not name.endswith((".step", ".brep", ".igs")): continue
        s = Part.Shape(); s.read(os.path.join(sys.argv[-1], name))
        ok = s.isValid() and len(s.Solids) == 1 and s.Solids[0].isClosed()
        bad += not ok
        print(name, ok, len(s.Faces), s.Volume)
    sys.stdout.flush(); sys.exit(1 if bad else 0)
    ```
*   **Done when** the tests pass, the script prints `True` for each file, and `--exact-check FOLDER --old` has 0
    failures.
*   **Do not touch** the code that writes flat faces, the readers, or the other two writers.

#### P10: a body of a file

*   **Files:** new `src/io/ex_in.blood`; `src/kernel/brl_tess.blood` (only `pub` on `brl_chain`).
*   **Read:** 3.3, 3.4 and 3.6. Ball and Ring in 3.5.
*   **Tests first.** A helper in the test reads a file, makes its mesh as `doc_mesh_model` does, and calls `exi_body`.
    (`doc_mesh_model` is `priv`; this package lifts it to `pub` for the test and says so in its hand-back — review
    readiness.)
    1.  The 12 STEP files of `tests/data/brep`: 11 give a body (`spline_prism.step` gives the text of step 2).
        `ex_problem` is "", the face count and the volume are those of `volumes.txt` (volume within 0.0001). Tag `i`
        has the `local` of entry `i` of the face table. A copy whose one sense is turned over fails
        `the side of face N does not fit the file`.
    2.  The IGES and BREP files give `face N has no direction in the file` (owner answer Q3), except the seven that
        decision 4 names first: a revolution surface in `box_fillet.igs`, `hollow.igs`, `sphere.igs`, `torus.igs`; an
        extrusion surface in the three `spline_prism` files that are no STEP.
    3.  Two rims without a seam, built in the test: a cylinder, a cone, a zone of a ball, the outer half of a ring. The
        second vertex at 0, 1.0 and 3.5 rad, loops both ways round. Each gives a body, with the volume of its formula
        within 1e-12.
    4.  A cap of a ball with one rim: `face N has one rim alone`. A pipe bend of 90 degrees:
        `face N goes round its tube without a seam`.
    5.  An edge 0.005 mm off its surface gives a body with `tol` 0.00505. 0.02 mm off gives the text of step 10.
    6.  With `left = 1000`: `spent`.
*   **Done when** these tests pass.
*   **Do not touch** the readers and the mesher. The fault D49 stays for another task.

#### P11a: the exact path of one step

*   **Files:** new `src/doc/doc_exact.blood`; `src/doc/doc.blood` (Import and Move leave their matrix);
    `src/doc/docops_shape.blood` (`dsh_align`).
*   **Read:** 3.1, 3.3, 3.9, 3.18. "New fields" and "The mesh tools leave their matrix" in 3.10. `ske_all` in 3.7.
    "Moves" and "Agreement with the mesh" in 3.4. The signatures in 3.5 and 3.8.
*   **Build:** all of 3.9. No replay calls `dex_finish` yet.
*   **Tests first.** A helper runs `doc_exec` with `want`, then `dex_finish`.
    1.  A new Box, Cylinder, Cone, Sphere, Ring, Extrude and Revolve: `exact` is there, `faceted` is "", and the tags
        are the face table.
    2.  The same with Add, Cut and Intersect: the text of reason 2. All other kinds of steps:
        `TOOL has no exact form yet`. Go over the whole list of kinds, so that a new kind cannot be forgotten.
    3.  Move with a shift, a turn about each axis, "Turn about axis" and the scale 1.5; Align with one and with two
        bodies; Copy. `ex_agree` passes for each moved body against its moved mesh, and the boxes and centres of mass
        agree within 0.01 mm (review finding 1). Swapping the exact bodies of two Align results fails. A Move
        with uneven scales: reason 5 with its text.
    4.  Each row of the Import table of 3.9.
    5.  With `ex_work = 0` each made body has reason 4, and the stamp of its mesh does not change. `rough` is false.
        With `ex_work = 1000` it is true.
    6.  `dex_cause`: its four rows. `dex_plain`: control characters, brackets, quotes, and a cut in the middle of a
        two-byte character.
    7.  `dex_take_forms`: good bytes; bytes cut short; bytes of another body; a used-up budget. `dex_switch` on, off, on
        gives the state of the first time.
    8.  `dex_key` is not 0, and it changes with `bstamp`.
*   **Done when** these tests pass, and `--exact-check FOLDER --old` has 0 failures.
*   **Do not touch** `doc_walk` and the cache.

#### P11b: the replay

*   **Files:** `src/doc/doc.blood`; tests in `src/doc/doc_core_tests.blood`.
*   **Read:** 3.1. "New fields" and "The replay" in 3.10. 3.9 up to "The exact body of a stored mesh". The code of
    `doc_walk`, `doc_walk_fetch`, `doc_walk_whole`, `doc_replay`, `doc_cache_strip`.
*   **Tests first:**
    1.  Switch on: Box, Extrude with a hole, Revolve and a Round edge on the box. The first body says
        `Step Round 1: Round edge has no exact form yet`. The others are exact. A later Move of the round body keeps
        this text. A Copy of it has the same text.
    2.  Switch on or off: each body has the same stamp, the same face table and the same `problem()`.
    3.  Switch off: `exact` and `faceted` are empty everywhere, and the cache has the keys of today (`doc_step_key`
        alone).
    4.  A second replay runs no step (`regen_ran` is 0), and the marks stay. An edit of the last step runs that step
        only.
    5.  A cache that is full drops an exact body together with its mesh. The next replay makes both again.
    6.  `ex_work = 1000`: rough results. `doc_drop_rough` gives true and removes them, also the result of a Copy that
        read one. With the full budget the next replay gives exact bodies. A second `doc_drop_rough` gives false.
    7.  A project that is opened, edited, undone and redone ten times has the marks of a fresh replay each time.
    8.  `beat` gets `id | DEX_PART` before the exact part of a step with an exact form, and not for a Round edge. When
        it gives false, the replay stops as it does today before a step.
    9.  After each replay each body has an exact body or a text, never both.
*   **Done when** these tests pass, and `--exact-check FOLDER` and `--exact-check FOLDER --old` have 0 failures.
*   **Do not touch** the mesh tools, and the limits of today for time and triangles.

#### P12a: import and bake

*   **Files:** `src/doc/doc_import.blood`, `src/doc/doc_body.blood` (`Doc.bake`), `src/app/ses_export.blood`
    (`import_file`, `ses_import_all`).
*   **Read:** 3.11, Import and Bake. 3.3 (budgets) and 3.18 (texts). `exi_body` in 3.6. "The exact body of a stored
    mesh" in 3.9. "Moves" and `ex_beside` in 3.4.
*   **Tests first:**
    1.  The 42 samples with `exact = true`: 11 forms and 31 texts (owner answer Q3; P10 recounts the split). With
        `true` and `false` the solids have the same stamps, and all notes are the same.
    2.  STL and 3MF: both lists are empty.
    3.  An assembly made in the test: one body at 3 places, one of them mirrored and one with the scale 2. Three forms,
        each beside its mesh, from one `exi_body`. One place stands 5 km away and one has the scale 2: both give a form
        (review finding 7). A place whose face table differs gives `the places do not agree on their faces`. A place
        with uneven scales gives its text, and the other places keep their forms.
    4.  `Doc.import_file_at` with the switch on: the body is exact after the replay. A Cut on it gives reason 2 with the
        name of the Cut.
    5.  An import in the window that lands beside other bodies: the form moved with its mesh.
    6.  `join_all`, and a file with more bodies than `DOC_IN_MAX`: `several bodies of the file are joined`.
    7.  An import of the same file into a project without exact forms gives the asset its form.
    8.  Bake of an exact body: exact again. Bake of a faceted body: `the baked body was faceted (..)`.
*   **Done when** these tests pass.
*   **Do not touch** the mesh side of an import: names, notes, tolerances and stamps stay.

#### P12b: the project file

*   **Files:** `src/doc/doc.blood` (`doc_save_bytes_thumb`, `doc_read_bytes`); tests in `src/doc/doc_core_tests.blood`.
*   **Read:** "The project file" in 3.10. "The exact body of a stored mesh" in 3.9. 3.3 (limits).
*   **Build:** the loop that writes the entries is a private function with the limit `most: u64` as a parameter. So a
    test can use a small limit.
*   **Tests first:**
    1.  A project with an exact asset: save, open. The body is exact, and `brx` has the same bytes. A project with a
        text: the same text.
    2.  Open with the switch off, save, open with the switch on: still exact.
    3.  Damaged entries: bytes cut short, a wrong mark, one that is too large, a `.txt` that is no UTF-8, both entries
        for one asset, an entry for an asset that does not exist. The project opens each time, and the mesh is there.
    4.  With a small limit: `exact/KEY.txt` stands in place of the bytes, with its text.
    5.  A project without exact forms has the bytes of today, with the switch on and off.
*   **Done when** these tests pass, and `--exact-check FOLDER --old` has 0 failures.
*   **Do not touch** the mesh entries and `doc.json`. The fault D57 is another task.

#### P13a: the wire and the process

*   **Files:** `src/app/geo_wire.blood`, `src/app/geo_worker.blood`, `src/app/geo_check.blood`; tests in
    `src/app/geo_tests.blood`.
*   **Read:** "The messages" and "The process" in 3.12. 3.8. "The exact body of a stored mesh" in 3.9. `doc_drop_rough`
    in 3.10.
*   **Tests first:**
    1.  Request, asset and answer come back as they went in: an asset with bytes, with a text, with neither; an answer
        with an exact body, with a text, and with an empty mesh.
    2.  Each shorter piece of these messages fails or gives an answer of today's kind. Bytes and a text together fail.
        Bad bytes or wrong tags keep the mesh and give the text `the stored exact form is damaged` (review finding 2);
        no call traps.
    3.  `geo_work_run` gives the bodies, marks and texts of a replay in the window's process, for a project with each
        making tool, Move, Align, Copy and an import (`geo_same`).
    4.  With `drag_work = 1000`, a request with `drag` gives rough results. The next request without `drag` makes them
        again.
    5.  A request with another switch gives the marks of that switch.
*   **Done when** these tests pass and `--geo-check FOLDER` has 0 FAIL with one more case: a project with exact bodies
    and an exact import goes through a real child process and comes back equal.
*   **Do not touch** `geo_link.blood`. With `exact` false an answer has the bodies of today. Until P13b the window does
    not know the bit `DEX_PART`. An id with it names no step, so `geo_lost` counts a loss and turns no step off (read).

#### P13b: the window side

*   **Files:** `src/app/geo_link.blood`, `src/app/geo_doc.blood`, `src/app/geo_check.blood`; tests in
    `src/app/geo_tests.blood`.
*   **Read:** "The window" and "The switch in the document" in 3.12. `dex_switch` in 3.9. `doc_drop_rough` in 3.10. The
    code of `geo_pump`, `geo_apply` and `geo_lost`.
*   **Tests first:**
    1.  `Doc.set_exact`: the marks change, there is no new undo point and no dirty mark. The same choice again gives
        false and runs nothing.
    2.  A drag with `drag_work = 1000`, so with rough results: the picture follows the hand. After the hand goes up the
        body is exact, and no entry of the cache is rough.
    3.  Esc while the first exact replay runs: the switch is back, and the bodies are those from before.
    4.  An answer that was asked with the other switch is not shown as an older state.
    5.  A process that ends while `in_exact` is set: the switch goes off, no step goes off, and the message names the
        step.
    6.  A process that ends in the mesh tool: as today.
*   **Done when** these tests pass and `--geo-check FOLDER` has 0 FAIL with one more case: `trap-exact:NAME` in a real
    child process. The switch is off after it, and the bodies are there.
*   **Do not touch** the undo rules, the patience of a slow step and the messages of today.

#### P14: recovery

*   **Files:** `src/doc/doc_journal.blood`.
*   **Read:** "Recovery" in 3.11. "The exact body of a stored mesh" in 3.9. 3.3 (limits).
*   **Tests first:**
    1.  Write and open: an exact import is exact again, and a faceted one has its text. Two snapshots of the same state
        write the `.brx` file once.
    2.  A `.brx` file that is missing, cut short, changed, or too large: the work comes back, `lost` is empty, and the
        body has reason 5.
    3.  An asset that no step uses any more: its `.brx` file is removed. A `.brx` file of today's assets stays.
    4.  Without an exact form `doc.json` has the bytes of today. A `doc.json` of today opens.
    5.  A text with `]` and `"` in it does not end the list of meshes too early.
*   **Done when** these tests pass.
*   **Do not touch** the order in which files are written, and `shell_files.blood`.

#### P15: export

*   **Files:** `src/doc/doc_body.blood` (`placed_exact`), `src/io/x_limit.blood`, `src/app/ses_export.blood`
    (`ses_export_told`, `ses_export_data`), `src/app/ses_cmds.blood` (`ses_parts`), `src/app/shell.blood`
    (`shell_export`), `src/cli/cli.blood` (`cli_doc_parts`, `cli_write_model`).
*   **Read:** 3.14, 3.18, and 3.13 up to "Surfaces". 3.3 (budgets). `ex_xf` and `ex_check` in 3.4. `brpx_fits` in 3.13.
*   **Tests first:**
    1.  A project with a Box, a Sphere and a Round edge on the box, switch on. STEP, IGES and BREP: the ball is one
        face. The note is `1 of 2 bodies have true surfaces`. STL, OBJ, 3MF and GLB have the bytes of the same project
        with the switch off.
    2.  Switch off: no note, and all files have the bytes of today.
    3.  A placed body goes out at its place. Read the file back and compare the box.
    4.  `xlim_parts`: a damaged exact body is dropped, and the note says why. A form with more faces and control points
        than the limit allows is dropped when its mesh fits. A model over the limit without exact forms fails with the
        text of today, word for word.
    5.  The command line writes the note after `Wrote PATH`. An open body that is left out has the note of today.
    6.  A file with 30 bodies, 10 of them faceted: `20 of 30 bodies have true surfaces`.
*   **Done when** these tests pass, and `--exact-check FOLDER --old` has 0 failures.
*   **Do not touch** the writers, the mesh formats, and `import_file`.

#### P16a: the switch in the window

*   **Files:** `src/app/theme.blood`, new `src/app/shell_exact.blood`, `src/app/session.blood`, `src/app/ses_cmds.blood`
    (table, `ses_do`, `ses_load`), `src/app/shell.blood` (`shell_shot`, `shell_live`, `app_run`),
    `src/app/shell_trace.blood` (`ShtModes`), `src/main.blood` (one call), `tools/check/pass/view.txt`; tests in
    `src/app/theme_tests.blood`, `src/app/shell_tests.blood`.
*   **Read:** 3.15 without the part on the command line. `dex_switch` in 3.9. "The switch in the document" in 3.12.
    `src/app/shell_fps.blood` is the model for a setting with a command.
*   **Build:** all but `exs_args`. `main` calls `app_run(args, .None)` until P16b.
*   **Tests first:**
    1.  The setting: no file gives `THM_EXACT_DEFAULT`. Save and load. The theme, the frame rate and the other settings
        stay. A damaged file gives the default.
    2.  The command: on and off, with its two messages. With an open tool the tool stays open. In a sketch the sketch
        stays. In Photo mode the picture stays.
    3.  New and Open keep the switch. A project that was opened is not "not saved" after the command.
    4.  `exs_marker`: no left folder; no markers left; one marker names a step of the project (that step is faceted
        with `EXS_TRAP_WHY`, the switch and the other steps stay); two markers block two steps. It stores no setting.
    5.  A switch that a fault turned off is stored by `exs_keep`. A value from `--exact` is not. `exs_load` takes the
        value of `--exact` before the stored one.
*   **Done when** these tests pass, and `tools/check/pass/run.sh --strict view:136,149` ends with 0. A picture by
    `--shot` has the bytes of the picture before this package.
*   **Do not touch** the layout, the toolbar and other settings. Do not add a hotkey.

#### P16b: the command line

*   **Files:** `src/app/shell_exact.blood` (`exs_args`), `src/main.blood`, `src/cli/cli.blood`; tests beside the code.
*   **Read:** "`main.blood` and the command line" and `ExsArgs` in 3.15. `dex_open_as` in 3.9. The table with
    `doc_read_meshes_in` in 3.11.
*   **Tests first:**
    1.  `exs_args`: no flag; `on`; `off`; the flag before, between and after other words; without a word; with `yes`;
        two times; with `--geo-check`, `--exact-check`, `--photo-bench`.
    2.  `cli_exec_with`: `box`, `import`, `info` and `export` with the switch on and off. `info` prints `, exact` and
        `, faceted: WHY`. Without the switch each text is that of today, also for a file that does not exist.
    3.  `info` and `export` give the same for a copy of the project with the ending `.bwproj`.
    4.  A project that leaves out a size: the note of today comes with the switch on too.
    5.  `gridfinity`, `bolt`, `nut`, `thread`, `magnet` and `naca` with the switch on and off: STL files with the same
        bytes.
    6.  `set` on a project with an exact import: the file still has the entry `exact/KEY.brx`.
    7.  `cli_help` has the three lines of 3.15.
*   **Done when** these tests pass, `BIN info FILE --exact on` prints `, exact` for a box, and
    `BIN --shot out/x.png --demo --exact on` writes a picture. Try the setting without the folder of the owner: make a
    new folder H with the file `H/.bloodcad/settings.json` that holds `{"exact":true}`. `HOME=H BIN info FILE` prints
    `, exact`. With `--exact off` it does not.
*   **Do not touch** the other commands of the command line, and the texts of today.

#### P17: the mark in the Bodies list

*   **Files:** `src/app/shell_exact.blood`, `src/app/shell.blood`, `src/app/shell_trace.blood` (`ShtBody`); tests in
    `src/app/shell_tests.blood`.
*   **Read:** 3.16. `src/app/btn.blood`.
*   **Tests first:**
    1.  `exs_mark`: its four cases. `exs_text`, and `exs_tip_text` with a text of 110, 111 and 400 bytes, also with a
        two-byte character at the cut.
    2.  Switch on: the row has one more button. Its name is `exs_text`, and an assistive tool finds it one time (as the
        test of `btn.blood` 261).
    3.  A click on it says the whole text. The selection does not change.
    4.  The tip shows when the pointer rests on the mark. It does not show under the command list or a question.
    5.  Switch off: no new node, and the picture has the bytes of today.
    6.  A name of 40 characters with all marks (reference, placed, exact) does not cover a mark, in a window of 1000
        by 640.
    7.  A message of 400 bytes wraps and stays inside the window (expected).
*   **Done when** these tests pass, and `tools/check/pass/run.sh --strict` ends with 0. Look at two pictures:
    `out/bloodcad_next --shot out/x1.png --demo --exact on`, and the same with `--exact off`.
*   **Do not touch** the order of the rows, the eye button and the colour chip.

#### P18a: the referee

*   **Files:** new `src/app/exact_ref.blood` (groups primitives, export, hard shapes, import, projection),
    `src/app/exact_check.blood`, new `tools/check/exact_ref.py`, `tools/check/README.txt`.
*   **Read:** 3.17. The rows D47 to D52 in 2.3. `tools/check/check_export.py` is the model for the script.
*   **Tests first:**
    1.  Each group runs in a test with `std.sys.MemFs` on a part of its cases and reports 0 failures.
    2.  Each group finds a fault that the test puts in: a radius that is 0.001 % too large (primitives), a face left out
        of a file (export), a point 0.001 mm off its surface (projection).
    3.  `expect.txt` has one line for each file, with 10 fields, and each file of a line exists.
*   **Done when** these tests pass, `--exact-check FOLDER` ends with `RESULT exact-check: 0 failed`, and
    `FREECMD tools/check/exact_ref.py FOLDER` (full path of 5.3) ends with `RESULT exact-ref: 0 failed`.
*   **Do not touch** `tools/check/check_export.py`, the baselines and the fixed set.

#### P18b: old projects, share, speed, and the suite with other start values

*   **Files:** `src/app/exact_ref.blood` (groups three ways, share, speed), `src/app/exact_check.blood` (`--old` with
    the switch off and on), new `tools/check/exact_suite.sh`, `tools/check/README.txt`.
*   **Read:** 3.3, 3.17 and 3.18.
*   **Tests first:**
    1.  The three-way group finds a changed tag, a changed stamp, and a body with neither mark nor text, when a test
        puts one in.
    2.  The share of a project with 2 exact and 2 faceted bodies is `2 of 4`, with a count for each reason.
    3.  `exact_suite.sh` without a word, with a wrong word, and with a folder that exists ends with 2 and changes
        nothing.
    4.  `exc_slow` uses the 50 ms floor, and a replay under it passes only when one more run gives the same verdict
        (owner answer Q2).
*   **Done when** these tests pass, `--exact-check FOLDER` and `--exact-check FOLDER --old` have 0 failures at a load
    under 8, and `exact_suite.sh on COPY` runs to its end and removes its copy. Its number of failing tests is not
    part of this package: write it into your hand-back.
*   **Do not touch** any test.

#### P19a: the suite with the switch on, and with forced failure

*   **Files:** any test. A file of the program only to repair a fault that a test shows.
*   **Read:** 3.17 (the suite three ways), 3.18.
*   **Steps:**
    1.  `tools/check/exact_suite.sh on COPY`. For each failing test decide: does it compare bytes, a count of faces in
        a file, or a message of today? Then add the one line of 3.17 with a comment. Else the test shows a fault: repair
        the code, and add a test for it.
    2.  The same with `fail`.
    3.  Commit, and run both again.
*   **Done when** the suite passes three times: as it is, with `on`, and with `fail`. The commit message has the number
    of tests that got the line, and why.
*   **Do not touch** what an old test expects.

#### P19b: the numbers, the documents, and the switch on by default

1.  Wait for a 1-minute load under 8. Run every command of 5.1 and every group of 5.2 with the commands written here. Keep the texts.
2.  Write the section "Stage 2" of `docs/exact-status.md`: one table for each goal, the share with its reasons, the
    nanoseconds for each work unit, the versions of FreeCAD and OpenCascade, what was tried by hand, and what stage 2
    does not have.
3.  Do 5.4 by hand.
4.  **The gate (review readiness: the old text had a check "by hand" with no command and no pass rule).** The switch
    goes on by default only when every command of 5.1 ends with its recorded pass text at a load under 8 — including
    line 10 with the full path `/Applications/FreeCAD-1.1.1.app/Contents/Resources/bin/freecadcmd` — and every group
    of 5.2 reports its pass. Then set `THM_EXACT_DEFAULT = true` in `theme.blood`; in `view.txt` swap the lines `want`
    and `back` of block 136, because the start state is on now, and correct the extra lines; run line 9 of 5.1 once
    more and it must end with 0. When any command fails, the default stays off, the status page names the failing
    command and its text, and the owner decides. There is no other way to turn the default on. The walk-through of
    5.4 stays a supplement, not the gate.
5.  Run the whole pass and make the document from it: `tools/check/pass/run.sh --strict --shots --expect-gone LIST`,
    then `python3 -B tools/check/pass/gen/mkdoc.py`. LIST is the list of the run before (the head of
    `docs/click-through.md`).
6.  Bring the texts up to date:

    | File | What |
    |---|---|
    | `README.md` | line 11 (shapes are meshes: now also true surfaces) and the first two points of "Limits" |
    | `AGENTS.md` | the kernel map: `exact`, `ex_make`, `ex_in`, `brx`, `sk_exact`, `doc_exact`, `shell_exact`, `exact_ref`; the command for the referee |
    | `docs/app-spec.md` | the command, the setting, the mark, the message after an export |
    | `docs/roadmap.md` | line 26: stage 2 is done |
    | `docs/launch/README.md` | the counts |
    | `site/index.html` | the number of commands (plus 1; the GPU design can bring one more) and of tests, in lines 91, 182, 276 and 286. Do not publish the site |

*   **Read:** `THM_EXACT_DEFAULT` and the block of `view.txt` in 3.15. 5.1 to 5.4.
*   **Files:** those of steps 2, 4, 5 and 6.
*   **Done when** the whole suite and all lines of 5.1 pass with the switch on by default, and the status page has every
    number of 5.2.
*   **Do not touch** `DOC_EXACT_START`: it stays false, so that tests and tools say what they want.

--------------------------------------------------------------------------------

## 5. The checks

### 5.1 Commands

All run from the root of the worktree. `BIN` is `out/bloodcad_next`. `FOLDER` is a new folder outside `tools`, for
example `out/xc`.

| # | Command | Pass | From package |
|---|---|---|---|
| 1 | `blood test -k "exact2"` | all pass | P1 |
| 2 | `blood check` | no error | P1 |
| 3 | `blood lint` | no line of level `error` | P1 |
| 4 | `blood test --timeout 240` | all pass | P1 |
| 5 | `blood build bw.main -o out/bloodcad_next --release` | it builds | P3 |
| 6 | `BIN --exact-check FOLDER --old` | `RESULT exact-check: 0 failed`: 204 projects, 335 bodies, each STL hash, STEP hash and volume as recorded | P3 |
| 7 | `BIN --exact-check FOLDER` | `RESULT exact-check: 0 failed` | P11b |
| 8 | `BIN --geo-check FOLDER` | 0 FAIL | P3, P13a, P13b, P19b |
| 9 | `tools/check/pass/run.sh --strict` | exit code 0 | P13b, P15, P16a, P17, P19b |
| 10 | `FREECMD tools/check/exact_ref.py FOLDER`, FREECMD is the full path of 5.3 | `RESULT exact-ref: 0 failed` | P18a |
| 11 | `tools/check/exact_suite.sh on COPY`, then `fail`. COPY is a new folder outside the project | all tests pass | P19a |

`blood test` keeps the result of a test that passed. `BLOOD_NO_VERDICT_CACHE=1` runs it again. Today lines 6, 7 and 8
take about 4 s, 0.2 s and 30 s (measured). Line 9 takes 3 to 6 minutes (read in `docs/click-through.md`).

### 5.2 The goals of stage 2 and their pass numbers

| Goal | What is measured | Pass | Where |
|---|---|---|---|
| 1, without sweep and loft | volume of each shape against its formula | within 1 part in 1,000,000, for all 160 bodies | group primitives |
| 2 | each file of the test set in FreeCAD | one valid closed solid, the same face count, volume within 1 part in 100,000. For the shapes of D51 the volume of the fine mesh, within `area * 0.01` mm3 | group export and hard shapes, `exact_ref.py` |
| 3 | each import that the rules allow | The STEP samples whose faces the file gives a direction for are exact: 11 of the 42 by the review's count (P10 recounts from the files). The rest name decision 4 or `face N has no direction in the file` (owner answer Q3). Exported again: the same face count, and volume within 1 part in 100,000, in STEP, IGES and BREP | group import, `exact_ref.py` |
| 8 | the marks | each body has a mark, and each faceted one names its step and the reason. The share is reported, for the examples, the demo and the 200 projects. No pass mark for the share | group share |
| 9 | the switch on against the switch off, in the same run | each replay without a faceted step, and each export: at most 2 times, or under 50 ms with a reproducible measurement (owner answer Q2). Each step with the drag budget: at most 2 times or 50 ms. The whole budget: at most 3 s, one time only | group speed |
| 9, as today | the four examples, the demo and the curves against the recorded baselines, switch off | as today | groups speed and curves of today |
| 10 | the 204 old projects, switch off and on | each opens, passes the solid check, and has the recorded STL hash, STEP hash and volume | `--old` |
| Projection test | 32 points on each edge of each face of all test bodies and samples | the way back is within `tol` for at least 99 % of the faces, and each search ended | group projection |
| Stage end | the whole suite | passes with the switch off, with it on, and with each exact tool forced to fail | `exact_suite.sh` |

If the projection test fails, stage 2 is not done. Then stored (u, v) curves come into the model before stage 4, as the
design says. The probe had 757 of 757 faces under `tol` (measured, A.4 and A.10).

**The three-way test** (decision 1 of the design). It replays the projects 001 to 020 with an empty cache: switch off,
switch on, switch on with a budget of 0. It compares validity, volume and tags. It also compares the stamp of each mesh,
because in this plan the mesh is the same. 3.17 has the exact list, and 6 more projects for the steps that the fixed set
does not have.

### 5.3 The referee

**What must be installed:** FreeCAD 1.1.1 for macOS, in `/Applications/FreeCAD-1.1.1.app`. It holds OpenCascade 7.8.1
and its own Python. Nothing else. Both are on this Mac (measured). The program to call is
`/Applications/FreeCAD-1.1.1.app/Contents/Resources/bin/freecadcmd`.

**How it runs:**

1.  `BIN --exact-check FOLDER` writes `FOLDER/ref/*.step`, `*.igs`, `*.brep` and `FOLDER/ref/expect.txt`. It needs no
    FreeCAD.
2.  `FREECMD tools/check/exact_ref.py FOLDER` (FREECMD = the full path above) reads them, and prints one line for each file and the pass rate of each
    group.
3.  Exit code 0: all pass. 1: a file failed. 2: the folder has no files.

**Without FreeCAD:** step 1 and all tests run as they are. The program then has read its own files with its own readers
only. The status page says `goal 2 and 3: FreeCAD not measured`. It never says "passed" for them, and the switch stays
off by default. Do not install FreeCAD yourself: ask the owner.

**Nothing is downloaded.** The build, the tests and the referee use no network. `package.blood` does not change, and no
package needs `blood pkg`. FreeCAD is no part of the program: no code links to it.

Another version of FreeCAD can give other last digits. Write its version into the status page. Do not change a pass
number for it.

### 5.4 By hand in the window

After P17, and again in P19b, with `BIN` and an own project file:

1.  Start, open the command list, run "Exact bodies". Each body of the demo gets a mark. The tip and the click name the
    step.
2.  Draw a rounded rectangle with two holes, and extrude it. The mark is a circle. Drag the height for 5 seconds: the
    picture follows the hand as with the switch off.
3.  Export STEP. The message says `1 of 1 bodies have true surfaces`. Open the file in FreeCAD: each hole is one
    cylinder face. (This is journey CUJ 1 of the design without the rounds. A Round edge makes the body faceted until
    stage 5.)
4.  Round one edge. The mark becomes a hexagon and names `Round edge`. Undo: a circle.
5.  Import `tests/data/brep/box_fillet.step`. The mark is a circle. Move it, turn it, scale it by 2. Export STEP, and
    compare in FreeCAD.
6.  Save, close, open. The marks are the same.
7.  Close with unsaved work, start again, recover. The marks are the same.
8.  Open a project from before stage 2 (`tools/check/old/001.bloodcad`, a copy). It has the same steps and sizes, and
    each body has a mark (journey CUJ 5).
9.  Switch it off. All marks go away. Close and start again: still off.

--------------------------------------------------------------------------------

## 6. Risks and questions

### 6.1 Questions for the owner

The owner answered Q1 to Q4 on 2026-12-30 (card t_e1d44cc8). The answers are applied in this revision; the rows keep
the question and the recommendation for the record.

| # | Question | Answer (2026-12-30) | Why it was asked | If the answer had been "no" |
|---|---|---|---|---|
| Q1 | May the picture, STL and 3MF keep the mesh of today's tools in stage 2, with the exact body beside it? The design wanted the mesh of the new tessellator. | Yes to decision B, with a condition: the rough mesh is no proof; unproven bodies are marked faceted (1.5, D31) | The tessellator changes volumes by up to 5.2 %, where goal 10 allows 0.1 %. It takes 28 ms for a ball and 93 ms for a ring, where today's tools take 0.1 ms (measured, 1.5) | P2 and P11a change: `ex_mesh` gives the solid of the body. Goal 10 and the drag limit of goal 9 then need other numbers first |
| Q2 | May a whole replay that takes under 50 ms pass goal 9, also when it is more than 2 times its baseline? | Yes, with a condition: under 50 ms passes only with a reproducible measurement (D15, 3.17, P18b) | A replay of one primitive takes 0.002 to 0.03 ms and its check 0.02 to 0.46 ms (measured). Nobody sees that. The curves group has this rule already, and the question has been open since stage 0 | P18b: goal 9 fails for each single primitive. The check would have to move out of the replay, to the export |
| Q3 | Goal 3 asks for bodies "whose face directions are known". Does a direction count as known when the program finds it itself, from the closed mesh and the loops of the file? | No: a direction found from the mesh is unknown, not known (D6, 3.6, goal 3) | IGES files give no direction, and BREP files give the same one for each face (read). For each STEP sample the found direction was the one of the file (measured) | P10: all IGES and BREP imports stay faceted. Then 11 of the 42 samples are exact, not 34 |
| Q4 | Align and Copy are not in the design's table for stage 2. May they keep an exact body, like Move? | Yes, within the first slice (D8, 4.2) | Both only move or repeat a body. The code is the one of Move | P11a: both give reason 2, `Align has no exact form yet` |

### 6.2 Risks

| # | Risk | What the plan does |
|---|---|---|
| R1 | Opening a project with very large exact imports checks them on the thread of the window: up to `EX_WORK` per body, and the loop stops between bodies on a stop request (review findings 6 and 8) | A stopped or budget-less body keeps today's mesh; the next run checks it again. The usual sample takes under 1 ms |
| R2 | The tessellator is slow and wasteful on a cone tip, a ball and a ring (A.1). The first tool without a mesh twin (sweep or loft in stage 3) needs it for the picture | It stays out of stage 2. The document of stage 3 must start with it: a tip with 224 triangles in place of 42,448, and a ring under 50 ms |
| R3 | An answer of the geometry process gets the structure check only. A wrong body would show "exact" until an export refuses it | Both programs come from one build, the process checked the body itself, and the export checks it again |
| R4 | A B-spline face takes 0.3 to 0.9 ms to measure (measured, A.9). So an import with more than about 1,000 to 3,000 such faces uses up `EX_WORK` and is faceted (expected) | The reason says "took too long". A faster search for (u, v) helps later |
| R5 | A trap in the exact code of the window's own process ends the program | Tests with damaged bytes for each reader. Recovery gives the work back; the marker blocks the one step that trapped and the switch stays on (D60, review finding 3). A project that traps while it opens has no recovery folder: then start with `--exact off` |
| R6 | The window and the process used to spend one shared pool, so the order of bodies could change a mark (review finding 8) | Resolved by this revision: each body has its own budget, and both sides spend the same number. No order dependence |
| R7 | The exact work of one replay has no limit in all: up to 1 s for each step, and D59 does not count it | Each result is cached. Esc stops the replay, and then the switch goes back (3.12) |
| R8 | A request to stop waits for the end of one `ex_check`, up to 1 s. The window is patient for 0.7 s, then it starts the process again | The result is right, and the work is done two times. Only bodies near the limit show it |
| R9 | The designs of the GPU view and of the quiet layout change `shell.blood`, `session.blood` and `theme.blood` too | P15, P16a and P17 do not run beside them. The one that comes second merges |
| R10 | Nobody knows how many tests of today compare bytes or messages that change with the switch (expected: under 40) | P19a has no other work. Each such test gets one line and a comment |
| R11 | `Volume` of FreeCAD is wrong for some right files (D51). A later version can be wrong in other cases | The referee uses the volume of the fine mesh there. A new failure is first compared with the mesh volume |
| R12 | Today a project with a very large mesh can be saved and not opened again (D57) | Repair it before stage 2, as its own task. Stage 2 leaves out an exact form that would pass the limit |
| R13 | Today a pipe bend without a seam gets a wrong mesh in silence (D49) | Its own task. In stage 2 such a body is faceted, with a reason |
| R14 | The probe did not cover these points: a B-spline surface with a pole, weights along v only, a closed B-spline edge with one span, `exact_suite.sh`, the time the window needs to decode a large answer | Each is marked (expected) where it stands, and a package tests it. The first one gives a faceted body, never a wrong one |

### 6.3 What comes after

*   Stage 3 needs: the tessellator for the picture (R2), sheets (`ex_sheet_problem`, D14), and the open points that the
    design names for lofts and patches.
*   Tasks beside stage 2, in this order: D57 (loss of work), D49 (wrong mesh of a pipe bend), an IGES reader for type
    104 (D50).
*   A spline side (decision 2 of the design) needs one tag for a whole spline on the mesh path. That changes the tags of
    old projects, so it needs its own design.

--------------------------------------------------------------------------------

## Appendix A: What was measured

All rows are from this Mac on 2026-12-28 and 2026-12-29, with the code of `db7ce2b`. The probe programs are not part of
the repository, and no package needs them.

The 1-minute load was 8.9 for the times of A.1, 6.6 to 6.9 for A.3, and 5.4 to 5.6 for A.9. It was 9.8 to 15.7 for A.8
and 9.0 to 18.6 for A.10. For the times of A.4 it was not written down. One run of A.5 had 17.6. The rows of A.5, and
all but two of A.10, hold counts, volumes and distances, which do not depend on the load. So the times show sizes only.
P18b measures them again at a load under 8.

### A.1 Today's tessellator on exact primitives with explicit seams

`brl_mesh_in(model, tol, left)` against `prim_*` with the same sizes. Every mesh had `problem() == ""` and no skipped
face. Review finding 4: these rows measure today's tessellator on exact primitives — the path of design A, which
decision B rejects. They are evidence against A only; no kernel-mode path was measured, and stage 2 has none for the
screen (1.5, R2).

| Body | tolerance | triangles (prim) | time ms (prim ms) | work units | volume against prim | prim against formula |
|---|---|---|---|---|---|---|
| cylinder r 1 | 0.02 | 88 (60) | 0.258 (0.0023) | 201,048 | +1.346 % | -2.550 % |
| cylinder r 5 | 0.02 | 196 (140) | 0.388 (0.0045) | 504,501 | +0.245 % | -0.507 % |
| cylinder r 5 | 0.04 | 140 (140) | 0.220 | 325,679 | 0 | |
| cylinder r 10 | 0.02 | 280 (204) | 0.499 (0.0075) | 859,464 | +0.113 % | -0.243 % |
| cylinder r 50 | 0.02 | 628 (444) | 1.914 (0.026) | 3,438,753 | +0.026 % | -0.052 % |
| cylinder r 100 | 0.02 | 888 (508) | 3.362 (0.029) | 6,531,648 | +0.027 % | -0.040 % |
| cylinder r 300 | 0.02 | 1,536 (508) | 7.873 (0.026) | 18,579,426 | +0.036 % | -0.040 % |
| cone r 10 to 3 | 0.02 | 234 (208) | 0.252 (0.0020) | 574,548 | +0.102 % | -0.243 % |
| cone r 1 to 0.3 | 0.04 | 50 (64) | 0.053 (0.0008) | 132,658 | -0.160 % | -2.550 % |
| cone tip r 5 | 0.02 | 6,022 (72) | 1.904 | 4,343,166 | +0.299 % | -0.507 % |
| cone tip r 50 | 0.02 | 42,448 (224) | 10.96 | 32,997,822 | +0.0003 % | -0.052 % |
| sphere r 1 | 0.02 | 1,044 (224) | 0.567 (0.0024) | 1,017,243 | +5.158 % | -6.259 % |
| sphere r 5 | 0.02 | 4,610 (1,224) | 2.376 (0.0095) | 4,904,520 | +0.966 % | -1.263 % |
| sphere r 10 | 0.02 | 10,054 (2,600) | 4.806 (0.018) | 10,650,564 | +0.460 % | -0.607 % |
| sphere r 50 | 0.02 | 45,322 (12,320) | 28.28 (0.081) | 56,824,463 | +0.099 % | -0.131 % |
| ring 4 / 1 | 0.02 | 6,042 (1,152) | 2.834 (0.0092) | 5,450,132 | +2.286 % | -3.044 % |
| ring 20 / 5 | 0.02 | 31,824 (5,760) | 17.53 (0.039) | 30,275,883 | +0.460 % | -0.609 % |
| ring 100 / 25 | 0.02 | 171,338 (20,480) | 93.27 (0.130) | 176,044,049 | +0.113 % | -0.143 % |

### A.2 What the three readers give for the 42 sample files

`tests/data/brep`. "Opposite" is the number of edges that two uses walk in opposite directions.

| File | bodies (shells) | sense 0/1/2 | edges: opposite | surface kinds |
|---|---|---|---|---|
| box .step / .igs / .brep | 1 (1) | 0/3/3, 6/0/0, 0/6/0 | 12: 12, 12, 6 | 6 planes |
| box_fillet .step / .igs / .brep | 1 (1) | 0/23/3, 26/0/0, 0/26/0 | 48: 48, 48, 24 | 6 planes, 12 cylinders, 8 spheres (.igs: 8 revolution) |
| box_hole .step / .igs / _solid.igs / .brep | 1 (1) | 0/3/4, 7/0/0, 7/0/0, 0/7/0 | 15: 15, 15, 8, 8 | 6 planes, 1 cylinder |
| bracket .step / .igs / .brep | 1 (1) | 0/7/2, 9/0/0, 0/9/0 | 21: 21, 21, 16 | 8 planes, 1 cylinder |
| cone .step / .igs / _solid.igs / .brep | 1 (1) | 0/2/1, 3/0/0, 3/0/0, 0/3/0 | 3: 3, 3, 2, 2 | 2 planes, 1 cone |
| cylinder .step / .igs / .brep | 1 (1) | 0/2/1, 3/0/0, 0/3/0 | 3: 3, 3, 2 | 2 planes, 1 cylinder |
| hollow .step | 1 (2) | 0/4/3 | 12: 12, one face without a loop | 6 planes, 1 sphere |
| hollow .igs | 2 (1, 1) | 7/0/0 | 13: 13 | 6 planes, 1 revolution |
| hollow .brep | 1 (2) | 0/7/0 | 13: 7 | 6 planes, 1 sphere |
| loft .step / .igs / .brep | 1 (1) | 0/7/0, 7/0/0, 0/7/0 | 15: 15 in all | 2 planes, 5 B-spline |
| sphere .step | 1 (1) | 0/1/0 | no edge, one face without a loop | 1 sphere |
| sphere .igs / _solid.igs / .brep | 1 (1) | 1/0/0, 1/0/0, 0/1/0 | 1: 1 | .igs: revolution; others: sphere |
| spline_prism .step / .igs / _solid.igs / .brep | 1 (1) | 0/1/2, 3/0/0, 3/0/0, 0/3/0 | 3: 3, 3, 2, 2 | 2 planes, 1 extrusion |
| torus .step / .igs / _solid.igs / .brep | 1 (1) | 0/1/0, 1/0/0, 1/0/0, 0/1/0 | 2: 2 | .igs: revolution; others: torus |
| two_solids .step / .igs / _solid.igs / .brep | 2 (1, 1) | 0/5/4, 9/0/0, 9/0/0, 0/9/0 | 15: 15, 15, 8, 8 | 8 planes, 1 cylinder |

Eight files stay faceted by decision 4 of the design. Four hold a revolution surface: `box_fillet.igs`, `hollow.igs`,
`sphere.igs`, `torus.igs`. Four hold an extrusion surface: the four `spline_prism` files. At the time of this
measurement the other 34 became exact; with owner answer Q3 only the STEP samples keep their direction from the file,
and goal 3 counts 11 of the 42 (5.2).

### A.3 The checks of today's program (`out/bloodcad` of 2026-12-28 22:26), load 6.6 to 6.9

| Command | Result |
|---|---|
| `--exact-check FOLDER` | 0 failed; curves 51 of 51; demo 5.33 ms against 4.48 ms (1.19 times); baseplate 1.31 times; `sketch-closed-d5` 1.73 times; 0.16 s in all |
| `--exact-check FOLDER --old` | 204 projects, 335 bodies, 335 recorded, 0 failures; 4.4 s |
| `--geo-check FOLDER` | 0 FAIL, 22 ok; 29.8 s |

### A.4 Normal form, volume, and the three writers

*   16 bodies built from the rules of 3.5: box, cylinder, cone (narrower, wider, tip up, tip down), sphere, ring, a
    rounded rectangle with a round and a square hole, slot, revolve of 360, 100 and 300 degrees of a profile with
    lines, arcs, a slanted side and a hole, revolve of 360, 90 and 270 degrees of a profile that touches the axis. The
    volume of the loop integral equals the formula to 15 digits.
*   34 of 42 samples reach the normal form. Volume and area equal the list `volumes.txt` to its 4 decimals.
*   FreeCAD 1.1.1 (OpenCascade 7.8.1) reads all 50 bodies in all three formats as one valid closed solid with the same
    face count. The largest volume difference is 1.5e-10 (loft). The largest area difference is 7.3e-8.
*   The direction found from the loops equals the direction in the file for every STEP sample.
*   Loops that are not head to tail: 6 of 6 in `box.brep`, 4 in `box_hole.step`. Without a new order, 8 files gave a
    wrong volume.
*   Two closed pieces in one shell (a full revolve with a hole): today's mesher gives a volume of 45,517 in place of
    42,376, and `problem()` is "". With one shell for each piece it is right.
*   The import rule of 3.6: 34 of 34 with the right volume, no face disagrees with its neighbours. It takes 6 to 290 us
    a body, and 10 ms for the loft with 5 B-spline faces.
*   The projection test: 229 of 229 faces under 0.00001 mm at 32 points an edge. The worst distance is 5.2e-8 mm.
    Every point converged.
*   The volume of a body with simple surfaces takes 16 to 460 us, not tuned.
*   Derived JSON of Blood 0.0.23: an unknown field is ignored. A missing field with a default, or an `Option`, is
    filled in.

### A.5 The agreement rule between an exact body and the mesh of today's tools

`ex_agree` of 3.4. "Use" is the largest part of the limit that a good body needed (1 = the limit).

| Set | Bodies | Wrongly refused | Other face count or order | Use of the volume limit | Use of the area limit |
|---|---|---|---|---|---|
| Primitives, r 0.05 to 2,000, h 0.1 to 1,000 | 200 | 0 | 0 | 0.333 | 0.404 |
| Extrudes of random outlines, 0.3 to 1,000 mm, 0 to 2 holes | 1,978 (21,082 faces) | 0 | 0 | 0.333 | 0.288 |
| Revolves of the same outlines, full and 0.5 to 359.5 degrees, all mirror cases | 1,978 (19,526 faces) | 0 | 0 | 0.229 | 0.288 |
| Imports (34 samples and 5 built files) | 39 | 0 | 0 | 0.164 | 0.027 |

The outlines are rectangles, rounded rectangles, circles, slots, polygons, and paths with arcs. 22 of 2,000 random
outlines crossed themselves and were left out. The vertices lie within 5e-13 mm of the box of the mesh.

### A.6 True ellipses: a cylinder (r 5) cut by a tilted plane, and its half

The volumes are 785.398163 and 392.699082. The seam stood at three angles. The own volume equals the formula to 15
digits.

| Format | FreeCAD | Largest volume difference |
|---|---|---|
| STEP | 20 of 20 valid, right face count | 2.3e-6 (the integration of FreeCAD) |
| BREP | 20 of 20 | 6.1e-7. The fitted (u, v) curves lie within 9.64e-6 mm with 32 pieces |
| IGES | 20 of 20 valid, right face count. `Volume` within 1 part in 100,000 for 16 of 20 | -3.8e-5, 3.3e-4, 1.1e-4 and -2.0e-5 for the four ellipse bodies (type 126) |

The mesh volume of these four bodies (`tessellate(0.01)`) is the same in all three formats: 8.3e-5 to 9.3e-5 too
small, as a mesh inside a round body must be. So the files are right, and `Volume` is not.
A whole ellipse of type 104 that does not start on its large axis gave a tolerance of 4.9 mm and a volume 7.7 % too
small. An arc of type 104 whose x axis is the short one gave 0.59 mm and 1.8 %. The 20 cases are the 16 of A.4 and
these 4.

### A.7 Faces without a seam

| Case | Result |
|---|---|
| Two rims: cylinder, two cones, a zone of a ball, the outer half of a ring; second vertex at 0, 1.0 and 3.5 rad; loops both ways round (30 cases) | 30 of 30 exact, volume within 1.7e-15, projection within 1.3e-14 mm |
| One rim alone: a cap of a ball, the tip of a cone (8 cases) | today's mesher leaves the face out in 8 of 8 |
| Two rims around the tube: a pipe bend, R 20, r 5, 90 degrees | today's mesher gives an area of 1,528 in place of 987 mm2, and `problem()` is "" |
| The same, 200 degrees | volume 4,380 in place of 5,483 mm3, `problem()` is "" |
| The same, 350 degrees | volume 274 in place of 9,595 mm3 (the other part of the ring), `problem()` is "" |

The pipe bends were built as a model in memory. No file with such a face was at hand.

### A.8 FreeCAD without a window

*   The program is `/Applications/FreeCAD-1.1.1.app/Contents/Resources/bin/freecadcmd`. It starts in about 0.7 s.
*   `freecadcmd SCRIPT FOLDER` gives `sys.argv = [freecadcmd, SCRIPT, FOLDER]`. The working folder stays.
*   The exit code of `sys.exit(n)` is passed on (3 and 4 tested). `sys.exit` also stops FreeCAD from opening `FOLDER`.
*   Text that is not flushed is lost: call `sys.stdout.flush()` before `sys.exit(n)`.

### A.9 The volume of a B-spline face when the basis functions along u are kept

| Face | Samples | Time today's way | Time with kept functions | Of that, the search for (u, v) |
|---|---|---|---|---|
| Loft, degree 9 by 1, 10 by 2 poles | 110 | 1.46 to 1.54 ms | 0.82 to 0.93 ms | 0.69 to 0.79 ms |
| Loft, degree 6 by 1, 7 by 2 poles | 90 | 0.62 to 0.80 ms | 0.35 to 0.45 ms | 0.30 to 0.38 ms |
| The same two, one piece for each knot span | 80, 60 | | 0.69 to 0.89, 0.27 to 0.35 ms | |
| Wave, degree 3 by 3, 5 by 5 spans, one piece | 100 | 4.9 ms (four pieces) | 0.29 ms | 0.24 ms |
| Wave, 20 by 20 spans, one piece | 400 | 62.4 ms (four pieces) | 1.24 ms | 0.90 ms |
| Wave, 50 by 50 spans, one piece | 1,000 | | 3.65 ms | 2.23 ms |

With one piece for each knot span the volume differs by less than 1e-15 of its value, and the area by less than 2e-8.
One piece is enough. The search for (u, v) takes most of the time.

### A.10 The last points

| Check | Result |
|---|---|
| A project with one imported mesh of 1,297,660 triangles (STL of 64,883,084 bytes): `import`, then `info` | saved, and opened again |
| The same with 1,396,120 triangles (69,806,084 bytes) | `import` ends with exit code 0 and `Wrote .. (1 body)`. `info` of this project: `This is not a BloodCAD project file`, exit code 1. **The work is lost** (D57) |
| Revolves of random outlines with a side on the axis, against `prim_revolve` | 1,699 bodies, 6,356 faces: 0 refused, 0 with another face count or order. Use of the volume limit 0.333, of the area limit 0.404. The points lie within 5.7e-14 mm of the box |
| Of the same set left out | 14 outlines that cross themselves, 287 with an arc whose circle reaches the axis |
| Face order of the box against `prim_box` | 6 of 6 planes |
| Copies of 13 bodies, turned and scaled by 1.5, and mirrored | 26 of 26: volume and area within 2e-15 of the factor, the neighbours agree, the mesh is closed |
| Side with a closed rational B-spline surface (tube, horn) | own volume within 9.9e-8 relative with one Gauss piece for each span. BREP curves in (u, v): 3.3e-5 mm with 32 pieces, 2.3e-6 to 3.4e-6 mm after doubling |
| 39 bodies in 3 formats (117 files: the 20 of A.6, the tube and horn cases, mirrored copies) read by our own readers | 117 of 117 exact again |
| Projection test on these 117 bodies | 528 of 528 faces. Worst distance 9.5e-12 mm. Every point converged |
| Projection test on the 34 samples | 229 of 229 faces. Worst distance 5.2e-8 mm |
| Largest step of u or v between two samples, all bodies | 0.018 of a period |
| FreeCAD reads the 117 files | 117 of 117: one valid closed solid with the right face count |
| `Volume` of FreeCAD within 1e-5 of the 117 | STEP 33 of 39, BREP 33 of 39, IGES 27 of 39. The others are the rational sides (up to 8.0e-3 in STEP and IGES, 2.9e-4 in BREP) and the ellipses in IGES (up to 3.3e-4) |
| Volume of the FreeCAD mesh for 10 of these bodies in 3 formats, `tessellate(0.01)` | 8.3e-5 to 1.83e-3 too small. Largest use of the limit `area * 0.01` mm3: 0.500. At most 0.67 s each |
| The same with `tessellate(0.05)` and `area * 0.05` | the use reaches 1.03. So 0.05 is too coarse |
| `tessellate(0.001)` on the tube | no end after 3 minutes. The run was stopped |
