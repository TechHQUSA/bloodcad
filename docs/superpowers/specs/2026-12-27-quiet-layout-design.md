# The Quiet layout: one rail, one view, one line

*   **Author:** BloodCAD owner, with Claude
*   **Status:** Proposed
*   **Date:** 2026-12-27

--------------------------------------------------------------------------------

## Overview

The window of BloodCAD shows 53 buttons before you do anything. The panels and
bars take 46 % of a 1280x800 window and 57 % of a 1000x640 one.

This design replaces the two side columns, the top bar and the status bar with
three small parts:

*   a **rail** of 5 icons with words, 56 points wide, on the left. Each icon
    opens a **fly-out** with its commands.
*   a **bottom line**: Undo and Redo, the hint, and a prompt where you can type
    a command with its numbers.
*   three **chips** at the top right (Bodies, Steps, Values). A click opens
    their lists. They start closed.

The panel of the open tool floats over the view, beside the body it changes.
The view takes 88.7 % of a 1280x800 window and 85.8 % of a 1000x640 one.

No command goes away and no command changes what it does. All 150 commands get
one place in a fly-out, one word for the command line and one key path.

The work has 7 stages, 0 to 6. The new layout sits behind a setting until
stage 5 makes it the default. Stage 6 removes the old layout.

### What can go wrong (read this first)

1.  **The view costs more to draw.** It has 1.65 times the points of today's
    view at 1280x800, and 2.0 times at 1000x640. The program draws the 3D view
    in software. A frame costs 1.4 to 1.55 times as much. On slow cores the new
    view at 1280x800 took 17.3 ms at full size, which is over the 16.7 ms of 60
    frames per second. Mitigation: a smaller picture while the view moves
    (goal 7), measured at the end of stage 1.
2.  **Commands are one step further away.** 34 named buttons become 5 words.
    Seven of the 20 most used commands cost one click more than today. A new
    user must know that Shell is in "Change". Mitigation: words under the
    icons, a start card, a command line that knows other words ("fillet",
    "rotate"), and press, slide, release in one gesture. No usage data proves
    that this is enough.
3.  **The floating panel can cover the work.** In a simulation of 40 cases at
    1000x640 a tall panel covered part of the body in 6 cases, at worst 8 %.
    Mitigation: placement rules, drag to move, and a live check in stage 3.
4.  **Two layouts live side by side for five stages.** Every change to a panel
    must work in both. Mitigation: the same trace scripts run in both, and the
    old layout has a planned end.
5.  **The cause of the accessibility fault is a guess.** The code points to it,
    but only a live window can prove it. Mitigation: the check comes at the end
    of stage 0, before anything is built on it.

The strongest argument against this design: today's left panel is dense, but
every tool has its name on screen, and one click starts it. A person who
already knows the program is faster with it. The owner has chosen the quiet
window because the sides are "too busy".

## The Problem

All numbers come from the code of commit `2fb561a` and from pictures and traces
made with `out/bloodcad_next --shot ... --mac`.

1.  **The panels and bars take almost half of the window.** The left panel is
    210 points wide, the right column 290, the top bar 68 (28 of them for the
    macOS title strip), the status bar 26.

    | Window | View today | Share of the window |
    |---|---|---|
    | 1280x800 | 780x706 | 53.8 % |
    | 1000x640 | 500x546 | 42.7 % |

2.  **53 buttons show in the default state.** 52 command buttons and the
    Commands button:

    | Group | Buttons | Where |
    |---|---|---|
    | Add | 10 | left panel, 97x28 points each |
    | Change | 17 | left panel |
    | Maker | 7 | left panel |
    | Top bar | 17 | New, Open, Save, Import, Export, Undo, Redo, views, zoom, Fit, Print check, ... |
    | Commands | 1 | top bar |
    | Theme | 1 | status bar |

    Sketch mode replaces the left panel with up to 24 buttons (Draw 14, Edit 7,
    Sketch 3). At 1000x640 the Maker group does not fit: the last buttons need
    scrolling.
3.  **The hint is on the screen three times and still cut.** It stands in the
    view, in the status bar and in the tool panel. At 1000x640 the view has
    room for 38 characters and 69 of the 104 hint texts are longer. The
    status bar cuts a text of 123 characters at 1000x640 too.
4.  **The tool panel is far from the work.** It is in the right column, at the
    edge of the window, wherever the edge or face it changes is.
5.  **On macOS the top bar buttons show no tooltip.** 9 of them are icons
    without a word (New, Open, Save, Import, Undo, Redo, Fit, Zoom in, Zoom
    out). `shell_hover_tip` compares with the button path of the other systems.
    The path on macOS has one more level, so the tip never comes. This fault is
    not in `docs/click-through.md` yet. (Checked: a hover in a `--mac` trace
    gives an empty tip; without `--mac` it gives "Undo (Cmd+Z)".)
6.  **Icon buttons have no name for assistive tools**, and an accessibility
    press on any button does nothing (fault 1 of the click-through).

### Faults of `docs/click-through.md` and this layout

| Fault | What | With this design |
|---|---|---|
| 1 | An accessibility press does nothing | Fixed if the cause is the one in the code (stage 0, live check) |
| 2, 8 | New bodies are placed inside each other | Stays. It is a fault of the tools, not of the window |
| 3 | Zoom buttons move when Persp/Flat changes | Gone: no label with changing width beside other buttons |
| 4 | "Unsaved work found" for an empty session | Stays |
| 5 | A sketch does not turn the view | Fixed as a small win (stage 1) |
| 6 | Save offers `part.bloodcad.bloodcad` | Stays |
| 7 | Save starts in Documents | Stays |
| 9 | The last row of the command list is cut | Gone: the list shows whole rows only |
| (new) | No tooltip on the macOS top bar | Gone in stage 0, before the top bar goes |
| (known) | Hint cut in the view at 1000x640 | Gone: the hint has one place with room for 115 characters |

## Goals

Each goal has a number that a test can check. "Default state" means: one body,
nothing selected, no tool open, no list open.

1.  **The view gets the window.** At 1280x800 the 3D view is at least 88 % of
    the window, at 1000x640 at least 85 %. In the default state nothing covers
    at least 87 % and 84 %. With the Box panel open, 80 % and 73 % stay free.
    *   Today: 53.8 % and 42.7 %.
    *   Measure: a window test reads the rectangle of the view and of every
        overlay, for both sizes.
2.  **Few buttons.** At most 13 pressable things in the default state (today
    53): 5 rail icons, Undo, Redo, the prompt, Fit, the View button, 3 chips.
    The 3D view counts as one area; the balls of its axis gizmo and its handles
    are not counted.
    *   Measure: the window draws every pressable from tables through one
        function; a test counts the tables for the default state.
3.  **The common commands stay close.** Each of the 20 most used commands needs
    at most 2 clicks. The sum over all 20 is at most 27 (today 20), and at most
    7 of them cost one click more than today. By key, each needs at most 2 key
    presses.
    *   Measure: a trace script runs each command through the window
        (`press:CMD` opens the fly-out first) and counts the clicks it used.
    *   The list of 20 is an assumption. No usage data exists.
4.  **No text is cut.** At 1000x640 every hint, message, field label, command
    title and readout fits the place where it is drawn.
    *   Measure: the trace scripts of `tools/check/pass/` run every command at
        1000x640; in every trace line `hint_len` is at most `hint_room` (115
        characters in Quiet). Every message is at most 2 rows. A window test at
        1000x640 lays out labels, titles and readout and fails on a cut.
5.  **Every command has three ways.** Each of the 150 commands has one place in
    a fly-out (or is one of the 4 fixed buttons), one short name that finds it
    first in the command line, and one key path of at most 2 keys, or its Cmd
    chord. The short name is the title without brackets, dots and lists: "flat
    view", "import".
    *   Measure: unit tests over the command table: each command is in one
        place, its short name typed as a line finds it first, and its key path
        is its own.
6.  **Assistive tools can press everything outside the 3D view.** Every
    pressable is one accessibility node with a name, and a press on it does
    what a click does. A row of a list is one node for the row and one for each
    small button on it. The 3D view, its gizmo and its handles stay as they
    are; the same commands are in the fly-outs. Dragging a step to another
    place has no key way today, and this design does not add one.
    *   Today: icon-only buttons have no name, and an accessibility press does
        nothing (fault 1).
    *   Measure: the shared button function requires a name; a test checks that
        no name is empty and that none is there twice. The press itself needs a
        live window (stage 0, stage 2).
7.  **The moving picture keeps 60 frames where it keeps them today.** On a
    machine where today's window draws a frame of the moving view in 16.7 ms or
    less, the Quiet window does too, by drawing a smaller moving picture where
    it must (the pace rule under "Motion"). A camera move ends within 300 ms on
    every machine.
    *   Today on the stand-in for old hardware (the slow cores of an M4,
        `taskpolicy -c background`): 13.0 ms at 1280x800, 10.4 ms at 1000x640.
    *   Measure: `--bench` with the Quiet view sizes, on normal and slow cores,
        and unit tests that feed frame times to the pace function.
8.  **A failed step is visible while the lists are closed.** Within one frame
    after a change that makes a step fail, the Steps chip shows it, and a
    message names the step.
    *   Today: the failure stands only in the step row, which can be scrolled
        away. (Checked in a trace: a box of 40 x 30 x 20 with a round of 5,
        then Height 4: step 2 shows "The size is too large for this edge", and
        no message comes.)
    *   Measure: a trace script that makes a round fail by making its box
        smaller, then reads the chip and the message.
9.  **The three small wins work.**
    *   A number typed while an edge, a face or an arrow is dragged sets the
        size, and moving the mouse no longer changes it. Measure: a trace
        script with a press, a move, digits, a move and a release.
    *   A sketch turns the view to its plane, to within 1 degree, and back
        after Finish. Measure: the `view` part of the trace line.
    *   A camera move is a sequence of pictures (goal 7), and a test of the
        pace function covers how it ends.

### The 20 most used commands

"Clicks" are presses of the mouse that start the command. A selection that the
command needs is not counted, because it is the same in both layouts.

| Command | Clicks today | Clicks in Quiet | How in Quiet | Keys |
|---|---|---|---|---|
| Sketch | 1 | 2 | Draw, Sketch | K |
| Rectangle | 1 | 2 (0 at the start of a sketch) | Draw, Rectangle | D R |
| Circle | 1 | 2 | Draw, Circle | D C |
| Finish sketch | 1 | 1 | in the sketch panel | I F |
| Extrude after a sketch | 0 | 0 | opens by itself | E |
| Box | 1 | 2 | Add, Box | B |
| Cylinder | 1 | 2 | Add, Cylinder | C |
| Push/Pull | 1 | 1 | bar beside the selection | P |
| Round edge | 1 | 1 | bar beside the selection | N R |
| Chamfer | 1 | 1 | bar beside the selection | N C |
| Shell | 1 | 1 | bar beside the selection | N S |
| Hole | 1 | 1 | bar beside the selection | H |
| Move | 1 | 1 | bar beside the selection | G |
| Duplicate | 1 | 1 | bar beside the selection | Cmd+D |
| Delete | 1 | 1 | bar beside the selection | Delete |
| Undo | 1 | 1 | bottom line | Cmd+Z |
| Save | 1 | 2 | Project, Save | Cmd+S |
| Export STL | 2 | 2 | Project, Export STL | Cmd+E |
| Fit | 1 | 1 | bottom line | F |
| Print check | 1 | 2 | Project, Print check | O P |
| **Sum** | **20** | **27** | | |

With press, slide, release (see "The rail"), the seven commands with 2 clicks
become one gesture. On an empty project the start card gives Sketch and Box in
one click.

## Non-Goals

*   No command changes what it does, except the three small wins of goal 9.
*   No rail or fly-out that the user can arrange, and no user-defined keys.
*   No native macOS menu bar for our commands. The `ui` package gives an app no
    call for its own menus (`ui.Menu` exists, but nothing uses it).
*   No font file in the program. The mono face comes from the system.
*   No docked panels, no split views, no second window.
*   No change for touch or pen.
*   The faults 2, 4, 6, 7 and 8 of the click-through stay with their own fix.

## The layout

```text
strip (28 pt)  the title; on macOS the system owns it, so it has no button
rail (56 pt)   5 icons with words; each opens a fly-out over the view
view           the rest: (W - 56) x (H - 58) points; it never changes size
bottom line    30 pt: Undo, Redo, the prompt and the hint, Fit, the View button
over the view  chips and their lists, readout, tool panel, quick bar, messages
```

Everything over the view is an overlay, so opening a list or a panel does not
resize the 3D picture and does not draw it again.

### Default state (1280x800)

```text
+--------------------------------------------------------------------------+
| (x)(-)(+)               bracket.bloodcad  (not saved)                    |
+---------+----------------------------------------------------------------+
|   /\    | Box 1: 40 x 30 x 20 mm           [Bodies 1][Steps 2][Values 0] |
|  Draw   |                                                                |
|         |                                                                |
|   []    |                         +----------+                           |
|  Add    |                        /          /|                           |
|         |                       /          / |                           |
|   <>    |                      +----------+  |                           |
| Change  |                      |          |  |                           |
|         |                      |          |  +                           |
|   ->    |                      |          | /                            |
|  Move   |                      |          |/                             |
|         |                      +----------+                              |
|   ==    |                                                                |
| Project |   Z                                                            |
|         |   |                                                            |
|         |   +--X   |---- 20 mm ----|                                     |
+---------+----------------------------------------------------------------+
| [<] [>] | > Click to select. Drag an edge in to round it...  [Fit] [Iso] |
+--------------------------------------------------------------------------+
```

### A fly-out open (Add, with "More" closed)

```text
+---------+---------------------------------+------------------------------+
|  Draw   | ADD                         A   |                              |
|         |  []  Box                    B   |                              |
| >[]<    |  ()  Cylinder               C   |                              |
| >Add<   |  o   Sphere                 A S |                              |
|         |  ^   Cone                   A O |                              |
| Change  |  @   Ring                   A R |                              |
|         |  #   Gridfinity bin         A G |                              |
|  Move   |  |   Bolt                   A L |                              |
|         |  *   Nut                    A N |                              |
| Project |  More: baseplate, thread...   > |                              |
|         +---------------------------------+                              |
```

A row shows its icon, its name and its shortest key path. "More" opens the rest
in a second column in the same fly-out.

### A tool running, with the floating panel

```text
|  Draw   | Box 1: 40 x 30 x 20 mm           [Bodies 1][Steps 2][Values 0] |
|         |                                                                |
|  Add    |          +----------+     += Round edge ================+      |
|         |         /          /|     | Radius        [ 2         ] mm |   |
| Change  |        /          / |     |                              |     |
|         |       +----------+  |     |                              |     |
|  Move   |       |          |  +     | > More for this              |     |
|         |       |          | /      |------------------------------|     |
| Project |       |          |/       |        [Cancel]  [OK]        |     |
|         |       +----------+        +------------------------------+     |
+---------+----------------------------------------------------------------+
| [<] [>] | > Drag in to round, out to chamfer.                [Fit] [Iso] |
+--------------------------------------------------------------------------+
```

The panel sits beside the body, 24 points away, and does not follow it. Its
title is the drag handle.

### Sketch mode

```text
|  Draw   | Sketch on Box 1, top face        [Bodies 1][Steps 2][Values 0] |
|         |                                  += Sketch =================+  |
|  Curve  |        . . . . . . . . . . .     | Rectangle selected       |  |
|         |        .  +-----------+    .     | Width   [ 24      ] mm   |  |
|  Edit   |        .  |           |    .     | Height  [ 12      ] mm   |  |
|         |        .  |           |    .     |--------------------------|  |
|  Rules  |        .  +-----------+    .     | [Cancel] [Finish sketch] |  |
|         |        . . . . . . . . . . .     +--------------------------+  |
| Project |           [Offset][Mirror][Row]                                |
+---------+----------------------------------------------------------------+
| [<] [>] | > Click a corner, then the opposite one.           [Fit] [Top] |
+--------------------------------------------------------------------------+
```

The view has turned to the plane. Four rail icons change to the sketch groups;
Project stays. The bar beside the selected shape stays, as today.

### The command line open

```text
|         |                                                                |
|         +------------------------------------------+                     |
|         | Hole             diameter depth        H |                     |
|         | Threaded hole                        A T |                     |
|         | Resize hole or boss                  N B |                     |
|         | Move hole                            N D |                     |
+---------+------------------------------------------+---------------------+
| [<] [>] | > hole 5 12|                                       [Fit] [Iso] |
+--------------------------------------------------------------------------+
```

The list stands above the line. The view stays bright and takes clicks.

### A 1000x640 window

```text
+----------------------------------------------------------+
|                 bracket.bloodcad                         |
+-------+--------------------------------------------------+
| Draw  | Box 1: 40 x 30 x 20 mm  [Bodies 1][Steps 2][V 0] |
| Add   |                                                  |
| Change|          +-------+        += Box =============+  |
| Move  |         /       /|        | Width  [40   ] mm |  |
|Project|        +-------+ |        | Depth  [30   ] mm |  |
|       |        |       | +        | Height [20   ] mm |  |
|       |        |       |/         |  [Cancel]  [OK]   |  |
|       |        +-------+          +-------------------+  |
+-------+--------------------------------------------------+
| [<][>]| > Type a size, or drag the arrow.   [Fit] [Iso]  |
+----------------------------------------------------------+
```

The view is 944x582 points. The hint line has room for 115 characters.

### Where today's parts go

| Today | In Quiet |
|---|---|
| Left panel: Add, Change, Maker, sketch groups | Fly-outs of the rail |
| Top bar: New, Open, Save, Import, Export, Print check | Fly-out "Project" |
| Top bar: Undo, Redo, Fit | Bottom line |
| Top bar: views, projection, zoom | Fly-out "View" (the View button of the bottom line shows the name of the view), the wheel, and the keys `=` and `-` |
| Top bar: Commands | The prompt `>` in the bottom line |
| Status bar: hint | Bottom line, behind the prompt |
| Status bar: readout | Top left of the view, as text |
| Status bar: theme name | Row "Next theme" of the fly-out "View" shows the name |
| Right column: Bodies, Steps, Values | Chips; a click opens the list (290 wide) under them. Rename, the eye, the colour, dragging steps and the "drag up to go back" line work as today |
| Right column: print check with its two pickers | A fourth chip while the check is on; its list has the pickers |
| Right column: tool panel, sketch panel, photo panel | The floating panel |
| "More tools for this" | With a tool open: a row at the bottom of the floating panel. With only a selection: a last button "More" on the quick bar opens the same list |
| OK and Cancel | Bottom of the floating panel, always visible |
| Drawn into the picture: corner brackets, view name, ORTHO, triangles, replay time, hint | Gone from the picture. The View button says "Top, flat". Triangles and replay time stand at the foot of the Steps list |
| Drawn into the picture: the passes of photo mode | On the photo panel |
| Drawn into the picture: axis gizmo, scale bar | Stay. A click on a ball of the gizmo sets that view |
| Quick bar beside a selection, messages, dialogs, offer of unsaved work, geometry progress, recent projects | Stay as overlays. Recent projects move into the start card |

### The start card

On an empty project, a card stands in the middle of the view: Sketch, Box,
Open, Example, and under them the recent projects. One click on each. It goes
away with the first body or sketch.

## The rail and its groups

The rail has five groups. In sketch mode four of them change; Project stays.
The sixth fly-out, View, opens from the button at the right end of the bottom
line, not from the rail: it is about the picture, not about the model.

A row of a fly-out has a letter that is unique in its group. While the fly-out
is open, the letter runs the row. So every command has a key path: `A S` is
Add, Sphere. The hotkeys of today (`B`, `C`, `Cmd+S`, ...) all stay.

Normal mode (150 commands = 110 rows below + 36 sketch rows + Undo, Redo, OK
and Cancel, which are fixed buttons):

| Group | Key | Rows | Common | Under "More" |
|---|---|---|---|---|
| Draw | D | 15 | Sketch `S`, Extrude `E`, Revolve `R`, Sweep `W`, Loft `L`, 3D curve `3`, 3D bridge `B`, Edit sketch `D` | Edit sweep path `P`, Loft guide `G`, Top plane `T`, Front plane `F`, Side plane `Y`, Plane `A`, Axis `X` |
| Add | A | 13 | Box `B`, Cylinder `C`, Sphere `S`, Cone `O`, Ring `R`, Gridfinity bin `G`, Bolt `L`, Nut `N` | Gridfinity baseplate `I`, Threaded hole `T`, Threaded rod `H`, Magnet pocket `M`, Magnet `A` |
| Change | N | 21 | Push/Pull `P`, Round edge `R`, Chamfer `C`, Shell `S`, Hole `H`, Combine `O`, Split `L`, Grow/Shrink `G` | Taper `T`, Tilt face `F`, Move face `M`, Scale face `A`, Merge faces `E`, Remove feature `V`, Resize hole or boss `B`, Move hole `D`, Unfold sheet `U`, Separate pieces `I`, Sew surfaces `W`, Patch holes `J`, Fill space `K` |
| Move | M | 23 | Move `M`, Turn `T`, Scale `S`, Mirror `I`, Duplicate `D`, Row pattern `R`, Circle pattern `C`, Delete `E` | Align `A`, Drop to bed `B`, Lay flat for printing `L`, Place `P`, Undo placement `U`, Group bodies `G`, Ungroup `N`, Bake `F`, Reference body on/off `O`, Hide selected `H`, Show all `W`, Select `J`, Lock X axis `X`, Lock Y axis `Y`, Lock Z axis `Z` |
| Project | O | 18 | Save `S`, Open `O`, New `N`, Import `I`, Export STL `E`, Export menu `X`, Print check `P`, Save as `A` | Export 3MF `3`, Export OBJ `R`, Export STEP `T`, Export IGES `G`, Export BREP `B`, Export glTF `L`, Export DXF `D`, Export SVG `V`, Save picture `C`, Open example `M` |
| View (bottom line) | W | 20 | Fit all `F`, Iso view `I`, Front view `V`, Right view `R`, Top view `T`, Flat view `N`, Photo mode `P`, Show edges `S` | Back view `B`, Left view `L`, Bottom view `O`, Zoom in `Z`, Zoom out `M`, Snap to grid `G`, Curvature comb `C`, Next theme `E`, Save photo `A`, Next photo studio `X`, Next photo finish `H`, Printed look `D` |

Sketch mode (Project stays as above):

| Group | Key | Rows | Common | Under "More" |
|---|---|---|---|---|
| Draw | D | 10 | Rectangle `R`, Circle `C`, Line path `L`, Open line `O`, Arc `A`, Polygon `P`, Slot `S`, Rounded rectangle `U` | Text `T`, SVG or DXF `D` |
| Curve | U | 5 | Spline `S`, Curve `C`, Bridge `B`, Airfoil `A`, Airfoil file (.dat) `F` | none |
| Edit | I | 8 | Pick `P`, Trim `T`, Round corner `R`, Offset `O`, Mirror shapes `M`, Row of shapes `S`, Circle of shapes `C`, Finish sketch `F` | none |
| Rules | L | 13 | Coincident `C`, Horizontal `H`, Vertical `V`, Parallel `P`, Perpendicular `E`, Equal `Q`, Distance `D`, Angle `A`, Radius `R`, Fix `F`, Tangent `T`, Midpoint `M`, Concentric `O` | none |

`docs/click-through.md` counts 137 commands. That is the command table of
`ses_cmds.blood`. The 13 constraint commands (Coincident to Concentric) are made
from a list of kinds and are not in the table, so the full count is 150. The
"rarely used" commands are the rows under "More": 64 of the 146.

The tables use short names. A row in the program shows the full title ("Import
STEP, STL, 3MF..."), except two titles too long for a row: "SVG or DXF into the
sketch" shows "SVG or DXF", and "Airfoil file (.dat) into the sketch" shows
"Airfoil file (.dat)". The command line and the tooltips keep the full title.

Buttons that exist only on a panel, such as "Add section" of a loft, "Draw
pockets" of a bin or "Raise degree" of a curve, stay on their panel and are not
in the count. While the old layout still exists (stages 2 to 5), one more
command, "Quiet layout on/off", sits under "More" in View with the letter `Q`.

### Rail rules

1.  An icon is 56x52 points: the icon (20) over a word (10 point mono). The key
    letter of the group stands in the word in the bright red of the theme
    (`glow`), and the open group has a red bar at its left side.
2.  **Press, slide, release.** Pressing an icon opens its fly-out at once. If
    the pointer then moves into the fly-out with the button down, the row under
    it lights up, and releasing runs it. Releasing on the icon leaves the
    fly-out open for clicks. So a two click command can be one gesture, as in
    the menu bar of macOS.
3.  A fly-out is 300 points wide with rows of 28. Eight common rows, then
    "More". "More" opens the other rows in a second column. The largest group
    (Move, 23 rows) needs 448 points of height, so it fits at 1000x640.
4.  Moving the pointer to another icon while a fly-out is open opens that one.
    A click outside, `Esc` or a key that is no row letter closes it.
5.  A row that cannot run now (for example Shell without a body) is dim, still
    readable, and its tooltip says what is missing. The fly-out shows it, so a
    user learns where it is.
6.  Keys are read in this order: (1) a text field with the focus, (2) the open
    command line, (3) the open fly-out, (4) digits, `.`, `-`, `,` and Tab for
    the open tool, (5) the 37 hotkeys of commands, (6) the rail letters. The
    rail letters do not clash with any hotkey: a script checked both sets.
7.  Hover on a rail icon shows its name and key after 500 ms, as the other
    tooltips do.

## The floating tool panel

The panel holds what the right column holds for a tool today: title, fields,
flags, choices, buttons, "More for this". It leaves out the hint, which stands
in the bottom line.

**Where it goes.** The program chooses the place once, when the tool opens or
when the body of the tool first exists. It uses the box of that body on the
screen (the corners of `ses_shown_box`, projected with `Camera.project`). It
tries six places in this order and takes the first that is free:

1.  right of the body, 24 points away, at the height of its middle
2.  left of the body, the same way
3.  the upper right corner, under the chips
4.  the lower right corner
5.  the upper left corner
6.  the lower left corner, right of the axis gizmo

"Free" means: 12 points inside the view, no handle of the tool under it (the
tip of the arrow, the point of an edge pull), less than 5 % of the body box
covered, and no open list under it. If no place is free, it takes the one that
covers least. Sketch mode always uses the upper right corner.

A simulation of this rule (five bodies, four views, two zoom levels, two panel
heights) gave:

| View | Panel | Covers nothing | Worst case |
|---|---|---|---|
| 1224x742 | 290x240 and 290x420 | 40 of 40 | 0 % |
| 944x582 | 290x240 | 38 of 40 | 1 % |
| 944x582 | 290x420 | 34 of 40 | 8 % (a 200 mm bar seen from the top or front) |

**It does not follow.** While the tool is open, the panel stays where it is.
A size that you drag, an orbit or a zoom does not move it. A panel that moves
under the pointer is worse than one that covers a corner. Only a smaller
window moves it, back inside the view.

**Drag to move.** The title row is the handle. The title row always stays
inside the view. A panel that the user has moved keeps that place for the rest
of the session, for every tool. A double click on the title goes back to the
automatic place.

**Size.** 290 points wide. Label column 124 points, field 112, unit 22. At most
the view height less 24 points; then the middle scrolls, and the row with
Cancel and OK stays at the bottom.

**Errors.** Today's texts stay. They stand in three places:

*   A field that cannot be read ("not a number") turns `bad` and has its text
    under it.
*   A step that the kernel refuses ("The size is too large for this edge") gets
    a bar in `bad` at the left side of the panel, and the text above Cancel and
    OK. The Steps chip shows it too.
*   OK on a failed step keeps today's text ("Not kept: ... Change the step, or
    press Cancel.").

**With an open list or fly-out.** The panel stands above the lists, so a list
never hides it. When you open a list that would lie under an automatic panel,
the panel moves once, to the left of the lists. A panel that you moved keeps
its place. A fly-out opens over everything and closes after the pick, so
nothing moves for it.

Order of the overlays, from the bottom: the view, readout, chips and lists, the
tool panel, the quick bar, the fly-out and the list of the command line, the
messages, the dialogs, the tooltip.

## Chips, lists and a failed step

*   A chip is a label with a count: "Bodies 2", "Steps 7", "Values 1". While
    the print check is on, a fourth chip shows its result: "Check: 2 problems".
*   A click on a chip opens its list under it. Open lists stack in one column at
    the right edge, in today's order. So all of them open look like today's
    right column. A click on the chip closes its list; a click in the view does
    not, so a list can stay open while you work.
*   Every start begins with all lists closed.

**How a failed step shows while the lists are closed.** A step can fail when
you change an earlier step or a value, long after its own panel closed. Then:

1.  The Steps chip changes in shape and in words, not only in colour: a
    triangle with "!" and "Steps 7, 1 failed", text in `bad`.
2.  One message names the first failed step: "Step 5, Round edge: The size is
    too large for this edge." It stays 6 seconds. It appears again only when
    another step fails.
3.  A click on the chip or on the message opens the Steps list, scrolls to that
    step and marks it. A click on the step opens its panel, as today.
4.  If more than one step fails, the message adds "and 2 more".

The chip reads the error texts that the step rows carry today (`ShellStepRow`,
filled by `ses_step_why`), so nothing new is computed.

## The command line

Space, Cmd+K or a click on the prompt opens it. (The Commands button and the
list in the middle of the window go away.) It is one text field in the bottom
line, with a list of at most 8 whole rows above it.

### Grammar

```text
line    = command [values]        box 40 30 20
        | name "=" formula        wall = 2.4
        | values                  20            (for the open tool)
values  = value { separator value }
value   = [ label ":" ] formula   h:20
formula = as in every field today: 2in + 5mm, wall*2, sqrt(2)*10
```

1.  **Command** is the longest run of words at the start of the line that is a
    title, a word of a title or an other word: `row pattern 5 20` is Row pattern
    with 5 and 20, `3d curve` is 3D curve. If no run fits, the first word finds
    commands and the rest are values. Examples of the other words: fillet (Round
    edge), rotate (Turn), torus (Ring), copy (Duplicate), array (Row pattern),
    union, subtract and intersect (Combine), slice (Split), hollow (Shell),
    offset face (Push/Pull), grid plate (Gridfinity baseplate).
2.  **Values** go to the fields of the tool in the order of its panel. A label
    sets one field: `box h:20`. The first letters of a label are enough; if
    they fit two labels, the line says which ones and does nothing.
3.  **Units** work as in a field: `10mm`, `1 cm`, `2in`, `90deg`. No unit means
    millimetres or degrees.
4.  **Separators** are commas and blanks. A blank does not separate when it
    stands beside an operator on both sides or before a unit:

    | Text | Values |
    |---|---|
    | `40 30 20` | 40, 30, 20 |
    | `40, 30, 20` | 40, 30, 20 |
    | `40 -2` | 40, -2 |
    | `40 - 2` | 38 |
    | `2in + 5 mm` | 55.8 |

5.  **Values can wait.** `round 2` with no edge selected opens the tool and
    keeps the 2. The hint says "Click an edge (2 waits)". The first edge gets
    it.
6.  `name = formula` makes a value or changes it (`Session.set_param`).

### Keys

| Key | What it does |
|---|---|
| Enter | Runs the line. With a tool open, the line stays open and empty. Enter on the empty line is OK: it keeps the step and closes the line |
| Tab | Takes the grey text: the rest of the command name, then the next value of the tool with its default |
| Up, Down | Choose in the list. Up on an empty line brings back the last lines (20, for this session only) |
| Esc | Empties the line, then closes it. The tool stays open; one more Esc is Cancel, as today |

So a box of 40 x 30 x 20 is: Space, `box 40 30 20`, Enter, Enter.

### How it differs from Cmd+K today

| | Cmd+K today | The command line |
|---|---|---|
| Place | A panel in the middle; the window goes dark | At the bottom; the view stays bright and takes clicks |
| Search | Any part of the title, in table order | Ranked: the whole title first ("circle" is Circle, not Circle pattern), then a whole word, the start of the title, the start of a word, any part; plus the other words. Commands that work in the mode of now come first |
| Values | None | Yes, with units and labels |
| Rows | A list of 336 points, last row cut (fault 9) | At most 8 whole rows |
| After Enter | Always closes | Stays while a tool is open |

## Colours and type

**Source.** `oc` gave only the text of https://blood-lang.org, so the colours,
faces and corners were read from the page's own CSS in the built-in browser on
2026-12-27. The site is almost black (`#0a0a0a`), its text is grey to white,
and one red (`#dc1f3a`) marks the active tab and stamps. A second, paler red
(`#ff4258`) is used for some text. Corners are square, or 2 px. The face is a
mono web font of its own ("OpenMono"), with "SF Mono" and Menlo as fallbacks.

**Rule for red.** Red marks what is active or selected, and the corners of the
bed. Everything else is neutral. Today the grid, the bed and the lines of the
Blood theme are red too, so most of the picture is red.

New values of the Blood theme. "Site" means read from the site, "derived" means
chosen to fit the site values and the contrast rules of `theme_tests.blood`.

| Name | Today | New | From |
|---|---|---|---|
| win | 0A0506 | 0A0A0A | site |
| panel | 110809 | 131211 | site (cards) |
| raised | 1B0D10 | 1C1B1A | derived |
| hover | 2A1218 | 242424 | site |
| line | 3B1219 | 23211E | site (card border) |
| text | F3E9E6 | F2F2F2 | site |
| dim | B49C99 | A2A2A2 | site |
| faint | 8F7572 | 7A7A7A | derived: the site's 686868 passes the rule (3.36, limit 3) with little room, and faint is used for small texts |
| accent | E1162C | DC1F3A | site |
| accent_text | FFFFFF | FFFFFF | site |
| glow | FF2F45 | FF4258 | site |
| ok, warn, bad | 62D68F, FFB454, FF6B6B | the same | |
| sky_top, sky_bottom | 050203, 1A070B | 050505, 131211 | derived |
| bed | 12070A | 0F0E0E | derived |
| grid, grid_major | 34111A, 6E1B29 | 242424, 3C3C44 | site (tab bar tones) |
| hud | D9A7A2 | A2A2A2 | site |
| ink, pick, axis | | the same | |

A script computed every contrast rule of `theme_tests.blood` for these values:
all pass. The lowest results are accent on panel 3.83 (limit 3) and white on
accent 4.88 (limit 4.5). So red text always uses `glow` (5.50 on the panel),
never `accent`.

The other three themes keep their values. The test that checks Slate keeps its
values stays.

**Type.** The Quiet layout uses one face for all text and all four themes:
`ui.FACE_MONO`, which is SF Mono on macOS. It is one of the site's own
fallbacks, so no font file goes into the program. Weight does not exist in this
face, so capitals and colour carry the headings. A mono face is 31 % wider than
the system face at 11 points (6.80 against 5.19 points per character). That
costs room, but every character is equally wide, so one length test covers all
texts:

| Size | Points per character | Used for |
|---|---|---|
| 13 | 8.04 | panel titles |
| 12 | 7.42 | fly-out rows, errors, messages |
| 11 | 6.80 | hint, labels, values, lists |
| 10 | 6.18 | words under rail icons, key paths |

Corners: 0 for the bar and the rail, 2 points for panels, chips and fields.
Active things have a red bar or underline, not a filled red button. The one
filled red button is OK.

## Motion

| What | Time | Why |
|---|---|---|
| Camera: Fit, a standard view, Iso, a click on the gizmo, a sketch that turns the view and turns it back | 280 ms, slows down at the end | The `ui` package gives this time for a pan or zoom (its token "glide"). The move shows where the view went |
| Camera: Zoom in and out by key or row | 150 ms | A small step |
| Camera: orbit, pan, wheel | 0 | The picture follows the hand |
| Persp / Flat | 0 | The two projections have no picture between them |
| Fly-out, list, line, panel, chip | 0 | They open under the pointer and carry no information in the move. Each animated step would also draw the whole window again |
| Message | stays 2.5 s (6 s for a failed step) | as today |

**How a camera move is cut short.** The session's camera jumps to the end at
once. Tools, picking, tests and traces always work on that end position. Only
the picture is late. The live window draws a camera between the start and the
end, by the time that has passed:

```text
at each frame of a move, with t = time since the start:
  if the last frame took more than 16.7 ms   -> draw the end position, done
  if a press, a wheel step or a key comes    -> draw the end position, done
  else                                       -> draw the position for t / 280
```

A move is a function of time, not of frames. So a slow frame makes fewer and
larger steps, never a longer move. If the first frame of a move takes more than
16.7 ms, the second frame is the end: the move becomes a jump, as today. On the
stand-in for old hardware, that is what happens to every move at full size in a
1280x800 Quiet window (17.3 ms a frame). The pace rule below prevents it.

**The pace rule.** While the view moves (a camera move, an orbit, a pan, a
wheel), the picture may be drawn smaller and stretched. The size starts at 1.
Two frames in a row over 16.7 ms, or three frames over 14 ms, make it one step
smaller: 0.75, then 0.5. It becomes one step larger when ten frames in a row
would stay under 12 ms at the larger size (frame time times the growth in
points: 2.25 from 0.5 to 0.75, 1.78 from 0.75 to 1). So a single slow frame
changes nothing, and the size does not swing back and forth. The first picture
of the window counts too. The still picture 200 ms after the last move is
always full size, as today.

Measured time to draw one frame of an orbit, in ms (best of 6 runs on an Apple
M4 while other work ran, demo part, 1 pixel per point):

| Window | View today | Quiet view | Today | Quiet | Slow cores today | Slow cores Quiet |
|---|---|---|---|---|---|---|
| 1000x640 | 500x546 | 944x582 | 2.6 | 4.1 | 10.4 | 11.1 |
| 1280x800 | 780x706 | 1224x742 | 4.4 | 6.0 | 13.0 | 17.3 |

The Quiet sizes were measured with today's window made larger (1444x676 and
1724x836), which gives views of the same size. "Slow cores" means
`taskpolicy -c background`, which puts the program on the small, slow cores. It
stands in for old hardware; it is not an old machine.

At 0.75 the moving picture of the Quiet view at 1280x800 has 510,867 points,
less than today's view (550,680). At 1000x640 it has 309,042 points, 13 % more
than today's 273,000; there a slow machine may go to 0.5 (137,352 points). So a
machine that keeps 60 frames today should keep them with Quiet, at 0.75 or 0.5.
The time for the upload to the screen and the `ui` step is not in the measured
frame. The 14 ms limit leaves 2.7 ms for them; stage 1 measures them.

In a smaller picture the bitmap texts (size labels, the scale bar) are drawn
larger than normal. So during a camera move at 0.5 the labels are left out.
While you drag a size, the picture stays at 1 or 0.75, because the label is the
information.

Reduce Motion: the `ui` package reserves a bit for it on macOS but does not
report it. The program reads the system value once at start
(`defaults read com.apple.universalaccess reduceMotion`). If it is on, every
camera move is a jump.

## Accessibility

**The fault today.** An accessibility press (`AXPress`) on a button is accepted
and does nothing. In the code, a row with `on_click` becomes a Button node that
takes its name from its texts. Each text is also a node of its own. The macOS
host answers "yes" to a press on any of them, but the press of a text node
runs nothing (`step.blood` of the `ui` package). So an assistive tool that
presses the text presses nothing. This is a reading of the code; only a live
window can prove it (stage 0).

**The new button.** All pressables use one function that builds the row as the
`ui` package builds its own menu rows (`menu_with` in `kit/menu.blood`):

*   one node, `v.button_box(key, name, ...)`, with the name, the press and the
    size of the whole row;
*   the icon, the word and the key path are `v.decorative()`: they are drawn,
    but they are not nodes;
*   `v.describe` adds the state: on, off, disabled.

The name is a required argument. An icon-only button gives the title of its
command. The package menu itself is not reused, because its rows have a fixed
face, no icon and no second column.

**Reading order.** Rail icons, then the open fly-out, then the view, then the
chips and lists, then the tool panel, then the bottom line. When a fly-out
opens by a key, its first row gets the focus, and `Esc` gives the focus back to
the rail icon.

**Not only colour.** A selected or failed thing always has a second sign: a
bar, a triangle, or a word.

## How every hint and message fits

The fixed advance of the face turns "fits" into a count of characters. The
smallest window is 1000x640.

| Text | Where in Quiet | Room at 1000 wide | Longest today | Rule |
|---|---|---|---|---|
| Hint | Bottom line, behind the prompt | 787 points = 115 characters | 128 | At most 110. Three texts get shorter. A longer one (a name inside) makes the line two rows high, over the view |
| Message | Above the bottom line | 800 points = 107 characters at 12 points | 131 | At most two rows |
| Error in the panel | Above Cancel and OK | 264 points = 35 characters at 12 points | wraps today too | Wraps, never cut |
| Field label | Panel | 124 points = 18 characters | 18 (without the part in brackets) | 18, as `ses_panel.blood` tests today |
| Flag, choice | Panel | 264 points = 38 characters | 34, 36 | the same limits |
| Command title | Fly-out row | 26 characters at 12 points | 35 | Two titles get a short form |
| Readout | Top left of the view | 662 points = 97 characters | a body name is free text | A name over 24 characters is cut in its middle; its tooltip has all of it |
| Chip | Top right | grows with its text | "Steps 12, 1 failed" | Chips push the readout, not each other |

The hint stands in one place, not three. The bottom line keeps it while a
fly-out, a list or a dialog is open. While the command line is open, the hint
moves to a row above the line.

## Critical User Journeys

### CUJ 1: The first part
**Given** an empty project and the start card,
**When** the user clicks Sketch and the bed, drags a rectangle, clicks Finish
sketch, types `20` and presses Enter,
**Then** the view turns to the bed and back, Extrude opens by itself, and a body
20 mm high exists. The user pressed the mouse 4 times (Sketch, bed, one drag,
Finish).

### CUJ 2: Round an edge with the keyboard
**Given** a box with one edge selected,
**When** the user presses Space, types `round 2`, and presses Enter twice,
**Then** the edge has a radius of 2 mm and the step is kept.

### CUJ 3: A change breaks a later step
**Given** a box with a round of 5 mm and all lists closed,
**When** the user changes the box height to 4 in the panel of the box,
**Then** the chip says "Steps 2, 1 failed", a message names step 2, and a click
on it opens the list at that step. (Today the same change gives the error only
in the step row.)

### CUJ 4: A small window
**Given** a window of 1000x640,
**When** the user starts the tool with the longest hint,
**Then** the whole hint stands in the bottom line and the view is 944x582.

### CUJ 5: A slow machine
**Given** a machine that draws the full view in 20 ms,
**When** the user presses F,
**Then** the first move ends after its first frame, as a jump, and the pace goes
to 0.75. The next press of F runs as a move of 280 ms at the smaller size. If
0.75 is still over 16.7 ms, that move ends early too, and the pace goes to 0.5.

### CUJ 6: An assistive tool
**Given** VoiceOver,
**When** the user presses "Add" and then "Box",
**Then** both names are spoken once, and the Box tool opens.

## Technical Plan

```text
Session (pure)                         Window (shell)
  ses_line.blood   parse, rank           lay.blood       rectangles for a size
  Session.cam      end position          rail.blood      groups, keys, fly-out
  Session.look     shown position        chips.blood     chips, lists
  ses_tool_box     body box on screen    tool_panel.blood place, drag, draw
        |                                line.blood      the field and its list
        v                                btn.blood       one accessible button
  Session.render(q) -> picture  ----->   shell.blood     assembles, live loop
                                         cam_move.blood  moves, pace (pure)
```

The split of `docs/app-spec.md` stays: the session knows tools and geometry,
the window draws the view-model. The new modules on the right hold tables and
pure functions first, drawing second, so most tests need no window.

### Decisions

| Question | Decision | Reason |
|---|---|---|
| Direction of the edge pull (carried from the kernel design) | Stays: into the body rounds, out chamfers | The owner decided it. Shapr3D does the opposite; the hint names both |
| Rail with words or only icons | Icons with words, 56 points | An icon-only rail of 44 points gives the view 0.9 % more and takes away the only names |
| When a fly-out opens | On press, not on release | One gesture then does the work of two clicks |
| Where the view commands go | A sixth fly-out from the bottom line | The owner approved five rail icons. The button can show the name of the current view |
| Does the panel follow the body? | No, it is placed once | A panel that moves while you drag a size moves under the pointer |
| Which camera do tools use? | The end position, always | Picking on a camera that moves would pick something else than the user sees one frame later |
| Hint | One place, the bottom line | It is on the screen three times today and still cut |
| Face for all text | `ui.FACE_MONO` | A fallback of the site itself, on every Mac, one width for the fit test |
| Themes | Only the Blood theme changes values | The owner asked that the other themes keep working |
| Where the layout setting lives | `layout` in `settings.json`, with a default in the struct | The JSON reader gives a missing field its default, so old files still read |
| The old layout during the work | Stays complete until stage 6 | The owner can go back in one step at any time |

### Risks of the plan and mitigations

1.  **Another worker edits the same files.** `shell_trace.blood` has uncommitted
    changes now, and the kernel stages change `ses_panel.blood` and
    `shell.blood`. Mitigation: stage 0 starts after the trace worker commits;
    each stage is committed whole before the next begins.
2.  **`View.on_drag` is new for this program.** The rail and the panel title use
    it. Mitigation: stage 0 has a small test with a drag that leaves the button.
    If it fails, both use the raw `on_input` events that the step list uses for
    its drag today.
3.  **The accessibility cause is wrong.** Mitigation: the live check at the end
    of stage 0. If the press still does nothing, stage 2 waits until the real
    cause is known, because the rail would have the same fault.
4.  **The pace rule makes the picture poor on machines that do not need it.**
    Mitigation: the limits are constants with a test, and the trace line
    records the size of each moving picture.

### Goals by stage

| Goal | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| 1 View share | | | x | x (panel) | | | |
| 2 Few buttons | | | x | | | | |
| 3 Clicks | | | x | | | | |
| 4 No cut text | | | x | x | x | | |
| 5 Three ways | | | x (rail, keys) | | x (line) | | |
| 6 Accessibility | x (button) | | x | x | x | | |
| 7 Frames | | x (pace) | x (at Quiet size) | | | | |
| 8 Failed step | | | x | | | | |
| 9 Small wins | | x | | | | | |

### When a stage is done

1.  `blood test` and `blood check` pass.
2.  The trace scripts of `tools/check/pass/` give the same results in both
    layouts (stages 2 to 5), and the new scripts of `tools/check/quiet/` pass.
3.  Someone has looked at pictures at 1280x800 and 1000x640, with and without a
    tool.
4.  `--bench` at the Quiet view sizes is not slower than the numbers of the
    stage before, beyond the noise.
5.  The live checks of the stage are done, with the test copy of the app.
6.  `docs/app-spec.md` and `AGENTS.md` say what is true now.
7.  After stages 2, 3 and 5: the owner has used it and says go on.

## Alternatives Considered

### Alternative A: Keep the panels, but make them collapsible

A button at each panel hides it; a key shows it again.

*   **Pros:** The smallest change. Nothing moves for people who know the
    program. No new fly-outs, letters or placement rules.
*   **Cons:** Open, the panels are as busy as today, and closed, no command is
    on the screen at all. The panel must be open to work, so in practice it
    stays open. The tool panel still sits at the far right. The hint is still
    cut.
*   **Reason for Rejection:** The complaint is about the open state, and this
    leaves the open state as it is. The chips and lists of this design take the
    good part of it: the right column collapsed.

### Alternative B: A radial menu

A press in the view opens a ring of 8 commands around the pointer, with a
second ring for the rest.

*   **Pros:** Short pointer paths, no fixed area at all. Fusion and Blender
    have one, and people learn the directions.
*   **Cons:** A ring shows 8 of 150 commands, so it needs several rings. It
    covers the body at the exact point where the user works. Nothing is on
    screen until you know it is there. A press in the view already has a
    meaning here (select, drag an edge, orbit), so the ring needs a modifier
    or a second button. Nested rings are hard to press with an assistive tool.
*   **Reason for Rejection:** It hides commands more than the rail does, and it
    takes the main press of the view. The quick bar beside the selection
    already gives its best part: the likely tools at the pointer.

### Alternative C: A ribbon

One band at the top with tabs (Draw, Change, Maker, ...), as in Office or
SolidWorks.

*   **Pros:** Names for all tools, grouped, one row. Many people know it from
    other programs.
*   **Cons:** A band with icons and names needs about 90 points of height over
    the whole width: 11 % of a 1280x800 window and 14 % of a 1000x640 one. A
    wide, short band gives a 3D view a flat shape. With 34 tools in normal mode
    it is as busy as today's left panel, only turned.
*   **Reason for Rejection:** The view would get 81.5 % of a 1280x800 window and
    76.9 % of a 1000x640 one (goal 1 asks 88 % and 85 %), and "too busy" stays.

### Alternative D: Only the command line and hotkeys, no rail

*   **Pros:** The view takes the whole window. Fast for people who know the
    words.
*   **Cons:** A new user sees no command at all. Nothing can be found by
    looking. The program is for people who are "easy" with CAD, not only for
    typists.
*   **Reason for Rejection:** "Easy" is the first word of the owner's wish.

### Alternative E: A floating rail over the view

The five icons float over the view at its left edge, like a tool strip on a
tablet.

*   **Pros:** The view gets the last 4 %, and the picture reaches the window
    edge.
*   **Cons:** The strip covers the part of the view at the left edge, and the
    axis gizmo has to move. The view share in goal 1 would count points that
    are covered.
*   **Reason for Rejection:** The fixed rail costs 56 points and covers nothing.
    The gain is small and the cost is a second thing over the work.

## Non-Functional Requirements

*   **Speed.** No new work per frame in the session except the move of the
    camera (one interpolation) and the box of the open tool (8 projections per
    body, once when a tool opens).
*   **Memory.** Tables of the rail and of the words: under 20 kB.
*   **Files.** `settings.json` gains one field. Old files read. An older version
    of the program ignores the new field (the JSON reader skips unknown keys).
*   **Tests.** Every new module has its tests beside its code. The Quiet window
    tests live in their own file.
*   **Text.** All new texts follow the house style of the hints: short, active,
    no exclamation marks.

## Detailed Implementation Plan

Rules for every stage: house rules of `AGENTS.md`; one prefix per module
(`lay_`, `btn_`, `mot_`, `rail_`, `chip_`, `tpan_`, `sesl_`, `cline_`,
`quiet_`; a script checked that no name uses them now); tests beside the code;
the old layout keeps working until stage 6.

"Trace script" means a file in the form of `tools/check/pass/*.txt`, run by
`tools/check/pass/run.sh` with `out/bloodcad_next` and no window.

### Stage 0: groundwork, almost nothing changes on the screen

The old window keeps its look. Two faults go away in it: the tooltips of the
macOS top bar, and (if the cause is right) the accessibility press.

#### 1. `src/app/lay.blood` (Create)
*   **Type / Scope**: The geometry of the window, in one place. Prefix `lay_`.
*   **Proposed Changes**: `pub struct Lay` (the rectangles strip, left, view,
    right, line and lists) and
    `pub fn lay_of(w: f32, h: f32, mac: bool, quiet: bool) -> Lay`. The
    constants `SHELL_LEFT_W`, `SHELL_RIGHT_W`, `SHELL_BAR_H`, `SHELL_STATUS_H`,
    `SHELL_STRIP_H` and `shell_top_h` move here for the old layout; Quiet has
    its own (`LAY_RAIL` 56, `LAY_STRIP` 28, `LAY_LINE` 30).
*   **Tests**: the old layout gives today's numbers (view 700x730 at 1200x800,
    500x546 at 1000x640 with `mac`), Quiet gives 1224x742 and 944x582; the
    parts never overlap and fill the window for 200 random sizes from 1000x640
    up.

#### 2. `src/app/btn.blood` (Create)
*   **Type / Scope**: The one accessible button. Prefix `btn_`.
*   **Proposed Changes**:
    `btn_row(mut v, key, name, icon, word, keys, state, msg)` and
    `btn_icon(...)`: `v.button_box` with the name, a decorative row with icon,
    word and key path, and `v.describe` for on and off. The name is not
    optional. A returned id feeds the tooltip.
*   **Tests**: a small app with one button: the name is there once, the text
    parts are no nodes, a press sends the message, a drag that leaves the
    button works with `v.on_drag` (risk 2).

#### 3. `src/app/shell.blood` (Modify)
*   **Type / Scope**: The old window uses `lay_of` and `btn_*`.
*   **Proposed Changes**: `shell_draw_frame`, `shell_hover_tip`,
    `shell_draw_quick`, `shell_menu_x`, `shell_draw_menu`, the toast and the
    first `set_viewport(780, 730)` of `shell_live` take their places from
    `lay_of`. The 17 rows with `on_click` become `btn_*` calls. The tooltip
    finds a button by the id that the button returns, so the extra level of the
    macOS top bar no longer matters.

    The rows of Bodies and Steps, and the "drag up to go back" line, take raw
    pointer events today (`on_input`) and hold small buttons (eye, colour,
    on/off, delete) or a rename field. A row becomes a stack: at the back one
    `btn_*` node with the name of the row ("Step 2, Round edge, failed"), whose
    press does what a click on the row does; `on_drag` on that node does the
    dragging; the texts are decorative; in front, each small button is a
    `btn_icon` of its own. A second click on the row within 400 ms starts the
    rename, because a click message carries no click count.

    `shell_shot_args` learns `--layout old|quiet`. Without it, `--shot` and
    `--trace` use the old layout until stage 5 and Quiet after it, never the
    user's setting, so a script gives the same result on every machine.
*   **Tests**: "layout: the viewport takes the space between the panels", the
    tests of the lists and of dragging a step stay unchanged and pass. New: with
    `--mac`, a hover on Undo gives "Undo (Cmd+Z)"; a second click on a step
    starts the rename.

#### 4. `src/app/shell_files.blood`, `src/app/geo_ui.blood` (Modify)
*   **Type / Scope**: Places from `lay_of`; the recent rows become `btn_row`.
*   **Proposed Changes**: `shell_draw_recent` and `geo_draw_pill` read `Lay`.
*   **Tests**: the recovery test of `shell_tests.blood` stays.

#### 5. `src/app/theme.blood`, `src/app/theme_tests.blood` (Modify)
*   **Type / Scope**: The setting.
*   **Proposed Changes**: `ThmSettings` gets `layout: str = "old"`.
    `thm_settings_load` and `thm_settings_save` read and write both fields, and
    saving one keeps the other.
*   **Tests**: an old file `{"theme":"Plasma"}` reads as Plasma and "old". The
    test of the exact text of the file changes.

#### 6. `src/app/shell_trace.blood` (Modify)
*   **Type / Scope**: The trace knows both layouts and a hand that stops in the
    middle.
*   **Proposed Changes**: `sht_line` and `sht_reveal` read `Lay`; the line gets
    `layout`, `clicks` (presses so far) and the size of the last moving
    picture. New actions `down:MODS:X:Y:Z`, `to:MODS:X:Y:Z`, `up` split a drag,
    so a script can type in the middle of it.
*   **Tests**: "the room for a hint is what the view draws" for both layouts;
    `down`, `to`, `up` gives the same model as one `pull`.

#### Live check of stage 0
In the test copy: an accessibility press on one toolbar button, one top bar
icon, one row of Steps, its on/off button and one button of the quick bar; each
must do what a click does. Dragging a step still moves it, and a double click
still renames it. A hover on each top bar icon shows its tip.

### Stage 1: small wins, in both layouts

#### 7. `src/app/cam_move.blood` (Create)
*   **Type / Scope**: Camera moves and the pace, pure functions. Prefix `mot_`.
*   **Proposed Changes**: `mot_at(from, to, t_ms, len_ms) -> Camera`;
    `mot_next(m, now_ns, last_frame_ms) -> MotStep { cam, done }` (the cut
    rule); `MotPace { q, slow, fast }` with `mot_pace(mut p, frame_ms)` (the
    pace rule).
*   **Tests**: the start and the end are exact; the yaw goes the short way
    round; a frame of 17 ms ends the move at the next frame; a list of frame
    times gives the expected sizes (1, 0.75, 0.5 and back); a move of 280 ms
    with frames of 5 ms has more than 40 pictures and ends within 300 ms.

#### 8. `src/render/camera.blood` (Modify)
*   **Type / Scope**: Two camera helpers.
*   **Proposed Changes**: `Camera.face(n: V3, keep_yaw: f64) -> Camera`: looks
    along the normal; for a horizontal plane it keeps the yaw nearest to a
    quarter turn. `Camera.lerp(b, t)`: target linear, distance by its
    logarithm, yaw the short way round.
*   **Tests**: facing a wall gives pitch 0; facing the bed gives pitch PI/2 and
    a yaw at a multiple of PI/2; the lerp at 0 and 1 is exact.

#### 9. `src/app/session.blood`, `src/app/ses_overlay.blood` (Modify)
*   **Type / Scope**: The picture may show another camera than the one the
    tools use.
*   **Proposed Changes**: `Session.look: Option<Camera>` and `Session.glide`
    (set by commands that move the camera, read and cleared by the live loop).
    `ses_draw` draws with `look` when it is set. `Session.render_at(q)` for the
    pace. `Session.sk_back: Option<Camera>`.
*   **Tests**: picking with `look` set gives the same result as without it.

#### 10. `src/app/ses_cmds.blood`, `src/app/ses_input.blood`, `src/app/ses_scene.blood` (Modify)
*   **Type / Scope**: Which commands glide, and clicks on the axis gizmo.
*   **Proposed Changes**: `ses_view`, `ses_fit` and the zoom commands set
    `glide`. `ses_triad_hit(w, h, x, y, cam) -> Option<u8>`: the ball under a
    point; a click on it sets that view. An orbit drag that starts on the gizmo
    stays an orbit.
*   **Tests**: the three balls of the iso view give Right, Back and Top; a
    point beside them gives nothing.

#### 11. `src/app/ses_sketch.blood`, `src/app/ses_make.blood`, `src/app/ses_sweep.blood` (Modify)
*   **Type / Scope**: A sketch turns the view.
*   **Proposed Changes**: after the frame of the sketch is set (in
    `ses_sketch_on_face`, `ses_sketch_on_bed`, `ses_sketch_on_plane`,
    `ses_sketch_edit`, `ses_loft_next` and the sweep path), store the camera in
    `sk_back` and face the plane. `ses_sketch_leave` goes back to `sk_back` if
    the camera still faces the plane within 5 degrees; a user who turned the
    view keeps it. Going back matters: facing the plane, the Extrude arrow
    points at the eye and cannot be dragged.
*   **Tests**: a sketch on each of the 6 faces of a box faces its plane; after
    Finish the camera is the one from before; after an orbit in the sketch it
    is not changed. The tests of today click at points of the model through the
    camera of the moment (`ses_t_click`, `ses_w3_sk`, `ses_sk_at`), so they
    follow the turn. A script over all tests found none that compares the
    camera before and after the start of a sketch.

#### 12. `src/app/ses_live.blood`, `src/app/ses_grab.blood`, `src/app/ses_make.blood`, `src/app/ses_input.blood` (Modify)
*   **Type / Scope**: Typing a number while dragging.
*   **Proposed Changes**: `ses_pull_drag`, `ses_arrow_drag`, `ses_arrow_to` and
    `ses_face_pull` do nothing while `s.typed` holds a number. A press for an
    edge pull or a face pull clears `s.typed`, as a press on the arrow does
    today. `ses_entering` is true while a pull is held, so digits count before
    the step exists. A typed number sets `s.live.fit_on = false`.
*   **Tests**: unit tests for the four paths; the trace script of file 14:
    `down` on an edge, `to`, `type:3`, `to` further, `up` gives a round of 3
    mm, the same for a chamfer, a face pull and the arrow of Extrude.

#### 13. `src/app/shell.blood` (Modify)
*   **Type / Scope**: The live loop draws moves.
*   **Proposed Changes**: `shell_live` starts a move when `glide` is set, draws
    the camera of `mot_next` until it is done, and waits 0 ms while a move runs.
    A press, a wheel step or a key ends the move. The size of moving pictures
    comes from `MotPace`. The system setting for reduced motion is read once.
*   **Tests**: `sht_turn_one` in `shell_trace.blood` (Modify) keeps the same
    order of work, with moves that end at once.

#### 14. `tools/check/quiet/small_wins.txt` (Create)
*   **Type / Scope**: Trace scripts for goal 9, in the form of
    `tools/check/pass/*.txt`.
*   **Proposed Changes**: a number typed in the middle of an edge pull, a face
    pull and an arrow drag; a sketch on the bed and on two faces of a box, with
    the `view` of the trace line before, during and after; Fit and Front with a
    look before and after.
*   **Tests**: this is the test. It runs with the old layout, because stage 1
    is for both.

#### 15. `docs/app-spec.md` (Modify)
*   **Type / Scope**: The behaviour changes.
*   **Proposed Changes**: "Camera keeps its angle" becomes "The view turns to
    the plane, and back after Finish". New lines for camera moves, the gizmo
    and typing during a drag.

#### Live check of stage 1
Fit, Front and a sketch on a face look like one smooth move; a click during a
move picks what stands under the pointer at the end; orbit on battery with the
slow cores forced feels no worse than today.

### Stage 2: rail, fly-outs, bottom line, chips (behind `--layout quiet`)

The tool panel stands at the upper right, under the chips, until stage 3. The
command list still opens from the prompt, as Cmd+K does today, until stage 4.

#### 16. `src/app/rail.blood` (Create)
*   **Type / Scope**: The groups as data, the fly-out, press-slide-release.
    Prefix `rail_`.
*   **Proposed Changes**: `RailRow { cmd, letter, more }`,
    `rail_groups(sketching: bool) -> Vec<RailGroup>` (the tables of this
    document), `rail_path(cmd) -> str` ("A S", "B", "Cmd+S"),
    `rail_row_at(x, y)`, `rail_draw`, `rail_fly_draw`.
*   **Tests**: every id of the command table and of the constraint list is in
    exactly one row or is Undo, Redo, OK or Cancel; no letter twice in a group;
    no rail letter is a hotkey; every command has a path of at most 2 keys or
    its Cmd chord; the short titles are at most 26 characters.

#### 17. `src/app/chips.blood` (Create)
*   **Type / Scope**: The chips and the column of lists. Prefix `chip_`.
*   **Proposed Changes**: `chip_texts(view: ShellView) -> Vec<Chip>` (pure:
    counts, "1 failed", the print check result), `chip_draw`, and the lists,
    drawn with the row functions of the old right column (`shell_draw_*` for
    bodies, steps, values and print check). The Steps list ends with triangles
    and replay time.
*   **Tests**: a view-model with one failed step gives the chip text and the
    message of goal 8; no failed step gives "Steps 7".

#### 18. `src/app/quiet.blood` (Create)
*   **Type / Scope**: The Quiet window. Prefix `quiet_`.
*   **Proposed Changes**: `quiet_draw` assembles strip, rail, view, bottom line
    and overlays; the readout as text at the top left; the hint in the bottom
    line, two rows high if it must be; the mono face for all of it.
*   **Tests**: in `src/app/quiet_tests.blood` (Create), window tests at 1280x800
    and 1000x640: goal 1 (view share and free share), goal 2 (13 pressables),
    goal 4 (no cut text), each of the 150 commands pressed through its fly-out,
    each key path, a hint of 110 characters, a second row for a longer one.

#### 19. `src/app/shell.blood`, `src/app/ses_cmds.blood` (Modify)
*   **Type / Scope**: State and messages of Quiet.
*   **Proposed Changes**: `shell_draw` calls `quiet_draw` when the layout is
    Quiet. A command "Quiet layout on/off" (`CMD_LAYOUT` in `ses_cmds.blood`,
    row `Q` under "More" in View) switches the layout and saves it; it goes away
    in stage 6. New state: the open fly-out, "More" open, the open lists. New
    messages: `Fly`, `FlySlide`, `List`. `shell_keys` adds the rail letters in
    Quiet, and the row letters while a fly-out is open. Esc closes the fly-out
    first. `shell_hover_tip` covers rail, chips and rows.
*   **Tests**: keys go to the right place in the order of the rail rules.

#### 20. `src/app/shell_files.blood`, `src/app/geo_ui.blood` (Modify)
*   **Type / Scope**: Start card and progress line in Quiet.
*   **Proposed Changes**: `shell_draw_recent` draws the start card in Quiet
    (Sketch, Box, Open, Example, recent projects). `geo_draw_line` becomes an
    overlay at the top of the view in Quiet, so the view keeps its size while
    the geometry process works.
*   **Tests**: the card is there on an empty project and gone after a sketch.

#### 21. `src/app/session.blood`, `src/app/ses_scene.blood`, `src/app/ses_overlay.blood` (Modify)
*   **Type / Scope**: What is drawn into the picture.
*   **Proposed Changes**: a new field `Session.quiet`, set by the window from
    the layout. In Quiet, `ses_hud` draws only the scale bar and the axis
    gizmo; the brackets, the view chip, the photo passes and the hint chip stay
    for the old layout.
*   **Tests**: a Quiet picture has no text at the top left.

#### 22. `src/app/ses_core.blood`, `src/app/ses_make.blood`, `src/app/ses_sketch.blood`, `src/app/ses_place.blood` (Modify)
*   **Type / Scope**: The hints.
*   **Proposed Changes**: The three hints over 110 characters get shorter: the
    bent sheet (`ses_make_hint`, 128), the first point of a path
    (`ses_sketch_hint`, 123) and Place (`ses_place.blood`, 117). "Start with Box
    or Sketch on the left" (`ses_core.blood`) loses "on the left".
*   **Tests**: a test calls the hint functions for every tool, stage and mode it
    can reach and fails at 111 characters.

#### 23. `src/app/shell_trace.blood` (Modify)
*   **Type / Scope**: Trace scripts work in Quiet.
*   **Proposed Changes**: `press:CMD` opens the fly-out of the command (and
    "More" when needed) before the press, and counts the clicks. The line says
    which fly-out and which lists are open. `voice:` finds rows of closed
    fly-outs the same way.
*   **Tests**: `press:10` in Quiet makes a box with 2 clicks.

#### 24. `src/app/shell_tests.blood`, `src/app/shell_w3_tests.blood`, `src/app/ses_curve_tests.blood` (Modify)
*   **Type / Scope**: Tests that pin today's places.
*   **Proposed Changes**: they name the old layout explicitly.
*   **Tests**: all pass unchanged in their numbers.

#### 25. `tools/check/pass/pass.py` (Modify), `tools/check/quiet/*.txt` (Create)
*   **Type / Scope**: The trace scripts in both layouts.
*   **Proposed Changes**: an option that adds `--layout quiet` to each run.
    New scripts: `twenty.txt` (goal 3), `fail.txt` (goal 8). Goal 4 is a check
    over all trace lines of the pass scripts at 1000x640 (`SIZE=1000x640`).
*   **Tests**: this is the test.

#### Live check of stage 2
Press, slide, release on the rail; a second icon while a fly-out is open;
an accessibility press on a rail icon and on a row; the pictures at 1000x640 on
a real screen; goal 7 with `--bench` at 1224x742 and 944x582.

### Stage 3: the floating tool panel

#### 26. `src/app/tool_panel.blood` (Create)
*   **Type / Scope**: Placement, drag, drawing. Prefix `tpan_`.
*   **Proposed Changes**:
    `tpan_place(view, size, body, handles, taken) -> TpanAt` (the six places and
    the scoring, pure), `tpan_drag(at, dx, dy, view)`, `tpan_draw` with the
    content of `shell_draw_panel_body`, the error bar, and the pinned row with
    Cancel and OK.
*   **Tests**: the 40 cases of the simulation, with the limits of this document
    (nothing covered in all cases at 1224x742, at most 10 % at 944x582); never
    outside the view; no handle covered when a free place exists; a drag stays
    inside; a double click goes back to automatic.

#### 27. `src/app/ses_panel.blood`, `src/app/session.blood` (Modify)
*   **Type / Scope**: The session says where the work is.
*   **Proposed Changes**: `ses_tool_box(s) -> Option<SesRect>` (the projected
    box of the bodies the open step touches) and `ses_tool_handles(s)`. The
    panel hint is left out in Quiet.
*   **Tests**: the box of a round is the box of its body; a tool without a body
    gives none.

#### 28. `src/app/shell.blood`, `src/app/quiet.blood` (Modify)
*   **Type / Scope**: The panel replaces the fixed place of stage 2.
*   **Proposed Changes**: state for the place and "moved by the user"; messages
    for the drag of the title and its double click.
*   **Tests**: in `quiet_tests.blood`: OK stays visible with the longest panel
    at 1000x640; the panel does not move while a size is dragged; the free share
    of goal 1 with the Box panel.

#### Live check of stage 3
Drag the title with the mouse and a trackpad; look at the place for ten real
parts of the owner; check that the panel never covers the arrow.

### Stage 4: the command line

#### 29. `src/app/ses_line.blood` (Create)
*   **Type / Scope**: Grammar, ranking, other words, waiting values. Prefix
    `sesl_`.
*   **Proposed Changes**: `sesl_parse(text) -> LineCmd` (command, values with
    labels, or a value name and its formula, or a message about what is wrong),
    `sesl_find(text, commands) -> Vec<u64>` (ranked), `SESL_WORDS` (other
    words), `sesl_grey(s, text) -> str` (the grey text).
*   **Tests**: the tables of this document, line by line; every command has a
    word that finds it first; every other word names one command; 2,000 random
    lines never stop the program and always give a command, a value or a
    message.

#### 30. `src/app/line.blood` (Create)
*   **Type / Scope**: The field and its list. Prefix `cline_`.
*   **Proposed Changes**: draws the field over the prompt, the grey text, the
    list of at most 8 whole rows above it, and the keys of this document.
*   **Tests**: window tests: Enter, Tab, Up, Down and Esc; the last row is whole
    at 1000x640; a click in the view keeps the text.

#### 31. `src/app/ses_live.blood`, `src/app/ses_panel.blood`, `src/app/session.blood` (Modify)
*   **Type / Scope**: Values that wait for the step.
*   **Proposed Changes**: `Session.line_wait: Vec<SeslValue>`; when a tool step
    gets its first fields, the waiting values go in by `ses_set_field` in the
    order of the panel, or by label. A value for a field that does not exist
    gives a message and the tool stays open.
*   **Tests**: Round edge with and without an edge selected gives the same step.

#### 32. `src/app/shell.blood`, `src/app/shell_trace.blood` (Modify)
*   **Type / Scope**: Space, Cmd+K and a click on the prompt open the line in
    Quiet; the old layout keeps its list.
*   **Proposed Changes**: a trace action `line:TEXT` types a line and presses
    Enter.
*   **Tests**: trace scripts `line_box.txt`, `line_round.txt`, `line_value.txt`.

#### Live check of stage 4
Type with a real keyboard while the view has the pointer; a second language
keyboard for `^` and `*`.

### Stage 5: colours, and Quiet becomes the default

#### 33. `src/app/theme.blood`, `src/app/theme_tests.blood` (Modify)
*   **Type / Scope**: The Blood theme values of this document, and the default
    layout.
*   **Proposed Changes**: the values of the table; `ThmSettings.layout` defaults
    to "quiet". A file that says "old" still gives the old layout.
*   **Tests**: all contrast rules; new: the grid of Blood has no red cast (its
    channels differ by at most 8); red text never uses `accent`.

#### 34. `docs/app-spec.md`, `docs/ui-cookbook.md`, `AGENTS.md`, `README.md` (Modify)
*   **Type / Scope**: What the program looks like now; the kernel map rows of
    the new files; the prefixes.

#### Live check of stage 5
The picture on the owner's screen in daylight and at night; the three other
themes; a first start with an old settings file.

### Stage 6: the old layout goes away

Starts when the owner says that Quiet works for real parts.

#### 35. `src/app/shell.blood`, `src/app/lay.blood`, `src/app/shell_files.blood`, `src/app/geo_ui.blood`, `src/app/ses_scene.blood` (Modify)
*   **Type / Scope**: Removal.
*   **Proposed Changes**: `shell_draw_top`, `shell_draw_toolbar`,
    `shell_draw_right`, `shell_draw_status`, `shell_draw_frame`,
    `shell_draw_menu`, `shell_menu_x`, the command list, `shell_wide`,
    `shell_small`, `shell_pins`, the old branch of `lay_of`, and the old picture
    texts go. The row functions that the lists use move to `chips.blood`.
*   **Tests**: the program has no name that only the old layout used (a script
    over the names).

#### 36. `src/app/theme.blood`, `src/app/shell_trace.blood`, `src/app/shell_tests.blood`, `src/app/shell_w3_tests.blood`, `tools/check/pass/pass.py` (Modify)
*   **Type / Scope**: The setting, `--layout` and the old tests go. A settings
    file that still says "old" reads, and the field is ignored.
*   **Tests**: every trace script passes with the one layout.

#### 37. `AGENTS.md`, `docs/app-spec.md`, `docs/ui-cookbook.md` (Modify)
*   **Type / Scope**: The old layout leaves the documents.

### Order of work

| Stage | Files | Leaves the program | Ends with |
|---|---|---|---|
| 0 | 1 to 6 | the same window; tooltips and accessibility press fixed | live press check |
| 1 | 7 to 15 | the same window; typing in a drag, sketch turns, camera moves | feel check |
| 2 | 16 to 25 | Quiet behind the setting, tool panel at a fixed place | owner looks |
| 3 | 26 to 28 | Quiet with the floating panel | owner looks |
| 4 | 29 to 32 | Quiet with the command line | keyboard check |
| 5 | 33 to 34 | Quiet as the default, new Blood colours | owner uses it |
| 6 | 35 to 37 | one layout | done |

Stage 1 can also come before stage 0 if the owner wants the small wins first.
Only its trace scripts need the split drag of file 6.

## Stress test of this design

For each goal: how it can fail although its test passes, and what stands
against it.

| Goal | How it could fail | What stands against it |
|---|---|---|
| 1 View share | Lists stay open, more chips come, the panel stands in the middle. The 88 % is the size of the view, not what you see of it | The free share is a second number in the test |
| 2 Few buttons | Every new feature wants a button in the bottom line | The test fails at 14. A new button needs a change of this goal |
| 3 Clicks | The count is for a person who knows the right group. A wrong fly-out costs 2 clicks more, and nothing here measures how often that happens | The command line finds by other words; the start card; the owner's use after stage 2 |
| 4 No cut text | A name in the project, a translated text, or another system with another mono face | Runtime texts wrap or are cut in the middle with a tooltip; the window test runs on each system |
| 5 Three ways | The test counts tables. A row can exist and do nothing in a mode | The trace scripts press every row through the window |
| 6 Accessibility | The names are there, but the order or the words are bad; or the cause of fault 1 is another one | The live check in stage 0, before the rail is built |
| 7 Frames | The upload and the `ui` step are not measured. At 0.5 the picture looks poor. The full picture after a move takes longer: on an M4 about 41 ms instead of 26, on slow cores about 150 ms instead of 90 (computed from the size, not measured). A new press in that time waits | The bench at the Quiet sizes at the end of stages 1 and 2. If the still picture is too slow on an old machine, it can first come at 1.5 pixels per point |
| 8 Failed step | Several steps fail at once, or the step is in a group that is hidden | The message counts them; the chip shows the count until all are fixed |
| 9 Small wins | A typed size is out of range; the turn of the view confuses people who liked the old angle | The panel shows the error as today; the view turns back after Finish, and an orbit in the sketch keeps the user's view |

### The two weakest points

1.  **Finding a command.** Today every common tool has its name on the screen.
    In Quiet a person has to know, or guess, which of five words holds it.
    "Shell" under "Change" and "Drop to bed" under "Move" are guesses of this
    document. Seven of the 20 common commands cost a click more, and the click
    count says nothing about the time a person spends looking. The command
    line, the start card and the words under the icons lower this. Nothing in
    this design proves that they are enough, because no usage data exists.
2.  **Old machines.** The view is almost twice as large in the small window, and
    the program draws every point of it in software. The design keeps 60 frames
    only by drawing a smaller picture while the view moves, and the pause after
    each move gets longer. If that looks poor on a real old Mac, the choice is
    between a smaller view and less picture quality. That was not tried: no old
    machine was at hand.

After these two, the floating panel is the part whose quality depends most on
feel. Its rules passed a simulation, not a person.

## Open questions for the owner

1.  **Are these the right five groups?** Draw, Add, Change, Move and Project,
    with View outside the rail. Which command goes where is a guess of this
    document (weakest point 1). Recommendation: read the table "The rail and its
    groups" now, move what you would look for elsewhere, and then decide again
    after stage 2, when you have used it. Moving a command later is a change of
    one table.

2.  **A mockup first?** (Carried from the kernel design.) Recommendation: no
    separate mockup. Stage 2 behind the setting is the mockup: real tools, real
    parts, and pictures from `--shot --layout quiet` before anyone uses it. A
    drawing in another tool would answer less and cost its own time.
3.  **Should the red leave the 3D view?** Today the grid, the bed and the sky
    of the Blood theme are red. This design makes them neutral, as the site is,
    and keeps red for what is active or selected. Recommendation: yes. The
    picture gets quieter, and a red selection stands out. It is a visible
    change of the program's character, so it is yours to decide.
4.  **The font of the site?** It is a web font of its own, not on the Mac, and
    its licence was not checked. Recommendation: no. Use SF Mono from the
    system: the site names it as a fallback, no file goes into the program, and
    no licence question comes up.
5.  **When does the old layout go?** Recommendation: stage 6 starts when you
    have made some real parts with Quiet as the default and found no reason to
    go back. The setting goes with it; keeping both means that every later
    change is done twice.
