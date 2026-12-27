# Stage 5: Initial Zoom Out

Verdict of the reviewer: FAIL (1 blocker, 4 major, 4 nits). All checked against the code and found true.

| # | Severity | Finding | What was done |
|---|---|---|---|
| 1 | Blocker | `SK_CURVE = 7` is taken by `SK_TEXT` | Numbers removed; the kinds take the next free numbers |
| 2 | Major | `ex_problem` would refuse the open sheets of stage 3 | `ex_sheet_problem` added, with the two places an open body is allowed |
| 3 | Major | A cheaper way to true cylinders in STEP was not considered | Added as Alternative H and as stage 0 |
| 4 | Major | `brl_mesh` can leave out faces without failing; its limit is 20 s | `ex_mesh` uses `brl_mesh_in` with the step budget and falls back on any left-out face |
| 5 | Major | Goal 8 asked for exact threads in stage 6 | 100 % for the two Gridfinity examples; bolt and nut are reported only |
| 6 | Nit | "Face i = entry i" needs shells in index order | Stated as a rule of `ExBody` |
| 7 | Nit | `nb_nearest` repeats `brl_curve_param` | Removed |
| 8 | Nit | "Two paths until stage 6" was wrong | Reworded |
| 9 | Nit | Signatures are below design altitude | Contested: the drafting process asks for file-level detail. Number values were removed. |
