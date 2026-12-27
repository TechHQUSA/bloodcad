# Stage 8: Intermediate Zoom Out

Verdict of the reviewer: FAIL (2 blockers, 9 major, 5 nits), "the fixes are small and the overall design can stay". All accepted.

| # | Severity | Finding | What was done |
|---|---|---|---|
| 1 | Blocker | The stages 4 to 6 table still had the old pass marks | Copied from goal 6 |
| 2 | Blocker | A budget of "4 times the mesh time" is undefined on a first replay and depends on the machine | Fixed work-unit budgets: 30,000,000 in a drag, 1,000,000,000 otherwise |
| 3 | Major | A budget class in the cache key re-keys the whole history on a drag | Only the switch is in the key; a drag result that ran out of budget is not cached |
| 4 | Major | A seam is used twice by one face; the check asked for two faces | "Used exactly twice, in opposite directions" |
| 5 | Major | File 20 disagreed with the tolerance rule | Fixed |
| 6 | Major | The projection test had no file and used stage 4 code | Round trip only, run by `exact_check.blood` |
| 7 | Major | Goal 1 named sweep and loft, which are stage 3 | Goal and table split |
| 8 | Major | Goal 9 could not be measured as written | Primitive and export cases are timed; the failure hook can use up the budget |
| 9 | Major | Two budgets added up | One shared budget |
| 10 | Major | A regenerated set does not test that old files open | 200 project files are committed once |
| 11 | Major | CUJ 1 to 5 were cited but missing | An earlier edit had removed the section by mistake. Restored. |
| nits | | Reserved (u, v) field; test only on a cylinder; way-back promise; stage 0 detail; reason number | Removed; more shapes tested; promise narrowed to what is recorded (STL and STEP); stated; fixed |
