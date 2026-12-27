# Click-through of the live window

Test copy: `out/bloodcad_next` at commit 3f214aa, with its own home folder. State per row: pass, FAULT, or blank (not reached).

## Faults found

| # | Where | What happens | Weight |
|---|---|---|---|
| 1 | Every button | An accessibility press (AXPress) is accepted and does nothing; only a real mouse click works. | Major for assistive tools |
| 2 | Add: Box, Cylinder, Sphere, Cone, Ring | Each new body starts at the origin, inside the last one. After five tools you see one box. | Major (first use) |
| 3 | Top bar: Persp / Flat | The switch works and the model stays in place, but the two zoom buttons move 11 pt when the label changes. | Minor |
| 4 | Start, after a crash or kill | "Unsaved work found" shows for a session that had no step. | Minor |
| 5 | Sketch | The view does not turn to the sketch plane. Seen live. | Major (known) |
| 6 | Save | The Save panel offers the name `part.bloodcad.bloodcad`: the ending is there two times. | Major |
| 7 | Save | The Save panel starts in Documents, not in the folder of the last project. | Minor |
| 8 | Add: primitives against Maker | A Maker part (grid plate, bolt, nut) is placed beside what is there. A primitive is not (fault 2). | part of 2 |
| 9 | Command list | The last row (Chamfer) is cut to 6 pt at the lower edge of the list. | Minor |

## Coverage

Pass 1 (2026-12-27): 35 of 137 commands driven in the live window. Not reached: most Change tools that need a
picked face or edge, the sketch tools other than Rectangle, the body tools, the export formats (no file was
written, because the file panel opens in the owner's Documents), hotkeys, themes, Option+drag.

Method note: the window takes real mouse clicks only (fault 1), so each click was sent as a 1 pt drag.

## Known before the pass

- Hint in the view is cut at a 1000x640 window.
- Sketch on a face does not turn the view.
- Buttons ignore accessibility presses.

## Commands

| Group | Command | Key | State | Note |
|---|---|---|---|---|
| Edit | Select | V | | |
| Add | Sketch | K | pass | live: enters sketch mode on the bed; see fault 5 |
| Add | Box | B | pass | live: button and hotkey B; see fault 2 |
| Add | Cylinder | C | pass |  |
| Add | Sphere |  | pass | makes the body; see fault 2 |
| Add | Cone |  | pass | makes the body; see fault 2 |
| Add | Ring |  | pass | makes the body; see fault 2 |
| Change | Extrude | E | pass | live |
| Change | Revolve |  | | |
| Change | Push/Pull | P | | |
| Change | Round edge |  | pass | live: by edge drag; stops at the largest radius with a message |
| Change | Chamfer |  | | |
| Change | Shell |  | pass | live |
| Change | Hole | H | | |
| Change | Move | G | | |
| Change | Turn | R | | |
| Change | Scale | S | | |
| Change | Mirror |  | pass | live: panel only, cancelled |
| Change | Row pattern |  | pass | live |
| Change | Circle pattern |  | pass | live |
| Change | Combine |  | | |
| Change | Split |  | | |
| Change | Grow/Shrink |  | pass | live: panel only, cancelled |
| Change | Duplicate | Cmd+D | | |
| Change | Delete | Delete | | |
| Maker | Gridfinity bin |  | pass | live |
| Maker | Gridfinity baseplate |  | pass | live: placed beside the bin |
| Maker | Bolt |  | pass | live |
| Maker | Nut |  | pass | live |
| Maker | Threaded hole |  | | |
| Maker | Threaded rod |  | | |
| Maker | Magnet pocket |  | | |
| Maker | Magnet |  | | |
| Add | Loft |  | | |
| Add | Sweep |  | | |
| Change | Unfold sheet |  | | |
| Change | Loft guide |  | | |
| Sketch | Edit sweep path |  | | |
| Sketch | Open line |  | | |
| Sketch | Text |  | | |
| Sketch | Arc |  | | |
| Sketch | Round corner |  | | |
| Sketch | Airfoil |  | | |
| Sketch | Airfoil file (.dat) into the sketch |  | | |
| Sketch | Trim |  | | |
| Sketch | Offset |  | | |
| Sketch | Mirror shapes |  | | |
| Sketch | Row of shapes |  | | |
| Sketch | Circle of shapes |  | | |
| Sketch | SVG or DXF into the sketch |  | | |
| Sketch | Spline |  | | |
| Sketch | Curve |  | | |
| Sketch | Bridge |  | | |
| Add | 3D curve |  | pass | live: Iso draws; Front refuses with a message; drag in Front lifts the point |
| Add | 3D bridge |  | pass | live: closes its own curve |
| View | Curvature comb |  | | |
| Add | Plane |  | | |
| Add | Axis |  | | |
| Add | Top plane (XY) |  | | |
| Add | Front plane (XZ) |  | | |
| Add | Side plane (YZ) |  | | |
| Change | Taper |  | | |
| Change | Move face |  | | |
| Change | Scale face |  | | |
| Change | Resize hole or boss |  | | |
| Change | Tilt face |  | | |
| Change | Merge faces |  | | |
| Change | Remove feature |  | | |
| Change | Move hole |  | | |
| Change | Align |  | | |
| Change | Separate pieces |  | | |
| Change | Sew surfaces |  | | |
| Change | Patch holes |  | | |
| Change | Fill space |  | | |
| Body | Place (no step) |  | | |
| Body | Undo placement |  | | |
| Body | Group bodies |  | | |
| Body | Ungroup |  | | |
| Body | Bake (freeze steps) |  | | |
| Body | Reference body on/off |  | | |
| Maker | Drop to bed |  | | |
| Maker | Lay flat for printing |  | | |
| Sketch | Rectangle |  | pass | live |
| Sketch | Circle |  | | |
| Sketch | Polygon |  | | |
| Sketch | Slot |  | | |
| Sketch | Rounded rectangle |  | | |
| Sketch | Line path |  | | |
| Sketch | Pick |  | | |
| Sketch | Finish sketch |  | pass | live: goes on to Extrude |
| Sketch | Edit sketch |  | | |
| Edit | Lock X axis | X | | |
| Edit | Lock Y axis | Y | | |
| Edit | Lock Z axis | Z | | |
| File | New | Cmd+N | pass | live: asks Save changes? |
| File | Open... | Cmd+O | | |
| File | Save | Cmd+S | FAULT | live: panel opens; default name is part.bloodcad.bloodcad (fault 6); not saved |
| File | Save as... | Shift+Cmd+S | | |
| File | Import STEP, STL, 3MF... |  | | |
| File | Export STL... | Cmd+E | | |
| File | Export 3MF... |  | | |
| File | Export OBJ... |  | | |
| File | Export... |  | pass | live: menu opens, no file written |
| File | Export STEP... |  | | |
| File | Export IGES... |  | | |
| File | Export BREP... |  | | |
| File | Export glTF... |  | | |
| File | Export DXF... |  | | |
| File | Export SVG... |  | | |
| File | Save picture... |  | | |
| File | Open example |  | | |
| Edit | Undo | Cmd+Z | pass | live |
| Edit | Redo | Shift+Cmd+Z | pass | live |
| Edit | OK | Enter | pass | live |
| Edit | Cancel | Esc | pass | live |
| View | Hide selected |  | | |
| View | Show all |  | | |
| View | Fit all | F | | |
| View | Front view | 1 | pass | live |
| View | Back view |  | | |
| View | Left view |  | | |
| View | Right view | 3 | pass | live |
| View | Top view | 7 | pass | live |
| View | Bottom view |  | | |
| View | Iso view | 0 | pass | live |
| View | Flat view (no perspective) | 5 | pass | live: toggles, model stays |
| View | Zoom in | = | | |
| View | Zoom out | - | | |
| View | Print check |  | pass | live |
| View | Show edges |  | | |
| View | Snap to grid |  | | |
| Look | Next theme | Shift+T | | |
| Look | Photo mode (ray traced) | Shift+P | pass | live |
| Look | Save photo | Shift+Cmd+P | | |
| Look | Next photo studio | Shift+L | | |
| Look | Next photo finish | Shift+F | | |
| Look | Printed look (layer lines) |  | | |
