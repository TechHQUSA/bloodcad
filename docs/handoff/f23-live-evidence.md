# F23 live evidence — final record

Date: 1 Jan 2027 (rewritten after the merge wave; supersedes the working notes of the same name on
`fix/F23-a11y-live-proof`). F23 — "every button, for assistive tools (AXPress)" — is CLOSED and
machine-proven in a live window. This file records the final root-cause chain, the hypotheses that
were retired along the way with the evidence that retired them, and the human VoiceOver witness
procedure for the owner GUI session. The trace-level analysis lives in `f23-axpress-trace.md` on
the fix branch; the harness lessons in `docs/handoff/a11y-harness.md` (retro branch).

## Final root-cause chain

1. **Structure and press crossed the bridge all along.** The diagnostic rebuild of 1 Jan (scratch
   worktree at main `fda31a4`) walked the live m6-bolt window from inside the app: a deep walk found
   65 elements and 20 AXButton nodes, every one implementing `accessibilityPerformPress`, and a real
   AppKit AX-bridge self-walk (`AXUIElementCreateApplication` + windows) saw 23 buttons — the actual
   client path works. The named-button path was in the app since `a9ef3d4` (`btn_at`,
   `src/app/btn.blood`). The event path was never broken.
2. **The labels were empty because the Quiet chrome never staged names.** The Quiet top bar named
   its buttons with sentences ("Save the project") where the word a person reads — and a script of
   the system looks for — is "Save", and the rest of the Quiet chrome staged structure with no label
   text at all. The decisive probe: `--trace 'turns:30:100,say:Save:0,look'` answered
   **"0 nodes have this name"** while the window shows Save, Import and Export. VoiceOver found
   unnamed buttons and read nothing; a by-name lookup found none.
3. **Fixed at `d4605ac`.** Every spoken name is now the shown word: Save/Import/Export speak their
   labels, a tab speaks the model's base name instead of its folder — through the existing `btn_at`
   named path, no package change. A mirror test of btn.blood's finding covers the Quiet top bar and
   rail: one node per name, button role, runs, and an assistive press on the name opens the Export
   menu (`src/app/quiet.blood`, test "an assistive tool finds one button with the name on the top
   bar and the rail").
4. **The remaining live-window failures were harness-side, not app or pkg.** After the naming fix,
   four top-bar widgets still recorded NO-EVIDENCE and two tabs GONE in native-engine runs. Both
   classes were manufactured by the harness, fixed at `9c76c06`:
   - NO-EVIDENCE (Export, tab, Parameters 0, More commands): the Import press runs
     `[panel runModal]`, which blocks the app loop until answered; every later press sat undrained
     in the shell inbox and no `a11y:` line ever answered (the window dump caught
     `NSOpenPanel 'Import a file'` open across the whole tail). The probe now aborts a visible
     dialog (`DISMISS`) and injects the Escape keydown through `blood_ui_post_event` for in-app
     flyouts — the same event the pump pushes for a real key, no TCC.
   - GONE (Bodies 1 / Steps 1): legitimate churn — the Box press grew the counts, the chips widened
     1–4pt, and identity keyed on the pre-press rect found nothing. The probe re-resolves on the
     same row by nearest centre and says `MOVED` with the drift; the name gates apply only to
     exact-rect matches.

Independent QC re-verification at committed `9c76c06` (own worktree, native engine, isolated HOME,
`BLOODCAD_LOG_A11Y=1`): **20/20 proven, zero unproven**, exit 0. Evidence zip attached to card
t_fc0f0916; the previously-failing widgets answer with their own log lines (`press on button
"Export"` → cmd 172; `MOVED idx=16/17` with drifts under churn).

**Measurement note (how to read the old "labels" claims):** the pkg bridge serves button names
through `accessibilityTitle` and returns nil `accessibilityLabel` for buttons *by design* (pkg/ui
`a11y_mac.m`: buttons speak via title, to avoid duplicate VoiceOver speech). The original diag
probe counted Label only, so its `labeled=0` could not see button names at all. The live metric
that matches what VoiceOver and AX clients read is Title; the post-fix verification counts both:
`A11Y-PROBE summary els=65 buttons=20 press=20 titled=20`, AX-bridge `buttons=23 titled=20`. And
the assistive tool's own view resolves by name: `say:Save` / `say:Export` both `miss:""` with the
press taking effect (save panel, export dialog); `voice:102` / `voice:172` likewise.

## Retired hypotheses

Each of these was the leading explanation at some point; each was retired by evidence, recorded
here so no future investigation re-walks them.

| Hypothesis | What it claimed | Evidence that retired it |
|---|---|---|
| **Stale element handle** | A client holding a cached `NSAccessibilityElement` across tree churn holds an object whose store is nil, so the press returns NO silently (trace doc drop point 1; also the Dec-31 "no app buttons in System Events" reading) | The instrumented build printed every frame: `host_handle=0x100000001` — gen 1 slot 0, fresh, not stale — with CAP_A11Y set and the flush running each frame; every gate passed. The old "zero buttons" readings were a stale binary or wrong process targeting against the current build. Post-fix, presses on fresh handles are answered by the app every time (20/20). |
| **Overlay walk** | Two stacked Metal views — `UiMetalView` carrying `accessibilityChildren` with `UiOverlayMetalView` added frontmost (`NSWindowAbove`, shell_mac.m:3484-3502) — block AppKit's walk, so clients never see the app buttons | The diagnostic stack had **no overlay view in it**, and the real AppKit AX-bridge self-walk sees 23 buttons: the client path reaches them. Exposure was never gated by a second Metal view. |
| **Bump-independence scope** | The defect sat in the locked blood v0.0.23 native path, so a package bump/fork (upstream ran to v0.0.30) might fix it — the "external-dependency defect" fork/bump/instrument options | Upstream tags v0.0.23..v0.0.30 carry a **byte-identical** mac exposure path (`accessibilityChildren`, `ui_mac_a11y_root_children`, flush gate unchanged); only 2 commits touch mac a11y files in range (#5194 IME cap/commit queue, #299 mouse identity), neither about exposure. No bump fixes F23 — and with the root cause app-side (names), the fork/bump/package-instrumentation questions are moot entirely. |

Two further readings retired earlier belong to the same family: the shallow System Events walk
(window level saw only close/full-screen/minimize — `entire contents` unbounded is required), and
the "event lost before the event list" trace reading (trace voices inject at step 5/6 and skip the
native steps 1–4 entirely, so traces could never see this class).

## VoiceOver witness procedure (owner GUI session, post-fix)

The machine proof covers every button automation can enumerate. This is the human pass for the
owner's own session: what to press, and what VoiceOver must say. It doubles as the regression
check — if any of these announcements fails, F23 is back.

Setup: open the m6-bolt example in the Quiet layout; turn VoiceOver on (Cmd-F5). Navigate with
Ctrl-Option-Right Arrow until the announcement matches the name below; press with
Ctrl-Option-Space. **The rule for every row: VoiceOver must speak the shown word first, then the
role ("Save, button").** Silence, "unlabeled button", or a sentence that is not the shown word is
the original defect recurring — stop and record it.

| # | Navigate to (VO must say) | Press does | Must observe |
|---|---|---|---|
| 1 | Sketch, button | runs the Sketch tool | tool arms; hint line changes |
| 2 | Box, button | runs Box | box tool arms |
| 3 | Push/Pull, button | runs Push/Pull | push/pull arms |
| 4 | Round edge, button | runs Round edge | fillet/chamfer tool arms |
| 5 | Shell, button | runs Shell | shell tool arms |
| 6 | Hole, button | runs Hole | hole tool arms |
| 7 | Move, button | runs Move | move tool arms |
| 8 | Add, button | opens the Add menu | menu opens, rows announced |
| 9 | Change, button | opens the Change menu | menu opens |
| 10 | Maker, button | opens the Maker menu | menu opens |
| 11 | File, button | opens the File menu | menu opens |
| 12 | View, button | opens the View menu | menu opens |
| 13 | Save, button | saves / opens the save panel | panel or saved state, per document |
| 14 | Import, button | opens the file panel | `NSOpenPanel` appears; Escape closes it |
| 15 | Export, button | opens the export menu/dialog | export rows appear (this was a NO-EVIDENCE widget pre-fix) |
| 16 | m6-bolt.bloodcad, button (the tab — speaks the base name, not the folder) | re-selects the tab | nothing breaks; no error line |
| 17 | Bodies 1, button | opens the bodies list/panel | count may read higher after other presses (legitimate churn) |
| 18 | Steps 1, button | opens the steps list/panel | same churn note as Bodies |
| 19 | Parameters 0, button | opens the parameters panel | — |
| 20 | More commands, button | opens the overflow menu | 10 named rows: Save as, Save picture, Open example, Show all, Show edges, Snap to grid, Printed look, and the three planes |

Capture: screen-record with QuickTime (File → New Screen Recording, click the window area), keep
it beside the run folder (`out/<run>/witness-<date>.mov`), and say each button name and outcome
aloud in the recording — the audio is the witness. If automation cannot reach a case (buttons
under a collapsed more-menu, recent-project cards, focus/cursor announcements, presses while a
panel is open), record those by hand the same way; a witnessed failure is F23 evidence too.

## Running the machine proof again

```sh
bash tools/check/a11y-live-probe.sh out/f23-proof native
```

from a checkout of `fix/F23-a11y-live-proof` on the Mac (toolchain v0.0.23). `native` walks the
app's own tree through `accessibilityPerformPress` — no Accessibility grant, runs over ssh; the
default `external` engine drives System Events and needs the TCC grant (pre-check exits 3 without
it). The app runs against a COPY of the project under an isolated HOME with `BLOODCAD_LOG_A11Y=1`;
state a press opens is cancelled before the next one (`DISMISS`, injected Escape); identity under
churn re-resolves by nearest centre and logs `MOVED`. A button is PROVEN when the transcript shows
`a11y: press on button "<name>"` answered by `a11y: ran cmd <n>` (formats pinned by
`src/app/btn_log.blood` tests); declared menu-openers answer `ran no command` and must be listed
in `NOOP_ALLOW` (the accepted set for m6-bolt: Add/Change/Maker/File/View, the tab, Bodies, Steps,
Parameters 0, More commands). Exit codes: 0 all proven, 1 unproven list in `summary.txt`, 3 no
grant, 4 build failed. Run outputs: `provenance.txt` (commit, sha256, macOS), `run.log`,
`buttons-live.tsv`, `transcript-live.txt` (the evidence), `results.tsv/.json`, `summary.txt`.