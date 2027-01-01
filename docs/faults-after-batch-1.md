# Faults found while fix batch 1 was built (2026-12-27)

Not in `docs/click-through.md` yet (that file is generated). Workers and reviewers reported these; none is fixed.
They go into fix batch 2 or later. "Proven" means a test, trace or script showed it; "read" means from the code only.

## Loss of work
- An open, changed sketch is lost at window close and in a crash (proven). In work on the sketch branch.

## Wrong body without a message
- Extrude of a plate with two round holes that touch at one point: open body, 80 open edges (proven).
- Extrude drops a hole that touches the wall from inside (proven).
- Loft: a hole that breaks an edge by 0.1 mm passes as a closed body with a tiny window; two holes that touch give an edge with four faces (proven).
- Loft from picked faces drops holes (`ses_make.blood:630`, read).
- A sketch point dragged until sides cross gives a wrong body (1000 for 2000 mm3, proven). A closed Spline that crosses itself is accepted.
- One pair of opposite corners joined (0 with 2 of four points): flat body of volume 0 (proven).
- Threaded rod, Bolt, Nut and Gridfinity with Result = Cut cut nothing.
- Combine with a hidden first body from the list: the result stays hidden, the visible box disappears (script in the tools hand-back).

## Tools that say nothing or the wrong thing
- Mirror, Row pattern, Shell with nothing selected: a click in the body list only selects; a click in the view starts the tool.
- No highlight under the pointer while Move, Turn, Scale or Place waits (`ses_input.blood:101`).
- Lock X/Y/Z do nothing on a Move step opened from the list (read). Panel title of Turn and Scale is "Move". "1 steps became one".
- Duplicate of a mesh over 1,000,000 triangles: Move opens on the original.
- A hole that touches the outline in a Loft sketch: refused with the wrong reason ("has 2 shapes").
- Drag of a bridge, and command 210 without a conflict, say nothing. A drag of two selected shapes where constraints hold one: the other moves alone.
- SVG import during a half-drawn path drops its points.
- Circle pattern angle limit is 1 to 360 (`doc.blood:244`). Corner radius above half a side crosses itself. Two Horizontals flatten a triangle.
- Print check shows red slivers on two trial parts.

## Undo and Redo
- `ses_arc.blood:371`: a refused corner radius clears Redo (proven). `ses_con_add` at the constraint limit adds an undo step (read).
- Full undo list: Cancel after the step's own sketch was open still costs one old state (`ses_accept.blood:167-192`); a step that a late result drops restores nothing (`ses_accept.blood:96-123`, `geo_doc.blood:150`).
- A refused axis lock (slow model, several bodies) also reverts a typed value or mouse movement (`ses_grab.blood:328-339`).

## Checks and documents
- `--geo-check` cannot write into a new folder (`geo_check.blood:367`).
- `tools/check/pass/gen/mkdoc.py:59`: the new assert also stops on a finding that a listed fault explains.
- The full-list undo test compares one value per state, not whole documents.
- `docs/app-spec.md` needs the new Esc steps in a sketch, the hidden-body message and the refused axis lock.
- File format: a build before these fixes opens new files without a message and ignores the Loft and Revolve marks and Scale X/Y/Z. Decide the format number before the first public release.

## Owner decisions (resolved 31 Dec, card t_aa7e9965)
Owner pick verbatim: "Slate neutral app-wide". One neutral slate behaviour app-wide, both rows closed.
- Startup theme: the program starts with Slate everywhere; `THM_DEFAULT` (`src/app/theme.blood`) and the `--shot` default stand with it. A saved theme still wins.
- Joined paths: two corners of one path joined through another shape stay a conflict; the old body is not built. Pinned by test in `src/doc/sk_tests.blood`.

## Reported during batch 2 (2026-12-28)

State: "open" unless a branch is named.

### Wrong body or wrong place
- Sweep on an open Extrude before the model is there stands in the wrong plane (`ses_sweep.blood:46`). In work: files branch, item 8a.
- Sweep on a face of a placed body stands in the air (`ses_sweep.blood:96`, `ses_place.blood:104`). In work: item 8b.
- A path or guide opened before the model shows at the first place (`ses_sketch.blood:209`). In work: item 8c.
- An outline drawn exactly twice fills its holes (12000 for 11218.583 mm³).
- About 4 % of right Lofts with holes carry a zero-area fold from the boolean ("edge used twice").
- Finish sketch does not stop at two shapes in a Loft section.

### Undo and saved state
- Esc with an open edit during a replay, when the cache lost the state before the edit: the edit can stay without an undo point (`geo_cancel`, `geo_doc.blood:148`). Read in the code only; no test.
- A plain command such as Hide, between a waiting step and its late failure, costs one undo state at a full list.
- `ses_con_add` adds an undo step at the constraint limit (`ses_con.blood`).
- Undo with a half-drawn line drops its points and also takes back the last shape (read only).
- After Recover the sketch undo list is gone (by design since `04a45cd`: only what is drawn after the recovery can be undone).

### Tools that say nothing
- With an open sketch, the check mark of a step and the history marker do nothing and say nothing.
- A copy from Duplicate that stays on its original gets no "changes nothing" message.
- Another command (not OK) keeps the last good value of a field with an error without a word.
- Lock X/Y/Z on a reopened Move step only gives a message; option: the lock starts the move.
- "Use as" is missing for a reference body made from a Box.

### Window
- F23: a press from assistive tools on the text inside a button does nothing (macOS finds the text element; `pkg/ui/mac/a11y_mac.m:277`, `authority/picking.blood:87`). Planned: one element per button in Quiet stage 1.
- "Saved photo: PATH" is cut when the path is long.
- With "More tools for this" open, Tab to the next field loses the focus (read only).
- "Drop to bed" and "Lay flat" step names can repeat.
- `ses_make.blood:404`: a full stop is missing.
- F25 limit: a face under 2 points wide still gives the edge (accepted).
- F29 limit: a plane in front of a face is taken only at its outline.

### Checks and documents
- `docs/click-through.md` was made again on 2026-12-28 from a full run. F34 is fixed, and its row does not name "Move face" any more.
- `docs/app-spec.md` lacks the tools-branch behaviours (view turn, axis message, Undo/Redo with an open tool, OK with a field error, "changes nothing", joined Save message, list click, hidden body); the rule near line 101 (an edge within 6 px wins) is not what the code does.
- `AGENTS.md` kernel map has no row for `src/kernel/meet.blood`, `shell_trace.blood`, `tools/check/pass`.
- The speed check fails on five replay lines when the machine load is high; one run on a quiet machine is owed.

## Reported in the last rounds of batch 2 (2026-12-28, later)

### Fixed since the list above
- Lines "Esc with an open edit during a replay" and "A plain command ... costs one undo state": fixed (`b8930dc`, `95de481`): Esc gives back the undo and redo lists exactly.
- The check mark of a step beside an open sketch works now. The history marker is still silent there.
- The three Sweep and path faults on placed bodies (items 8a, 8b, 8c), the outline-twice Sweep rule for a new step from an older Extrude, and the `meet.blood` budget are fixed.

### Open: placed bodies while an update waits
- Other tools read the shown place of a body while an update waits, after Undo or Redo of a placement; `Doc.settle` can then write a wrong Move step. Places: `ses_curve.blood:152`, `ses_live.blood:726, 1060`, `ses_make.blood:220, 334`, `ses_place.blood:112, 131, 164, 301`, `ses_planes.blood:270`. Read in the code; not traced.
- A step on a face of a placed body, opened again from the list, Result New body: the body jumps once to the first place of the body (x 4 to 14, not 104 to 114). One fix was tried and reverted (`a44dfc7`).
- A sketch on a face that is opened while an update moves the body shows at the old place until it closes. The step is right.
- A Sweep or Loft started from a selected face while an update changes that body takes the old outline (z 20, not 33).
- Editing the sketch of an existing step during an update does not follow its face.

### Open: undo and saved state
- Save with a failed step below an open tool, then Cancel of the tool: the project says "saved", but the file still has the failed step.
- Hide a body while the sketch of a changed step is open, then Finish sketch and Cancel: Cancel takes back the Hide, and the step's edit stays.
- A named value or a rename, changed while the sketch of a step that is not kept yet is open, can make a later Cancel leave that step (read only).
- `geo_good_sketch` checks step ids, not the plane or body of a new sketch: after Esc a new sketch could point at a plane that only the update had (not confirmed).
- `geo_good_has` returns false whenever `good_undo.rest` is not empty: a step dropped from mid-history, then Esc in a sketch, may drop the held edit (not confirmed).

### Open: bodies
- Loft between a round and a square outline: the volume depends on how the ring is given, up to 6 %.
- A closed sweep path that crosses itself is not checked. Bin pockets ignore holes in a pocket outline.
- Drop to bed on a reference body leaves a failing step and says nothing.
- A new step refuses an outline with a spike of no width through another side, although the older body was right.
- A Revolve of 90 degrees whose two round holes touch takes 1.4 to 1.7 s.
- Cut with a rod or bolt has no fit clearance; Nut + Cut has no hex pocket.
- Sketch: a Distance value can make a rounded outline cross itself (Finish says it); two Horizontals flatten a triangle; Vertical on an exactly level side is a conflict.

### Open: window and messages
- `shell.blood:453, 469` replaces the reason for a refused named value with "check the expression".
- While the path of a Sweep is drawn, the picture of the profile uses the older rule (the finished step is right).
- The first push after Undo with 100 redo states of 400 steps and 10 shapes each takes 38.6 ms in the window.

### Decisions that wait for the first public release
- `DOC_FORMAT` stays 2. An older build does not know `Sketch.rule` and `ref_steps`; if it opens and saves a new project it drops them, and a hole that touches the wall comes back filled (with a note). Not verified that the older build skips unknown keys. Raise the format number before the release. *(Resolved 2027-01-01, t_e8430ce2: the owner picked 1; pre-release files stamped 2 open leniently — see docs/app-spec.md.)*
- A hole that breaks through the wall by more than 0.00001 mm is joined to the outline, not cut, without a note (the documented sketch rule).

### Tests
- In `doc_meet_tests.blood` and `doc_w4_tests.blood` the "older body" comes from today's code in old mode, not from the older program. The proof against the older program is `--exact-check --old` and the random comparisons.
- No test shows that an old step's edit, recovered unchanged, keeps no mark.
- No test changes `nozzle` through a printer with another nozzle.

## After the last merge of batch 2 (main `00bbd7a`, 2026-12-28)

53 of 63 faults of `docs/click-through.md` are closed: 51 with this merge, then F11 (small wins) and F26 (Quiet stage 1). Open: F27, F45, F46, F47, F58, F59, F62 (layout, with Quiet), F44 and F61 (size labels in a sketch, with Quiet), F23 (one element per button: Quiet stage 1 has the first one, and a press in a live window must prove it).

Fixed by the last merge, from the lists above: the New body jump on a face of a placed body (`0da86db`); a sketch on a face that an update moves (`4f9b152`); the sketch of an existing step during an update (test in `2ace3ff`); Cancel in the update box beside a held edit (`d930e2b`). The speed check ran on a quiet machine: 0 failed.

Minor points of the last review, open:
- Recover brings back a pocket or a Loft guide that was deleted on purpose (`ses_sketch.blood:1309-1312`, `ses_kept_state`): return `.None` when `k.pockets || k.stage == SES_STAGE_GUIDE`.
- Recover of a sketch whose shapes were all deleted brings the last shapes back, and the message only says "Recovered unsaved work" (`shell_files.blood:300`).
- A click on the bed with an opened old step drops the whole placement of its body, rotation included (`ses_live.blood:443-452`). Cancel and Undo restore it.
- A sketch whose face is gone or not flat jumps to the plane from its opening without a word (`ses_sketch.blood:271-273`).
- `shell_w3_lies` checks only the normal distance and the z axis; `0da86db` has no test for Cylinder, Cone, Sphere, Ring, Threaded rod.
- Reverted fix `6e37e35` (a body at the first place when another tool starts while the model updates): take it again as its own item, with the checks on the present main.
- A new Box on a face of a placed block, while an update waits after Undo of a Place: the undone place comes back as a Move step.
- Add section on a Loft whose last section came with an update that Esc stops: leaving the empty sketch can lose that section (read only).
- `docs/click-through.md` was made again on 2026-12-28 from a full run with `--shots`. `mkdoc.py` refuses a run that is not whole or that is older than the program.
- `docs/app-spec.md` lacks three behaviours of the last tools round: Esc stops the update that runs before anything else; printer and material are a setting of the project, not a step (Undo keeps them); a new sketch goes along with its face or plane. It also lacks the tools-branch behaviours listed further up.
- Fixed in tests and traces, not yet seen in the live window: F5, F48, F22 (the macOS Save panel), F6, F15, the view jump, Cancel in the update box, Esc that stops an update.

## Owner's requests of 2026-12-28 (after the first cut, after the public repository and the sharing)

In the owner's order of work: first cut done, public git, sharing, then these.
- Settings: a settings window, and control styles the user can choose. The touch pad is reversed now. Pinch to zoom, two fingers up and down, and hotkeys that the user can set.
- The "Value" field in the lower right corner (the named-value row, `shell.blood:1857`): nobody knows what it is. It needs a label, help and a hint for what to type.
- Millimetres, not inches (find where the owner sees inches; the program's unit is mm).
- A better view cube that can look Normal to a plane or face.
- More maker tools. The owner names: picture to Gridfinity cutouts, 3D scan mesh to solid, reverse engineering, mesh bump mapping, automatic supports made of wedges. A search of the old Bendwright chats for the full list runs.
- Imported assemblies: one node that moves as one (a group).
- Parametric design "like other CAD programs" (owner, 2026-12-28). The parts exist (steps that replay, named values with expressions, sketch dimensions and constraints) but the window hides them: the named values are an unnamed row in a corner. Wanted: a Parameters table with names, expressions, results and units; a step list that reads as a feature tree (double-click a step to edit it, drag to reorder, roll back); dimensions on the sketch that show and take names; a mark on a size field that a name drives; a list of where a name is used; a clear message when a change breaks a later step.
- Builds for all major operating systems, and "fast speed on even an ipad 6" (owner, 2026-12-28). The iPad 6 (2018) has an A10 chip, 2 GB of memory and no mouse by default. Blood 0.0.23 documents macOS arm64, Linux x86-64 and arm64, Windows x86-64 (experimental), Wasm, and an iOS surface in the `ui` package. Needs: the geometry process and the render threads within 2 GB; touch gestures as first-class input (this joins the control-styles request); the software rasterizer and the path tracer measured on a 2-core-fast chip; file access through the system picker; a memory and speed budget in the checks.
- Pen and stylus support; small fold phones; a web version "eventually" (owner, 2026-12-28). Pen: pressure and tilt are of little use in CAD; hover (a preview before the touch), palm rejection, the barrel button as the second button, and a precise tip for sketch points are. Fold phones: two window sizes that change while the program runs (about 370 pt wide closed, about 700 pt open); the layout must reflow without a restart and keep the open tool. Web: Blood builds Wasm with one thread only, so the geometry cannot run beside the window and the path tracer has one core; files come through the browser's picker; no install. The product rule stays: no cloud, no accounts, no telemetry (a web version is a static page that runs on the user's machine).

## After small wins, round 4 (2026-12-28)

One Minor of the last review is open:
- `shell_pointer_out` (`src/app/shell.blood`): a drag ends when one sample is exactly the window point (-1, -1). Rare on macOS. On Windows at 100 % scale a captured drag reports whole pixels, so the corner can be hit. On Linux (X11) the host sends that point for an ungrab whatever the button state. Needs a "left, no button" flag from the `ui` package before the Windows and Linux builds.

## After the open Minors (2026-12-29)

62 of 63 faults of `docs/click-through.md` are closed. Open: F23 (one element per button; a press in a live window must prove it).

Fixed, from the lists above:

| What | Commit |
|---|---|
| F27, F44, F45, F46, F47, F58, F59, F61, F62 | `52f4d9b`, `f8e39c7`, `b41c523`, `9066b82`, `29c3d45`, `039eedc`, `0ed6472`, `40a4385`, `607d8fa` |
| Save photo directly after a change of the view wrote the old view. It says "The photo is not ready yet" now | `551739b` |
| Photo mode on a very slow machine: the first guess of the step time comes from the preview, not from a limit of 120 ms | `f6f1fcb` |
| The bench sums leave out the time that the Mac slept | `8548783` |
| The recovery copy missed later sizes of a long drag. It also missed a second placement with the open tool, and each name, colour or eye while the undo list was full | `8bd1b03` |
| An axis lock with a typed number replayed twice. The test helper `ses_lv_lock` hid a lock that does not replay | `43e88f5`, `da67c96` |
| A late "cannot work" of a pull bound the hand of a new press | `2dda72b` |
| Undo while the button holds a shape of a sketch. A started line or shape is what Undo takes back first, and not the finished shape before it too | `ee9c30b`, `2f8685e` |
| A test of a small model at 100000.003 mm: no shadow on its own flat face | `1dab66a` |
| A project file that leaves out sizes stopped the program. It opens with the standard values, and the message names the steps | `3d7f442`, `054f921` |

Seen on the way or found in the review of it, and fixed:

| What | Commit |
|---|---|
| A start with such a repaired project did not offer the work that a crashed window left. The repair counted as a change of the person. It does not now: no star, no question, no recovery copy | `8d46d6e` |
| Undo with an unfinished sketch line took all its points, and Redo did not bring them back. Undo takes one point now, as `Backspace` does, and Redo puts it back. The points that Redo can bring back count as unsaved work, and the recovery copy holds them | `3ec06f9` |
| In the smallest window (1000 x 640) a long message lost its end, and each message showed for 2.5 s. A long one has more lines now and stays as long as it takes to read (2.5 to 12 s) | `5a2563e` |
| A path without spaces that is wider than a line still lost the name of the file. The folders in its middle give way now | `2fddbc5` |
| Five scripts of `tools/check/pass` were right only at 1280 x 800. `--strict` ends with 0 not explained in both sizes now | `e798316` |

## After the save of large projects (2026-12-29)

Open:
- The window still closes at once when BloodCAD cannot keep the changes for the next start (the mark RECOVERY OFF). `shell_may_close` (`src/app/shell_files.blood`) asks "Save changes?" then and has its tests, but the loop `shell_live` does not call it yet. The worker who owns the loop adds the call, with a test of the loop.
- A mesh far from the origin can lose triangles when its project opens again (older fault, proven). The `.stl` form of a mesh that is not baked has single precision: at 100 m two points closer than 0.008 mm can become one point, at 1 km points closer than 0.06 mm. A ball of 0.1 mm at 900 m on each axis keeps 32 of 224 triangles. A baked mesh (`.bwm`) keeps all. A mesh from an STL file loses nothing more: its points have single precision already.
