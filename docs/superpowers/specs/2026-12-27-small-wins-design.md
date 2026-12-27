# Small wins: numbers in a drag, a sketch that turns the view, camera moves

*   **Author:** BloodCAD owner, with Claude
*   **Status:** Signed off by the owner on 2026-12-27, with the recommended answer to each open question (the five groups of the program; seven tools on the rail; build the two remedies if the speed gate fails, then compare on an old Mac; site colours after stage 2 with the mono face for numbers and keys only; the view returns after a sketch). The build starts after the fault fixes land.
*   **Date:** 2026-12-27

--------------------------------------------------------------------------------

## Overview

Three small changes to the drags and to the view:

*   **A number typed during a drag sets the size.** Pull an edge, type `3`: the
    round is 3 mm, and the mouse no longer changes it.
*   **A sketch turns the view.** The view looks straight at the plane when the
    sketch opens, and goes back when it closes.
*   **The camera moves instead of jumping.** Front, Fit and the sketch turn take
    280 ms, the zoom keys 150 ms.

They do not need the Quiet layout (`2026-12-27-quiet-layout-design.md`) and it
does not need them. They can be built before it or after it.

There are 3 stages, A, B and C. Each leaves the program working, and the work
can stop after each. Stage C waits for a measurement of the whole loop.

Fault numbers (F12) are those of `docs/click-through.md`. Line numbers are of
commit `6223026`. The trace and the command pass changed after it; what this
document says about them is true for `cfff97f`.

### What can go wrong (read this first)

1.  **The camera move does nothing for an old machine.** On the slow cores of an
    Apple M4 (`taskpolicy -c background`) one turn of the window's loop takes
    about 42 ms at 1280x800 today. A move of 280 ms needs a turn of 33.3 ms or
    less. So there the slow-frame rule ends the move at its second picture: the
    view jumps, as it does today.
2.  **The view turns when you do not want it.** A person may want to see the
    body at an angle while they draw. Mitigation: orbit works in a sketch. A
    view that you turned yourself stays, and does not go back at the end.
3.  **An old test script breaks, because the view has turned.** The command pass
    has 2,382 runs. Most of them click at points of the model, which the trace
    projects again for each click. But in a few of them a body may now be in the
    way. Mitigation: the full pass belongs to the "done" of stage B.
4.  **A click in the middle of a camera move can hit another thing.** Tools use
    the end position of the move at once. A press ends the move, so the picture
    and the tools agree from then on. The risk lasts 280 ms.
5.  **Keys during a drag are not proven in a live window.** The trace can send
    them. Whether macOS sends them while the button is held needs a live check
    at the end of stage A.

## The Problem

1.  **A typed number is lost during a drag.** While a handle is held, digits
    already set the size (`ses_type`, `src/app/ses_input.blood:276`). The next
    mouse move writes the size of the drag over it: `ses_move_to` calls
    `ses_arrow_drag`, `ses_pull_drag` or `ses_face_pull` (`:153-161`), and none
    of them looks at `s.typed`.
2.  **A sketch is drawn at an angle (F11).** `ses_sketch_enter` does not touch
    the camera. A sketch on the bed opens in Iso.
3.  **A sketch can open on its edge (F14).** In Front and Right, Loft and Sweep
    open a sketch on the bed, which is a line there. A drag draws nothing, and
    nothing is said.
4.  **An arrow that points at the eye cannot be dragged (F12).**
    `ses_along_axis` (`src/app/ses_grab.blood:211`) gives 0 when 10 mm of the
    axis is shorter than 1 point on the screen. Move with a locked axis uses the
    same function (`:269`). It fails in the same way: in Top, Move with Z locked
    does nothing (also F12).
5.  **View commands jump.** Front, Top or Fit show the new picture at once. You
    must find out for yourself which way the model turned.

## Goals

1.  **The typed number wins.** With each of the 3 kinds of handle (the arrow of
    a tool, an edge, a face), a number typed during the drag stays the size
    through all later moves and the release.
    *   Measure: 3 lines in `tools/check/pass/change.txt`, one for each handle
        (item 5). Each presses, moves, types `3`, moves two more times and
        releases. The size field is 3 in every trace line after the key, and the
        volume is that of 3 mm.
2.  **An arrow can be dragged in every view.** F12 is gone, also for Move with a
    locked axis.
    *   Measure: `tools/check/pass/run.sh faults:12` says "gone and fixed", and
        a line in the block of Move (item 5) moves a body 10 mm along Z in Top.
3.  **A sketch looks straight at its plane.** At all 8 places that open a sketch
    (table below), the view is within 0.01 radians of the normal. After Finish
    or Cancel the old camera is back, to 0.000001 in each value, when the user
    did not orbit.
    *   Measure: a session test for each of the 8 places and for the way back,
        with these limits (items 7 and 8). In the window, `run.sh faults:11,14`
        says "gone and fixed" two times. The scripts of F11 look at the turn and
        at the way back for the bed, a side of a body and Edit sketch. Those of
        F14 (Loft, Sweep, its path and the guide) also accept a message in place
        of the turn, so they do not prove it.
4.  **A camera move ends in time.** For every row of frame times, the end
    picture starts at most one turn after 280 ms.
    *   Measure: a unit test with turns of 1, 5, 16, 33, 34, 50, 200 and 1000
        ms, and with mixed ones.
5.  **Scripts, pictures and tests see no moves.** They get the end camera at
    once.
    *   Measure: `tools/check/pass/run.sh` gives the same `findings.txt` before
        and after stage C.

## Non-Goals

*   **No pace rule.** The moving picture keeps 1 pixel for each point. Whether a
    slow machine needs a smaller one is not designed here: bench the whole loop
    first (the speed gate in the Quiet document).
*   No change to orbit, pan, wheel and pinch. They follow the hand at once.
*   No change to digits while no handle is held: 1, 3, 7, 0 and 5 still turn the
    view.
*   No turn of the view for tools other than a sketch.
*   No setting for the turn, and none for the camera moves. The system setting
    Reduce Motion switches the moves off.

## Critical User Journeys (CUJs)

### CUJ 1: A round of exactly 3 mm

Press on an edge and pull in. The panel shows Radius 1.5. Type `3`. The panel
shows 3, and the mouse no longer changes it. Release. The Round step has 3 mm.
Backspace while you still hold takes the number away: the edge follows the mouse
again.

### CUJ 2: Draw on the side of a box

Press K and click the right side. The view turns to look straight at it. Draw a
circle. Press Enter to finish. The view goes back to the angle you had, and
Extrude shows its arrow from the side.

### CUJ 3: A loft in the Front view

In Front, start Loft. The view turns to look down at the bed. Draw the first
section and finish it. The second plane is 20 mm higher, and the view stays
straight above it. Finish. The view is Front again.

## Technical Plan

### Decisions

| Decision | Choice | Reason |
|---|---|---|
| Who wins, hand or key | The typed text, until it is empty again | The user types because the hand is not exact |
| Digits while a handle is held | Always a size, never a view key | A view that turns under a held handle changes the drag |
| Arrow seen from its end | Up on the screen is out | `ses_drag_along` does this for faces already |
| What tools see during a camera move | The end camera, at once | Picking and dragging stay exact, and tests need no clock |
| Start time of a move | Set by the first turn of the loop after the command | The wait before a key press is not a slow frame |
| Yaw above a flat plane | The quarter turn nearest to the present yaw | The picture turns as little as possible |
| Where the way back is kept | On `Session`, not in `s.sk` | `ses_sketch_leave` replaces `s.sk`, and a loft leaves and enters in one command |
| Where the view goes back | One place: `ses_sync`, at the end of each command | `ses_sketch_leave` has 7 callers |
| Reduce Motion | Read once, when the window opens | The `ui` package reserves a flag for it, but its macOS host does not set it |

### Which sketches turn the view

These are all places that set `s.sk.frame`, and the one that opens a sketch
without setting it. "From" is the side that the view looks from. A plane that is
seen exactly from its edge has no side of the eye: then its own normal counts.

| Place | What it does | Turns? | From |
|---|---|---|---|
| `ses_sketch.blood:130` `ses_sketch_on_face` | a sketch on a face | yes | outside the body |
| `ses_sketch.blood:143` `ses_sketch_on_plane` | a sketch on a construction plane | yes | the side of the eye |
| `ses_sketch.blood:147` `ses_sketch_on_bed` | a sketch on the bed, on its own | yes | above |
| `ses_sketch.blood:206, 212` `ses_sketch_edit` | an old sketch opens again | yes, once, at its end | the side of the eye |
| `ses_make.blood:678` `ses_loft_next` | the next section, 20 mm higher | yes; it is parallel, so only the target moves | the side of the eye |
| `ses_make.blood:689` `ses_loft_height` | the plane moves while its height is typed | **no**: a view that moves while you type a height is wrong | |
| `ses_make.blood:760` `ses_pockets_edit` | the pockets of a bin: the old sketch, then its plane goes to the top | yes, after the plane has moved | the side of the eye |
| `ses_sweep.blood:87` `ses_path_side` | the path of a sweep, also when you choose another plane for it | yes, each time | the side of the eye |
| `ses_sweep.blood:193` `ses_guide_start` | a new guide for a loft | yes | the side of the eye |

`ses_sketch_on_bed` is also the first half of four other functions
(`ses_sketch.blood:141`, `ses_make.blood:672`, `ses_sweep.blood:70, 190`). There
it must not turn the view, or the view would turn two times. So its present body
becomes `ses_sketch_blank`, which those four call. `ses_sketch_on_bed` calls
`ses_sketch_blank` and then turns the view. Its other callers turn with it:
`ses_sketch.blood:192`, `ses_make.blood:663`, `ses_sweep.blood:62`,
`ses_skedit.blood:663` and `ses_airfoil.blood:104`.

**The way back** is stored only when there is none yet. So all sections of a
loft share the view from before the first one. At the end of a command, when no
sketch is open and a way back is stored, the view goes back. It stays where it
is when `yaw` or `pitch` differ by more than 0.01 radians from the last turn:
then the user has turned the view. Pan and zoom do not count as a turn.
Perspective or flat stays as it is at that moment. `ses_load` drops the way
back.

### Types and formulas

```text
// src/render/camera.blood
/// This camera, turned to look straight at the plane through `o`. `n` is the unit
/// normal and points to the side to look from.
pub fn Camera.face(c: Camera, o: V3, n: V3) -> Camera

// src/app/session.blood
/// The view before a sketch turned it, and the angles that the sketch gave it.
@derive(Copy)
pub struct SesBack { pub cam: Camera, pub yaw: f64, pub pitch: f64 }

// src/app/cam_move.blood
/// A camera move. `start_ns` is 0 until the first turn of the loop. `last_ns` is
/// the time of the last turn.
@derive(Copy)
pub struct Mot {
    pub from: Camera
    pub to: Camera
    pub start_ns: u64
    pub last_ns: u64
    pub len_ms: f64
}
pub const MOT_LEN: f64 = 280.0
pub const MOT_ZOOM_LEN: f64 = 150.0
pub const MOT_SLOW_NS: u64 = 33300000
```

`Camera.face(c, o, n)` gives:

*   `target = c.target - n * ((c.target - o) . n)`. The target goes along the
    normal onto the plane, so the middle of the view stays the middle.
*   `pitch = asin(n.z)` and `yaw = atan2(n.x, -n.y)`.
*   When the plane is flat (`|n.z| > 1 - 1e-9`), the yaw is open. Then
    `pitch` is exactly a quarter turn up or down, and `yaw` is
    `round(c.yaw / 90 deg) * 90 deg`. This is what "keep the yaw" means here:
    the nearest quarter turn, not the exact old angle.
*   `dist`, `fov` and `ortho` stay.

(Checked with the formulas of `camera.blood` for 20,000 normals: `forward` is
`-n` to 1e-14, and Front, Right and Top come out as `set_view` has them.)

A camera move at time `now`:

*   `u = clamp((now - start_ns) / len, 0, 1)`
*   `e = 1 - (1 - u)^3`. It starts fast and ends slowly: at a quarter of the
    time it is 58 % of the way.
*   `target` and `pitch` go in a straight line with `e`. `yaw` goes the short
    way round. `dist = from.dist * (to.dist / from.dist)^e`. `fov` and `ortho`
    are those of `to` from the start.

### The slow-frame rule

There is one rule. **The picture depends on the time, not on a count of frames.
When more than 33.3 ms lie between two turns of a move, the next picture is the
end picture.**

*   The first turn after the command only sets `start_ns` and `last_ns`. So the
    time before the key press never counts as a slow frame.
*   A move ends at the first turn at or after `start_ns + len`, or earlier by
    the rule. So its end picture starts at most one turn after `len`.

| One turn takes | Pictures of a 280 ms move | The end picture starts after |
|---|---|---|
| 10.6 ms (today at 1280x800, normal cores) | 28 | 287 ms |
| 16.7 ms | 18 | 285 ms |
| 42 ms (today at 1280x800, slow cores) | 2 | 43 ms |

**What keeps the loop turning.** The loop waits up to 100 ms for an event
(`src/app/shell.blood`, `idle` in `shell_live`). While a move is on, the wait is
0, as it is while Photo mode works.

**What ends a move early:** a press, a wheel turn, or another command that sets
the view. A new move starts at the picture that shows now, so nothing jumps.

### `ses_fit` has three changes from three sides

The camera move, the Quiet layout (Fit uses the part of the view that no panel
covers) and the faults F24 and F57 (more bed around the body, one start
distance) all change `ses_fit`. So the first of them to be built splits it:

*   `ses_fit_cam(s: Session) -> Camera` only computes. It has three lines that
    do not depend on each other: which box (F24, F57), `Camera.frame`, and the
    free part of the view (Quiet).
*   `ses_fit(mut s)` sets the view to it. Only this line knows about moves.

Then the order in which the three are built does not matter. `ses_load` and the
late result of the second process (`src/app/geo_session.blood:114`) also call
`ses_fit`; they set the view at once, without a move.

## Alternatives Considered

### Alternative A: A button "Look at the plane" instead of the turn

*   **Pros:** The view never turns without a press.
*   **Cons:** One more button. F11 and F14 stay for everyone who does not know
    it.
*   **Reason for Rejection:** Drawing at an angle is the exception, and orbit
    gives it.

### Alternative B: Only turn when the plane is seen badly

*   **Pros:** Fewer turns.
*   **Cons:** The program would need a limit angle. The same command would turn
    the view on one day and not on the next.
*   **Reason for Rejection:** A command must do the same thing each time.

### Alternative C: Put the typed number into the text field of the panel

*   **Pros:** The number shows where it lives.
*   **Cons:** The field takes the keyboard. Enter, Esc and X, Y, Z then belong
    to the field, in the middle of a drag.
*   **Reason for Rejection:** `s.typed` does the work today and shows in the
    panel too.

### Alternative D: A fixed number of pictures for each camera move

*   **Pros:** Simple.
*   **Cons:** 18 pictures take 300 ms at 60 frames and 750 ms at 24.
*   **Reason for Rejection:** The time must have a limit, not the count.

## Detailed Implementation Plan

| Stage | Content | Done when |
|---|---|---|
| A | A number in a drag; the arrow in every view | `blood test -k "typed drag"` passes; `run.sh change:22,23,31 --strict` ends with 0, with the 4 new lines; `run.sh faults:12` says "gone and fixed"; `run.sh --strict` ends with 0; the live check is written down |
| B | The sketch turns the view and turns it back | `blood test -k "sketch turn"` passes; `run.sh faults:11,14` says "gone and fixed" two times; `run.sh --strict` ends with 0 |
| C | Camera moves | the bench first: median turn at 1280x800 on normal cores at most 16.7 ms; `blood test -k "camera move"` passes; the full `run.sh` gives the same `findings.txt` as before the stage |

`run.sh` is `tools/check/pass/run.sh`. The new tests of each stage have the
words of its `-k` filter in their names. If the bench of stage C gives more than
16.7 ms, stage C is not built.

### Stage A: a number in a drag

#### 1. `src/app/ses_input.blood`, `src/app/ses_tests.blood` (Modify)

*   **Type / Scope**: `ses_down`, `ses_move_to`, `ses_type`
*   **Proposed Changes**:
    *   The mode of a press (`s.ptr.mode`) is 4 for the arrow, 7 for an edge and
        8 for a face.
    *   `ses_down`: a press in mode 7 or 8 also clears `s.typed`. Mode 4 does
        this today.
    *   `ses_move_to`: in the modes 4, 7 and 8, once the drag has started,
        return `false` when `s.typed != ""`. The pointer position is still kept,
        so the drag goes on from there when the text is empty again.
    *   `ses_type`: while the button is down in one of these modes and no size
        is awaited yet, a digit does nothing. Today it would turn the view.
*   **Tests**: in `ses_tests.blood`, where the tests of the pull are (from line
    1060). The tests of items 2 and 3 stand there too. One for each of the 3
    handles: press, move, type, move two times, release; the slot has the typed
    value. One where a digit comes before the first move: the camera is
    unchanged.

    One with Backspace. The key runs `CMD_DELETE` (`shell.blood:2198`), and
    `ses_do` (`ses_cmds.blood:505`) takes the last character of `s.typed` away;
    `ses_type` ignores this key. Nothing changes there. When the text is empty,
    the next move writes the size of the drag again.

#### 2. `src/app/ses_grab.blood`, `src/app/ses_make.blood` (Modify)

*   **Type / Scope**: `ses_drag_along`, `ses_arrow_drag`, `ses_grab_to`,
    `ses_apply_typed`
*   **Proposed Changes**:
    *   Move `ses_drag_along` from `ses_make.blood:593` to `ses_grab.blood` and
        make it `pub`. `ses_arrow_drag` (`:383`) and the locked axis of
        `ses_grab_to` (`:269`) call it in place of `ses_along_axis`, which then
        has no caller and goes away.
    *   `ses_apply_typed`, where it writes the size of a step: set
        `s.live.fit_on = false` and `s.live.pending = false`. A typed size is
        wanted exactly. Without this, the search for the largest size that fits
        can change it: the running search, or on a slow model the one that
        `ses_up` starts at the release (`ses_input.blood:238`).
*   **Tests**: the arrow of Push/Pull in Top: 40 points up make the size larger,
    40 points down make it smaller. Move with Z locked in Top. A typed size that
    is too large for the edge stays, with its error, also after the release of a
    drag that waits for its replay (`pending`).

#### 3. `src/app/ses_cmds.blood` (Modify)

*   **Type / Scope**: OK and Cancel while the button is down
*   **Proposed Changes**: when the button is down in the modes 4, 7 or 8,
    `CMD_ACCEPT` and `CMD_CANCEL` set `s.ptr.mode = 0`. Without this, the next
    move after Enter would start a second pull on the same edge.
*   **Tests**: pull an edge, type `3`, OK, move, release: one step, 3 mm.

#### 4. `src/app/shell_trace.blood` (Modify)

*   **Type / Scope**: 3 new actions, on the session
*   **Proposed Changes**: `down:MODS:X:Y:Z` presses at a point of the model,
    `to:MODS:X:Y:Z` moves there with the button held, `up` releases. Today every
    drag of the trace is one action, so no key can come in the middle. `down`
    and `to` also go into `sht_mods_at` and into the row "at notch" of
    `sht_odd`, so that a wrong key or number is a `miss`.
*   **Tests**: in the same file: `down`, `to`, `up` make the same document as
    one `pull`.

#### 5. `tools/check/pass/change.txt` (Modify)

*   **Type / Scope**: the scripts of the goals 1 and 2
*   **Proposed Changes**: four lines, each in the block that its command has
    already. They go in after item 4, because today's program does not know
    `down`, `to` and `up`.

    ```text
    == 22 Push/Pull
    -- a digit while the arrow is held | {box},at:-:0:0:20,22,set:Distance:20,down:-:0:0:40,to:-:0:0:45,key:3,to:-:0:0:50,to:-:0:0:60,up,113 | all(x.panel.fields[0].value == "3" for x in L[-5:-1]) and near(vol, 27600)
    -- a digit while the face is held | {box},at:-:0:0:20,down:-:0:0:20,to:-:0:0:25,key:3,to:-:0:0:30,to:-:0:0:40,up,113 | all(x.panel.fields[0].value == "3" for x in L[-5:-1]) and near(vol, 27600)
    == 23 Round edge
    -- a digit while the edge is held | {box},114,down:-:20:0:20,to:-:18:0:20,key:3,to:-:16:0:20,to:-:12:0:20,up,113 | all(x.panel.fields[0].value == "3" for x in L[-5:-1]) and near(vol, 23940, 3)
    == 31 Move
    -- along Z, seen from above | {box},125,31,key:z,over:0:0:20,over:0:10:20,113 | near(last.lo.z, 10, 1) and near(last.lo.x, -20)
    ```

    The names in a `want` (`vol`, `last`) are those of the last line, and `L` is
    the whole trace. `L[-5:-1]` are the lines after the key, the two moves and
    the release.

    There is no new file. `gen/mkdoc.py` keeps one block for each command, so a
    second block for Push/Pull would stop it. After the next full run with
    `--shots` it writes the new count (2,386 runs) into `docs/click-through.md`.
*   **Tests**: `run.sh change:22,23,31 --strict`. The lines were tried with the
    real checks of `pass.py`, with actions of today in place of the three new
    ones. A right trace gives no finding. A size that changes after the key
    gives WANT, and so does today's Move.

#### Live check of stage A

In the real window, for each of the 3 handles: press, pull, type `3` while the
button is held, move, release. Expected: 3 in the panel. This proves that macOS
sends keys during a drag. If it does not, goal 1 fails, and stage A keeps only
the fix of F12.

### Stage B: the sketch turns the view

#### 6. `src/render/camera.blood` (Modify)

*   **Type / Scope**: `Camera.face`
*   **Proposed Changes**: as in "Types and formulas".
*   **Tests**: `forward` is `-n` for 200 normals; Front, Right, Top as
    `set_view`; `dist`, `fov` and `ortho` unchanged; a yaw of -100 degrees above
    the bed gives -90; the old target projects to the middle of the view.

#### 7. `src/app/ses_sketch.blood`, `src/app/ses_make.blood`, `src/app/ses_sweep.blood` (Modify)

*   **Type / Scope**: `ses_sketch_blank`, `ses_look_at`, `ses_keep_in_view`,
    `ses_eye_side`, and the calls of the table above
*   **Proposed Changes**:
    *   `pub fn ses_look_at(mut s: Session, o: V3, n: V3)`: stores the way back
        if there is none, sets the view to `Camera.face`, and notes the new
        `yaw` and `pitch` in the way back.
    *   `pub fn ses_eye_side(s: Session, f: Frame) -> V3`: `f.z` or its
        opposite, whichever points to the eye.
    *   `pub fn ses_keep_in_view(mut s: Session, p: V3)`: when `p` is outside
        the view after the turn, `p` becomes the target. `ses_sketch_on_face`
        calls it with the middle of the face, `ses_sketch_pick_plane` with the
        clicked point. (With the Quiet layout, the view here means its free
        part, `Session.free`, and `p` goes to the middle of that part.)
    *   `pub fn ses_sketch_blank(mut s: Session)`: the present body of
        `ses_sketch_on_bed`.
*   **Tests**: in `ses_tests.blood`: one for each "yes" row of the table, and
    one that `ses_loft_height` leaves the camera alone. In the window only the
    bed, a side of a body and Edit sketch are proven (F11). For the other places
    these tests are the only proof.

    Tests that open a sketch on the bed and then use a screen position need the
    point projected again (`ses_curve_tests.blood:115, 136, 715`,
    `ses_w3_sketch_tests.blood:9, 251, 309`).

#### 8. `src/app/session.blood`, `src/app/ses_core.blood`, `src/app/ses_cmds.blood` (Modify)

*   **Type / Scope**: `Session.back: Option<SesBack>`, `ses_sync`, `ses_load`
*   **Proposed Changes**: `ses_sync` gives the view back as described above.
    `ses_load` sets `s.back = .None`.
*   **Tests**: Finish and Cancel give the old camera; a loft of 3 sections gives
    the camera from before the first; an orbit in the sketch keeps the new view;
    a zoom in the sketch does not.

#### 9. `docs/app-spec.md` (Modify)

*   **Type / Scope**: line 70 of the specification
*   **Proposed Changes**: "Camera keeps its angle" becomes "The view turns to
    look straight at the plane. It goes back after Finish or Cancel, unless you
    turned it." There is no new script file, for the reason in item 5. The proof
    for all 8 places is in the tests of items 7 and 8.
*   **Tests**: `run.sh faults:11,14`.

### Stage C: camera moves

**First measure.** The Quiet document defines one turn of the loop and adds a
line `turn` to `--bench` in its stage 1. If this stage comes first, it adds that
line. The number to pass is in the stage table. A first measurement through
traces gave 10.6 ms on normal cores.

Then, at module level:

*   `src/app/cam_move.blood` (Create, prefix `mot_`): `Mot`, `mot_ease`,
    `mot_at`, `mot_done`. Pure functions of a time.
*   `src/app/session.blood` (Modify): `Session.mot: Option<Mot>`,
    `Session.glide: bool` (default `false`),
    `Session.tick(mut s, now_ns: u64) -> bool`. `Session.render` draws the
    camera of the move while one is on; all other code keeps using `s.cam`,
    which is the end camera.
*   `src/app/ses_cmds.blood` (Modify): first the split of `ses_fit` into
    `ses_fit_cam` and `ses_fit` ("`ses_fit` has three changes from three
    sides"), if neither the Quiet layout nor the fix of F24 and F57 has made it.
    Then one function `ses_go(mut s, to: Camera, len_ms: f64)` for the 7 views,
    Fit, the zoom keys, the sketch turn and the way back. Not for orbit, pan,
    wheel, Persp/Flat, `ses_load` and the late fit.
*   `src/app/shell.blood` (Modify): `shell_live` calls `tick` in each turn,
    waits 0 ms while a move is on, and sets `glide` when the window opens:
    `true`, unless `defaults read com.apple.universalaccess reduceMotion` prints
    `1`. On other systems it is `true`. (On the machine of this check the key
    does not exist and the command ends with an error: that means `true`.)
*   `src/app/shell_trace.blood` (Modify): `glide` switches the moves on,
    `turns:N:MS` runs N turns that are MS apart, and the line gets `shown` with
    the yaw, pitch and distance of the picture. Then
    `10,113,glide,125,turns:5:16,turns:20:16` must show a pitch between the two
    views first and the end pitch after that.

**Live check of stage C.** Press 1, 3, 7, 0 and F in the real window: each move
ends in the right view, and a press during a move picks what stands there at its
end. Switch Reduce Motion on, start again: the views jump.

## Open question for the owner

**Must the view go back after a sketch?** Recommendation: yes, as described. The
other choice is to stay straight above the plane. That saves a camera move when
you draw several sketches on one side, but Extrude then starts with its arrow
pointing at you.
