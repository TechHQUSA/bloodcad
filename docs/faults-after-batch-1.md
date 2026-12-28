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
