# Click-through of the window

Two passes drove the commands and wrote down what a person would see:

- Live pass, on 2026-12-27: a test copy of the program (commit 3f214aa) in a real window, with its own home folder.
- Trace pass, first on 2026-12-27 and again on 2026-12-29: the program of commit 2ed9300, without a window. Scripts go
  through the real session and window code. After every action the program writes one line with all that the window
  shows (`--trace FILE`).

## Result

**63 faults were found, and 63 of them are fixed.** A fault is "fixed" when each of its scripts shows, in the last trace pass,
that the program does what it should. One fault has no such script, F23 (the press of a button by an assistive tool). It is
fixed, proven in a live window where every button answers (`docs/handoff/f23-live-evidence.md`).

| Weight | Found | Fixed | Open |
|---|---|---|---|
| Blocker | 4 | 4 | 0 |
| Major | 20 | 20 | 0 |
| Minor | 39 | 39 | 0 |

| State | Commands |
|---|---|
| pass: no fault was found | 40 |
| fixed: it had faults, and all of them are fixed | 122 |
| FAULT: a fault is open, the worst one is a Blocker | 0 |
| FAULT, the worst one is Major | 0 |
| FAULT, the worst one is Minor | 0 |
| not reachable without a window | 2 |
| all | 164 |

What works in all 2544 runs:

- There is no trap, and every body that a step makes is closed.
- Cancel, Undo and Redo bring back the exact state.
- Save and Open give the same document. STL, 3MF, STEP, IGES and BREP files come back with the same volume (within 0.05 %).
- All drawing tools work, also on a face in Front, Right, Top and Iso. Each of the 13 constraints works.
- Only the button of the present view is lit. Eight presses of Persp/Flat give the exact earlier view.

## Run it again

```sh
blood build bw.main -o out/bloodcad_next --release
tools/check/pass/run.sh                     # every command, 3 to 6 minutes (twice that with --shots)
tools/check/pass/run.sh change:22 --shots   # one command, with its pictures
tools/check/pass/run.sh --strict            # the gate for a change: every finding needs a reason
tools/check/pass/run.sh faults              # which faults of the table are still there, 1 minute
tools/check/pass/run.sh faults --expect-gone 12,13   # the gate for a fix: these two are fixed, all others are still there
tools/check/pass/run.sh --strict --shots --expect-gone LIST   # all of it: the run that this document is made from
python3 -B tools/check/pass/test_pass.py    # the tests of the runner, 20 seconds
```

| Exit code | Meaning |
|---|---|
| 0 | The run is complete. Without a gate it says nothing about the findings |
| 1 | A gate does not hold: `--strict` has a finding without a reason, or `--expect-gone` finds another list of faults |
| 2 | The run is not valid: nothing ran, the program stopped in a script, a script could not do an action, or a picture failed |

`out/pass/findings.txt` has the places to look at and the reason of each one, `summary.txt` the states, `texts.txt` every
hint and message, `shots/` the pictures. The traces are `out/pass/GROUP_COMMAND_NAME.jsonl`. `SIZE=1000x640` runs the smallest
window (`--strict` holds in both sizes), `LAYOUT=` the top bar without the room for the macOS buttons.

Each script of `tools/check/pass/faults.txt` has two expressions. The first one is true while the program has the fault.
`fixed` is true only when the program does what the column "What should happen" says. So a fault can be gone and not
fixed; the gate refuses that. A script with an action that could not run is not fixed either (a line `misses` names the
exceptions). 1 fault has a question there, because no trace can show it: F23.
Look at it by hand: `--expect-gone` cannot hold when it names it. The LIST of the faults that are fixed today:

```
1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,47,48,49,50,51,52,53,54,55,56,57,58,59,60,61,62,63
```

A script changes files only in the folder of its trace and below, whatever way it takes. It never changes `.bloodcad` or
`.bendwright`, the folders where the program keeps its unsaved work. An action that is refused says so in `miss`.

To change a row of the table, change `tools/check/pass/gen/flist.py`. Then run `mkfaults.py`, the pass with everything, and
`mkdoc.py`. Nobody writes "fixed" by hand: it comes from that run. `mkdoc.py` refuses a run that was not the whole one, a run
with source or scripts that are in no commit, and one that is older than the program or a script.

Today 2476 of 2544 runs have no finding, and 29 were skipped: they press the button of a command that has none on the screen.
The other 39 have 41 findings. 0 of them come from an open fault of the table. 41 are no fault
(the lines `right` of `faults.txt`):

- a second press of Extrude or Revolve keeps the tool
- the copy starts on the body and Move is open
- Align puts two equal boxes in one place
- a bolt of 1 m does not fit the view
- the long file name of the test
- Select is on already in a new document, and the hint says where to start
- Enter has nothing to keep: a second Enter after a step must not bring a message, and no OK button shows
- Esc has nothing to close: a person presses it more than once to be sure
- a new document shows the whole bed already, as Fit does
- a new document is in the Iso view already, and its button is lit
- only the box of a slow model has the button, so a person cannot press it here
- only a row of the recent projects starts it, so a person cannot press it here
- only the question about unsaved work has the button, so a person cannot press it here
- a question for the owner: must the selected face go to the bed?

## Faults found

The worst fault is first. Only F63 stands at the end: it was found when the numbers were in use. The row of a fixed fault
tells what was wrong, and its lines of code are those of the day when it was found. "Steps" is the script
for `--trace FILE --mac --run "STEPS"`; the head of `src/app/shell_trace.blood` explains the actions. A script that saves
a file needs a FILE in `out/pass`. All 276 scripts that prove a fault are in `tools/check/pass/faults.txt`, under the same
number. "Seen" says where: in the live window, in the trace, or in a picture (`--shot`).

| # | Weight | State | Where | Steps | What happens | What should happen | Cause | Fix | Seen |
|---|---|---|---|---|---|---|---|---|---|
| F1 | Blocker | fixed | Sketch: Esc or Cancel with shapes drawn | `2,at:-:-45:-45:0,60,pull:-:-10:-10:0:10:10:0,key:esc,look,110` | One Esc drops every drawn shape and closes the sketch. No question, no message. Undo then says "Nothing to undo". The changes to an old sketch are lost in the same way. | The program asks before it drops drawn shapes, or Undo brings them back. | `src/app/ses_sketch.blood:462-486` (`ses_sketch_cancel`): with nothing half drawn it leaves the sketch at once, and the undo list of the sketch goes with it | Ask "Drop the sketch?" when it has changes, or make the dropped sketch an undo point | trace |
| F2 | Blocker | fixed | Loft: a hole or a second shape in a section | `150,60,pull:-:-20:-20:0:20:20:0,pull:-:-10:-10:0:10:10:0,67,60,pull:-:-15:-15:20:15:15:20,pull:-:-7:-7:20:7:7:20,67,113` | The body is solid: 24667 mm3, the same as without the holes. No message. The hint said "Draw more shapes (a shape inside another makes a hole)". | The program says that a section takes one closed shape (the design has one loop for each section) and its hint offers no hole, or the loft has the hole (18827 mm3). Extrude, Revolve and Sweep keep holes. | `src/doc/docops_shape.blood:35-39` (`dsh_section`) takes `profs[0].loops[0]` and says nothing about the rest; the hint is in `src/app/ses_sketch.blood:872` (`ses_sketch_hint`) | Stop at Finish with "A loft section takes one closed shape", and leave that hint out in Loft | trace |
| F3 | Blocker | fixed | Revolve: less than 360 deg, shape on the left of the axis | `2,at:-:-60:-60:0,60,pull:-:-20:10:0:-10:20:0,67,21,set:Angle:90,113` | The turn starts on the other side of the axis: the body stands at x 0..20, the shape is at x -20..-10. | The body starts at the drawn shape. | `src/doc/doc.blood:1022-1037` (`doc_revolve`): `flip` mirrors the profile to the near side, but the start of the turn stays where it was | Turn the frame of the revolve by 180 deg about its axis when `flip` is true | trace |
| F4 | Blocker | fixed | Sketch: Horizontal and Vertical on one side | `2,at:-:-45:-45:0,65,at:-:-10:-10:0,at:-:20:-6:0,at:-:15:20:0,at:-:-12:18:0,113,66,at:-:5:-8:0,222,223,look,67,113` | The side gets the length 0 and the part another form: 3680 mm3 in place of 7730 mm3. No message, and the sketch shows no conflict. | The second constraint does not agree with the first, and the program says so, as for other conflicts. | `src/doc/sk_solve.blood:225` (`sks_errors`) and `:613` (`sks_solve`) accept a side of length 0; `src/app/ses_con.blood:423-449` (`ses_con_add`) does not look at it | Treat a side that shrinks to less than 0.01 mm as a conflict and take the constraint back | trace |
| F5 | Major | fixed | Save, Save as, then Export | `10,113,do:102` | The panel gets the name `part.bloodcad` and the ending `bloodcad`, and macOS adds the ending again: `part.bloodcad.bloodcad` on the disk and in the title. Export then offers `part.bloodcad.stl`. BREP is asked for in the same way (not tried live). | The file is `part.bloodcad`. Export offers `part.stl`. | `src/app/shell.blood:2323-2329` (`shell_default_name`) and `:2348-2357` (`shell_ask_save`). The `ui` package makes a file type from each ending (`pkg/ui/desktop/mac/desktop_mac.m:100, 721`), and macOS does not know these three | Give the panel the name without its ending for `bloodcad`, `bwproj` and `brep` | live, trace |
| F6 | Major | fixed | New, Open, Example with changes that are not saved | `10,113,press:100,seen,look` | The first press shows nothing. "Save changes?" shows only with the next event. A move of the pointer is enough; a hand that rests sees nothing and presses again. Cmd+N, Cmd+O and the command list do the same. A selected body does not matter. | The question shows at the first press. | `src/app/shell.blood:3014-3022` (`shell_live`): the frame is drawn, then `shell_take_request` (`:515-529`) sets the question, and nothing asks for a new frame | In `shell_live` set `changed` when `s.confirm` changed. Do the same in `sht_turn_one` (`src/app/shell_trace.blood`): the trace has its own copy of this loop | live, trace |
| F7 | Major | fixed | Box, Cylinder, Sphere, Cone, Ring: a second shape | `10,113,10,113` | The new shape stands at the origin, inside the last body. Two boxes show as one. | It stands beside what is there, as the Maker parts do. | `src/app/ses_live.blood:309-310` (`ses_start_shape`): `ses_place_right` runs only when the shape is not a primitive | Call `ses_place_right` for a primitive too when no flat face is selected | live, trace |
| F8 | Major | fixed | Box, Cylinder, Sphere, Cone, Ring on a face: Result = Cut | `10,113,at:-:0:0:20,10,set:Width:10,set:Depth:10,set:Height:5,way:Result:Cut,113` | Nothing is cut: 24000 mm3. The step stays in the list and nothing is said. | A pocket of 10 x 10 x 5 mm (23500 mm3 are left), as Extrude does with Cut. | `src/app/ses_live.blood:270-274` (`ses_place_on`): the shape stands outside of the face. Extrude turns for Cut (`src/app/ses_grab.blood:340-341`), a primitive does not | Turn the shape into the body for Cut and Keep overlap | trace |
| F9 | Major | fixed | 15 tools with several bodies selected | `10,113,10,at:-:60:0:0,113,114,twice:0:0:20,twice:60:0:20:s,25,113` | The tool changes the first body only. Both stay highlighted and nothing is said. It is so in Shell, Grow/Shrink, Mirror, Row pattern, Circle pattern, Split, Drop to bed, Lay flat, Duplicate, Taper, Separate, Patch, Place and Bake. Combine takes two of three. | The tool changes every selected body, or it says that it takes one. Move, Turn, Scale, Hide, Group, Reference, Undo placement and Delete take all. | These tools ask `ses_target` (`src/app/ses_live.blood:564`), which gives one body. Combine: `src/app/ses_live.blood:755-760` takes the first two | Say "This tool takes one body: Box 1" when more are selected, or make one step for each body | trace |
| F10 | Major | fixed | A second press on the button of the open tool | `10,113,at:-:0:0:20,25,25,look` | The step is kept and the tool starts again on its result: a second Box, a second Mirror, the copies of a pattern again. Round edge, Chamfer, Shell, Separate and Magnet pocket end with an error. 37 tools do it. | The tool stays open as it is. Extrude, Revolve, Move, Turn, Scale and Place do so, and the app spec says that another tool accepts the open one. | `src/app/ses_live.blood:669-681` (`ses_start_tool`) calls `ses_accept` and does not test for the tool that is open | Return at the top of `ses_start_tool` when a step is live and `s.tool == cmd`. Three starts are in other places: Duplicate (`ses_duplicate`, it opens Move), Plane and Axis (`ses_start_frame`), and the Top, Front and Side plane, which open the tool Plane | trace |
| F11 | Major | fixed | Sketch: the view | `2,at:-:-45:-45:0,look,114,look` | The view stays as it is, so a new sketch on the bed is drawn in Iso, at an angle. | The view turns to look straight at the plane and comes back after Finish or Cancel. | `src/app/ses_sketch.blood:112-119` (`ses_sketch_enter`) does not touch `s.cam` | Turn the camera in `ses_sketch_enter`, keep the old one and give it back when the sketch closes. Fix F12 first: Extrude starts in this view | live, trace |
| F12 | Major | fixed | Extrude, Push/Pull, Move, Move face, the plane tools: a movement in line with the eye | `10,113,125,at:-:0:0:20,22,arrow:10,look` | The arrow is there, but a drag on it changes nothing and nothing is said. It is so in Top, Front and Right on the face that looks at you. Move with the axis locked that points at you does nothing too (Z in Top, Y in Front). | A drag up pulls and a drag down pushes, or a message says "Turn the view to drag the arrow". | `src/app/ses_grab.blood:211-218` (`ses_along_axis`): an axis that is shorter than 1 pt on the screen gives 0. The arrows and Move with a locked axis use it | Use the movement up and down on the screen, in the scale of the view, when the axis points at the eye | trace |
| F13 | Major | fixed | Front and Right: a click beside the model with Box or a Maker part | `10,113,114,121,10,at:-:45:0:10` | The shape goes 470 mm away, to the place of the eye, and is off the screen. In the flat projection nothing happens. Nothing is said in both. | The shape stays, with a message as in 3D curve: "The work plane is not under the pointer. Turn the view, or select a plane first". | `src/app/ses_live.blood:333-341` (`ses_click_place`): `rs_ray_plane` accepts a bed that is seen from its edge | Refuse the click with that message when the ray meets the bed at less than 2 deg | trace |
| F14 | Major | fixed | Sketch, Loft, Sweep, Loft guide: the plane is seen from its edge | `121,128,150,60,pull:-:-10:0:5:10:0:15,look,pull:-:-10:-10:0:10:10:0,look` | In Front and Right, Loft and Sweep open their sketch on the bed at once, and Sketch does it after a click beside the model. In Top, the path of a Sweep and the guide of a Loft stand upright. A drag or a click draws nothing then, and nothing is said. In perspective the shape gets its first corner and never its second, and three clicks for a path in Top make a sweep 470 mm high. | The view turns to the plane, or the program says that this view cannot draw on it. | `src/app/ses_make.blood:663` (`ses_loft_start`), `src/app/ses_sweep.blood:62` (`ses_sweep_start`) and `src/app/ses_sketch.blood:177-196` (`ses_sketch_pick_plane`) do not look at the view; `src/app/ses_sweep.blood:33-36` (`ses_best_side`) takes the better one of two upright planes, and in Top both are seen from the edge | Turn the view to the plane (F11); then this is gone too | trace |
| F15 | Major | fixed | A click in a number field of the panel | `10,field:Width,type:55,key:enter` | The click puts the caret behind the old number. The typed digits join it: 4055 mm. | The click selects the whole number, so that the typed one replaces it. Tab does so today. | `src/app/shell.blood:1642-1657` (`shell_draw_field`) has no action for the focus; only `FieldTab` (`:658-663`) calls `select_all` | Select the whole text when a number field gets the focus | trace |
| F16 | Major | fixed | Duplicate, then Esc | `10,113,115,key:esc,look` | The copy stays exactly on the original. The window shows one body, the list has two. | Esc takes the copy back (the app spec: Cancel undoes the tool), or the copy starts beside the original. | `src/app/ses_live.blood:883-899` (`ses_duplicate`): the copy has its own undo point, and Cancel takes back only the Move that starts after it | Let Cancel of this Move undo the copy too | trace |
| F17 | Major | fixed | Fill space: a body without a closed space | `10,113,114,165,at:-:0:0:20,113` | Fill makes a full copy of the body in the same place: 2 bodies, 48000 mm3 in all. An export has both. | The message that is there for it: "There is no closed space behind this point". | `src/app/ses_make.blood:130-166` (`ses_fill_point`) takes the inside of one body as its last choice. That is right for bodies that meet, and gives a copy for a body alone | Refuse the point when the result is the whole body | trace |
| F18 | Major | fixed | Sketch: Line path with lines that cross | `2,at:-:-45:-45:0,65,at:-:-10:-10:0,at:-:10:10:0,at:-:10:-10:0,at:-:-10:10:0,113,look` | Enter drops all the points. Nothing is drawn and nothing is said. | The points stay, with a message: "The lines cross. Move a point first". | `src/app/ses_sketch.blood:488-496` (`ses_add_shape`) clears the points before `sk_valid` refuses the shape | Call `sk_valid` first; when it fails keep the points and say why | trace |
| F19 | Major | fixed | Revolve: the direction of a part of a turn | `2,at:-:-60:-60:0,60,pull:-:10:10:0:20:20:0,67,21,set:Angle:90,113` | The turn always goes down: the body stands under the bed (z -20..0), and on a face it goes into the body. There is no Flip direction, and Angle refuses a number below 1. | On the bed the turn goes up. A Flip direction or a negative angle turns the other way. | `src/doc/doc.blood:222` (`feat_slots`: Angle from 1 to 360); Revolve has no flag for it | Accept -360 to 360, and start up from the bed and out of a face | trace |
| F20 | Major | fixed | Scale: Lock X, Lock Y, Lock Z | `10,113,33,70,key:2,key:enter` | The lock does nothing: with X the body still grows on all three axes (192000 mm3). The panel shows the three buttons. | Scale along one axis, or no lock buttons in Scale. | `src/app/ses_grab.blood:304-324` (`ses_lock_axis`) keeps the axis, but a Move step has one number for the scale | Leave the three buttons out of Scale and say "Scale works on all axes" | trace |
| F21 | Major | fixed | Sew surfaces: two open surfaces of two files | `i:out/pass/in/left.stl,i:out/pass/in/right.stl,175,set:Move X:-10,113,114,163,look` | Open surfaces come in as reference bodies. Move refuses them. When Place has moved one, Sew does not start: "Placement of right: This is a reference body. A step cannot change it." Two halves in one file sew correctly. | Sew takes the two surfaces where they stand. | `src/app/ses_place.blood:104-120` (`ses_settle_for`) writes a Move step for a placed body, and `src/doc/doc.blood:1873-1877` refuses a step on a reference body | Let Sew read the place of a reference body and make no Move step | trace |
| F22 | Major | fixed | Save photo: project without a file, program started from the Finder | `10,113,141,wait:3000,do:142,look` | The photo goes to the working folder without a question: "Saved photo: bloodcad-photo-1.png". For a program from the Finder this folder is `/`: "Could not save the photo: bloodcad-photo-1.png cannot be written" (tested in the trace with this folder, not in a live window). | The photo goes to a folder that a person knows, or the program asks where. | `src/app/shell.blood:2550-2570` (`shell_photo_save`) writes to the working folder (`:2979`, `PWD`), which is `/` for a program from the Finder | Open the Save panel when the project has no file | trace |
| F23 | Major | open | Every button, for assistive tools (AXPress) | `10,113,voice:125,look` | The live pass: AXPress on Front, Commands and Print check does nothing. The same event works in the trace. | The press runs the button. VoiceOver needs it. | Not found. The way is `pkg/ui/mac/a11y_mac.m:269`, `pkg/ui/mac/shell_mac.m:980`, `pkg/ui/window/core.blood:510`, `pkg/ui/step.blood:4226`. The numbers agree and the last part works, so the event is lost before the event list | Log the event in a live window at `shell_mac.m:980` to see where it stops | live |
| F24 | Minor | fixed | Fit, and the view after Open and Recover | `10,113,120,look` | A box of 40 x 30 x 20 mm fills the view (distance 134 mm; a new window has 470 mm). The bed is mostly off the screen. | Some of the bed stays in sight, as in a new document. | `src/app/ses_cmds.blood:250-261` (`ses_fit`) frames the bodies only; it takes the bed only when there is no body | Frame the bodies with about 100 mm of bed around them | live, trace |
| F25 | Minor | fixed | Select and Tilt face: a click on a narrow face | `10,set:Height:5,113,114,at:-:0:-15:2.5,look` | A click in the middle of the side of a 5 mm plate takes an edge, never the face, and Push/Pull then asks for a face again. In a new window it is so for each face of less than about 8 mm (11 mm in the smallest window). Tilt does nothing. It works after a zoom, or when Push/Pull, Hole or Sketch starts first. | The click takes the face that is under the pointer. The app spec (line 101) gives an edge 6 px. | `src/app/ses_core.blood:201` (`ses_pick_any`): an edge within 9 pt wins, so a face under 18 pt on the screen has no free point. Tilt: `src/app/ses_make.blood:394-395` | Limit the distance to a quarter of the width that the face has on the screen | trace |
| F26 | Minor | fixed | Top bar in the macOS window: no tips | `10,113,hover:100,look` | No button of the top bar shows a tip. New, Open, Save, Import, Undo, Redo, Fit and the two zoom buttons are symbols only, so nothing names them. In the plain layout the tips show. | "New (Cmd+N)" shows under the button. | `src/app/shell.blood:918` (`shell_top_id`) names `root/top/b`, but on macOS the row is in `topc` (`:1124-1142`), so `shell_hover_tip` (`:2241-2281`) finds no button | Use the id with `topc` when `s.chrome_left > 0` | trace |
| F27 | Minor | fixed | The hint in the view is cut | `10,113,at:-:0:0:20,182,look` | At 1280 wide 85 characters fit. Six hints are longer: Unfold (128), Open line and Spline (123), Loft guide (104), a selected edge (92), Photo mode (88). At 1000 wide 38 fit, so most hints are cut. The status line there cuts the long hints too, and the end of the size of a body with a long name. | Each hint is whole, on two lines when it must be. | `src/app/ses_scene.blood:500-509` (`ses_hud`) cuts the hint to one line (`ses_cut`); the status line: `src/app/shell.blood:1862, 1873` (`shell_draw_status`) | Break the hint into two lines and keep each hint under 76 characters: two lines of 38 in the smallest window. `sht_hint_room` (`src/app/shell_trace.blood`) has the same sum for the trace: change it too | trace |
| F28 | Minor | fixed | "Unsaved work found" for an empty document | `131,tap:PLA,tap:ABS,look` | Another printer or material in Print check marks an empty document as changed. A copy is written, and the next start asks about it. | No question when the document has no step, no named value and no file, and Undo and Redo bring none back. (Steps that were deleted or undone are work: the question comes, and the copy holds them.) | `src/app/shell_files.blood:125-139` (`shell_journal_due`) asks only for `doc.dirty`, and so does the end of the loop (`src/app/shell.blood:3080`); `src/app/shell_old.blood:75-83` (`shell_offer_left`) offers every copy | Write no copy, and offer none, for a document without a step and without a file | live, trace |
| F29 | Minor | fixed | Sketch on a plane: a click near an edge of a body | `10,113,at:-:0:0:20,167,113,114,2,at:-:0:0:30,look` | The sketch opens on the bed, not on the plane at z 30. Nothing is said. | It opens on the plane that is under the pointer. | `src/app/ses_planes.blood:110-118` (`ses_pick_shown`): an edge within 9 pt comes first, and `src/app/ses_sketch.blood:177-196` (`ses_sketch_pick_plane`) then finds no plane | Leave edges out when Sketch asks for a plane | trace |
| F30 | Minor | fixed | Sketch: a click exactly on an outer edge | `10,113,114,2,at:-:0:15:20,look` | The sketch opens on the hidden back face. | It opens on a face that is in sight. | `src/app/ses_core.blood:116-135` (`ses_pick_face`) takes the first triangle that the ray meets, also one that looks away | Leave out faces that look away from the eye | trace |
| F31 | Minor | fixed | The command list (Cmd+K): an exact name | `10,113,key:k:c,type:Magnet,key:enter` | Another command runs: "Magnet" starts Magnet pocket, "Undo" starts Undo placement, "Circle" starts Circle pattern. | The command with exactly that name comes first. | `src/app/shell.blood:893-900` (`shell_matches`) keeps the order of the command table | Put an exact title first, then the titles that start with the text | trace |
| F32 | Minor | fixed | OK while a field shows an error | `10,set:Width:1e9,look,113` | The field says "Too large". OK closes the panel and keeps the last good size (40 mm). Nothing is said. | OK leaves the panel open and points at the field. | `src/app/ses_accept.blood:86-102` (`ses_ok`) does not look at the text errors in `s.live.errs` (`src/app/ses_panel.blood:369-401`, `ses_set_slot`) | Refuse OK while a field has an error | trace |
| F33 | Minor | fixed | Text in a sketch: letters outside of ASCII | `2,at:-:-45:-45:0,202,at:-:0:0:0,set:Text:été,look` | A letter that the font does not have becomes a "?" in the part. Nothing is said. | A message under the field: "The font has no é". | `src/doc/sk_text.blood:303-307` (`skt_code`) gives the code of "?" for every other letter | Say in the panel which letters are missing | trace |
| F34 | Minor | fixed | OK for a step that changes nothing | `10,113,at:-:0:0:20,160,look,113` | The step is kept without a message: Remove feature on a plain face, Split outside of the body, Mirror of a body in the middle, a counterbore smaller than its hole, Row pattern with Count 1. Lay flat says "Turned for printing" for a body that lies flat already, and for a reference body, where its step has an error. Ungroup without a group makes an undo point. Merge faces with one face closes. | A message says that nothing changed. | `src/app/ses_accept.blood:86-102` (`ses_ok`) does not compare the bodies before and after | At OK compare the bodies with those before the step and say "This step changes nothing" | trace |
| F35 | Minor | fixed | Fields for a whole number: Count, Cells | `10,113,35,set:Count:2.5,look` | The field keeps 2.5 and the program uses 3. | The field shows the number that is used, or refuses 2.5. | `src/app/ses_panel.blood:390` (`ses_set_slot`) rounds only for its range test and keeps the typed text | Write the rounded number back into the field | trace |
| F36 | Minor | fixed | Save while the open step has an error | `10,113,114,at:-:0:-15:20,23,set:Radius:50,reply:save:out/pass/files/err.bloodcad,do:102,look` | The step with the error is dropped. The only message is "Saved err.bloodcad". | The message also names the step that was dropped. | `src/app/ses_cmds.blood:285-289` (`ses_ask`) closes the step, and the message of Save covers its message | Join both messages | trace |
| F37 | Minor | fixed | Undo and Redo with a tool open | `10,113,110,11,111,look` | Redo says "Nothing to redo", but it closes Cylinder and keeps its step. Undo in a tool that waits for a click also takes back the last finished step. | Redo leaves the tool as it is. Undo first closes the tool that waits. | `src/app/ses_cmds.blood:263-276` (`ses_undo_redo`) closes the tool before it looks for something to do | Look first; when there is nothing to redo leave the tool open | trace |
| F38 | Minor | fixed | A tool that waits for a face or an edge: a click beside it | `10,113,114,26,at:-:-60:-60:0,look` | Nothing happens and nothing is said. It is so in 17 tools, from Push/Pull, Hole and Round edge to Unfold. Fill space gives a message. | "Click a flat face" or "Click an edge", as the hint has it. | `src/app/ses_make.blood:401` (`ses_make_click`) returns without a word, and the other tools do the same | Say the hint as a message when the click hits nothing | trace |
| F39 | Minor | fixed | Commands that do nothing and say nothing | `117,look` | Show all with nothing hidden, Show edges, Lock X/Y/Z without a tool, Delete a constraint with none selected, Round corner with nothing drawn, Enter after one point of an Open line. | A short message, as Hide and Undo give. | `src/app/ses_cmds.blood:309-312` (`ses_show_all`), `src/app/ses_grab.blood:304-305` (`ses_lock_axis`), `src/app/ses_con.blood:452` (`ses_con_remove`): each returns without a word | Add a message at each of these returns | trace |
| F40 | Minor | fixed | Move, Turn, Scale, Place with nothing selected and two bodies | `10,113,10,at:-:60:0:0,113,114,31,at:-:0:0:20,look` | "Click a body first". But no tool is open: the click then only selects a face. | The click takes the body and the tool goes on. | `src/app/ses_grab.blood:130-136` (`ses_start_grab`) and `src/app/ses_place.blood:188` say the text and end the tool | Keep the tool open and wait for the click, as Hole does | trace |
| F41 | Minor | fixed | Messages that do not say what to do | `10,113,180,27,look` | "This is a reference body. A step cannot change it.", "Needs a step that was deleted", "This tool cannot use what was selected.", "That size does not work", "The size is too large for this edge", "Could not open: Could not read ...". An import error has the whole path (up to 154 characters) and does not say "Use Open" for a project. Export says "there is no visible body" while a reference body shows, and "the outline of all bodies, from above has no lines" for an empty bed. Bake of one step says "1 steps became one". | Each message names the next action, for example "Press Cancel, double-click it and press Reference". An import error has the file name once. | `src/doc/doc.blood:1875, 2051`, `src/app/ses_steps.blood:128`, `src/app/ses_make.blood:371`, `src/app/ses_sketch.blood:969`, `src/app/shell.blood:2457`, `src/app/ses_export.blood:77, 86`, `src/app/ses_place.blood:353` | Write these texts again with the next action | trace |
| F42 | Minor | fixed | Constraints: the message for a wrong selection | `2,at:-:-45:-45:0,200,at:-:-30:-20:0,at:-:10:-14:0,113,at:-:-30:10:0,at:-:4:24:0,113,66,at:-:-10:-17:0,224` | "Parallel does not fit what is selected. Pick points, lines or circles first (Shift+click adds)". It does not say that Parallel takes two lines. The same text shows when the constraint is there already. | "Parallel takes two lines", and "This line is horizontal already". | `src/app/ses_con.blood:426` (`ses_con_add`): one text for all kinds | One text for each kind, and one for a constraint that is there | trace |
| F43 | Minor | fixed | Hints and titles of another tool | `10,113,at:-:0:0:20,153,look` | Magnet pocket and Threaded hole say "Click to move the hole. Pick a screw size in the panel". Mirror in a sketch says "Set the sizes" but has none. Turn and Scale open a panel with the title "Move" and make a step "Move 1". | Each tool has its own words. | `src/app/ses_panel.blood:342-343` (`ses_live_hint`) has one text for the three hole tools; `src/app/ses_sketch.blood:841`; Turn and Scale use the step of Move | Give Magnet pocket, Threaded hole and Mirror their own hint, and name the step after the command | trace |
| F44 | Minor | fixed | Sketch: the size labels in the view | `2,at:-:-45:-45:0,60,pull:-:-20:-15:0:20:15:0,61,pull:-:0:0:0:5:0:0,look` | The label hides a small shape while it is drawn. Labels of shapes with one centre lie on each other: a plate with a hole reads "4⌀10 0". | The label stands beside the shape, and two labels do not touch. | `src/app/ses_overlay.blood:389-402` (`ses_draw_sketch`): each label stands in the middle of its shape | Put the label at the lower edge of the shape, and move it when it meets another one | picture |
| F45 | Minor | fixed | The bar beside the selection (Move, Turn, Scale ...) | `10,113,125,look` | It covers a part of the body, or of the line that is selected. | It stands beside the body. | `src/app/shell.blood:2102-2107` (`shell_draw_quick`): a fixed distance of +18 and -52 pt from one point | Put it above the box that the selection has on the screen | picture, trace |
| F46 | Minor | fixed | The step list: the text of an error | `152,set:Pitch (0 = auto):20,look` | The text ends after about 260 pt: "The pitch is too large for this diameter (at most …". It is whole only in the panel, while the step is open. | The text is whole, on two lines. | `src/app/shell.blood:1552` (`shell_draw_steps`): one line of 260 pt | Use `shell_wrapped` for the error | trace |
| F47 | Minor | fixed | Lists in the panel: printer, screw size, thread size | `10,113,131,tap:Generic 220,look` | A list shows exactly 7 rows and no sign that there are more. The eighth printer (Voron 2.4 350) is found only by a scroll. | A part of the next row shows, or a mark. | `src/app/shell.blood:1585-1588` (`shell_draw_pick`): at most 7 whole rows | Show 7.5 rows | trace |
| F48 | Minor | fixed | Save, Open, Import, Export: the folder of the panel | `10,113,reply:save:out/pass/files/f.bloodcad,do:102,do:103` | The panel starts in Documents, not in the folder of the project. | It starts in the folder of the project, else in the last one that was used. | `src/app/shell.blood:2335` (`shell_ask_open`) and `:2350` (`shell_ask_save`) do not set `directory` (`pkg/ui/desktop/desktop.blood:46, 65`) | Set `directory` to the folder of `s.ses.path` | live, trace |
| F49 | Minor | fixed | A reference body is selected | `10,113,180,look` | The hint offers "G moves, R turns, S scales", but no step can change this body. | The hint names Place and "Use as: Solid". | `src/app/ses_core.blood:431` (`ses_hint`): one text for each body | Ask `is_reference` in `ses_hint` | trace |
| F50 | Minor | fixed | Sketch: the hint after SVG/DXF or Airfoil file | `2,at:-:-45:-45:0,reply:open:out/pass/in/plate.svg,do:208,look` | The status line keeps "Click and drag to draw a shape". The panel says that the shape can be moved. | Both say the same. | `src/app/ses_skedit.blood:638-676` (`import_outline`) and `src/app/ses_airfoil.blood:87-108` (`import_airfoil`) change the sketch without `ses_sync` | Call `ses_sync` at the end of both | trace |
| F51 | Minor | fixed | The first hint | `look,10,114` | On the empty bed at the start: "Click to select. Drag an edge in to round it, out to chamfer it". The text for a start shows only after the first action. | The text for the empty bed that names the first tools. | `src/app/session.blood:291` (`Session.new`) starts with `ses_hint_idle()` | Start with `ses_hint` | trace |
| F52 | Minor | fixed | Sketch: a drag of a line that is fixed | `2,at:-:-45:-45:0,200,at:-:-30:-20:0,at:-:10:-14:0,113,at:-:-30:10:0,at:-:4:24:0,113,66,at:-:-10:-17:0,230,pull:-:-10:-17:0:0:0:0` | Nothing moves, but the undo list gets a step more. | No undo step, and a message that the line is fixed. | `src/app/ses_sketch.blood:723-735` (`ses_drag_mark`) writes the undo point before it is known that something moves | Write the undo point at the first change | trace |
| F53 | Minor | fixed | Gridfinity bin: Finger scoops | `40,look,flag:Finger scoops,look` | Without drawn pockets the switch changes nothing, and nothing says so. | The switch shows only with pockets, or a note says that it needs them. | `src/doc/doc.blood:317` (`feat_flags`) lists the switch for every bin | Leave the switch out while the bin has no pockets | trace |
| F54 | Minor | fixed | Next photo studio, Next photo finish, Printed look without Photo mode | `10,113,143,look` | They only say the new name. Nothing in the view changes. Save photo says "Open Photo mode first (Shift+P)". | They open Photo mode, or give the same message. | `src/app/ses_cmds.blood:398-411` changes the setting without a look at `s.fx.photo` | Give the message of Save photo | trace |
| F55 | Minor | fixed | The key + without Shift (number block, some keyboards) | `10,113,key:+` | It does nothing. `=`, `-` and Shift with `+` work. | It zooms in. | `src/app/shell.blood:2181-2184` (`shell_keys`) binds `+` with Shift only | Bind `+` without Shift too | trace |
| F56 | Minor | fixed | "Save changes?": Enter | `10,113,do:100,key:enter,look` | Enter does nothing, although Save is drawn as the main button. | Enter presses Save. | `src/app/shell.blood:2056-2067` (`shell_draw_confirm`): the dialog binds only Escape | Bind Enter to the main button | trace |
| F57 | Minor | fixed | The distance of the view: start, New, Fit in a sketch | `look,notch:-:300:300:5,do:100,look,notch:-:300:300:5,120,look` | The program starts at 470 mm. New, and Fit on the empty bed, give 776 mm. Fit in a sketch shows the bed, not the shapes. | One distance for an empty bed. Fit in a sketch frames the shapes. | `src/app/ses_cmds.blood:250-261` (`ses_fit`) and the start value in `src/render/camera.blood:19` (`Camera.default`) | Use one distance for both, and add the box of the sketch in `ses_fit` | trace |
| F58 | Minor | fixed | Top bar: the zoom buttons | `look,128,look` | They move 11 pt to the left when the label changes from Persp to Flat. | They stay where they are. | `src/app/shell.blood:1175` and `:1084` (`shell_top_button`): the button is as wide as its label | Give the button a fixed width | live, trace |
| F59 | Minor | fixed | The command list: its last row | `key:k:c,look` | The last row in sight is cut to 6 pt. | The list ends with a whole or a half row. | `src/app/shell.blood:1976` (`shell_draw_palette`): a height of 336 pt for rows of 28 + 2 pt | Use 328 or 343 pt | live, trace |
| F60 | Minor | fixed | Loft: the field for the next section | `150,60,pull:-:-10:-10:0:10:10:0,67,look` | The label is cut: "Above the last se…". | The label is whole. | `src/app/ses_sketch.blood:878` (`ses_sketch_fields`): the text is wider than the 112 pt for a label (`src/app/shell.blood:1645`) | Name it "Height above" | trace |
| F61 | Minor | fixed | Text in a sketch: its size label | `2,at:-:-45:-45:0,202,at:-:0:0:0,look,67` | The label shows the box of the font (32.67 x 17.25), not of the letters (31.65 x 11.4). | The size of the letters. | `src/app/ses_overlay.blood:241-246` (`ses_shape_size`) uses the box of `sk_text_box` (`src/doc/sketch.blood:425`) | Show the Height of the text | picture |
| F62 | Minor | fixed | Small faults of the picture | `10,113,do:172,look` | The last text of the Export menu stands 8 pt left of its rows. The title line has the name two times ("BLOODCAD BloodCAD - not saved"). After Undo back to the saved state the title keeps its star. The button Lock X does not show that it is on. After Fit the green axis crosses the scale bar (only a picture shows that). | One left edge, one name, no star, a lit button, a free scale bar. | `src/app/shell.blood:2039` (menu text) and `:1132-1138` (title); `Doc.undo` sets `dirty` (`src/doc/doc.blood:606`); `src/app/ses_scene.blood:485-497` (scale bar) | One small change for each. Draw a lock that is on with `thm_lit`, as the top bar draws its button: the trace asks for that colour | trace, picture |
| F63 | Major | fixed | Reference on a body that a step changed | `10,113,31,set:Move X:30,113,180,look` | The body goes back to what its first step made: the box jumps back 30 mm, a hole is gone. These steps get the error "This is a reference body. A step cannot change it." The message says only "Reference body: shown, but not printed, checked or exported". The same command again brings the steps back. | The body stays as it is, or the program refuses and says why. | `src/doc/doc.blood:1873-1877, 2051`: the replay refuses every step on a reference body, also one that is older than the choice | Refuse only new steps, where a tool starts, and let the replay make the old ones | trace |

The first list of the live pass had other numbers. 1 is F23, 2 and 8 are F7, 3 is F58, 4 is F28, 5 is F11, 6 is F5,
7 is F48, 9 is F59. The cut hint that was known before is F27.

## Questions for the owner

These are choices, not faults:

1. Delete with one face selected deletes the whole body (`10,113,at:-:0:0:20,112`). Undo brings it back.
2. Lay flat takes the best side and ignores a selected face. The specification says so. Must a selected face go to the bed?
3. Digits turn the view while Box or a Maker part is open (`10,key:1`). In Push/Pull and in a sketch they type a size.
4. Circle pattern turns around the middle of the bed when no axis is selected. The hint does not say so.
5. A group shows only in the list of bodies, not in the view.
6. These commands have no button, only a name in the command list (Cmd+K): Save as, Save picture, Open example, Show all, Show
   edges, Snap to grid, Printed look and the Top, Front and Side plane. Must the new layout give them a place?

## Coverage

| | Live pass | Trace pass |
|---|---|---|
| Commands | 40 of 164 | 162 of 164 |
| How | real clicks and keys. Each click was a drag of 1 pt, because the window ignored presses of assistive tools (F23) | 2544 scripts, 146 pictures. Each full run makes the pictures again; only those of the first pass were looked at |
| Window | one window in its first size | 1280 x 800, 1000 x 640, and the layout without the macOS buttons |
| Files | through the real file panels | the answer of the file panel is in the script; the files are real |

Each tool ran from the state that it needs: panel, drag in the view, OK, Undo, Redo, Cancel, with nothing selected, with
another tool after it, with a second press, by its button, its key and its name in the list. 71 commands take a click or a
drag in the view. They also ran in Front, Right, Top and Iso, each in perspective and flat.

**385 of the 830 extra scripts (the `--` lines of the group files) have only the generic checks.** 14 of the 385 also compare two
states. The generic checks look for a trap, an open body, two bodies in one place, a body outside the view, a cut text, a
wrong light on a button, a step with an error, a press that does nothing and says nothing, and an Undo that is not exact.
They do not know what the tool must make: a wrong size or a wrong place in one of these scripts is not seen. The other
445 extra scripts, and the main script of all but 6 commands, check the result too (volume, place, count, message).

In the first pass, the smallest window (1000 x 640) had the same faults. Its cut hints (F27, now fixed) and narrow faces
(F25, now fixed) were worse.

Check of the method: the trace agrees with the live window on all 35 rows of the first live pass. The width of the texts is
within 1 pt of a real picture.

The trace cannot see these, so a live pass must:

- The real file panels: the name that is offered (F5, now fixed), the first folder (F48, now fixed), which files are grey.
- The files of the running program: unsaved work after a crash (F28, now fixed), the list of recent projects.
- The worker process and time: Keep waiting, long steps, the first press on New (F6, now fixed).
- The trackpad, a drag that leaves the window, a start from the Finder (F22, now fixed).
- Assistive tools (F23).

macOS sends no right mouse button to the program, so a right click does nothing. That agrees with the specification.

## Commands

FAULT: an open fault of the table belongs to this command. "fixed": it had faults, and all of them are fixed. The note has
the numbers. Faults of the whole window do not count here: all ten are fixed, F15, F23, F27, F32, F45, F46, F48, F51, F59,
F62. The proof for F23 is docs/handoff/f23-live-evidence.md (witness commit 1b2cfb1).
"8 views": also in Front, Right, Top and Iso, in perspective and flat. "live": seen in the real window too. The last
10 rows have no name in the command list.

| Group | Command | Key | State | Note |
|---|---|---|---|---|
| Edit | Select | V | fixed | fixed F25. 39 runs, 8 views |
| Add | Sketch | K | fixed | fixed F1 F11 F14 F29 F30. 25 runs, 8 views. live: starts the sketch mode on the bed |
| Add | Box | B | fixed | fixed F7 F8 F10 F13. 34 runs, 8 views. live: button and key B |
| Add | Cylinder | C | fixed | fixed F7 F8 F10 F13. 20 runs, 8 views. live: works, key C |
| Add | Sphere |  | fixed | fixed F7 F8 F10 F13. 18 runs, 8 views. live: makes the body |
| Add | Cone |  | fixed | fixed F7 F8 F10 F13. 18 runs, 8 views. live: makes the body |
| Add | Ring |  | fixed | fixed F7 F8 F10 F13. 17 runs, 8 views. live: makes the body |
| Change | Extrude | E | fixed | fixed F12. 28 runs, 8 views. live: works |
| Change | Revolve |  | fixed | fixed F3 F19. 23 runs, 8 views |
| Change | Push/Pull | P | fixed | fixed F12 F38. 30 runs, 8 views |
| Change | Round edge |  | fixed | fixed F10 F38 F41. 32 runs, 8 views. live: by a drag of an edge; stops at the largest radius with a message |
| Change | Chamfer |  | fixed | fixed F10 F38. 21 runs, 8 views |
| Change | Shell |  | fixed | fixed F9 F10. 24 runs, 8 views. live: works |
| Change | Hole | H | fixed | fixed F10 F34 F38 F47. 28 runs, 8 views |
| Change | Move | G | fixed | fixed F12 F40 F41. 29 runs, 8 views |
| Change | Turn | R | fixed | fixed F40 F41 F43. 22 runs, 8 views |
| Change | Scale | S | fixed | fixed F20 F40 F41 F43. 22 runs, 8 views |
| Change | Mirror |  | fixed | fixed F9 F10 F34. 22 runs, 8 views. live: panel only, then Cancel |
| Change | Row pattern |  | fixed | fixed F9 F10 F34 F35. 24 runs, 8 views. live: works |
| Change | Circle pattern |  | fixed | fixed F9 F10 F35. 25 runs, 8 views. live: works |
| Change | Combine |  | fixed | fixed F9. 29 runs, 8 views |
| Change | Split |  | fixed | fixed F9 F10 F34. 23 runs, 8 views |
| Change | Grow/Shrink |  | fixed | fixed F9 F10. 22 runs, 8 views. live: panel only, then Cancel |
| Change | Duplicate | Cmd+D | fixed | fixed F9 F10 F16. 24 runs, 8 views |
| Change | Delete | Delete | fixed | fixed F41. 14 runs |
| Maker | Gridfinity bin |  | fixed | fixed F10 F13 F35 F53. 29 runs, 8 views. live: works |
| Maker | Gridfinity baseplate |  | fixed | fixed F10 F13 F35. 21 runs, 8 views. live: stands beside the bin |
| Maker | Bolt |  | fixed | fixed F10 F13 F47. 24 runs, 8 views. live: works |
| Maker | Nut |  | fixed | fixed F10 F13 F47. 21 runs, 8 views. live: works |
| Maker | Threaded hole |  | fixed | fixed F10 F38 F43 F47. 23 runs, 8 views |
| Maker | Threaded rod |  | fixed | fixed F10 F13. 23 runs, 8 views |
| Maker | Magnet pocket |  | fixed | fixed F10 F38 F43. 23 runs, 8 views |
| Maker | Magnet |  | fixed | fixed F10 F31 F38. 18 runs, 8 views |
| Add | Loft |  | fixed | fixed F2 F14 F60. 25 runs, 8 views |
| Add | Sweep |  | fixed | fixed F14. 23 runs, 8 views |
| Change | Unfold sheet |  | fixed | fixed F10 F38. 19 runs, 8 views |
| Change | Loft guide |  | fixed | fixed F14. 19 runs, 8 views |
| Sketch | Edit sweep path |  | pass | 7 runs |
| Sketch | Open line |  | fixed | fixed F39. 19 runs, 8 views |
| Sketch | Text |  | fixed | fixed F33 F41 F61. 22 runs, 8 views |
| Sketch | Arc |  | pass | 19 runs, 8 views |
| Sketch | Round corner |  | fixed | fixed F39. 24 runs, 8 views |
| Sketch | Airfoil |  | pass | 19 runs, 8 views |
| Sketch | Airfoil file (.dat) into the sketch |  | fixed | fixed F50. 11 runs |
| Sketch | Trim |  | pass | 20 runs, 8 views |
| Sketch | Offset |  | pass | 12 runs |
| Sketch | Mirror shapes |  | fixed | fixed F43. 11 runs |
| Sketch | Row of shapes |  | pass | 10 runs |
| Sketch | Circle of shapes |  | pass | 10 runs |
| Sketch | SVG or DXF into the sketch |  | fixed | fixed F50. 12 runs |
| Sketch | Coincident constraint |  | fixed | fixed F42. 11 runs |
| Sketch | Horizontal constraint |  | fixed | fixed F4 F42. 9 runs |
| Sketch | Vertical constraint |  | fixed | fixed F4 F42. 7 runs |
| Sketch | Parallel constraint |  | fixed | fixed F42. 8 runs |
| Sketch | Perpendicular constraint |  | fixed | fixed F42. 7 runs |
| Sketch | Equal constraint |  | fixed | fixed F42. 9 runs |
| Sketch | Distance constraint |  | fixed | fixed F42. 10 runs |
| Sketch | Angle constraint |  | fixed | fixed F42. 9 runs |
| Sketch | Radius constraint |  | fixed | fixed F42. 9 runs |
| Sketch | Fix constraint |  | fixed | fixed F42 F52. 8 runs |
| Sketch | Tangent constraint |  | fixed | fixed F42. 8 runs |
| Sketch | Midpoint constraint |  | fixed | fixed F42. 8 runs |
| Sketch | Concentric constraint |  | fixed | fixed F42. 8 runs |
| Sketch | Spline |  | pass | 18 runs, 8 views |
| Sketch | Curve |  | pass | 18 runs, 8 views |
| Sketch | Bridge |  | pass | 19 runs, 8 views |
| Add | 3D curve |  | pass | 22 runs, 8 views. live: Iso draws; Front refuses with a message; a drag in Front lifts the point |
| Add | 3D bridge |  | pass | 19 runs, 8 views. live: closes its own curve |
| View | Curvature comb |  | pass | 8 runs |
| Add | Plane |  | fixed | fixed F10 F12. 20 runs, 8 views |
| Add | Axis |  | fixed | fixed F10. 19 runs, 8 views |
| Add | Top plane (XY) |  | fixed | fixed F10 F12. 16 runs, 8 views |
| Add | Front plane (XZ) |  | fixed | fixed F10 F12. 16 runs, 8 views |
| Add | Side plane (YZ) |  | fixed | fixed F10 F12. 16 runs, 8 views |
| Change | Taper |  | fixed | fixed F9 F10. 21 runs, 8 views |
| Change | Move face |  | fixed | fixed F10 F12 F38. 20 runs, 8 views |
| Change | Scale face |  | fixed | fixed F10 F38. 20 runs, 8 views |
| Change | Resize hole or boss |  | fixed | fixed F10 F38 F41. 23 runs, 8 views |
| Change | Tilt face |  | fixed | fixed F10 F25 F38. 20 runs, 8 views |
| Change | Merge faces |  | fixed | fixed F34 F38. 19 runs, 8 views |
| Change | Remove feature |  | fixed | fixed F34 F38. 20 runs, 8 views |
| Change | Move hole |  | fixed | fixed F38. 20 runs, 8 views |
| Change | Align |  | fixed | fixed F10 F38. 20 runs, 8 views |
| Change | Separate pieces |  | fixed | fixed F9 F10. 10 runs |
| Change | Sew surfaces |  | fixed | fixed F21 F38. 21 runs, 8 views |
| Change | Patch holes |  | fixed | fixed F9 F10. 9 runs |
| Change | Fill space |  | fixed | fixed F17. 19 runs, 8 views |
| Body | Place (no step) |  | fixed | fixed F9 F40. 28 runs, 8 views |
| Body | Undo placement |  | pass | 7 runs |
| Body | Group bodies |  | pass | 11 runs |
| Body | Ungroup |  | fixed | fixed F34. 8 runs |
| Body | Bake (freeze steps) |  | fixed | fixed F9 F41. 10 runs |
| Body | Reference body on/off |  | fixed | fixed F63 F49. 16 runs |
| Maker | Drop to bed |  | fixed | fixed F9. 9 runs |
| Maker | Lay flat for printing |  | fixed | fixed F9 F34. 10 runs |
| Sketch | Rectangle |  | fixed | fixed F44. 34 runs, 8 views. live: works |
| Sketch | Circle |  | fixed | fixed F31 F44. 19 runs, 8 views |
| Sketch | Polygon |  | fixed | fixed F44. 20 runs, 8 views |
| Sketch | Slot |  | fixed | fixed F44. 18 runs, 8 views |
| Sketch | Rounded rectangle |  | fixed | fixed F44. 18 runs, 8 views |
| Sketch | Line path |  | fixed | fixed F18. 25 runs, 8 views |
| Sketch | Pick |  | pass | 20 runs, 8 views |
| Sketch | Finish sketch |  | pass | 9 runs. live: goes on to Extrude |
| Sketch | Edit sketch |  | fixed | fixed F1 F11. 9 runs |
| Edit | Lock X axis | X | fixed | fixed F20 F39. 11 runs |
| Edit | Lock Y axis | Y | fixed | fixed F20 F39. 9 runs |
| Edit | Lock Z axis | Z | fixed | fixed F20 F39. 10 runs |
| File | New | Cmd+N | fixed | fixed F6 F26 F56 F57. 29 runs. live: asks "Save changes?" on the second press (F6, now fixed) |
| File | Open... | Cmd+O | fixed | fixed F6 F24 F26 F41 F56. 21 runs. live: a file round trip works; other file types are grey; one time only the second press worked (F6, now fixed) |
| File | Save | Cmd+S | fixed | fixed F5 F26 F36 F41. 19 runs. live: a file round trip works; the name has the ending two times (F5, now fixed); the title shows a star after a change |
| File | Save as... | Shift+Cmd+S | fixed | fixed F5 F41. 10 runs |
| File | Import STEP, STL, 3MF... |  | fixed | fixed F26 F41. 27 runs |
| File | Export STL... | Cmd+E | fixed | fixed F5 F41. 20 runs. live: 12 triangles, 684 bytes |
| File | Export 3MF... |  | fixed | fixed F41. 8 runs |
| File | Export OBJ... |  | fixed | fixed F41. 6 runs |
| File | Export... |  | pass | 12 runs. live: the menu opens |
| File | Export STEP... |  | fixed | fixed F41. 8 runs |
| File | Export IGES... |  | fixed | fixed F41. 6 runs |
| File | Export BREP... |  | fixed | fixed F5 F41. 6 runs |
| File | Export glTF... |  | fixed | fixed F41. 5 runs |
| File | Export DXF... |  | fixed | fixed F41. 7 runs |
| File | Export SVG... |  | fixed | fixed F41. 6 runs |
| File | Save picture... |  | pass | 8 runs |
| File | Open example |  | fixed | fixed F6. 9 runs |
| Edit | Undo | Cmd+Z | fixed | fixed F26 F31 F37. 16 runs. live: works |
| Edit | Redo | Shift+Cmd+Z | fixed | fixed F26 F37. 10 runs. live: works |
| Edit | OK | Enter | pass | 13 runs. live: works |
| Edit | Cancel | Esc | fixed | fixed F1. 12 runs. live: works |
| View | Hide selected |  | pass | 11 runs |
| View | Show all |  | fixed | fixed F39. 7 runs |
| View | Fit all | F | fixed | fixed F24 F26 F57. 20 runs. live: key F (F24, now fixed) |
| View | Front view | 1 | pass | 14 runs. live: key 1 |
| View | Back view |  | pass | 5 runs |
| View | Left view |  | pass | 5 runs |
| View | Right view | 3 | pass | 7 runs. live: works |
| View | Top view | 7 | pass | 8 runs. live: works |
| View | Bottom view |  | pass | 5 runs |
| View | Iso view | 0 | pass | 7 runs. live: key 0 |
| View | Flat view (no perspective) | 5 | fixed | fixed F58. 15 runs. live: key 5; the model stays in its place |
| View | Zoom in | = | fixed | fixed F26 F55. 16 runs |
| View | Zoom out | - | fixed | fixed F26. 10 runs |
| View | Print check |  | fixed | fixed F47. 18 runs. live: works |
| View | Show edges |  | fixed | fixed F39. 7 runs |
| View | Snap to grid |  | pass | 9 runs |
| View | Touch pad: two fingers |  | pass | 14 runs |
| View | Touch pad: reverse direction |  | pass | 10 runs |
| View | Show frame rate |  | pass | 14 runs |
| Look | Next theme | Shift+T | pass | 12 runs. live: Shift+T |
| Look | Photo mode (ray traced) | Shift+P | pass | 20 runs. live: works |
| Look | Save photo | Shift+Cmd+P | fixed | fixed F22. 11 runs |
| Look | Next photo studio | Shift+L | fixed | fixed F54. 10 runs |
| Look | Next photo finish | Shift+F | fixed | fixed F54. 10 runs |
| Look | Next photo quality | Shift+Q | pass | 12 runs |
| Look | Printed look (layer lines) |  | fixed | fixed F54. 9 runs |
| Add | One more section (panel of Loft) |  | pass | Runs inside the scripts of Loft |
| Maker | Draw pockets (panel of Gridfinity bin) |  | fixed | fixed F53. 8 runs |
| Sketch | Delete a constraint (panel) |  | fixed | fixed F39. 7 runs |
| Sketch | Leave out the constraints that do not agree (panel) |  | pass | 6 runs |
| Sketch | Raise degree (panel of a curve) |  | pass | 7 runs |
| Sketch | Rebuild (panel of a curve) |  | pass | 7 runs |
| File | Recover (at the start) |  | fixed | fixed F24 F28. 28 runs. live: brings the work back |
| File | Discard the recovery (at the start) |  | pass | 6 runs |
| File | Open a recent project (menu of Open) |  | not reachable without a window | This mode has no home folder, so the list is empty. |
| Edit | Keep waiting (long step) |  | not reachable without a window | The geometry runs inside the process in this mode, so nobody waits. The live window has a worker process. |
