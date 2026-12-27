# Stage 7: Critic Review

Three reviewers on the feature part. Design: 2 blockers, 7 major, 2 nits. Structure: 3 major, 5 nits. Writing: 2 blockers, 8 major, 2 nits. The claims about the code were checked and found true.

## Design

| # | Severity | Finding | What was done |
|---|---|---|---|
| 1 | Blocker | The exact mesher cuts a circle into other segment counts than the mesh kernel, so volumes move about 0.24 %, over the 0.1 % of goal 10 | `ex_mesh` uses `circle_segments(r, CHORD_TOL)` (kernel mode of the tessellator) |
| 2 | Blocker | The step cache key has no budget or switch, so a faceted drag result is reused on release | Both are in the key |
| 3 | Major | A failing step can cost 2 s against a 50 ms goal | Budget tied to the mesh time of the step; goal 9 rewritten; a made-to-fail project is in the speed set |
| 4 | Major | Tolerance rules missing for fitted curves, mixed inputs, measurement, export | Stated in the Decisions table; kernel tolerance is now 0.00001 mm; `ex_gap` measures imports; goal 3 qualified |
| 5 | Major | No (u, v) curves; silent non-convergence; wrap-around faces | Layout reserves (u, v) curves; a projection test ends stage 2; point inversion reports failure; faces are cut at the seam |
| 6 | Major | `ex_problem` too weak; whole spheres have no loops; unknown face direction | Normal form (`ex_normalize`) and an edge-on-surface check |
| 7 | Major | "Simple" pairs are not all closed-form; test set has no mix; chains | List of closed-form pairs corrected; each set is 40 clean, 10 same-surface, 10 tangent; a chain mark of 60 % at stage 6 |
| 8 | Major | Mesh tools read tessellator meshes after a fallback | Same segment rule; a forced-failure test run per stage |
| 9 | Major | Meshing inside the step budget; a heavy import turns faceted on Move | Meshing has its own budget; rigid moves reuse the mesh |
| 10 | Nit | An empty face shifts face indices | An empty face fails the exact result |
| 11 | Nit | First derivatives exist | Risk text corrected |

Goal 6 changed with finding 7: because 10 of 60 pairs are tangent cases that the plan says fail, the mark for simple surfaces is 80 % (was 95 %), and NURBS at stage 6 is 80 % (was 85 %).

## Structure

Pipe in the Decisions table escaped. Both risk lists have mitigations; the second is named "Risks of the plan and mitigations". Scale limits added. Stage 6 has a subsection. The answered-questions paragraph is removed. Alternatives G and H swapped. Contested: the layout items stay in Open Questions, because the next document needs them.

## Writing

Goals are tied to stages in a new table "Goals by stage". Goal 3, 8, 9 qualified. `exact_check.blood` moves to stage 0. "Steps of 1 ns" is now "units". The stop rule names the end of stage 4. Other wording fixes applied.
