# Stage 9: Implementation Readiness

Three reviewers on the build list. All three said: not ready. Readiness: 2 blockers, 12 major. Code details: 2 blockers, 9 major. Writing: 3 blockers, 11 major. The code claims were checked against the source and were true.

## What this showed

Blockers per review stage were 1, 0, 4, 2, 7. The count did not go down. Each round of fixes to the file lists of stages 2 and 3 made new disagreements, because those lists describe changes to code that stages 0 and 1 have not written yet.

## What was done

1.  **The file-by-file list now covers stages 0 and 1 only.** Stages 2 to 6 are listed by module. The file list of each is written and reviewed just before that stage starts. This changes what the owner approved ("file level for stages 1 to 3").
2.  **The stage 2 findings are kept as nine decisions** ("Decisions already made for stage 2"): same face tags on both paths, spline sides stay faceted in stage 2, several shapes or text stay faceted until stage 4, the import mapping, the export carrier with the body's place, the drag flag, recovery, settings, limits.
3.  **Stage 3 is named as open design work**: loft section matching, the sweep frame, a G2 patch of 3 to 6 edges, the mesh of a failed bridge surface.
4.  **Stage 0 and 1 findings are fixed in place**: arc handling in each of the three writers; the generator and the hash of the fixed set; a per-step timer; a nearest-point search that reports failure; `NbHit`, `NbError`, `nb_insert_knot`; the knot and closed rule of `SK_CURVE`; `Sketch.remove` renumbers bridge ends; `sk_solve.blood`, `doc_body.blood`, `docops_shape.blood`, `geo_doc.blood` added; how a curve crosses to the window (`curve_cache`, `GeoCurve`); the Sweep's `path` field; a 3D bridge step; the "Curve" label clash.
5.  **Each fact has one home.** Tools per stage: "New code, by stage". Pass marks: the goals and "Goals by stage". Budgets: "How one step runs". The other places cite these.

## Not done

The findings about stage 2 and 3 file entries (for example the cases of goal 5, the volume check of sweep and loft) go to the file lists of those stages.

## Re-audit (one round, as the review process allows)

**Consistency of the whole document:** 8 contradictions, all fixed. Two changed a decision: `StpoBrep` now stays for good (removing it would change the export of every faceted body), and text stays faceted in every stage.

**Readiness of stages 0 and 1:** 1 blocker, 4 major, all fixed. The claim about `ses_live.blood` was checked in the code.

| # | Finding | What was done |
|---|---|---|
| 1 | A raised curve has repeated knots, and the stored form had no knots | Optional `knots` on the sketch shape and on the step |
| 2 | The bridge had no formula and no list of shapes it can join | Control-point formulas with the tension; open paths, splines and curves can be joined |
| 3 | Fit through points and Rebuild had no rules | Stated |
| 4 | `ses_live.blood` was missing; a curve step could not be opened again | Added, with command numbers under 200 |
| 5 | The speed baseline was written and never compared | A committed baseline; later runs compare and fail over the limit |

These fixes were not reviewed again. The file list of stage 1 gets a check by the builder's reviewer when stage 1 is built.
