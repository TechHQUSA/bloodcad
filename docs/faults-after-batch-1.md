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

## Owner decisions still open
- Two corners of one path joined through another shape are now a conflict; the old program built a body.
- Which theme the program starts with (Blood today).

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
- `docs/click-through.md` is not regenerated; line 113 (F34) still names "Move face".
- `docs/app-spec.md` lacks the tools-branch behaviours (view turn, axis message, Undo/Redo with an open tool, OK with a field error, "changes nothing", joined Save message, list click, hidden body); the rule near line 101 (an edge within 6 px wins) is not what the code does.
- `AGENTS.md` kernel map has no row for `src/kernel/meet.blood`, `shell_trace.blood`, `tools/check/pass`.
- The speed check fails on five replay lines when the machine load is high; one run on a quiet machine is owed.
