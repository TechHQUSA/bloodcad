# BloodCAD app spec (session + shell)

The app has two layers. They talk only through the API in `src/app/session.blood`.

| Layer | Files | Knows about |
|---|---|---|
| **Session** (pure Blood, no `ui`) | `src/app/session.blood`, other `src/app/ses_*.blood` | document, camera, tools, picking, drawing the viewport into a `Canvas` |
| **Shell** (`ui` package) | `src/app/shell.blood`, `src/app/shell_tests.blood`, `src/main.blood` | window, panels, text fields, hotkeys, file dialogs, main loop |

The shell is a generic renderer of the session's view-model (`toolbar()`, `panel()`, lists, `hint`, `readout`).
It holds no modeling logic. Every user action is `Session.command(cmd)` or one of the pointer/field calls.
The session never touches files or the window. For file work it sets `request`; the shell does the IO.

Goals, in order: **approachable** (a beginner makes a printable part in a minute, every tool says what to do next),
**fast on old hardware** (software rendering; render only when something changed; half resolution while moving),
**3D-print forward** (bed, print check, holes that print, threads, Gridfinity, STL/3MF export).

## Screen

```
+--------------------------------------------------------------------------------------------+
| BLOODCAD  [New][Open][Save][Export v] | [Undo][Redo] | [Fit][Front][Right][Top][Iso][Ortho] | [Print check] [Commands] |
+-----------+----------------------------------------------------------+---------------------+
| ADD       |                                                          | BODIES              |
| Sketch    |                                                          |  (eye)(color) name  |
| Box  Cyl  |                    3D viewport (image)                   | STEPS               |
| Sphere .. |                                                          |  Box 1              |
| CHANGE    |                                                          |  Round edge 1   (!) |
| Extrude.. |                                                          | --- history marker  |
| MAKER     |                                                          | <panel title>       |
| Gridfinity|                                                          |  fields / options   |
| Bolt Nut  |                                                          |  [OK] [Cancel]      |
|           |                                                          | NAMED VALUES        |
+-----------+----------------------------------------------------------+---------------------+
| hint: what to do next                              | readout: measurement | 12 ms  2,340 triangles |
+--------------------------------------------------------------------------------------------+
```
Left 210 pt, right 290 pt, top bar 44 pt, status 26 pt. Dark theme. Minimum window 1000 x 640.

The status line shows the hint and the readout whole. When they need the room (`shell_status_fit`), it leaves out first the name of the theme (its dot
stays), then the replay time and the triangles, then the end of the body's name inside the readout, and only then the end of the hint.

## Mouse and keys (macOS sends no right or middle button)

| Input | Effect |
|---|---|
| Left click | pick / place, by tool |
| Left drag (more than 4 pt) in Select, or starting on empty space in any tool | orbit |
| Shift + left drag | pan |
| Two-finger scroll (`precise`) | orbit. With Shift: pan. With Cmd, Opt or Ctrl: zoom. The model goes with the fingers, as with a drag; up is larger. See Touch pad |
| Mouse wheel (not `precise`) | zoom at the cursor |
| `F` fit, `1` front, `3` right, `7` top, `0` iso, `5` ortho on/off, `+` (with or without Shift) `-` zoom | views |
| `Esc` cancel the tool (in a sketch: see Sketch mode), `Enter` accept, `Delete`/`Backspace` delete | `Delete`/`Backspace` take typed digits away first. While the button holds a handle, a point, a shape or a label, they delete nothing |
| `Cmd+Z`, `Shift+Cmd+Z` undo, redo. `Cmd+S` save, `Cmd+O` open, `Cmd+N` new, `Cmd+E` export STL | |
| `Space` or `Cmd+K` | command palette (shell) |
| `G` move, `R` turn, `S` scale; then `X` `Y` `Z` lock an axis; digits type an exact value | on the selected body. When the view turns, a typed number stays. When `Backspace` has emptied the number, the body is where the mouse has it again at once, also when the mouse does not move. After a turn of the view it is where the number counted from, and the next movement starts there |
| Digits while the button holds the arrow of a tool, an edge or a face | the exact size: the mouse no longer changes it, until `Backspace` has emptied it. Then the size is that of the mouse again at once, also when the mouse does not move. `Enter`, `Esc` and every command that closes the open step or opens another one (Save, Undo, a tool) end the drag: the mouse then changes nothing until the button goes down again. The same when the step gets another kind (Revolve instead), when the steps list opens, switches off, deletes or moves a step, and when results of the geometry process close it. The release is then no click |
| A drag of an arrow, a face or a locked axis that points at the eye | up on the screen is out |
| `Up` and `Down` in a number field, or after digits typed in the view | one step more or less: 1 mm, 1 degree, 1 of a count, 0.1 of a factor. `Shift`: 10 times that, `Option`: a tenth of it (a count: 1). The number stops at the limits of the field. See Shell duties |
| `K` sketch, `B` box, `C` cylinder, `E` extrude, `P` push/pull, `H` hole, `V` select | tools |
| `Shift+P` Photo mode; `Shift+L` studio, `Shift+F` finish, `Shift+Q` quality of the photo | see Photo mode |

Modifiers arrive only on `pointer_down` and `wheel`; the session latches them for the drag.

When another program comes to the front in the middle of a drag, no release comes. The window calls `pointer_leave`, and the drag ends where it is (`ses_let_go`). A press that did not move is no click then. The same when a release gets lost in another way: a pointer that leaves the window or the view with no button down ends the drag.

### Touch pad

`ses_wheel` (`ses_input.blood`) moves the view, `ses_pad.blood` has the settings, `shell_pad.blood` the settings file.

- "Touch pad: two fingers" (147) goes through Orbit, Pan and Zoom: what two fingers do without a key. Shift stays Pan, and Cmd, Opt or
  Ctrl stays Zoom. The key of the move that needs no key now gives Orbit. The message says it.
- "Touch pad: reverse direction" (148) turns every move of two fingers around, and the mouse wheel. A drag and a list stay as they are.
- Both stay in `settings.json` (`two_fingers`, `scroll_reverse`). A file without them has Orbit and the normal direction. A wrong value in this file costs only its own setting: the theme and the others stay.
- The system goes on with a swipe for a time after the fingers left the pad. This rest does what the fingers did last, whatever keys are held
  then. A press anywhere or a command ends it: the view stays still for the click. The rest of a swipe in a panel never moves the view.
- `Wheel` in the view has no phase. So `shell_live` reads the raw events of each turn after the view had them (`shp_seen`).
- No pinch reaches the program: the Mac window of `ui` v0.0.23 does not take it. Set two fingers to Zoom, or hold Cmd.

### Frame rate

"Show frame rate" (149) shows a line such as `24 fps · 41 ms · 486k tri · 780x730` at the top right of the view (`shell_fps.blood`): the
average rate of the last half second, the whole work for the last picture (event, drawing, upload, window), the triangles of the shown bodies
("tri shown" when a body is hidden: the chip at the left counts all bodies) and the pixels of the picture. One frame here is one new picture
of the view that came to the window: a frame with new panels only does not count. The time has the wait for the screen in it, so on a screen
of 60 Hz a quick picture says 17 ms. It goes below the box of a slow step. While the view rests there is no rate, only the last picture. Off
at first; the choice stays in `settings.json` (`frame_rate`). It never asks for a picture of the view. A `--shot` and a `--trace` script have
no clock: there the rate and the time are dashes. Photo mode does not show it.

## Tools = live steps

Starting a tool that makes a step: `doc.checkpoint()`, `doc.add(step)`, `doc.regen()`. The step is real at once, so
the preview is the real result. The panel shows the step's fields (`feat_slots`), options (`feat_flags`), and for
shape steps the choice **New body / Add / Cut / Intersect** (`op`). Each change: write the slot, `doc.regen()`.
Another Result does not move a shape that stands free, also when its body or the body it joins was placed. A step on a
face of a placed body that becomes a body of its own stays on that face, where it shows (`ses_stand`). But a body that it
was before the edit goes back to its own place. A click puts a shape where the click is, also when a body was placed.
`CMD_ACCEPT` keeps it. `CMD_CANCEL` does `doc.undo()` and drops the redo entry. Starting another tool accepts the current one.
Clicking a step in the list opens the same panel on that step (one checkpoint for the whole edit; Cancel restores).
If the last regen took more than 60 ms, drags update a cheap ghost (lines) and regen on release.

| Tool | Flow | Step |
|---|---|---|
| Box, Cylinder, Sphere, Cone, Ring | placed on the bed at the origin, or on the selected flat face (frame on the face at its centre, `faces[0]` set). After that a click on a flat face or on the bed moves it there. If a body is selected the choice starts at New; the user can switch to Add/Cut on that body (the body under the placement face, else the selected one). | `FK_BOX` ... |
| Sketch | Click a flat face or the bed. The view turns to look straight at the plane, and the clicked place stays in it. It goes back after Finish or Cancel, unless you turned it (zoom and pan are no turn). Left panel switches to sketch tools. Draw with two clicks or click-drag: Rectangle, Circle, Polygon (sides field), Slot, Rounded rectangle, Line path (clicks; click the first point or Enter closes). Snap: grid (1 mm; 5 mm when zoomed out; 0.5 when zoomed in), points, centres, midpoints, axes (`sk_snap`). Live size labels beside the cursor. The Pick tool selects and drags shapes; the panel shows the selected shape's sizes (`sk_dims` / `sk_set_dim`); Delete removes it. **Finish sketch** goes straight to Extrude with this sketch. Typing digits while drawing sets the first size, `Tab`/`,` the second, Enter places the shape. | (none yet) |
| Extrude | From a finished sketch: op = Add on the body under the sketch face, else New. Drag the arrow handle at the sketch centroid along the normal, or type. Panel button **Revolve instead** switches kind to `FK_REVOLVE`; **Edit sketch** reopens the sketch. Started with `E` and no sketch: says "Draw a sketch first" and starts Sketch. | `FK_EXTRUDE` |
| 3D curve | Each click adds a control point on the selected flat face or plane, else on the bed. Drag a point to move it in the plane of the curve; Option+drag (or Cmd+drag) moves it along the normal of that plane. A plane seen from its edge takes no click; a view along the normal takes no Option+drag. Backspace removes the last point, Enter accepts, Esc cancels. Undo with one point (or one end of a bridge) takes only that back. Panel: Control points / Through points, Degree 2 to 5, Closed. | `FK_CURVE` |
| 3D bridge | Click near an end of a 3D curve, then near another end: of another curve, of a bridge, or the other end of the same curve (that closes it). Panel: how each end joins (Position, Tangent, Curvature; Curvature is the default) and Tension. It follows the two curves. | `FK_CURVE` |
| Curve, Bridge (in a sketch) | The same two tools in the sketch plane, for `SK_CURVE` and `SK_BRIDGE`. The old tool through points is now called Spline. A bridge has no points of its own to drag; its copies and mirrors join the copied shapes. | (in the sketch) |
| Raise degree, Rebuild | Buttons in the panel of a curve. Raise degree keeps the shape. Rebuild makes a new curve with the degree and spans of the two fields. A bridge has neither. Raise degree is refused when a constraint holds an inner point. | (same step) |
| Show comb | Button and command: lines out of the curve that is being edited, as long as the curve bends. | |
| Sweep | The profile is the selected flat face, the sketch of the open Extrude or Revolve, or a new sketch. Then the path is drawn in a plane through the middle of the profile. On a face of a body the shape joins that body, and the body keeps its place. When the sketch of the Extrude stands on a construction plane or a face, and the model before the Extrude is not there yet, the Extrude stays open: "The model is still updating. Press Sweep again in a moment". When that plane or body is gone: "The plane of this sketch is not there. Turn its step on first". | `FK_SWEEP` |
| Sweep along a 3D curve | Panel row **Path**: "Draw it here" or the name of a 3D curve. The profile must be at an end of the curve. On a body that was placed the choice waits while the model is updating: "The model is still updating. Finish the sketch when it is there". | `FK_SWEEP` with `path` |
| Push/Pull | Needs one flat face (selected, or the next click). Drag along the normal, or type. | `FK_PUSHPULL` |
| Round edge, Chamfer | Uses the selected edges; more clicks add or remove edges while the tool is open. | `FK_FILLET`, `FK_CHAMFER` |
| Shell | Selected faces become openings; more clicks toggle faces. | `FK_SHELL` |
| Hole | Click a flat face: the hole goes at that point (snapped to 0.5 mm in the face frame; snaps to the face centre and to circle centres within 8 px). Choice **Size**: Custom, then for M2..M12: "M3 clearance", "M3 tap drill", "M3 heat-set insert", "M3 cap screw (counterbore)", "M3 countersunk" filled from `fs_table()`. More clicks move the hole. | `FK_HOLE` |
| Threaded hole | Like Hole; choice of thread size. | `FK_THREAD_HOLE` |
| Move (G), Turn (R), Scale (S) | On the selected body. One `FK_MOVE` step; reopening G/R/S on a body whose last step is its own Move edits that step. G: the body follows the cursor on the horizontal plane through its centre; X/Y/Z lock to an axis. R: turns about Z (or the locked axis) by the cursor angle about the body centre on screen, snapped to 5 degrees (Shift latched at start: free). S: scale by cursor distance ratio. Click accepts. | `FK_MOVE` |
| Combine | Body A selected, then click body B. Choice Join / Cut / Keep overlap. | `FK_COMBINE` |
| Mirror | Choice of plane: Left-right (YZ), Front-back (XZ), Top-bottom (XY) through the body centre, or the selected flat face. | `FK_MIRROR` |
| Row pattern, Circle pattern | Fields only. Circle axis = vertical through the origin, or the normal of the selected flat face through its centre. | `FK_PATTERN`, `FK_CIRCULAR` |
| Split | Plane choice like Mirror, plus Offset. | `FK_SPLIT` |
| Grow/Shrink | Field only. Hint explains print clearance. | `FK_OFFSET` |
| Gridfinity bin / baseplate, Bolt, Nut | Placed on the bed, 10 mm to the right of everything else (bounding box), so they do not overlap. | `FK_GF_BIN` ... |
| Duplicate | `FK_COPY` then starts Move on the copy. | |
| Delete | Selected body: `FK_DELETE` step. Selected step (from the list): removes the step. In a sketch: the selected shape. | |
| Drop to bed | `FK_MOVE` with Move Z so the body's lowest point is at 0. | |
| Lay flat for printing | `pc_auto_orient` gives a matrix; turn it into Turn X/Y/Z + Move of an `FK_MOVE` step (if that is not exact, add the step only when the result matches within 1e-6; else toast "Could not find a better way up"). | |
| Import | The shell reads the file and calls `Session.import_file`: STEP, IGES, BREP, STL, 3MF. Each body gets an `FK_IMPORT` step. The bodies keep their places next to each other, and together they stand on the bed, to the right of the bodies already there. They are selected then. The stored mesh is centred, so a click places the body by its middle. A 3MF file with more than 24 objects comes in as one body, and its open objects as another; the same for an exact file with more than 200 bodies. | `FK_IMPORT` |
| STEP assembly | Each part is a body of its own, one for each use, where the file puts it: moved, turned, mirrored and scaled, in the length unit of the part. It has the name of its part, with a number when the name comes more than once. The parts are one group in the list of bodies, with the name of the assembly, or of the file when nothing in it holds all parts. One part alone has no group. With more than 1000 parts, or more than half of the steps that the project has left, the closed parts are one body and the open ones another. A part whose place cannot be read, or that is more than 1 km from the origin, stands without its placement. A part that the model has no room for is left out. The message says first what is about the whole file: "Imported lamp.step. The file has 1001 parts: they are now one body (and 1 more note)". One Undo takes all parts back. The parts do not hold together: select the group with its row in the list, then move it with Place. | `FK_IMPORT` for each part |

Until the kernel `ops` module is merged, the steps Round, Chamfer, Shell, Push/Pull, Hole, Grow/Shrink, Mirror,
patterns, Split and Threaded hole fail with "This step is not available yet". The tools must still create them correctly.

A build from before the fixes F8 and F20 (`docs/click-through.md`) ignores Scale X, Y and Z of a Move step and the new direction of a Cut or Intersect primitive on a face; no older build is in public use.

The project format version is 1: the owner picked it on 2027-01-01 (t_e8430ce2), superseding the earlier note that
`DOC_FORMAT` stays 2. New saves stamp 1. Files stamped 2 — every public pre-release (pre1..pre3) wrote 2 — open as
compatible equivalents (`DOC_FORMAT_PRE`): the layout has not changed incompatibly since, every field added later
is an `Option` that defaults when absent. A stamp past 2 is refused as "made by a newer BloodCAD". Older stamps
(e.g. the Bendwright-era examples, stamped 1) keep opening; a save restamps to the current number.

## Selection, hover, readout

Select tool: hover tints the face under the cursor; an edge within 6 px wins over the face. Click selects one;
Shift+click adds or removes; double-click selects the whole body; click on nothing clears. Selection stays when a tool starts.
`readout` describes the selection in plain words:
face "Flat face, 40 x 30 mm, 1200 mm2" or "Round face, diameter 8 mm"; edge "Edge, 40 mm" or "Circle edge, diameter 8 mm";
body "Body Lid: 40 x 30 x 20 mm, 24.0 cm3, about 30 g PLA"; two parallel flat faces or two edges "Distance 12.5 mm"; two faces at an angle "Angle 90 deg".
Nothing selected: the size of everything.

## Sketch mode: leave, undo, keep

An open sketch is not in the undo list of the document, and not in the project file. It holds work (`ses_sketch_has_work`) when it is
new and has a shape, when Undo or Redo can change it, when a section or a profile was drawn before it, or when its shapes went out of
its step with an update that was stopped. So a sketch whose shapes were all deleted or undone holds work, and an old sketch whose change
was undone too.

`Esc` takes back one thing at each press, in this order:

1. The update that runs ("Working on ..."), as Cancel in its box does. The sketch stays as it is.
2. The half-drawn shape, the typed digits, or the first end of a bridge.
3. An open edit (Offset, Mirror, Row), or the selected constraint.
4. The selection.
5. The tool, when there are shapes: "Your shapes stay. Press Finish sketch to use them, or Esc again to leave". Also when they were all
   deleted or undone: "The sketch has no shapes now. Press Redo, or press Esc again to leave" (or "Undo that, ..."). The points of an
   unfinished line that Undo took go with the tool, as the points that show do.
6. The sketch. With work the window first asks "Discard the sketch changes?". Only a click on Discard loses the work: Enter, Esc and a
   click outside keep the sketch open.

| With an open sketch | What happens |
|---|---|
| New, Open, Example, a recent file, Save, Save as, Import, Export | With a shape, a started shape or other work: "Finish or cancel the sketch first", also when an old sketch was not changed. When all shapes were deleted, also in a new sketch: "The sketch has no shapes now. Undo that, or cancel the sketch first". After Undo of all shapes: "... Press Redo, or cancel the sketch first". With nothing in the sketch, in its Undo and in its Redo the command runs. |
| A tool, Hide, Duplicate, a click on a step, Delete of a step, a step moved in the list, the check mark that turns a step off | The same messages. A sketch with nothing in it, in its Undo and in its Redo closes, and the command goes on. (Extrude, Revolve and Sweep use what is drawn: "Draw a closed shape first".) |
| The check mark that turns a step on | The step goes on and the sketch stays open: it can need the body of that step. Only the sketch of a step that is not kept yet gets the same messages. |
| Cancel in the box "Working on ..." | Stops the update. The sketch stays as it is. An edit of its step from before the update stays one edit: when the sketch closes, the step is open again, and Cancel takes all of it back. When the model before the update does not have the step of this sketch, the update goes on and the message is "Finish or cancel the sketch first". (`Esc` is then for the sketch.) |
| Finish of the path of a Sweep, and the body that the Sweep joins is not there | The sketch stays open. While the model is updating: "The model is still updating. Finish the sketch when it is there". Else: "The body of this sweep is not there. Turn its step on first", or "... Its step has an error: repair it first". |
| Undo in a sketch | One thing at each press: the last point of a started shape (a first corner, the points of an unfinished line), as Backspace takes it. Then the last finished change. While the button holds a shape or a new point, what it holds goes back and the drag ends. |
| Redo in a sketch | Puts back what Undo took, the last one first: a finished change, or a point (also one that Backspace took). A started shape stays. The points come back until a new point, the end of the shape, another change, another tool or `Esc`; only a change of Line to Curve and back keeps them. With nothing to redo: "Nothing to redo". |
| Undo in a sketch that came back from a recovery | Takes back what was drawn or clicked since then. After that: "The sketch came back from a recovery. Its earlier steps cannot be undone". Nothing is dropped: the points of an unfinished line that came back stay. Backspace can take them, and Redo puts them back. |

The sketch of a step opens where its step stands. The document knows the place of a body, so this is right also before the model is
there. A construction plane or a face comes with the model: the open sketch goes there when the model arrives, and it goes along when
an update moves the plane or the face, for example after another named value or material (`ses_sketch_follow`). A new sketch does the
same. What is drawn stays as it is in its plane. The place on a face is made each time from the plane that the sketch got when it
opened, as the step does it at each replay. So when a face tilts and comes back, the sketch is where it was. Until the result is there,
the old model shows, and the sketch stays on that.

The path of a new Sweep and the sections of a Loft stand on a body where the document has that body, also when Sweep takes an open sketch
on a face of it. Add section on a Loft that was placed opens above the Loft where it shows; the step keeps its sections in its own space.
While the model is updating, the screen can still show the body at another place (after Undo or Redo of Place). Cancel of the update can
give it its old place back. The open sketch goes along each time, so the result always stands on the body as it was drawn.

## Viewport drawing (session, into `canvas`)

Order: background gradient (dark grey-blue, lighter at the bottom); bed: the printer's rectangle on z = 0 centred on the
origin with a 10 mm grid, darker outside the bed, X axis red, Y axis green, Z axis blue through the origin; bodies (hidden ones skipped) with their colour
and hover/selection tints; feature edges (dark, 1 px; selected edges orange 3 px; hover edge light 2 px); the active sketch
(plane grid, shapes in white, the shape being drawn in orange, closed areas with a faint fill, snap marker, size labels);
tool handles (arrow for extrude / push-pull, axis lines for G/R/S, hole centre cross); view cube stand-in: a small XYZ triad
bottom-left; print check overlay when on (triangles needing support tinted red from `pc_overhang_maps` with the same bed height as `pc_check`, kept in `Session.over`; bed-fit warning outline when the model is larger than the bed).
Size labels of a sketch (`ses_size.blood`, up to 12 shapes): a label stands below its shape, else above, right or left of it, and inside only when
the shape fills the view (`ses_size_place`). No two labels touch, the labels of constraints count too, and a label hides a line only when there is
no other place. While a shape is drawn, its label is on the far side of the pointer. A text has the size of its letters. A trace lists the labels in `seen`.
The hint at the lower end of the view (`ses_hint_lines`) takes two lines when it must. Two lines of the smallest window (1000 x 640) have 38 characters
each, so a hint has at most 76, and it must break at a space: a test runs every command for it. The panel has room for a longer text. The hint, the bar
beside the selection and the size labels share the room there (`SES_HINT_ROOM`).
Labels use `Canvas.label2`. `set_viewport(w, h, scale)` gives the size in points and the pixel scale; `render(full)`
draws at 1 x points while `full` is false and at `scale` when true. Coordinates in all pointer calls are points.
`RenderMesh` per body is rebuilt only when `doc.rev` changes.

Fit (`ses_fit`) also runs after Open, Recover and Example.

| What is there | Distance of the camera |
|---|---|
| Nothing | The bed, as in a new window: 470 mm for a bed of 220 mm, and in proportion for another printer |
| Bodies | The bodies fill the view, but not nearer than 300 mm. A small body gets at most 2.5 times the distance at which it fills the view |
| A sketch with shapes | The shapes and the bodies fill the view |

When the model comes later than the view (geometry process), the view is fitted once more, but only when the person did not move it since.

### Moves of the view

A view key or button, Fit, a zoom key, and the turn of a sketch and its way back move the picture to the new view
(`src/app/cam_move.blood`): 0.28 s, a zoom key 0.15 s. `Session.cam` is the new view at once, so a click finds what stands
there at the end of the move. Only the picture (`render`) is on its way.

- The picture depends on the clock, not on a count of frames: `Session.tick(now_ns)` once in each turn of the window's loop.
  More than 33.3 ms between two turns ends the move with the end picture.
- A press, the wheel, a drag of the view, Persp/Flat, Photo mode and another view command end a move. A new move starts at the
  picture that shows.
- Another project, and a Fit that waited for the model, set the view at once.
- With Reduce Motion on in macOS the views jump (read when the window opens). They jump in scripts too, until the action `glide`.

## Print check

`CMD_CHECK` toggles it. `check_lines()` returns lines with a level (0 good, 1 note, 2 warning, 3 problem) from
`pc_check` on the visible bodies with the chosen printer and material: size and fit on the bed, volume, mass, layers,
support area, thinnest wall, plus each `PcIssue`. Printer and material are choices in the window's print-check section (`Session.set_printer`, `Session.set_material`) and are saved in the document.

## Photo mode

`CMD_PHOTO` (`Shift+P`) shows a ray traced picture of the model in place of the drawn view. A rough preview comes first. Then the
picture gets one pass after the other while the view rests, until it is done. The panel **Photo** has the choices Studio, Finish and
Quality, the flag Printed look, and the buttons Save photo and Back to model. `Esc` goes back too. A command that changes the model leaves the mode first.

| Quality | Done when the grain is at most | and at the latest after |
|---|---|---|
| Draft | 3 % of full white | 32 passes |
| Normal (the default) | 1.3 % | 256 passes |
| Fine | 0.65 % | 1024 passes |

- The grain is measured on the picture itself (`src/render/rt_noise.blood`): the passes fall into two halves, and the two halves differ
  only by their grain. The meter reads after every second pass, from pass 8 on, and takes the third worst tile of 16 x 16 pixels in every
  block of 3 x 3 tiles. On a Retina screen the limit is 1.2 times as high, because the pixels are smaller.
- The passes run on all threads, in steps of about 30 ms. Between two steps the window handles its events. A new picture goes to the window at
  most eight times a second. When a picture costs much, the next one waits 16 times as long as that cost, but not longer than two seconds. The
  preview, the first whole pass and the last picture always come at once.
- A script (`--run`) has a clock of its own, and each turn of its loop traces 16 rows (`wait:1000` is ten turns). So its pictures are the
  same on every machine.
- The chip at the top of the view says "Photo preview", then "Photo pass 84 of 256", then "Photo done at pass 146 (clean)" or
  "Photo done at pass 256 (limit)". In Photo mode it does not say the time of the last replay.
- A change of the view, the model, the colours, the studio, the finish or the printed look starts the picture again. A change of the quality
  does not: the picture goes on, or it is done at once.
- Save photo never writes the picture from before a change. Until the tracer had its next step it says "The photo is not ready yet".
- `Shift+L`, `Shift+F` and `Shift+Q` go to the next studio, finish and quality. The quality is kept in `settings.json` as `photo_quality`
  (no field = Normal).
- `--shot out.png --photo N` makes a picture of exactly N passes. The grain and the quality do not count there, so the same command gives
  the same photo each time. Its chip says "Photo N passes", and the panel has no Quality row.
- `--photo-bench FOLDER --scene demo|bin|rod|ball` says how long Photo mode needs for its picture and where the time goes. It opens no
  window. The options that compare two versions of the tracer are in the header of `src/app/photo_bench.blood`.

## Shell duties

- Panels as drawn above, from `toolbar()`, `doc.bodies`, `doc.d.features` + `doc.errors` + `doc.d.cursor`, `panel()`, `doc.d.params`.
- Step row: click = `click_step`; small buttons: on/off (`toggle_step`), delete (`delete_step`); a (!) with the error text under the row when `doc.errors[i] != ""`. A step that picks from an earlier one stands under it, indented by its depth: the list reads as a feature tree. A thin "history marker" row can be clicked into any position (`set_marker`).
- Body row: eye (`toggle_body_hidden`), colour chip cycling 8 colours (`set_body_color`), click = `click_body`, double-click to rename.
- Panel: one text field per `SesField` (commit on Enter, Tab or blur with `set_field`; Esc reverts; a click selects the whole number, so typed digits replace it, and the next click places the caret; the text of a sketch text keeps the caret), a checkbox per `SesFlag`, a segmented control or select per `SesChoice`, buttons per `SesButton` (`command(cmd)`). Re-sync the field texts whenever `panel_rev` changes. Field error text in red under the field.
- Bar beside the selection (`ses_quick.blood`): at most six tools for what is selected. It stands above the selected bodies, else below them,
  else right or left of them (`ses_quick_place`). When they leave no room, the body of the last click counts alone, then the selected face or
  edge alone. In a sketch: the shapes with a selected part, then the selected parts, then the last one. The bar always stays in the view, above the hint.
- Arrow keys (`ses_nudge.blood`, `shell_nudge.blood`): Up and Down in a number field change the number by the step of the field (`SesField.nud`: step, limits, whole numbers) and set it as Enter does. The field keeps the focus with the whole number selected. A typed number that is not set yet counts. In a formula, a name or a text the two keys move the caret. The presses in one field are one change for Undo, until another change, a command or the end of the focus. `Cmd+Z` in the field takes them back, as long as the field stays (`nud_follow`: a field that goes away with the focus in it gets no Blur). The named values work the same. The value of a new name changes only its text, and in the view the keys change the last number that is typed.
- Parameters (named values): rows "name = expression -> value unit"; the unit comes from the expression (`expr_unit_word`), and under a name
  other things use, "used by" lists them (`doc_param_uses`). A field whose text is a name or uses one wears a mark. Add row; uses
  `set_param` / `remove_param`. A click selects the whole expression, as in the panel. When a value edit breaks a later step the message
  names the change: "wall_t = 80 breaks Step 2, Shell 1: ...". A sketch dimension carries a name of its own (`SkCon.name`, typed in the Name
  field beside its size): constraints after it use the name, and `sks_seed_names` puts the named dimensions into the env before the solve.
  Each empty field of the add row shows an example (`wall`, `2.4 or width / 2`) and has a tip until it has the focus. A line under the row says what
  the block is for while there is no value. A refused name or value stays in its fields, and the message gives the reason of the session.
- Command palette: all `ses_commands()` filtered by a case-insensitive substring. The exact name comes first, then the names that start with the text, then the rest. Enter runs the first match.
- Toast when `toast_seq` changes. It shows for 2.5 s, a long one for the time to read it (`shell_toast_ns`, at most 12 s), or until the x or
  the next message. No message needs an answer: a question, an offer and "Working on ..." have a box that stays, and the error of a step or a
  field stays at that step or field. A message that is wider than the window less 200 points takes more lines, at most 6. A path without spaces
  can be wider than a line: then its folders give way, from the middle, and the name of the file stays (`shell_short_path`):
  "/Users/ann/…/out/look/lid-photo-1.png". A name that is itself wider than a line loses its middle and keeps both ends.
- `request != 0`: run the file dialog / IO in the main loop (not in `on`), then call the matching session function and clear it. New, Open, Example and a recent file with unsaved changes ask "Save changes?" at the same press (`shell_next_action`; the live loop and `sht_turn_one` of the trace keep one order). Enter is Save, Esc is Cancel, and Discard needs a click.
- **A project file that leaves out sizes of a step**, because somebody changed it by hand, opens with the standard values for them, and the
  message names the steps: "Opened lid.bloodcad. Box 1 has standard values for sizes that the file leaves out". This is no work of the
  person, because the file gives the same document at each open: no star, no question, no recovery copy, and a start with this file still
  offers the work of a crashed window. The next Save writes the sizes. Recover and the command line say the same. Sizes that a kind of step
  got later are no loss: an old project opens without a word.
- File panels start in the folder of the project, else in the folder of the last file that a panel gave since the start of the program.
- The Save panel shows the whole file name and gets no file type, because macOS adds the ending of a type that no program declares a second time. A missing ending is added. The panel did not ask about that file, so a file that is there already is not replaced: "lid.bloodcad is there already. Pick it in the panel to replace it, or type another name".
- Save photo writes `NAME-photo-N.png` with the first free N beside the project. Without a project file, or when its folder is gone, it asks with a Save panel. It never writes to the working folder without a question.
- Recovery: unsaved work is kept in a journal, and the next start offers it. See "The journal". (An old `~/.bloodcad/recover.bwproj` is still opened at the start: "Recovered unsaved work".)
- One turn of the loop (`shell_turn`) shows one frame. The order: the events; `shell_turn_open` (the panels as the events left them; it names the file action that waits); that action; the answers of the geometry process; the size and the move of the view; its picture; the journal, the messages, the tips, the readout; `shell_turn_close` (the panels again when something changed, then the frame). Each frame waits for the screen, so a second one in a turn would halve the pictures in a second. So a change of a panel shows together with the picture of the view. It shows first, in a frame of its own, only when slow work follows in the same turn:

  | Slow work | Rule |
  |---|---|
  | A file panel, an import, an export | `shell_waits` |
  | Photo mode builds its scene (or can do it), starts another look, or works on the passes, but not while only the view moves | `Session.photo_slow` |
  | The first picture of the window | `shell_slow` |
  | The sharp picture, 200 ms after the last change of the view | `shell_slow` |
  | An answer of the geometry process with more than 2.5 million bytes (about 90,000 triangles), but not while the hand pulls | `geo_heavy` |

  A turn without a change shows no frame, but for two cases (`shell_show`). The system had no place for the last frame: `ui` forgets such a frame, so it shows again after 0.5 s, and again, until the window takes it. And the last frame said that something moves while nothing moves any more: one more frame says so, or the screen would wake the loop at each refresh. `Shell.n_frame` counts the frames that the window took. The loop of a script (`sht_turn_one`) calls the same `shell_turn_open` and `shell_turn_close`.
- `BLOODCAD_TURN_BENCH=1` measures this loop in the real window with events of its own, prints pictures, frames and turns in a second, and closes the window after 25 s. `BLOODCAD_TURN_BENCH=large` does the same with 471,968 triangles (`src/app/turn_bench.blood`). The script drags in the window, so it has a model of its own and keeps no file: no settings, no recent projects, no journal. It does not start with a project on the command line, without `HOME`, or with a `HOME` that holds anything but `.bloodcad`, because that can be the one of a person: one line on the error stream says why, and the exit code is 2.
- Rendering: after each event, `if ses.render(false)` upload with `replace_image` and invalidate. When nothing happened for 200 ms and `scale > 1`, `render(true)` once.
- `BLOODCAD_LOG_A11Y=1` prints what assistive tools send and which command ran (`src/app/btn_log.blood`). Each turn of the window then first builds the list of all nodes: leave it off when you measure time. `--bench` does not read it.
- `bloodcad --shot out.png [--demo] [--run "cmd,cmd,..."] [--size 1280x800]`: offscreen window, optional demo document, run command ids, write the PNG. This is how the app is checked without a person.

## The journal: unsaved work after a crash or a closed window

Each window has one folder, `~/.bloodcad/journal-N` (N from 1 to 40). A lock file beside it keeps other windows out. The journal writes
nowhere else, and it does not change the project file format.

| File | Holds |
|---|---|
| `doc.json` | the document, the list of its meshes, and the open sketch when it has work |
| `assets/` | the meshes |
| `path.txt` | the project file that the work belongs to |
| `kept.txt` | only in a folder whose work was opened, but did not come back whole |

- **Unsaved work** (`Session.unsaved`) is a change of the document, an open sketch with work, or a line with two or more points that is not
  finished. Points that Undo or Backspace took count while Redo can put them back. The title shows it: "BloodCAD - not saved", or "lid * - BloodCAD" with a project file. A document without a file, a step and a
  named value holds nothing, also with another printer or material: no question, no copy, no offer.
- **Undo back to what the file has** (`Doc.like_file` compares the text of the file): the star goes and no copy stays, because the file has
  all of it. While Redo can bring back work from after the file was written, New, Open, Example and a recent file ask "Discard the undone
  work?". Enter and Esc keep it, and there is no Save button: Save cannot keep it. After a recovery the program does not know what the file
  has, so the star stays until the next Save.
- **All steps were deleted or undone** in a document without a file: it is work while Undo or Redo can bring a step or a named value back.
  New and Open ask. The copy has no undo list, so it holds the last work: the newest state that holds something. Steps that were deleted one
  after the other come back together. The copy never goes back past an edit: a step that was deleted before the last edit stays away.
  Printer and material are a setting, not a step: the copy has the ones of now, as after Undo.
- **All shapes of the open sketch were deleted or undone:** the copy holds the last ones, by the same rule. But when the document has them,
  because it is the sketch of a step, the copy holds the sketch as it is. A change that was undone stays undone. When the last work was an
  unfinished line, and Undo or Backspace took its points back, the copy holds the whole line and the shapes that were there with it.
- **Write:** 250 ms after the last change, on a thread, and not while the button is held. But a change waits 15 s at most: a longer drag is
  written while it goes on, and so is work after a release that got lost. The window writes it once more when it closes, because there is no
  question then. Save, New and a discarded sketch take the journal away.
- **Recover** opens the document and then the sketch, with its plane, its tool and the points of a line that was not finished. Not kept: the
  undo lists, the selection, the numbers of the tools, an open Offset, Mirror or Row, and the open Extrude that the sketch came from.
- **The question** "Unsaved work found": Enter presses Recover. Esc and a click outside are "Ask next time". Only a click on Discard deletes
  the work.
- **A loss has a name:** "Recovered unsaved work. The open sketch could not be brought back". A sketch part that is damaged, or that does not
  fit the document, costs only the sketch. The old folder then stays, and later starts offer it after all other folders, until
  Discard or a Recover that brings everything back.
- **Too large** (over 64 MB): "The open sketch is too large for the recovery file. Finish it, then save". The document and the name
  of its file are written without the sketch. When the document alone is too large, the last copy stays: "The project is too large for the recovery file. Save it".
- When the copy cannot be written after Recover, the message gives the reason, and the old folder stays.
- A journal without a sketch part still opens. A build from before the sketch part ignores it and then clears the journal: accepted, because
  no older build is in public use.

## Quiet layout

Stage 2 of the Quiet layout (design: `docs/superpowers/specs/2026-12-27-quiet-layout-design.md`).
The old layout stays the default until stage 3. The setting is `layout` in `settings.json`
(`thm_layout_load`/`thm_layout_save`; empty, missing or unknown reads as "old"); the window command
`CMD_LAYOUT` ("Quiet layout on/off", no hotkey, row under View's "More") toggles `Session.quiet`,
and `shell_live` saves the choice when it changes.

**Window.** `lay_of(w, h, mac, quiet)` cuts the window into tiles (`Lay`): in Quiet there is no top
bar and no side columns — a 56-point rail on the left, a bottom line, and the view takes the rest
(at least 85.8% of the window at 1000x640). Overlays (readout, chips, lists, tool panel) float over
the view; `lay_give_way` moves a panel out from under them.

**Rail** (`rail.blood`). Seven tools (Sketch, Box, Push/Pull, Round edge, Shell, Hole, Move; four in
a sketch: Pick, Line, Rectangle, Circle), then five group fly-outs per mode. Normal: Add (15),
Change (17 in sight, 28 under "More"), Maker (10), File (7 + 10), View (11 + 17). A sketch: Draw
(15), Edit (9), Rules (13 constraints), File, View. Nine commands are fixed buttons of the bottom
line and have no row (Undo, Redo, OK, Cancel); Sweep stands twice (Add and the sketch Edit). The
group keys a/n/m/l/w/d/i/u never collide with a plain hotkey. `rail_keys_on` silences the keys while
a task runs, a size is typed, the prompt has text, or a sketch has an edit open, a point placed or a
bridge end chosen.

**Search** (`cmd_find.blood`). `cmdf_list(commands, can, query)` ranks matches: whole text first,
then title prefix, then a title word, then another name of the command (`cmdf_words`), then
containment; runnable commands come first within each class. It replaces the old substring filter;
the palette keeps its behaviour of running the first match with Enter.

**Chips and hint** (`quiet.blood`). Three chips at the upper right — Bodies, Steps, Values — and a
fourth while the print check is on ("Check: 2 problems"). A failed step makes the Steps chip bad
("Steps 2, 1 failed"). `quiet_hint` takes the bottom-line ending out of a panel's hint text.

**HUD.** In Quiet `SesHud.bare`: the picture keeps only the scale bar and the photo note; brackets,
view chip and hint live in the window.
