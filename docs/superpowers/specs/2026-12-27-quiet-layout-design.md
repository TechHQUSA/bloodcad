# The Quiet layout: one rail, one view, one line

*   **Author:** BloodCAD owner, with Claude
*   **Status:** Signed off by the owner on 2026-12-27, with the recommended answer to each open question (the five groups of the program; seven tools on the rail; build the two remedies if the speed gate fails, then compare on an old Mac; site colours after stage 2 with the mono face for numbers and keys only; the view returns after a sketch). The build starts after the fault fixes land.
*   **Date:** 2026-12-27

--------------------------------------------------------------------------------

## Overview

The window of BloodCAD shows 53 buttons before you do anything. The panels and
bars take 46 % of a 1280x800 window and 57 % of a 1000x640 one.

This design replaces the two side columns, the top bar and the status bar with
three small parts:

*   a **rail**, 56 points wide, on the left. It has 7 tools that start with one
    click, and 5 groups. A group opens a **fly-out** with its commands.
*   a **bottom line** with Save, Undo, Redo, a prompt that finds a command by
    its name, the hint, and Fit.
*   three **chips** at the top right (Bodies, Steps, Values). A click opens
    their lists. They start closed.

The panel of the open tool floats over the view, at one fixed place: the upper
left. You can drag it away.

The view takes 88.7 % of a 1280x800 window and 85.8 % of a 1000x640 one. No
command goes away and no command changes what it does.

The work has 3 stages and one optional stage. The old layout stays the default
until stage 3. Between stage 1 and stage 2 there is a gate: a speed measurement
that can stop the work.

Three small changes that were in the first version (a number in a drag, the
sketch turns the view, camera moves) have their own document,
`2026-12-27-small-wins-design.md`. They do not depend on this one.

Fault numbers (F23) are those of `docs/click-through.md`. Line numbers are of
commit `6223026`. The trace and the command pass changed after it; what this
document says about them is true for `cfff97f`.

### What can go wrong (read this first)

The first two are the weakest points of this design.

1.  **Old machines get slower.** The view has 1.65 times the points of today's
    view at 1280x800 and 2.0 times at 1000x640, and the program draws it in
    software. On the slow cores of an Apple M4 one turn of the window's loop
    takes 61 ms in place of 42 ms at 1280x800. Today's window does not reach 60
    pictures per second there either. **The speed gate will probably say no at
    the first try.** There are two remedies to measure before the work stops
    (see "The speed gate"). No old machine was at hand.
2.  **Finding a command can take longer.** Today 34 tools show their names on
    the left. In Quiet 7 do, and the others stand behind the words Add, Change,
    Maker, File and View. The click count of goal 3 is for a person who knows
    the right word. No usage data exists. Mitigation: groups that keep today's
    names, a search that knows other words ("fillet"), and a timed test with a
    person after stage 2 that can fail.
3.  **Change is a long group.** It has 45 commands, 17 of them in sight and 28
    under "More". This follows the program's own table, so nothing moves to a
    new heading. Splitting it is the first question at the end.
4.  **The tool panel can cover the work.** It stands at a fixed place and does
    not look for a free one. A large body can lie under it. Mitigation: Fit uses
    the part of the view beside the panel, you can drag the panel, and it gives
    way to the arrow of the tool.
5.  **The cause of the accessibility fault is not known** (see "Accessibility").
    Stage 1 finds it on one button in a live window, before any other row is
    built. If it is in the `ui` package, this project cannot fix it, and goal 6
    waits.
6.  **Two layouts live side by side in stage 2.** Every change to a panel must
    work in both. Mitigation: the same trace scripts run in both, and a script
    compares the results.
7.  **Other work goes on in the same files.** The fault pass changes the window,
    the trace and the command pass. Each stage starts from a commit without open
    changes in these files.

The strongest argument against this design: today's left panel is dense, but
every tool has its name on the screen, and one click starts it. A person who
knows the program is faster with it. The owner has chosen the quiet window
because "the side UX is too busy".

## The Problem

All numbers come from the code and from pictures and traces made with
`out/bloodcad_next --shot ... --mac`.

1.  **The panels and bars take almost half of the window.** The left panel is
    210 points wide, the right column 290, the top bar 68 (28 of them for the
    macOS title strip), the status bar 26.

    | Window | View today | Share of the window |
    |---|---|---|
    | 1280x800 | 780x706 | 53.8 % |
    | 1000x640 | 500x546 | 42.7 % |

2.  **53 buttons show in the default state.**

    | Group | Buttons | Where |
    |---|---|---|
    | Add | 10 | left panel, 97x28 points each |
    | Change | 17 | left panel |
    | Maker | 7 | left panel |
    | Commands of the top bar | 17 | New, Open, Save, Import, Export, Undo, Redo, views, zoom, Fit, Photo, Print check |
    | The button "Commands" | 1 | top bar |
    | Theme | 1 | status bar |

    Sketch mode replaces the left panel with up to 24 buttons (Draw 14, Edit 7,
    Sketch 3). At 1000x640 the last buttons of Maker need scrolling.
3.  **The hint is on the screen three times and still cut (F27).** It stands in
    the view, in the status bar and in the tool panel. At 1000x640 the view has
    room for 38 characters, and 69 of the 104 hint texts are longer.
4.  **The tool panel is far from the work.** It is in the right column, at the
    edge of the window.
5.  **9 buttons of the top bar have no name.** New, Open, Save, Import, Undo,
    Redo, Fit, Zoom in and Zoom out are symbols, and on macOS their tooltip does
    not come (F26).
6.  **Assistive tools cannot press a button (F23).** The press is accepted and
    nothing happens.
7.  **Some commands have no button at all.** Save as, Save picture, Open
    example, Show all, Show edges, Snap to grid, Printed look and the three
    planes are only in the command list.

### Faults of `docs/click-through.md` and this layout

| Fault | What | Who fixes it |
|---|---|---|
| F23 | A press by an assistive tool does nothing | Stage 1 on one button, stage 2 on every row of Quiet. Only a live window can prove it |
| F26 | No tooltip on the macOS top bar | Stage 1 |
| F27 | The hint is cut | Stage 2, in Quiet: the hint has one place with room for the longest one |
| F31 | The command list starts another command than the one with the exact name | Stage 2, in both layouts: they use the same search |
| F46 | The text of a failed step is cut in the list of steps | Stage 2, in both layouts |
| F59 | The last row of the command list is cut | Stage 2, in Quiet: the list shows whole rows |
| F58, a part of F62 | Zoom buttons move; the title has the name two times | Go away with the old layout |
| F11, F12, F14 | Sketch at an angle, arrow that cannot be dragged, sketch on its edge | `2026-12-27-small-wins-design.md` |
| F24, F57 | Fit goes too near; the start distance is not one number | The fault pass. Fit changes here too: see "The tool panel" |
| F39 (a part) | Show all and the axis locks can do nothing and say nothing | The fault pass gives them a message. Quiet then shows it |
| F45, F51 | The bar beside the selection covers the body; the first hint | The fault pass |

The fault pass runs at the same time as this work. If it fixes F26, F31, F46 or
F59 first, the stage keeps that fix and its script.

The other faults are not about the layout. They stay, and have their own fixes.

## Goals

"Default state" means: one body, nothing selected, no tool open, no list open.
Each goal has a number that a test can check, and says how it can still fail.

1.  **The view gets the window.** At 1280x800 the 3D view is at least 88 % of
    the window, at 1000x640 at least 85 % (today 53.8 % and 42.7 %). In the
    default state nothing covers at least 87 % and 84 %. With the Box panel
    open, 80 % and 73 % stay free.
    *   Measure: a window test reads the rectangle of the view and of every
        overlay at both sizes.
    *   Can still fail: lists that stay open cover more. The test does not know
        how a person leaves the window.
2.  **Few buttons.** At most 20 things can be pressed in the default state
    (today 53): 12 on the rail, Save, Undo, Redo, the prompt, Fit, 3 chips.
    *   Measure: a window test counts the button nodes of the accessibility
        tree.
    *   Can still fail: every new feature wants a place here. Then the test
        fails, and this goal must be changed openly.
3.  **The common commands stay close.** For the 20 commands of the table below,
    the sum of the clicks is at most 24 when the slower order is counted (today
    20). None of the 20 needs more than 2. (A row under "More" needs 3.)
    *   Measure: a trace script runs each command with `press:CMD` in both
        orders; the trace line counts the presses.
    *   Can still fail: the 20 commands are an assumption, and the count says
        nothing about the time spent looking. **The real check is a person**:
        see "The find test" in stage 2.
4.  **No text is cut.** At 1000x640 every hint, message, label, title and error
    is whole. Names that the user typed may be shortened.
    *   Measure: the whole command pass runs at 1000x640. In every `look` no
        text has the `cut` "end", "box" or "all", except user names. The value
        "lines" (the text took a second row) is allowed for messages, errors and
        notes.
    *   Can still fail: the runs do not reach every text. `texts.txt` of the
        pass lists those that they reach.
5.  **Every command has a place and is found by its name.** Each of the 151
    commands (150 of today and "Quiet layout on/off") is in one group or is one
    of 4 fixed buttons. Its title, typed into the prompt, finds it first. 96 of
    them are in sight in a fly-out and have a path of 2 keys. All 75 commands
    that have a button today are among these or are fixed. All hotkeys of today
    stay.
    *   Measure: unit tests over the command table. The command pass also
        presses the button of every command. Today it skips 25, because no
        button is on the screen. In Quiet it may skip only 210, a button of the
        constraint panel that is no command of the table.
    *   Can still fail: a row can exist and do nothing in some mode. The command
        pass runs every command in Quiet for this.
6.  **Assistive tools can press everything outside the 3D view.** Each pressable
    is one accessibility node with a name, and a press on it does what a click
    does. **Edges, faces and points in the 3D view cannot be picked by an
    assistive tool, today or in Quiet.** So 99 of the 150 commands can be
    completed without the view, and 51 cannot (the list is in "Accessibility").
    *   Measure: the new trace action `say:NAME`, which presses the node with
        this name and fails if there is none or more than one. A window test
        checks that no button is without a name and that no name comes two times
        in one part (rail, fly-out, bottom line, chips, a list, tool panel).
    *   Can still fail: the trace starts where the system hands the event to the
        program. Only a live window shows that the event arrives.
7.  **The window is not slower than the gate allows.** The numbers are in "The
    speed gate".
    *   Measure: the line `turn` of `--bench`.
    *   Can still fail: slow cores of a new machine stand in for an old one.
8.  **A failed step is visible while the lists are closed.** One frame after the
    result of a replay arrives, the Steps chip shows the failure. (A slow replay
    runs in a second process, so the result can come many frames after the
    change.)
    *   Measure: a trace script makes a box lower than its round needs. The next
        `look` draws one frame, and in it the chip has the text "Steps 2, 1
        failed".
    *   Can still fail: nobody looks at the chip. A message says it too, but the
        next message replaces it.

### The 20 most used commands

"Tool first": nothing is selected, you click the tool and then pick. "Selection
first": you have picked, and the bar beside the selection offers the tool. A
pick is not counted; it is the same in all columns.

| Command | Today | Quiet, tool first | Quiet, selection first | Where in Quiet |
|---|---|---|---|---|
| Sketch | 1 | 1 | 1 | rail |
| Rectangle, in a sketch | 1 | 1 | 1 | rail |
| Circle, in a sketch | 1 | 1 | 1 | rail |
| Finish sketch | 1 | 1 | 1 | tool panel |
| Extrude after a sketch | 0 | 0 | 0 | opens by itself |
| Box | 1 | 1 | 1 | rail |
| Cylinder | 1 | 2 | 2 | Add |
| Push/Pull | 1 | 1 | 1 | rail; bar |
| Round edge | 1 | 1 | 1 | rail; bar |
| Chamfer | 1 | 2 | 1 | Change; bar |
| Shell | 1 | 1 | 1 | rail; bar |
| Hole | 1 | 1 | 1 | rail; bar |
| Move | 1 | 1 | 1 | rail; bar |
| Duplicate | 1 | 2 | 1 | Change; bar |
| Delete (always after a selection) | 1 | 1 | 1 | bar |
| Undo | 1 | 1 | 1 | bottom line |
| Save | 1 | 1 | 1 | bottom line |
| Export STL | 2 | 2 | 2 | File |
| Fit | 1 | 1 | 1 | bottom line |
| Print check | 1 | 2 | 2 | View |
| **Sum** | **20** | **24** | **22** | |

**The limit of 24 costs buttons.** The limit and the number of buttons pull
against each other. With only Sketch and Box beside the five groups, the rail
has 7 entries and the window 15 buttons, but the sum is 29. This document takes
24 clicks and 20 buttons. The other choice is question 2 at the end.

Four Maker commands that had only a place under "More" in the first version
(Gridfinity baseplate, Threaded hole, Drop to bed, Lay flat) are now rows in
sight.

## Non-Goals

*   No command changes what it does.
*   No typed values in the prompt (`box 40 30 20`), no `name = value`. It finds
    a command, as Cmd+K does today.
*   No search for a free place for the tool panel, and no memory of where you
    dragged it.
*   No press-slide-release on the rail, and no fly-out that opens by hovering.
*   No rail that the user can arrange, and no user-defined keys.
*   No animation. Fly-outs, lists and the panel open at once.
*   No rework of old-layout code that stage 3 removes. In stage 1 one old button
    changes, as the proof. The other buttons of the left panel, the top bar and
    the status bar stay as they are until they go.
*   No native macOS menu bar, no font file, no second window, no change for
    touch or pen.

## The layout

```text
strip (28 pt)  macOS only: the title. The system takes every press in it
rail (56 pt)   7 tools and 5 groups. A group opens a fly-out over the view
view           the rest: (W - 56) x (H - 58) points on macOS
bottom line    30 pt: Save, Undo, Redo, the prompt, the hint, Fit
over the view  readout, chips and lists, tool panel, quick bar, messages
```

Everything over the view is an overlay. Opening a list or a panel does not
change the size of the view, so the picture is not drawn again.

On other systems there is no strip, and the view is 28 points higher.

### Default state (1280x800)

```text
+--------------------------------------------------------------------------+
| (x)(-)(+)             BloodCAD   bracket.bloodcad                        |
+-----------+--------------------------------------------------------------+
|  Sketch   | Everything: 40 x 30 x 20 mm    [Bodies 1][Steps 1][Values 0] |
|  Box      |                                                              |
|  Push/Pull|                       +----------+                           |
|  Round    |                      /          /|                           |
|  Shell    |                     /          / |                           |
|  Hole     |                    +----------+  |                           |
|  Move     |                    |          |  |                           |
|  -------  |                    |          |  +                           |
|  Add      |                    |          | /                            |
|  Change   |                    |          |/                             |
|  Maker    |                    +----------+                              |
|  File     |   Z                                                          |
|  View     |   +--X                                        |-- 20 mm --|  |
+-----------+--------------------------------------------------------------+
|[Save][<][>] [Space: find a command]  Click to select. Drag...      [Fit] |
+--------------------------------------------------------------------------+
```

### A fly-out open (Change, with "More" closed)

```text
|  Move     +----------------------------+                                 |
|  -------  | CHANGE                     |                                 |
|  Add      |  Extrude                 E |                                 |
| >Change<  |  Push/Pull               P |                                 |
|  Maker    |  Round edge              O |                                 |
|  File     |  Chamfer                 C |                                 |
|  View     |  ... 13 more rows          |                                 |
|           |  More                    > |                                 |
+-----------+----------------------------+---------------------------------+
```

"More" opens the other rows beside the first column, under the headings Change,
Body, Edit and Sketch.

### A tool running

```text
|  Sketch   | Body Box 1: 40 x 30 x 20 mm   [Bodies 1][! Steps 2, 1 failed]|
|  Box      |                                                              |
|  Push/Pull| += Round edge ============+         +----------+             |
| >Round<   | | Radius      [ 30    ] mm|        /          /|             |
|  Shell    | | The size is too large   |       /          / |             |
|  Hole     | | for this edge           |      +----------+  |             |
|  Move     | |-------------------------|      |          |  +             |
|  -------  | |   [OK]      [Cancel]    |      |          | /              |
|  Add      | +-------------------------+      |          |/               |
|  Change   |                                  +----------+                |
+-----------+--------------------------------------------------------------+
|[Save][<][>] [Space: find a command]  Click more edges to add...    [Fit] |
+--------------------------------------------------------------------------+
```

The panel always opens at the upper left of the view. Fit puts the body into
the part of the view beside it. (This drawing leaves out the chip "Values".)

### Sketch mode

```text
| >Pick<    | Everything: 40 x 30 x 20 mm    [Bodies 1][Steps 1][Values 0] |
|  Line     |                                                              |
|  Rectangle| += Rectangle 20 x 10 =====+      . . . . . . . . . . .       |
|  Circle   | | Width       [ 20    ] mm|      .  +-----------+    .       |
|  -------  | | Height      [ 10    ] mm|      .  |           |    .       |
|  Draw     | | X           [ 0     ] mm|      .  |           |    .       |
|  Edit     | | Y           [ 0     ] mm|      .  +-----------+    .       |
|  Rules    | |-------------------------|      . . . . . . . . . . .       |
|  File     | | [Finish sketch][Cancel] |   [Length][Fix][Offset]...       |
|  View     | +-------------------------+                                  |
+-----------+--------------------------------------------------------------+
```

The rail changes to the tools of a sketch. File and View stay. The bar beside
the picked part stays too.

### The command list open

```text
|           +------------------------------------------+                   |
|           | Hole                   Change          H |                   |
|           | Threaded hole          Maker             |                   |
|           | Resize hole or boss    Change, More      |                   |
|           | Move hole              Change, More      |                   |
+-----------+------------------------------------------+-------------------+
|[Save][<][>] | hole|                                                [Fit] |
+--------------------------------------------------------------------------+
```

The list stands above the bottom line. The window does not go dark.

### A 1000x640 window

```text
+----------------------------------------------------------+
|                 BloodCAD   bracket.bloodcad              |
+---------+------------------------------------------------+
| Sketch  | Everything: 40 x 30 x 20 mm  [B. 1][S. 1][V. 0]|
| Box     | += Box =============+                          |
| Push/P. | | Width  [40   ] mm |        +-------+         |
| Round   | | Depth  [30   ] mm |       /       /|         |
| Shell   | | Height [20   ] mm |      +-------+ |         |
| Hole    | |-------------------|      |       | +         |
| Move    | |  [OK]    [Cancel] |      |       |/          |
| ...     | +-------------------+      +-------+           |
+---------+------------------------------------------------+
|[Save][<][>] [Space: find a command]  Type a size   [Fit] |
+----------------------------------------------------------+
```

The view is 944x582 points. The chips have their full words; the drawing is too
narrow for them. The 12 entries of the rail need 537 points, with the line
between tools and groups. The program does not allow a smaller window.

### Where today's parts go

| Today | In Quiet |
|---|---|
| Left panel | The rail and its fly-outs |
| Top bar: New, Open, Import, Export | Group File |
| Top bar: Save, Undo, Redo, Fit | Bottom line. Fit is in the group View too |
| Top bar: views, Persp/Flat, zoom, Photo, Print check | Group View. The row of the current view is lit, as its button is today |
| Top bar: Commands | The prompt |
| Status bar: hint | Bottom line. This is its only place |
| Status bar: readout | Upper left of the view, one line of text |
| Status bar: triangles, replay time | Last line of the Steps list |
| Status bar: theme name | Group View, row "Next theme" |
| Right column: Bodies, Steps, Values | Chips and their lists, drawn by the same functions as today |
| Right column: print check with its two pickers | A fourth chip while the check is on. Its list opens when you turn the check on |
| Right column: panel of a tool, a sketch or photo mode | The tool panel |
| Panel "Imported body" (only a selection, no tool: `ses_panel.blood:321-327`) | The tool panel, at the same place, while the body is selected |
| "More tools for this" with only a selection | A last button "More" on the bar beside the selection. It opens these buttons in the tool panel |
| "More tools for this" in a sketch (`ses_quick.blood:175`) | At the foot of the sketch panel, as today. No other tool has this part |
| In the picture: corner brackets, view name, triangles, hint | Gone. The scale bar, the axis gizmo and the photo note stay |
| Bar beside a selection, messages, dialogs, offer of unsaved work, recent projects, progress of a slow step | Stay overlays. They take their place from the view of the layout and not from the widths of the old panels |

The tool panel shows a hint of its own only when it says more than the bottom
line. (Examples: "Fully defined", and the text of the panel "Imported body".)

## The rail and its groups

The first question at the end of this document is about this section.

**The rule of the table: no tool of Add, Change and Maker gets a new heading.**
The groups Add, Change, Maker, File and View are the groups of the program's own
command table (`ses_cmds.blood`). Its groups Body and Edit, and its two commands
that open a sketch again, go under Change. Its group Look goes under View. So a
person who knows today's left panel finds each tool under the same word.

Two kinds of entries stand on the rail:

*   **Tools** start with one click. Normal mode: Sketch, Box, Push/Pull, Round,
    Shell, Hole, Move. Sketch mode: Pick, Line, Rectangle, Circle.
*   **Groups** open a fly-out. Normal mode: Add, Change, Maker, File, View.
    Sketch mode: Draw, Edit, Rules, File, View.

All 151 commands: 147 have a row, and Undo, Redo, OK and Cancel are fixed
buttons. The letter runs the row while the fly-out is open. Rows under "More"
have no letter: the arrow keys reach them, and the prompt finds them by name.
The rows show the titles of the program; some are shorter in these tables
("Bake" for "Bake (freeze steps)").

| Group | Key | Rows | In sight | Under "More" |
|---|---|---|---|---|
| Add | `A` | 15 | Sketch `K`, Box `B`, Cylinder `C`, Sphere `S`, Cone `O`, Ring `R`, Sweep `W`, Loft `L`, 3D curve `U`, 3D bridge `D`, Plane `P`, Axis `A`, Top plane `T`, Front plane `F`, Side plane `I` | none |
| Change | `N` | 45 | Extrude `E`, Push/Pull `P`, Round edge `O`, Chamfer `C`, Shell `L`, Hole `H`, Move `G`, Turn `R`, Scale `S`, Mirror `M`, Row pattern `W`, Circle pattern `I`, Combine `B`, Split `T`, Grow/Shrink `K`, Duplicate `U`, Delete `D` | **Change:** Revolve, Taper, Move face, Scale face, Resize hole or boss, Tilt face, Merge faces, Remove feature, Move hole, Separate pieces, Sew surfaces, Patch holes, Fill space, Align, Loft guide, Unfold sheet. **Body:** Place, Undo placement, Group bodies, Ungroup, Bake, Reference body on/off. **Edit:** Select, Lock X axis, Lock Y axis, Lock Z axis. **Sketch:** Edit sketch, Edit sweep path |
| Maker | `M` | 10 | Gridfinity bin `G`, Gridfinity baseplate `B`, Bolt `O`, Nut `N`, Threaded hole `H`, Threaded rod `R`, Magnet pocket `P`, Magnet `M`, Drop to bed `D`, Lay flat for printing `L` | none |
| File | `L` | 17 | New `N`, Open `O`, Save `S`, Save as `A`, Import `I`, Export STL `E`, Export (the menu of formats) `X` | Export 3MF, OBJ, STEP, IGES, BREP, glTF, DXF, SVG; Save picture, Open example |
| View | `W` | 24 | Fit all `F`, Front view `V`, Right view `R`, Top view `T`, Iso view `I`, Flat view `L`, Zoom in `Z`, Zoom out `O`, Photo mode `P`, Print check `C`, Next theme `N` | Back view, Left view, Bottom view, Hide selected, Show all, Show edges, Snap to grid, Curvature comb, Save photo, Next photo studio, Printed look, Next photo finish, Quiet layout on/off |

Sketch mode (File and View stay as above):

| Group | Key | Rows | In sight |
|---|---|---|---|
| Draw | `D` | 15 | Rectangle `R`, Circle `C`, Polygon `P`, Slot `S`, Rounded rectangle `U`, Line path `L`, Arc `A`, Open line `O`, Spline `I`, Curve `V`, Bridge `B`, Text `T`, Airfoil `F`, Airfoil file (.dat) `E`, SVG or DXF `X` |
| Edit | `I` | 9 | Pick `P`, Trim `T`, Round corner `R`, Offset `O`, Mirror shapes `M`, Row of shapes `S`, Circle of shapes `C`, Finish sketch `F`, Sweep `W` |
| Rules | `U` | 13 | Coincident `C`, Horizontal `H`, Vertical `V`, Parallel `P`, Perpendicular `E`, Equal `Q`, Distance `D`, Angle `A`, Radius `R`, Fix `F`, Tangent `T`, Midpoint `M`, Concentric `O` |

96 of the 147 commands with a row are in sight and 51 are under "More". All 75
commands that have a button today are in sight or fixed. So are the planes and
Save as, which have no button today. The constraints are in the command table
(`ses_cmds.blood:72-74`), so the table has 150 commands. "Quiet layout on/off"
is number 151, and it stays until stage 3 ends.

One heading of today goes away: "Sketch" with Finish sketch, Sweep and Cancel
(`ses_cmds.blood:203-205`). Finish and Cancel stand on the tool panel. Finish
and Sweep have rows in Edit. So Sweep is the one command with two rows: in Add,
and in Edit while a sketch is open, because the sketch can go on as the profile
of the sweep.

**Weak side of this table.** Change has 45 commands. The other choice is a new
group "Arrange" with Move, Turn, Scale, Mirror, the two patterns, Duplicate,
Align, the three locks and the six rows of Body. That gives Change 28 rows and
Arrange 17. The rail then has 13 entries, which is the most that fits at
1000x640 (581 of 582 points).

Buttons that exist only on a panel ("Add section" of a loft, "Raise degree" of a
curve) stay on their panel and are not counted.

### Rail rules

1.  An entry is 56x44 points: a symbol of 18 points over a word of 10 points. A
    lit entry shows the open tool, or the group of the open tool.
2.  A group opens on a click. A second click, a click outside or Esc closes it.
    One fly-out is open at a time.
3.  A fly-out has one column of 250 points with rows of 28. "More" adds columns
    of 200 points with at most 17 rows. The largest one (Change with "More")
    needs 650x544 points and fits into the view at 1000x640. No fly-out scrolls.
    It starts at the height of its entry and moves up until it fits.
4.  **A row that cannot run now is dim, but it takes a press.** A row is dim
    exactly when its command would only give a message ("Add a shape first").
    The tooltip shows this message, and a press says it. A mistake in this rule
    does little harm, because a dim row still runs its command.

    Today's left panel has its own rule, and it does not always agree with the
    commands. With one body, Combine is dim, but its command opens the tool.
    With two bodies and nothing selected, Move is bright, but it only says
    "Click a body first". Quiet follows the command.

    The flag `ui.DISABLED` is not used. The `ui` package does not report the
    pointer over such a button, so no tooltip could show (checked in a scratch
    test).
5.  The pointer on an entry or a row shows the full title and the hotkey after
    the time that tooltips have today.

### Keys

| State | What the keys do |
|---|---|
| A text field has the focus | It takes them |
| A dialog or the command list is open | It takes them |
| A fly-out is open | Up, Down, Left, Right, Enter, Esc and the letters of its rows. The other hotkeys are off until it closes |
| No tool is open | Today's hotkeys, and the key of each group on the rail |
| A tool is open | Today's hotkeys, digits, `.`, `-`, `,` and Tab. **The keys of the groups are off** |

The reason for the last row: an open tool takes only digits and `. - ,`
(`ses_input.blood:278`). With group keys on, `20mm` would open Maker and start
Magnet, because `M` is also a row there.
"A tool is open" means at least one of these:

*   a step is open (`s.live.on`)
*   a size is half typed (`s.typed`), or the next digit goes to a size
    (`ses_entering`)
*   in a sketch: an edit is open (`s.sk.op`: Offset, Mirror, Row of copies,
    Circle of copies, Round corners), a shape has its first point (`s.sk.pts`),
    or a bridge has its first end (`s.sk.join.shape`)

Esc looks at the same three fields of a sketch (`ses_sketch_cancel`). A drawing
tool without a first point does not count. So `D`, `I` and `U` open their groups
in an open sketch while nothing is half done.

The group keys do not collide with a hotkey of today. A script checked the 14
plain letters in use (`B C E F G H K P R S V X Y Z`).

## The tool panel

The panel holds what the right column holds for a tool today: title, choices,
fields, flags, buttons, error. The drawing function stays the same.

**Place.** Always the same: 12 points from the left edge of the view, 40 points
from its top, below the line of the readout. It is 290 points wide, as today, so
every label that fits today fits here. It is as high as its content, but not
higher than the view less 52 points. Then the middle scrolls, and OK and Cancel
stay at the foot.

The lists open at the upper right. At 1000x640 panel and lists stand side by
side (290 + 290 of 944 points). A fly-out opens over the panel. It closes after
the pick.

**Drag.** The title row is the handle. It uses the raw events that the list of
steps uses for its drag today. The title row always stays inside the view. The
next tool opens at the fixed place again. There is no memory.

**One rule keeps the work free: the panel gives way to the arrow.** Extrude,
Push/Pull, Plane and Move face have an arrow (`ses_arrow`). When the tool opens,
and each time the pointer button goes up, the program looks at the tip of the
arrow. If the panel covers it, or stands less than 24 points beside it, the
panel moves by the shortest way that frees it: up, down, left or right. It never
moves while a button is down. Sizes in other places, edges and faces are not
looked at. For those, drag the panel or press Fit.

**Fit uses the free part of the view.** The free part is the widest part of the
view, at full height, that no panel and no open list covers. Fit centres the
model in it and makes it fit there. Without a panel and lists the free part is
the whole view, and Fit gives the same camera as today at the same view size.
Today's Fit does not know the panel and would put a part of the model under it.
(Computed for 3,720 cases of view, box and panel place: every corner of the
model is in the free part, with at least 15 % of it as a margin.)

**Errors.** Today's texts stay. A field that cannot be read has its text under
it. A step that the kernel refuses has its text above OK and Cancel, in the
colour `bad`. All these texts wrap.

**Order of the overlays**, from the bottom: view, readout, chips and lists, tool
panel, bar beside the selection, fly-out and command list, messages, dialogs,
tooltip.

## Chips, lists and a failed step

*   A chip is a word with a count: "Bodies 2", "Steps 7", "Values 1". While the
    print check is on, a fourth chip shows its result: "Check: 2 problems".
*   A click opens the list of the chip at the upper right, 290 points wide.
    Several open lists stand in one column in today's order. If they need more
    height than there is, the column scrolls.
*   A second click on the chip closes its list. A click in the view does not, so
    a list can stay open while you work.
*   Every start begins with all lists closed.

**How a failed step shows while the lists are closed.** A step can fail when you
change an earlier step or a value. Its own panel is then closed.

1.  The chip changes in one frame after the result arrives: a triangle, the text
    "Steps 7, 1 failed", the colour `bad`. **This is the lasting sign.** It
    stays until no step fails.
2.  The session also says it one time: "Step 5, Round edge 1: The size is too
    large for this edge". This is an ordinary message. There is only one message
    at a time (`shell.blood:2143`). It goes after 2.5 seconds, and the next
    message replaces it.
3.  A click on the chip opens the list. The failed step has the triangle and its
    full text under it, on two rows if needed (F46). The list does not scroll to
    the step by itself, because the `ui` package has no call for it. The message
    gives the number of the step.

The session decides when to say it (at the end of `ses_sync`), so both layouts
behave the same: a step that is not the open one has an error that it did not
have before.

## The prompt and the command list

Space, Cmd+K or a click on "Space: find a command" opens it. It is today's
command list at another place, with a better order. It takes command names only.

*   The field stands in the bottom line in the place of the prompt and the hint.
    The list stands above it: at most 8 whole rows, 28 points each. If more
    commands fit the text, a last line says how many.
*   A row shows the title, the group where the command is in Quiet, and the
    hotkey. In the old layout it keeps today's word for the group.
*   Up and Down move the lit row. Enter runs it and closes the list, as today.
    Esc or a click outside closes it.

**The order.** The first class that fits counts:

1.  the text is the title (without "..." at its end)
2.  the title starts with the text
3.  a word of the title starts with the text
4.  one of the other words starts with the text: fillet (Round edge), rotate
    (Turn), torus (Ring), copy (Duplicate), array (Row pattern), union, subtract
    and intersect (Combine), slice (Split), hollow (Shell), offset face
    (Push/Pull), grid plate (Gridfinity baseplate)
5.  the title contains the text

In one class, the commands that can run now come first, then the order of the
table. With nothing typed the list has the order of the table, as today. The
full title always finds its own command, because no two titles are the same.
Today three titles run another command (F31): "Magnet" runs Magnet pocket,
"Circle" runs Circle pattern, "Undo" runs Undo placement. The old layout uses
the same function, so it gets the same order.

## The speed gate

**Stage 2 does not start before this gate has a result.**

**Frame time** here means the work of one whole turn of the window's loop while
the view moves: take the event, draw the window, draw the picture, upload it,
sync, draw the window again. `--bench` times only the picture today
(`render(false)`, `shell.blood:2847-2852`). The live loop adds an upload and two
presents (`shell.blood:3019, 3041, 3074`). So stage 1 adds the line `turn` to
`--bench`: the median of 40 whole turns that orbit the view.

What is known now, on an Apple M4. The numbers come from the run times of traces
without a window. There the present waits for the graphics chip. "Slow cores"
means `taskpolicy -c background`.

| Cores | Window | View today | Turn today | View in Quiet | Turn at that size | Ratio |
|---|---|---|---|---|---|---|
| normal | 1280x800 | 780x706 | 10.6 ms | 1224x742 | 13.3 ms | 1.26 |
| normal | 1000x640 | 500x546 | 6.6 ms | 944x582 | 9.7 ms | 1.48 |
| slow | 1280x800 | 780x706 | 41.8 ms | 1224x742 | 61.0 ms | 1.46 |
| slow | 1000x640 | 500x546 | 28.6 ms | 944x582 | 41.2 ms | 1.44 |

**Pass** means both:

1.  Normal cores: a turn takes at most 16.7 ms at 1224x742 and at 944x582.
    Expected: yes.
2.  Slow cores: a turn takes at most 1.10 times the turn of today's window of
    the same size, measured in the same run. Expected: **no**, at both sizes.

Why the second number is a ratio: today's window needs 42 ms and 29 ms on the
slow cores. It is over 16.7 ms already, so that limit cannot tell what the new
layout costs. The 1.10 is a choice. It means "about as fast as today".

**How to run it.** The gate needs no Quiet code. Today's layout gives the same
view sizes in a larger window. `tools/check/pass/gate.sh` (stage 1) runs this
command with the four sizes below, three times each, on normal and on slow
cores. It prints the medians, the ratios and PASS or FAIL.

```sh
out/bloodcad_next --shot out/gate.png --demo --mac --bench --size WxH --headless-daemon
```

`--headless-daemon` is an argument of the `ui` package. With it no window opens,
as for the pictures of the pass (`pass.py:994`). Without it `--shot` opens a
real one. The traces of the table above open no window either. Expected: the
gate gives about the numbers of the table. That is not measured yet, because
other builds ran on the machine: then the picture alone took 28 ms at 1280x800
on normal cores, and the table has 10.6 ms for the whole turn. So nothing else
may work on the machine while the gate runs.

| `--size` | View | Stands for |
|---|---|---|
| 1280x800 | 780x706 | today at 1280x800 |
| 1724x836 | 1224x742 | Quiet at 1280x800 |
| 1000x640 | 500x546 | today at 1000x640 |
| 1444x676 | 944x582 | Quiet at 1000x640 |

**If it fails**, stage 2 waits. Two remedies are measured, in this order. Each
is a small change of its own and helps today's layout too. The number to compare
with stays today's window before the remedy.

1.  **One present for each turn.** The first present of a turn shows the picture
    of the turn before, one more time. Without it, a turn in Quiet would take
    about 47 ms and 30 ms: 1.13 and 1.05 times today's window (computed from the
    table's data, not built). So this one alone is enough only at 1000x640.
2.  **A limit for the pixels of the moving picture**: at most 550,680, which is
    what 780x706 has today. The picture at rest stays sharp. At 1224x742 the
    moving picture is then 0.78 times as wide and as high, and it is stretched.
    At 944x582 (549,408 pixels) the limit changes nothing.

If both together still fail, the owner decides: accept the number, or stop. No
rule that changes the size of the picture from frame to frame is designed here.

**What the gate cannot say.** A live window can wait for the screen at each
present. With two presents in a turn, that could halve the picture rate. The
live check of stage 1 looks at it with `BLOOD_UI_METAL_TRACE=1`.

## Accessibility

**What the `ui` package does.** (Checked on 2026-12-27 in a scratch package.) A
button today is a row with `on_click` and a text in it. An assistive tool sees
two things: a button "Front" and a text "Front". A press on the button runs the
command. A press on the text runs nothing, and nothing is reported.

**What is not known.** In the live pass a press on Front did nothing (F23).
Either the tool pressed the text, or the event got lost between macOS and the
program. `docs/click-through.md` suspects the second. Stage 1 finds out: a log
line shows each accessibility event that arrives, and which node it names.

*   The event arrives with the id of the text: the new button below is the fix.
*   The event does not arrive: the cause is in the `ui` package, which this
    project does not own. Then stage 1 reports it with the log, goal 6 waits for
    a corrected package, and the owner decides if stage 2 goes on without it.
*   The event arrives with the id of the button, and nothing runs. This is not
    expected: the trace sends the same event into the same dispatch of the
    package, and there it works. The live loop can only draw a frame before it.
    Then stage 1 stays open until the difference is found, and no other row is
    built.

**The new button** (`btn_at`, stage 1) has one button node with a name. Its
symbol, word and letter are drawn but are not nodes. The state "on" or "open" is
part of the node. If it cannot run now, the reason is its value: "Shell, button,
Add a shape first". The name is a required argument, so no button can be without
one. It is the full title ("Round edge"), also where the rail shows a short word
("Round"). In the scratch package a click, the pointer over it and an
accessibility press all reached it. For 10 kinds of rows, each at rest, under
the pointer and pressed, its picture was equal to today's, byte for byte.

**What stays closed.** Edges, faces, points and drawing in the 3D view cannot be
reached by an assistive tool. This layout does not change that. So 51 of the 150
commands cannot be completed:

*   Sketch, and what needs a drawn shape: Extrude, Revolve, Loft, Sweep, Loft
    guide, 3D curve, 3D bridge.
*   What needs an edge, a face or a hole: Push/Pull, Round edge, Chamfer, Hole,
    Threaded hole, Magnet pocket, Magnet, Move face, Scale face, Tilt face,
    Merge faces, Resize hole or boss, Move hole, Remove feature, Unfold sheet.
*   15 sketch tools that draw or click, and the 13 constraints.

The other 99 can: for example Box, Cylinder, Bolt, Move, Combine, Row pattern
and all of File. A body is picked in the list Bodies.

**Not only colour.** A lit entry has a bar at its left side. A failed step has a
triangle and words.

## How every hint and message fits

The smallest window is 1000x640. The widths were measured with the system font.
The same method gives the widths that the trace reports, to 0.1 point.

| Text | Where in Quiet | Room at 1000 wide | Longest today | Result |
|---|---|---|---|---|
| Hint | Bottom line, 11 points | 687 points | 662 points (Unfold, 128 characters) | Whole |
| Message | Over the view, 13 points | 836 points | 725 points. An import error with a path is longer | One row, else two rows |
| Command title | Fly-out, 12 points | 194 points | 175 points ("Airfoil file (.dat) into the sketch") | Whole. The short titles of today's buttons are not needed |
| Title under "More" | Fly-out, 12 points | 162 points | 137 points ("Printed look (layer lines)") | Whole |
| Word on the rail | 10 points | 52 points | 48 points ("Rectangle") | Whole |
| Error in the tool panel | 264 points wide | wraps | wraps today too | Whole |
| Error of a failed step | Steps list, 260 points wide | wraps | cut today (F46) | Whole, two rows |
| Field label, flag, choice | Tool panel, as wide as today | as today | as today | As today |
| Chips | Upper right | 402 points for "Bodies 12", "Steps 120, 12 failed", "Values 12", "Check: 12 problems" | | Whole. They push the readout |
| Readout | Upper left | 506 points beside the longest chips | A body name is free text | Cut at its end, as today |

The hint has 25 points to spare. A new hint that is a few characters longer than
the longest one will not fit, so a unit test measures every hint. The room of a
message is the view less 108 points: 20 stay free at each side, and 68 are for
the other parts of its box.

One hint names a place of the window: "Start with Box or Sketch on the left". It
stays true, because both stand on the rail.

## Critical User Journeys

### CUJ 1: The first part

**Given** an empty project,
**When** the user clicks Sketch and the bed, drags a rectangle, clicks Finish
sketch, types `20` and presses Enter,
**Then** a body 20 mm high exists. That is 4 presses, and no group was opened.

### CUJ 2: A command by another name

**Given** a box with one edge selected,
**When** the user presses Space, types `fillet` and presses Enter,
**Then** Round edge opens on that edge, with its panel at the upper left.

### CUJ 3: A change breaks a later step

**Given** a box with a round of 5 mm, its panel open and all lists closed,
**When** the user sets Height to 4,
**Then** the chip says "Steps 2, 1 failed", and a message names step 2 and the
reason. A click on the chip shows the step with its full error.

### CUJ 4: A small window

**Given** a window of 1000x640,
**When** the user opens Unfold sheet and clicks a side of a box (the longest
hint),
**Then** the whole hint stands in the bottom line, and the view is 944x582.

### CUJ 5: An assistive tool

**Given** VoiceOver, **When** the user presses "Add" and then "Cylinder",
**Then** each name is spoken one time and the Cylinder panel opens. The user
sets the sizes in its fields and presses OK.

### CUJ 6: Back to the old window

**Given** the Quiet layout with a tool open, **When** the user runs "Quiet
layout on/off" (group View, "More"), **Then** the old window is back at once,
with the same model, tool, selection and camera. The next start has the old
window too.

## Technical Plan

```text
Session (pure)                          Window (shell)
  ses_cmds    can it run, is it on        lay.blood       rectangles for a size
  ses_core    says that a step failed     rail.blood      groups, keys, fly-outs
  ses_scene   the picture without words   cmd_find.blood  ranked search
        |                                 quiet.blood     line, chips, panel
        |                                 btn.blood       one accessible button
        v                                 shell.blood     state, messages, loop
  Session.render   ---- picture ---->     the view
```

The split of `docs/app-spec.md` stays: the session knows tools and geometry, and
the window draws the view-model. The new modules hold tables and pure functions
first and drawing second, so most tests need no window.

### Decisions

| Question | Decision | Reason |
|---|---|---|
| Direction of the edge pull | Stays: into the body rounds, out of it chamfers | The owner decided it. The quick bar stays too |
| Words on the rail? | Yes, 56 points wide | A rail without words of 44 points gives the view 0.9 % more and takes away the last names |
| Which tools get one click? | Sketch, Box, Push/Pull, Round, Shell, Hole, Move | With them, the slower order needs 24 clicks for the 20 commands. Without the last five it needs 29 |
| Names of the groups | The program's own | Nobody has to learn a new heading |
| Where is the tool panel? | Fixed, upper left | A rule that looks for a free place needs a score, tests over many bodies and a memory, and the panel would open somewhere else each time |
| Does it follow the body? | No | It would move under the pointer while a size is dragged |
| Where is the hint? | Only in the bottom line | It is on the screen three times today and still cut |
| What does the prompt take? | Command names | Values are typed into the open tool today already |
| A row that cannot run | It takes the press, and the session says why | The disabled state of the `ui` package allows no tooltip |
| Where is the setting? | Field `layout` in `settings.json` | Old files have no such field. They read as the default: "old" until stage 3, then "quiet" |
| Colours | Not in stage 2 | A new layout and new colours at one time could not be judged apart. They are an optional stage |

## Alternatives Considered

### Alternative A: Keep the panels, but make them collapsible

*   **Pros:** The smallest change. No fly-outs, no group keys, nothing to learn.
*   **Cons:** Open, the panels are as busy as today. Closed, no command is on
    the screen. The tool panel stays at the far edge. The hint is still cut.
*   **Reason for Rejection:** The complaint is about the open state, and this
    leaves the open state as it is. The chips take the good part of it.

### Alternative B: A radial menu

A press in the view opens a ring of 8 commands around the pointer.

*   **Pros:** Short ways for the pointer. No fixed area.
*   **Cons:** A ring has 8 places, and there are 150 commands. It covers the
    body where the user works. A press in the view already selects, drags and
    orbits, so the ring needs a key or a second button.
*   **Reason for Rejection:** It hides more than the rail does. The bar beside
    the selection already offers the likely tools at the pointer.

### Alternative C: A ribbon

One band at the top with tabs, as in Office or SolidWorks.

*   **Pros:** Names for all tools. Many people know it.
*   **Cons:** The band needs about 90 points of height over the whole width. The
    view gets 81.5 % of a 1280x800 window and 76.9 % of a 1000x640 one.
*   **Reason for Rejection:** Goal 1 asks for 88 % and 85 %, and with 34 tools
    in sight the band is as busy as today's left panel.

### Alternative D: Only the prompt and hotkeys, no rail

*   **Pros:** The view gets the whole width. Fast for people who know the words.
*   **Cons:** A new user sees no command, and nothing can be found by looking.
*   **Reason for Rejection:** "Easy" is the first word of the owner's wish.

### Alternative E: A rail that floats over the view

*   **Pros:** The view gets 4 % more of the window.
*   **Cons:** The strip covers the left edge of the view, and the axis gizmo has
    to move.
*   **Reason for Rejection:** Goal 1 would count points that are covered.

## Non-Functional Requirements

*   **Speed.** At the same view size a turn in Quiet takes at most 1.05 times
    the turn of the old layout (`gate.sh quiet`). The reasons of dim rows are
    computed only for the rows that show.
*   **Files.** `settings.json` gets one field. Project files do not change.
*   **Tests.** Each new module has its tests beside its code. The window tests
    run in both layouts until stage 3 removes the old one.
*   **Text.** New texts follow the style of today's hints: short, active, no
    exclamation marks.

## Detailed Implementation Plan

Rules for every stage: the house rules of `AGENTS.md`; one prefix for each new
module (`btn_`, `lay_`, `rail_`, `cmdf_`, `quiet_`; no top-level name starts
with one of them today); tests beside the code; the program works after every
stage.

A script is a line for `--run` with `--trace`, as in `tools/check/pass/*.txt`.
It opens no window.

### Stages

| Stage | What | Done when |
|---|---|---|
| 1. One accessible button | The button "Front" of today's top bar becomes the new kind. Tooltips on macOS. The bench line `turn` and the gate script | The 6 checks of stage 1 |
| Gate | The speed of the larger view | `tools/check/pass/gate.sh` prints PASS, or the owner decides |
| 2. Quiet behind the setting | Rail, fly-outs, bottom line, search, chips, tool panel, Fit | The 8 checks of stage 2 |
| 3. Quiet is the default | First the default changes. Later the old layout goes | `run.sh` in Quiet has no finding that stage 2 did not have. After the removal, `grep -rn -e CMD_LAYOUT -e shell_draw_toolbar -e shell_draw_status src/app` finds nothing |
| Optional, after 2: colours | The Blood theme, and a mono face for numbers and keys (Appendix A) | The contrast tests of `theme_tests.blood` pass with the new values. `run.sh` in Quiet at 1000x640 still has 0 findings CUT except user names |

The program is useful after each stage, and the work can stop there. `run.sh`
and `gate.sh` stand in `tools/check/pass/`. "In Quiet" means with
`LAYOUT="--mac --layout quiet"`.

**The checks of stage 1**

1.  After the first commit (#2), two runs of `run.sh --shots` with the same
    program give 134 equal pictures.
2.  `blood test` passes.
3.  `run.sh --strict` ends with 0. Expected: the 9 findings about a tip are gone
    (F26), and there is no new one.
4.  `run.sh faults --expect-gone 26` ends with 0. The list also needs the faults
    that were gone before (see below).
5.  The 134 pictures are compared with those from before. Expected: all are
    equal, byte for byte.
6.  In a live window 3 of 3 accessibility presses on Front turn the view, or the
    log says where they get lost. **Only the first result closes F23**, and only
    for this button. No script can close it.

**The checks of stage 2**

1.  `blood test` passes in both layouts (goals 1, 2, 5, 6).
2.  The old layout: `run.sh --strict` ends with 0 and has no new finding.
    `run.sh faults --expect-gone 26,31,46` ends with 0. The list also needs the
    faults that were gone before. Expected: the 134 pictures are as before.
3.  `run.sh --layouts` has 0 differences.
4.  In Quiet at `SIZE=1000x640`, `run.sh` has no finding CUT except user names
    (goal 4), and no finding DISABLED or SILENT that the old layout does not
    have. Expected: it skips only the button 210 (goal 5).
5.  In Quiet, `run.sh faults:27,31,59` says "gone and fixed" three times. (The
    pass runs fault scripts in Quiet only after #17.) F46 is not in this list:
    its script leaves the list of steps closed, so it could not fail there.
6.  `SCRIPTS=tools/check/quiet run.sh` in Quiet has no finding WANT: 24 and 22
    clicks (goal 3), the chip (goal 8), and the whole error in the open list of
    steps (F46).
7.  `gate.sh quiet`: a turn takes at most 1.05 times the turn of the old layout
    at the same view size (goal 7).
8.  The find test: 4 of 5.

**"As before"** compares two runs of `run.sh --shots`, each with its own folder
in `OUT`: one with the program before the stage, one with the program after it.
`diff` compares the two `findings.txt`: only the first line differs, the id of
the run. `diff -rq -x 'look_14[1345]_*'` compares
the two folders `shots`, without the six pictures of the photo commands: their
tracing follows the clock. The other 134 are 133 of today and a new one (#4).
The first commit of stage 1 makes them repeatable (#2).

**"Expected"** marks a number that was predicted and not measured. If the run
gives another one, record the number and say why. A difference without a reason
fails the check.

**The list after `--expect-gone`** is every fault that is gone so far, plus
those of the stage. It is not a fixed list: the numbers above are only those of
this work. `run.sh faults` on the commit where the stage starts gives the rest.
These can be faults of the small wins (F11, F12, F14) and of the fault pass that
runs now (F1 to F4, F7 to F10, F13, F16 to F20, F38, F40, F42, F50, F52, F53,
F60). F23 is never in the list.

### Stage 1: one accessible button

Only "Front" changes. The other buttons of the left panel, the top bar and the
status bar stay as they are until stage 3 removes them. The rows that both
layouts have (panels, lists, the command list) change in stage 2 (#13).

#### 1. `src/app/btn.blood` (Create)
*   **Type / Scope**: The one kind of button for all new code. Prefix `btn_`.
*   **Proposed Changes**:

    ```blood
    /// What a button says, and how it stands.
    pub struct Btn {
        /// Spoken. The picture does not show it.
        pub name: str
        pub on: bool = false
        pub open: bool = false
        /// Why it cannot run now, "" = it can. Spoken after the name.
        pub why: str = ""
        /// `.Fill`, `.Fixed` or `btn_wide(..)`. Never `.Hug`: a long name makes it too wide.
        pub w: ui.Sizing = ui.Sizing.Fill
        pub h: f32 = 28.0
        pub pad: f32 = 8.0
        pub justify: ui.Justify = ui.Justify.Start
    }

    /// The node of the button. The pointer, a click and an accessibility press are on it.
    pub fn btn_id(parent: ui.Id, key: str, ix: u64) -> ui.Id { parent.child(key).index(ix).child("hit") }

    /// The width of a button that is as wide as its label. `more` is all the rest: padding, symbol, gap.
    pub fn btn_wide(mut v: ui.View<ShellMsg>, label: str, font: ui.Font, more: f32) -> ui.Sizing {
        .Fixed { pt: v.measure_text(label, font) + more }
    }

    /// One button. `face` is its background, border and corners. `body` draws its picture.
    pub fn btn_at(mut v: ui.View<ShellMsg>, key: str, ix: u64, b: Btn, face: ui.Style, move msg: ShellMsg,
        body: |mut ui.View<ShellMsg>| -> ()) -> ui.Id

    /// A row that the pointer can drag. `grab` gets the pointer; `msg` comes only from an accessibility press.
    pub fn btn_drag_at(mut v: ui.View<ShellMsg>, key: str, ix: u64, b: Btn, face: ui.Style, move msg: ShellMsg,
        body: |mut ui.View<ShellMsg>| -> (), grab: (move ui.InputEvent) -> ui.Reply<ShellMsg>) -> ui.Id
    ```

    `btn_at` is a stack `v.stack_at(key, ix, ..)` with two children. At the back
    is `v.button_box("hit", b.name, .Fill, .Fill, st, msg)` (`pkg.sig:17963`; it
    takes no body, so the picture needs its own row), followed by
    `v.describe(flags, b.why)` with `ui.CHECKED` for `on` and `ui.EXPANDED` for
    `open`. `button_box` takes a `ui.StyleId` and no `ui.Style`, so `st` is
    `v.style(..)` of `face` with the changes below. In front is a row "look"
    with `v.decorative()` and `body`.

    A scratch package with this code showed five things (2026-12-27):
    *   **`button_box` paints its label.** Without more, the name stands behind
        the picture a second time. So `st` has a clear text colour, a font of 1
        point and no padding.
    *   **The name still takes room.** The package measures no font below 6
        points. A button with `.Hug` is at least as wide as its name at that
        size: 94 points for 29 characters, in place of 45. So its width comes
        from `btn_wide`.
    *   **It paints a background of its own** when the style has none. So `st`
        gets a clear one then.
    *   In `btn_drag_at`, `v.on_input(grab)` stands directly after
        `v.describe`, before the picture. Then the handler is on the button:
        the pointer sends only `grab`, and an accessibility press only `msg`.
        After the picture it would be on the picture, and the row would lose its
        look under the pointer.
    *   `ui.DISABLED` is not used. Such a node takes no press and is never
        hovered.
*   **Tests**: a small scene with one button of each kind. The accessibility
    list (`w.a11y.pack_full`) has one node with the name, and it is a button.
    `ui.Input.Activate { id }` (`pkg.sig:16881`) and a click in the middle send
    the message one time each. `w.hovered()` is `btn_id`, also on a row that
    drags. A press of the pointer there sends the message of `grab` and not
    `msg`.

    Two tests need a window with a surface, drawn with `w.step_host_with`
    (`ui.SurfaceMode.Headless { scale: .Retina2x }`): a name of 40 characters
    does not change the width of a button with a short label, and the pictures
    of 10 kinds of rows in 3 states equal those of a plain row. In
    `ui.Window.headless`, which `shell_tests.blood` uses, the width of a text is
    only an estimate. A long name has no effect there, so the first test could
    not fail.

#### 2. `src/app/shell.blood` (Modify)
*   **Type / Scope**: The button Front, the tooltips, the bench, a log.
*   **Proposed Changes**:
    *   First, in a commit of its own: directly before its `shell_sync` (line
        2921), `shell_shot` sets `s.ses.doc.regen_ms` to 0 and
        `s.ses.view_dirty` to true. Today every picture shows the replay time in
        two places. So 11 of the 133 pictures changed in four runs of the same
        program, and only in these two places. The pictures "before" come from
        this commit.
    *   `shell_top_button` draws `CMD_VIEW_FRONT` with `btn_at`, name "Front
        view", width `btn_wide`. All other commands keep the row of today.
    *   `shell_top_id(cmd: u64, mac: bool) -> ui.Id`: on macOS the bar is one
        level deeper (`topc`), so today no id fits and no tooltip comes (F26).
        For Front it gives the node "hit". Callers: `shell_hover_tip`,
        `shell_tests.blood:86`, `sht_find_top`.
    *   `shell_shot` with `--bench` also prints `turn N ms`, the result of
        `sht_bench` (#3).
    *   `shell_live`: with the environment variable `BLOODCAD_LOG_A11Y=1` it
        prints each accessibility event of a turn (kind
        `ui.engine.EV_A11Y_ACTION`), with its id and the name of the node that
        has this id. The events stay in the buffer of the loop (`ev`) after
        `sh.poll_inputs_with`, but their number is not returned. So the loop
        sets the kinds in the buffer to 0 before the call.
*   **Tests**: in `shell_tests.blood`: with `chrome_left` 66 and with 0, the
    pointer on Fit gives the tooltip "Fit view (F)".

#### 3. `src/app/shell_trace.blood`, `src/app/shell_tests.blood` (Modify)
*   **Type / Scope**: A press that finds its button as an assistive tool does,
    and the time of a turn.
*   **Proposed Changes**: a new action `say:NAME[:N]`. It reads the
    accessibility list and presses the node with this name. If no node or more
    than one has the name, the script gets a `miss` with the count. N chooses
    one of several, from 0, as in `tap`. (Stage 2 needs it: "Box" is on the rail
    and in the fly-out Add.) `sht_look` leaves out texts of 1 point, and layout
    findings about them: they are not on the screen.

    Both `say:` and `voice:CMD` send the event that macOS sends. But `voice:`
    takes the id of the button from the program's own table. So it already works
    today, where the live press fails (`10,113,voice:121` turns the view), and
    it is no proof.

    `sht_bench(mut s: Shell, mut w: ui.Scene<ShellMsg>, mut sh: ui.Window) -> f64`
    gives the median time in ms of 40 pointer moves of a drag that turns the
    view, 3 points each. Every move goes through `sht_send`, so it is one event
    and one whole turn. The files and the file panels are the stand-ins of
    `sht_script`.
*   **Tests**: in `shell_tests.blood`: the script `10,113,say:Front view`, run
    with `sht_run` and no trace file, ends in the view Front (yaw and pitch 0).
    In `shell_trace.blood`: `say:Right` misses with "2 nodes have this name":
    the button and its text, as every old row. Both begin where the program
    already has the event, so they do not close F23.

#### 4. `tools/check/pass/gate.sh` (Create), `tools/check/pass/edit.txt` (Modify)
*   **Type / Scope**: The gate, and one more picture.
*   **Proposed Changes**: `gate.sh` as in "The speed gate"; its exit code is 0
    for PASS and 1 for FAIL.

    In `edit.txt`, Select gets the picture of the command list, because none of
    today's 139 shows it: `shot = the command list | {box},key:k:c`. It goes in
    with the first commit of #2.

    `gen/flist.py` does not change in this stage. F23 has no script there, only
    a question for a person: does a live press turn the view? With the script
    `10,113,say:Front view` the pass would call F23 gone as soon as one node has
    the name, also when a live press still does nothing.
*   **Tests**: these are tests.

#### 5. `AGENTS.md`, `docs/ui-cookbook.md` (Modify)
*   **Type / Scope**: The map and one rule.
*   **Proposed Changes**: in `AGENTS.md` a row for `btn.blood`, and "A new
    button uses `btn_at`: a row with `on_click` is two nodes for an assistive
    tool". In the cookbook, section 6: the five facts above about
    `button_box`.
*   **Tests**: none.

#### Live check of stage 1

In a test copy of the program: three accessibility presses on Front, each after
a change to another view. If a press does nothing, the log gives one of three
answers, and "Accessibility" says what follows from each. In the same window, 10
seconds of orbit with `BLOOD_UI_METAL_TRACE=1` show the time of a turn on a real
screen.

### Stage 2: Quiet behind the setting

The order of the files is the order of the work. The old layout stays the
default, and nobody sees Quiet without the setting.

#### 6. `src/app/lay.blood` (Create)
*   **Type / Scope**: The rectangles of the window, in one place. Prefix `lay_`.
*   **Proposed Changes**:

    ```blood
    /// The window cut into parts, in points from its upper left corner.
    @derive(Copy)
    pub struct Lay {
        pub quiet: bool
        // Tiles. They fill the window and never overlap.
        pub top: ui.Rect
        pub left: ui.Rect
        pub view: ui.Rect
        pub right: ui.Rect
        pub foot: ui.Rect
        // Places for overlays, in Quiet only (else size 0). They lie inside `view`.
        pub head: ui.Rect
        pub panel: ui.Rect
        pub lists: ui.Rect
    }

    pub fn lay_of(w: f32, h: f32, mac: bool, quiet: bool) -> Lay
    /// The widest part of the view, at full height, that no rectangle of `cover` touches.
    pub fn lay_free(view: ui.Rect, cover: Vec<ui.Rect>) -> ui.Rect
    /// The panel, moved by the shortest way so that the point is outside it by 24 points or more.
    pub fn lay_give_way(panel: ui.Rect, view: ui.Rect, x: f32, y: f32) -> ui.Rect
    ```

    | Part | Old layout | Quiet |
    |---|---|---|
    | `top` | 68 high on macOS, else 44 | 28 high on macOS, else 0 |
    | `left` | 210 wide | 56 wide: the rail |
    | `right` | 290 wide | 0 wide |
    | `foot` | 26 high | 30 high: the bottom line |
    | `view` | the rest | the rest |
    | `head` | | `view.x + 12, view.y + 8`, size `view.w - 24, 24`: readout and chips |
    | `panel` | | `view.x + 12, view.y + 40`, size `290, view.h - 52` at most |
    | `lists` | | `view.x + view.w - 302, view.y + 40`, size `290, view.h - 52` at most |

    The overlays are exempt from the test that forbids overlaps, because a
    dragged panel may lie over a list. The drawing code that only the old layout
    has does not use `Lay`; it keeps its constants until stage 3.
*   **Tests**: the old layout gives today's views (700x730 at 1200x800 without
    `mac`; 780x706 and 500x546 at 1280x800 and 1000x640 with it). Quiet gives
    1224x742 and 944x582. For all sizes from 1000x640 to 2600x1600 in steps of
    40, the tiles do not overlap and their areas add up to the window, and
    `panel` and `lists` lie in the view beside each other. `lay_free` without a
    cover is the view. `lay_give_way`: for a grid of points over the view of
    944x582 and panels 120, 300 and 530 high, the result lies in the view and is
    at least 24 points away. (A place always exists: with 290 points for the
    panel and 24 for the distance, one side has room for every point.)

#### 7. `src/app/rail.blood` (Create)
*   **Type / Scope**: The tables of "The rail and its groups", and how they are
    drawn. Prefix `rail_`.
*   **Proposed Changes**:

    ```blood
    /// `more` is "" for a row in sight, else its heading under "More".
    pub struct RailRow { pub cmd: u64, pub key: str, pub more: str }
    pub struct RailGroup { pub id: u64, pub title: str, pub icon: str, pub key: u32, pub rows: Vec<RailRow> }

    pub fn rail_tools(sketching: bool) -> Vec<u64>
    pub fn rail_groups(sketching: bool) -> Vec<RailGroup>
    /// The group of a command in this mode, and if it is under "More". .None: it has no row there.
    pub fn rail_where(cmd: u64, sketching: bool) -> Option<(u64, bool)>
    /// True while the keys of the groups count.
    pub fn rail_keys_on(s: Session) -> bool
    pub fn rail_id(ix: u64) -> ui.Id
    pub fn rail_row_id(cmd: u64) -> ui.Id
    ```

    `rail_keys_on` is `!s.live.on && !ses_entering(s) && s.typed == ""`. In a
    sketch (`s.sketching`) also `s.sk.op == 0`, `s.sk.pts.len() == 0` and
    `s.sk.join.shape == 0` must hold. Each entry and row is a `btn_at`; a dim
    row has `why`. A fly-out starts at the height of its entry and moves up
    until it fits.
*   **Tests**: every id of the command table has one row, or is Undo, Redo, OK
    or Cancel; only Sweep has two. 96 commands are in sight and 51 under "More".
    No key two times in a group. No group key is a hotkey of the table. Every
    command with a button in the old layout is in sight or fixed. No fly-out is
    wider than 650 or higher than 544 points. `rail_keys_on` is true in a new
    sketch with the tool Line. It is false after the first point, with Offset
    open, and after the first end of a bridge.

#### 8. `src/app/cmd_find.blood` (Create)
*   **Type / Scope**: The search, for both layouts. Prefix `cmdf_`.
*   **Proposed Changes**:
    `cmdf_words(cmd: u64) -> str` holds the other words of a command with a
    comma between them ("union,subtract,intersect", "offset face"), "" for most.
    `cmdf_class(title: str, others: str, query: str) -> u64` gives 1 to 5 as in
    "The prompt and the command list", 0 = no.
    `cmdf_list(commands: Vec<SesCmd>, can: Vec<bool>, query: str) -> Vec<u64>`
    gives the indexes in their order. `shell_matches` goes away; its callers use
    `cmdf_list`.
*   **Tests**: each of the 151 titles finds its own command first (also
    "Magnet", "Circle" and "Undo", F31). `fillet` gives Round edge first, `hole`
    gives Hole.

#### 9. `src/app/session.blood`, `src/app/ses_cmds.blood`, `src/app/ses_core.blood` (Modify)
*   **Type / Scope**: What the window asks the session.
*   **Proposed Changes**:
    *   `Session.quiet: bool = false`. The window and the picture both read it.
        `CMD_LAYOUT` (300, "Quiet layout on/off", group View) changes it.
    *   `ses_why_not(s: Session, id: u64) -> str`: "" when the command would do
        something now, else the message that it would give. It is a new table of
        conditions; the handlers do not change. Expected size: in the six states
        of the test below 68, 29, 27, 27, 39 and 93 commands only give a
        message, with 23 different texts. (The text of the 13 constraints counts
        as one.) If the test finds other numbers, record them and say why.
    *   `ses_is_on(s: Session, id: u64) -> bool`: the open tool, the current
        view, and the switches (Flat, Photo, Print check, edges, snap, comb,
        printed look, axis locks).
    *   `Session.free: SesFree { x, y, w, h: f64 }`, the free part of the view,
        set by the window in each turn. All 0 means that nobody has set it. Then
        the whole view counts: `vw` and `vh` stand in for `free.w` and `free.h`.
    *   `ses_fit_cam(s: Session) -> Camera` is the first half of today's
        `ses_fit`: it only computes. Its step back for a tall view (`vh / vw`)
        becomes `vh / min(free.w, free.h)`. For the whole view this is 1 when it
        is wide and `vh / vw` when it is tall, as today. `Camera.pan` moves the
        model to the middle of the free part; for the whole view it moves
        nothing. The small wins (stage C) and the fixes of F24 and F57 change
        the same function. Who comes first splits it.
    *   At the end of `ses_sync`: `Session.failed: Vec<u64>` has the failed
        steps that were said already. A new one that is not the open step gives
        the message. If several are new, the message gives their number and the
        first one.
*   **Tests**: all 150 commands run on a copy of the session in six states
    (empty bed, a box, a selected face, a selected body, two bodies, an open
    sketch). If only the message changed, `ses_why_not` is this message, else it
    is "". Fit with an empty `free` gives today's camera in each value, at 5
    view sizes, two of them higher than wide. With the Box panel open at
    1000x640, the 8 corners of the model stand in the free part. A box of
    40x30x20 with a round of 5 and then a height of 4 says "Step 2, Round edge
    1: The size is too large for this edge" one time.

#### 10. `src/app/ses_scene.blood`, `src/app/ses_overlay.blood` (Modify)
*   **Type / Scope**: The words in the picture.
*   **Proposed Changes**: `SesHud` gets `bare: bool = false`, set from
    `Session.quiet`. With it, `ses_hud` draws only the scale bar and the photo
    note.
*   **Tests**: in Quiet the upper left 300x40 points of a picture of the empty
    bed have only colours of the sky.

#### 11. `src/app/theme.blood`, `src/app/theme_tests.blood` (Modify)
*   **Type / Scope**: The setting.
*   **Proposed Changes**: `ThmSettings { theme: str, layout: str = "" }`. The
    file is then `{"theme":"Blood","layout":"quiet"}`. New:
    `thm_layout_load(dir: str) -> str` gives "old" or "quiet", and
    `thm_layout_save(dir: str, layout: str)`. An empty, missing or unknown
    `layout` means "not chosen": it reads as "old" until stage 3, and as "quiet"
    after it. `thm_settings_load` and `thm_settings_save` keep their signatures,
    because `shell_old.blood` calls them too. Both save functions read the file
    first and keep the other field.

    **An older build** reads the theme and ignores `layout`. When the theme
    changes there, it writes the file without `layout`. The next start of the
    new build then has the default layout. Nothing else is lost.
*   **Tests**: `{"theme":"Plasma"}` reads as Plasma and "old". Saving the theme
    keeps "quiet", and saving the layout keeps the theme. The test of the exact
    text of the file changes to `{"theme":"Plasma","layout":""}`.

#### 12. `src/app/quiet.blood` (Create)
*   **Type / Scope**: Everything of Quiet that is not the rail: strip, bottom
    line, readout and chips, lists, tool panel. Prefix `quiet_`.
*   **Proposed Changes**:

    ```blood
    pub const QUIET_BODIES: u64 = 1
    pub const QUIET_STEPS: u64 = 2
    pub const QUIET_VALUES: u64 = 4
    pub const QUIET_CHECK: u64 = 8

    pub struct QuietChip { pub bit: u64, pub text: str, pub bad: bool, pub open: bool }
    pub fn quiet_chips(view: ShellView, open: u64) -> Vec<QuietChip>
    /// What the hint of a panel says beyond the bottom line: the panel's text without that ending.
    pub fn quiet_hint(panel: str, line: str) -> str
    fn quiet_draw(s: Shell, mut v: ui.View<ShellMsg>)        // strip, rail, view, bottom line
    fn quiet_draw_over(s: Shell, mut v: ui.View<ShellMsg>)   // readout, chips, lists, tool panel
    ```

    Lists and panel are drawn by the functions that draw them today
    (`shell_draw_bodies`, `shell_draw_steps`, `shell_draw_values`,
    `shell_draw_check`, `shell_draw_panel_body`). The middle of the panel is a
    `v.scroll` with `h: .Hug` and a `max_h`, so the panel is as high as its
    content and OK stays in sight (checked in the scratch package). The title
    row has the raw pointer events for the drag.
*   **Tests**: `quiet_chips` with one failed step of two gives "Steps 2, 1
    failed" and `bad`; without one it gives "Steps 2". `quiet_hint`: a panel
    text "Fully defined. Click…" with the line "Click…" gives "Fully defined.".

#### 13. `src/app/shell.blood` (Modify)
*   **Type / Scope**: State, messages, ids, keys, overlays, and the rows that
    both layouts share.
*   **Proposed Changes**:

    ```blood
    // new fields of Shell
    /// The open group of the rail (0 = none), its "More", and the row that the arrow keys lit.
    pub fly: u64 = 0
    pub fly_more: bool = false
    pub fly_row: u64 = 0
    /// The open lists, as bits (QUIET_*).
    pub lists: u64 = 0
    /// How far the tool panel stands from its fixed place. A new tool sets both to 0.
    pub panel_dx: f32 = 0.0
    pub panel_dy: f32 = 0.0
    /// Look after the next layout if the panel covers the arrow.
    pub panel_look: bool = false
    /// "More" of the bar beside the selection is open.
    pub more_open: bool = false
    /// The lit row of the command list.
    pub find_row: u64 = 0

    // new cases of ShellMsg
    Fly { group: u64 }       // opens it, or closes it when it is open; 0 closes
    FlyMore
    FlyMove { dx: i64, dy: i64 }
    List { bit: u64 }
    PanelDown { x: f32, y: f32 }
    PanelMove { x: f32, y: f32 }
    PanelUp
    MoreTools
    FindMove { by: i64 }
    ```

    *   `shell_draw` calls `quiet_draw` and `quiet_draw_over` when
        `s.ses.quiet`, else the five parts of today.
    *   Ids: `shell_vp_id` stays, because the view has the same path in both
        layouts. `shell_right_id` splits into `shell_lists_id(quiet: bool)` and
        `shell_panel_id(quiet: bool)`; in the old layout both are today's node.
        The nine functions that start there, and `shell_query_id`, get
        `quiet: bool`.
    *   `shell_keys`: with an open fly-out only its keys; with `rail_keys_on`
        also the keys of the groups.
    *   `shell_fit_viewport` also reads the rectangles of the panel and of the
        lists, sets `Session.free`, and calls `lay_give_way` when `panel_look`
        is set and no button is down. A new tool and each pointer release set
        `panel_look`.
    *   Quick bar, export menu, message, tooltip and dialogs take their place
        from `lay_of`. A message is at most `view.w - 108` wide and then wraps.
        In Quiet the export menu opens where the fly-out File stood.
    *   Rows that both layouts have become `btn_at` or `btn_drag_at`: panel
        buttons, icon buttons, choices, drop-downs, flags, the rows of all
        lists, the marker of the history, the rows of the command list, the
        export menu and the recent projects, and the bar beside the selection.
    *   `shell_hover_tip` also knows the entries and rows of the rail
        (`rail_id`, `rail_row_id`), the bottom line and the chips.
    *   `shell_draw_steps` wraps the error of a step (F46).
    *   `shell_live` reads the layout at the start and saves it when it changes,
        as it does for the theme.
*   **Tests**: Esc closes a fly-out before anything else. With the fly-out Add
    open `p` opens Plane and not Push/Pull. `m` opens Maker with no tool open;
    with an open Box panel it does nothing. In an open sketch `d` opens Draw;
    with Offset open it does nothing. A panel dragged by 100 points stays there
    until the next tool.

#### 14. `src/app/shell_files.blood`, `src/app/geo_ui.blood` (Modify)
*   **Type / Scope**: Places from `lay_of`.
*   **Proposed Changes**: the list of recent projects and the note of a slow
    step stand in the middle of the view. In Quiet the progress line lies over
    the top edge of the view and takes no height from it.
*   **Tests**: in Quiet the view has the same size with `--busy` and without.

#### 15. `src/app/shell_trace.blood` (Modify)
*   **Type / Scope**: Scripts run in both layouts.
*   **Proposed Changes**: the argument `--layout old|quiet` for `--shot` and
    `--trace`. Without it they use the old layout until stage 3, never the
    setting of the user. `press:CMD` and `voice:CMD` take a button that is on
    the screen, in this order: open list or menu, bar beside the selection, tool
    panel, rail, bottom line, open fly-out. If there is none, they open the
    group of the command first, and its "More" when needed. New field `presses`:
    how many presses the action took. `hint_room` uses the widths of the old
    sides; in Quiet it is an empty list, because the hint is a text of the
    window there and `cut` says if it is whole. `off` lists the dim buttons of
    the left panel; in Quiet it lists every dim row of the rail and its groups,
    with the reason. Then two checks that `pass.py` has today test the rule for
    dim rows with every command: DISABLED (a dim tool changed something) and
    SILENT (a dim tool said nothing). `lit` stays as it is, from `ses_toolbar`.
    The check HIGHLIGHT compares it with what is drawn, so in Quiet it tests
    `ses_is_on`.
*   **Tests**: `press:11` in Quiet opens the Cylinder tool with `presses` 2, in
    the old layout with 1.

#### 16. `src/app/quiet_tests.blood` (Create), `src/app/shell_tests.blood`, `src/app/shell_w3_tests.blood`, `src/app/ses_curve_tests.blood` (Modify)
*   **Type / Scope**: Window tests.
*   **Proposed Changes**: the tests of today get their places from the id
    functions and run one time for each layout (`for quiet in [false, true]`). A
    test of a part that only one layout has (the left panel, the status bar)
    names it. New tests for goal 1 (view and free share, both sizes), goal 2 (20
    button nodes), and goal 6: with every group, list and panel open, each
    button node has a name, and no name comes two times in one part.
*   **Tests**: these are tests.

#### 17. `tools/check/pass/pass.py`, `tools/check/pass/test_pass.py`, `tools/check/pass/run.sh`, `tools/check/pass/gate.sh`, `tools/check/pass/gen/flist.py` (Modify), `tools/check/quiet/*.txt` (Create)
*   **Type / Scope**: The command pass in both layouts.
*   **Proposed Changes**:
    *   `pass.py --layouts` runs every script in both layouts and compares each
        line. These fields must be equal:
        `title, hint, toast, tool, live, typed, panel, quick, lit, doc, dirty, copy, path, undo, redo, sel, readout, sketch, modes, check, asked, files`,
        and `name, flat, yaw, pitch` of `view`. Not compared, because the
        layouts differ there: `off`, `hint_room`, `seen`, `dialog`, `presses`,
        `miss`, and `w, h, target, dist` of `view`. A script that presses a
        button that the old layout does not have runs only in Quiet.
    *   `run()` (`pass.py:483`) gives `LAYOUT` to fault blocks too. Today they
        always run with `--mac`, so check 5 of stage 2 would look at the old
        layout. Their size stays 1280x800. Without `LAYOUT` nothing changes.
    *   `TOP_VIEWS` gets Back 122, Left 123 and Bottom 126. In Quiet the row
        Flat is lit in a flat view.
    *   Four scripts of today click at places of the old window (those with
        `vclick` or `vdrag` in `edit.txt` and `file.txt`). They get one place
        for each layout.
    *   `run.sh`: only its comment changes. `LAYOUT="--mac --layout quiet"`
        works without new code, because `LAYOUT` is split into arguments.
    *   `tools/check/quiet/twenty.txt`: the 20 commands in both orders, with
        `presses`. `fail.txt`: a failed step. The variable `SCRIPTS` names their
        folder. Pieces such as `{box}` come from the files of one folder, so
        they are defined there again. The blocks have `kind = own`, because the
        pass adds scenarios of its own to the kinds `step`, `draw`, `now` and
        `mode`. This is `fail.txt`:

        ```text
        @box = 10,113
        == 23 Round edge
        kind = own
        -- the chip | {box},114,at:-:0:-15:20,23,set:Radius:5,113,e:0,set:Height:4,113,look | any(t.text == "Steps 2, 1 failed" for t in seen.texts)
        == 152 Threaded rod
        kind = own
        -- the open list | 152,set:Pitch (0 = auto):20,say:Steps 1\, 1 failed,look | steps[0].error != "" and " ".join(t.text for t in seen.texts if t.cut in ("", "lines")).count(steps[0].error) == 2
        ```

        In the second one the error stands in the tool panel and in the list.
    *   `gen/flist.py` is the source of the faults: `gen/mkfaults.py` writes
        `faults.txt` from it, and `gen/mkdoc.py` writes `docs/click-through.md`.
        In Quiet `hint_room` is empty and the list of steps starts closed. So
        three expressions change, and hold in both layouts then:

        ```text
        F27, its 6 scripts  L[-1].hint_len > L[-1].hint_room[0] if L[-1].hint_room else shows(L[-1], L[-1].hint) == 0
        F27, fixed          L[-1].hint_len <= min(L[-1].hint_room) if L[-1].hint_room else shows(L[-1], L[-1].hint) >= 1
        F46, fixed          L[-1].doc.steps[0].error != '' and shows(L[-1], L[-1].doc.steps[0].error) == (2 if L[-1].hint_room else 1)
        ```

        In Quiet the two lines of F27 need the hint to stand only in the bottom
        line: `quiet_hint` takes it out of the panel. F31 and F59 stay as they
        are.

        All these lines were tried with the real checks of `pass.py`. Today's
        program gives WANT and "still there". Lines changed to what Quiet will
        write give no finding and "gone and fixed", and "still there" when the
        hint is cut.
    *   `gate.sh quiet`: Quiet at 1280x800 and 1000x640 against the old layout
        at 1724x836 and 1444x676. PASS is at most 1.05.
*   **Tests**: a trace of the old layout against itself gives 0 differences, and
    against a trace of another script more than 0. In `test_pass.py`: a fault
    block starts the program with the arguments of `LAYOUT`.

#### 18. `docs/app-spec.md`, `AGENTS.md` (Modify)
*   **Type / Scope**: What the window does, and the map.
*   **Proposed Changes**: a section "Quiet layout" with the tables of this
    document. Four rows in the map: `lay.blood`, `rail.blood`, `cmd_find.blood`,
    `quiet.blood`.
*   **Tests**: none.

#### The find test (end of stage 2)

This is the check that the click count cannot give. A person who has not read
the tables of this document gets five names, one after the other: Chamfer, Drop
to bed, Mirror, Print check, Threaded hole. A box is on the bed. The search and
the hotkeys are not allowed. The time runs from the name to the click on the
right row.

**Pass: at least 4 of 5 within 10 seconds each.** If it fails, the table changes
before stage 3, and the test is done again with another person or five other
commands. One person is a small test. It can show that the table is bad; it
cannot prove that it is good.

#### Live check of stage 2

One accessibility press on an entry of the rail, a row, a chip, a step and OK. A
drag of the tool panel. Fly-outs and the bottom line on a real screen at
1000x640.

### Stage 3 and the optional stage (module level)

*   **Quiet is the default.** An empty `layout` reads as "quiet"; `--shot`,
    `--trace` and `pass.py` use Quiet when nothing else is said. The old layout
    is one command away. Scripts that click at a place in the view get new
    numbers, for example the one in `README.md:104`.
*   **The old layout goes** when the owner agrees. The proposed time: after
    three real parts made with Quiet as the default and without a switch back.
    Until then every change to a panel is tested two times. Out go the left
    panel, the top bar, the status bar, the right column and the frame lines in
    `shell.blood`; the words of `ses_hud`; `ses_toolbar`; the old column of
    `lay_of`; every `quiet: bool`; `CMD_LAYOUT` and the field `layout`; and the
    option `--layouts` of the pass.
*   **Colours (optional).** The values of Appendix A go into the Blood theme.
    The mono face (`ui.FACE_MONO`) is only for numbers, sizes, the readout, keys
    and chips. Hints, titles, messages and labels keep the text face, because
    the mono face is 31 to 48 % wider: the longest hint would need 870 of 687
    points, and the longest title 260 of 194. The longest chips need 477 points
    in it, so the readout keeps 431. The other themes keep their colours.

## Open questions for the owner

1.  **Is this the right table of groups?** ("The rail and its groups".) It keeps
    the names of the program's own table, so Change has 45 commands, 28 of them
    under "More". The other choice is a sixth group, "Arrange", with moving,
    copying, aligning and body commands: Change 28, Arrange 17. Recommendation:
    keep the five groups, because nobody has to learn a new heading, and let the
    find test decide.
2.  **Seven tools on the rail, or two?** With seven, the 20 common commands need
    24 clicks and the window has 20 buttons. With only Sketch and Box, they need
    29 clicks and it has 15 buttons. Recommendation: seven. A limit of 24 clicks
    and about 16 buttons cannot both hold.
3.  **What if the speed gate fails on slow cores?** That is expected at the
    first measurement (1.44 to 1.46 against a limit of 1.10). Recommendation:
    build the two remedies first, in their order, because both also make today's
    window faster. If they are not enough, compare on a real old Mac before you
    decide.
4.  **Do you want the colours of blood-lang.org?** (Appendix A.) The red then
    leaves the bed, the grid and the sky, and marks only what is active or
    selected. The mono face comes with them, but only for numbers, keys and
    chips: a long hint in it needs 870 points and has 687. Recommendation: yes,
    but only after stage 2, so that you judge one change at a time.

## Appendix A: Colours and type of the optional stage

Read from the CSS of https://blood-lang.org in the built-in browser on
2026-12-27 ("site"), or chosen to fit it and the contrast rules of
`theme_tests.blood` ("derived").

| Name | Today | New | From |
|---|---|---|---|
| win | 0A0506 | 0A0A0A | site |
| panel | 110809 | 131211 | site |
| raised | 1B0D10 | 1C1B1A | derived |
| hover | 2A1218 | 242424 | site |
| line | 3B1219 | 23211E | site |
| text | F3E9E6 | F2F2F2 | site |
| dim | B49C99 | A2A2A2 | site |
| faint | 8F7572 | 7A7A7A | derived |
| accent | E1162C | DC1F3A | site |
| glow | FF2F45 | FF4258 | site |
| sky_top, sky_bottom | 050203, 1A070B | 050505, 131211 | derived |
| bed | 12070A | 0F0E0E | derived |
| grid, grid_major | 34111A, 6E1B29 | 242424, 3C3C44 | site |
| hud | D9A7A2 | A2A2A2 | site |

`accent_text`, `ok`, `warn`, `bad`, `ink`, `pick` and the axis colours stay. A
script computed every contrast rule of `theme_tests.blood` for these values: all
pass. The lowest are accent on panel with 3.83 (limit 3) and white on accent
with 4.88 (limit 4.5).

`ui.FACE_MONO` is SF Mono on macOS, which the site names as a fallback for its
own web font. A character is 8.04 points wide at 13 points, 7.42 at 12, 6.80 at
11 and 6.18 at 10.
