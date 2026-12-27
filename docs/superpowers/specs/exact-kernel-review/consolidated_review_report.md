# Consolidated Review: exact kernel design

Document: `docs/superpowers/specs/2026-12-27-exact-kernel-design.md`. Reviewed 2026-12-27 by the EGM reviewer personas (fresh agents).

| Stage | Review | Blockers | Major | Result |
|---|---|---|---|---|
| 5 | Scope (zoom out) | 1 | 4 | fixed |
| 6 | Comprehension | 0 | 11 | fixed |
| 7 | Design, structure, writing | 4 | 18 | fixed |
| 8 | Scope, second pass | 2 | 9 | fixed |
| 9 | Build list: readiness, code details, writing | 7 | 32 | plan narrowed, then fixed |
| 9b | Re-audit: consistency, readiness of stages 0 and 1 | 1 | 12 | fixed, not reviewed again |

## What changed since the owner approved the draft

1.  **Stage 0 is new**: rounds on straight edges export as true cylinders, with no exact kernel. It also records the speed baseline and 200 old projects.
2.  **The file-by-file list covers stages 0 and 1 only** (approved: 1 to 3). Each later stage gets its list just before it starts.
3.  **Pass marks are lower**: booleans of simple surfaces 80 % (was 95 %), NURBS booleans 80 % at stage 6 (was 85 %). New mark: 60 % of 10-step models end exact.
4.  **Limits in stage 2**: a sketch with a spline side, with several shapes, or with text gives a faceted body.
5.  **Kernel rules**: tolerance 0.00001 mm; a fixed work budget (about 30 ms in a drag, about 1 s otherwise); the exact mesher uses the segment rule of the mesh kernel; the exact form and the mesh form of a step must give the same face tags.
6.  **`StpoBrep` stays.** Text stays faceted.

## Accepted, not fixed

*   Stage 3 has open design work (loft section matching, sweep frame, G2 patch of 3 to 6 edges). Its own document settles it.
*   The fixes of the re-audit were not reviewed a second time.
*   The committed speed baseline holds times of one machine.

Stage reports: `zoom_out_report.md`, `comprehension_report.md`, `critic_report.md`, `intermediate_zoom_out_report.md`, `implementation_readiness_report.md`.
