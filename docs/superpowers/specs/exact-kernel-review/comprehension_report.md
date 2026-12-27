# Stage 6: Comprehension Test

Verdict of the reviewer: does not pass yet (0 blockers, 11 major, 5 nits). All accepted.

| # | Finding | What was done |
|---|---|---|
| 1 | Goal 8 and the stage 6 row disagreed | The stage 6 row now says two examples |
| 2 | "Byte for byte" ignored stage 0 | The switch row names the formats; STEP, IGES and BREP compare against the output after stage 0 |
| 3 | The 845 old projects cannot be found | They were in a temporary folder. Replaced by a fixed, generated set recorded in `tools/check/exact_old.txt` |
| 4 | An import with no gap got tolerance 0 | At least 0.000001 mm |
| 5 | Face tags of extrude and revolve not stated | Stated, with how the step id is written |
| 6 | BRX1, baseline.json, expect.json had no layout | Field table and schemas added |
| 7 | `ex_mesh` and `xs_*` took no budget | `mut left: u64` added |
| 8 | Only one faceted reason | Five texts, in order |
| 9 | `SK_BRIDGE` encoding missing | Stated |
| 10 | `xs_*` arguments untyped | Typed, with `fails` |
| 11 | No per-step baseline | The baseline records each step |
| nits | Stage count, Scale, box with hole, slow-step number, Quiet layout, G0 to G2 | Fixed |
