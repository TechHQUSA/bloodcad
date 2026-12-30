# Review findings on the kernel stage 2 plan (2026-12-29), not yet applied

Four reviewers read `docs/superpowers/specs/2026-12-28-exact-kernel-stage-2.md`. They ran nothing: verify each claim before you apply it.

## Design
1. **Blocker.** `ex_agree` is blind to placement (face count, volume, areas, vertices inside a box). A shifted ball, a tilted ring, a mirrored L, swapped Align matrices all pass. Each mesh vertex of face i must lie on surface i within `hf`; drop the diagonal growth; the referee compares bounding box and centre of mass.
2. Bad BRX bytes make `geo_ans_decode` fail `GeoBad`; `geo_pump` then turns the step off. Keep the mesh, mark faceted.
3. Primitives, imports, Move and Copy run exact code in the window: a trap ends the program and repeats at each start. Use a marker file; block the one step, not the whole switch.
4. A.1 measures today's tessellator, not kernel mode. The mesh key holds the switch, so a toggle reruns every mesh tool.
5. The mesh decides face direction, also for STEP, while some meshes are wrong in silence. A differing STEP sense gives faceted. Add samples from a second kernel.
6. Checks of up to 5 s run on the draw thread with no cancel.
7. Assemblies: other places take tags from their own face table. Compare the tables. A far and scaled part fails `ex_beside`.
8. A shared work pool gives order-dependent marks. Give each asset its own budget.

## Scope
* Ship a first slice: P1, P2, P3, P4, P7, primitive rows of P11a, P11b, STEP part of P15, `--exact`. `cli_make` replays in-process, so no wire, journal or import.
* First proof is a sphere or cone (box and cylinder are true surfaces today).
* Split the document: core, one file per cluster, appendix apart.
* Move to later: rough results in a drag, import hard shapes, `ex_mesh`, bake.
* Reuse `brl_tess.blood` lines 301-564 (u, v along a loop) and `geo_put_curve`/`geo_curve`.

## Readiness and code facts
* **Blocker.** P19b turns the switch on after a check "by hand" with no command or pass rule.
* P2, P4, P6, P10 need test bodies or helpers that do not exist at their step. `doc_exec`, `doc_asset`, `doc_step_key`, `doc_mesh_model` are `priv`.
* Pin tests pass at once, against the rule "tests fail first": add the exception.
* P15 does not say how true faces count against the triangle limit. Three places make an `XPart`.
* The Q2 change belongs to no package. Use the full path of `freecadcmd`.
* Move's `DocSet` is at `doc.blood:1839`; shift loop at `ses_export.blood:194`; `doc_model_forms` gives a false reason for direct CLI export.

## Owner questions (open)
Q1 keep today's mesh beside the exact body? Q2 may a replay under 50 ms pass the speed goal? Q3 does a face direction found from the mesh count as known (no: 11 of 42 samples exact, not 34)? Q4 may Align and Copy stay exact? Q1 and Q3 are not obviously "yes" after findings 1, 4 and 5.
