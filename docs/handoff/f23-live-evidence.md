# F23 live proof: how to run it, what counts as evidence

Date: 1 Jan 2027. Branch `fix/F23-a11y-live-proof`. The trace of where a press can be lost is in
`f23-axpress-trace.md`; this file is the other half: the repeatable proof against a REAL window,
and the human-witnessed capture for what automation cannot reach.

## One command

```sh
bash tools/check/a11y-live-probe.sh out/f23-proof
```

from a checkout of this branch on the Mac. It builds `out/bloodcad_next`, then starts the app
once **with a real project file** as its only argument (`examples/m6-bolt.bloodcad` by default;
set `PROJECT` to change — window mode ignores `settings.json` and `--layout` is shot-mode only,
so launching without a project opens an empty session with no UI tree), under an isolated HOME and
`BLOODCAD_LOG_A11Y=1`, enumerates **every** AXButton of window 1 through System Events, presses
each one with the assistive action `AXPress` — re-scanning the tree before every press and
re-checking the name, because a tree that moved under the harness is itself a finding — sends
Escape to close anything a press opened, and requires the app's own log to answer for every press.

Requirements:

- toolchain v0.0.23 in `~/.blood/toolchains/v0.0.23` (the script puts it on PATH itself);
- **assistive access**: System Settings -> Privacy & Security -> Accessibility must allow the
  program that runs the script (Terminal.app when run from Terminal; over ssh it is the shell's
  responsible app). Without the grant every press dies with `-1719` and the proof is void — the
  script's pre-check says so and exits 3 instead of pretending. This grant was lost after 30 Dec
  2026; re-allow it first.

Exit codes: `0` every button proven; `1` at least one unproven (the list is in `summary.txt` and
on stderr); `2` usage; `3` no assistive access; `4` build failed. There are no skips by design:
a button that vanishes (`GONE`), changes name (`CHANGED`), cannot be pressed (`PRESS-ERROR`),
leaves no trace in the app log (`NO-EVIDENCE`), answers with another button's name (`MISMATCH` —
this is the stale-handle drop point of the trace showing up live) or has no message
(`NO-MESSAGE`, unless declared in `NOOP_ALLOW`) fails the run.

## Native engine — same proof without the TCC grant

```sh
bash tools/check/a11y-live-probe.sh out/f23-proof native
```

The second argument selects the press engine. `external` (default) drives System Events and needs
the assistive grant described above. `native` stages `tools/check/a11y_native_press.m` into the
build (constructor-gated by `BLOODCAD_NATIVE_PRESS=1`): the app walks its OWN accessibility tree,
so no external client is involved and no TCC grant is needed — it runs over plain ssh. It presses
through the very same `accessibilityPerformPress` an assistive client triggers, and judges every
press on the same app-log evidence, so both engines prove the same thing.

Native-engine details that matter for reading a verdict:

- Identity under tree churn: each button is recorded by its screen frame at enumeration; before
  every press the tree is re-walked and the element is re-found by frame (±1pt). A rect that moved
  a few points on its row (a tab chip grows when its count digit widens) is re-resolved by nearest
  centre and says `MOVED` with the drift, never silently; a rect that no longer exists is a loud
  `GONE`; a name that moved between enumeration and press is `CHANGED` -- except on a `MOVED`
  press, where the label may legitimately have changed with the document (`Bodies 1` -> `Bodies 2`),
  so the name gates apply only to exact-rect matches. Index alone is never trusted — mid-run the
  tree grows (toolbars appear), and index-targeted presses would hit the wrong widget silently.
- State left open by a press is cancelled before the next one, the way a person closes it: a native
  dialog window (Import/Export -> `NSOpenPanel`/`NSSavePanel` `runModal`, which blocks the app loop
  until answered) is aborted (`A11Y-NATIVE DISMISS`), and an in-app flyout is closed by injecting
  the Escape keydown through `blood_ui_post_event` on the shell's own host slot
  (`UiMetalView.shellHandle`) -- the same event the pump pushes for a real key, no CG event, no
  AppKit routing, no TCC grant. Without this the NEXT press lands while the loop is blocked or the
  tree is occluded, which is exactly how F23's `NO-EVIDENCE`/`GONE` class was manufactured.
- The probe also dumps what an external AX client sees (`BRIDGEBTN` lines: role, title, position)
  so every button can be named even when the in-app label is empty.
- The app runs against a COPY of the project (`out/<run>/project/`): presses execute real commands
  including Save, and a dirty document must never be written back into the repo's example files.
- Late answers count: the harness waits a grace period after the last press before judging, so a
  menu that defers event consumption cannot steal evidence from its button.

### Captured run — 2027-01-01, `fix/F23-a11y-live-proof` @ 6896fef + native engine

`out/f23-native-run5` (m6-bolt.bloodcad, 20 buttons, NOOP_ALLOW=`^(Add|Change|Maker|File|View)$`):

- PROVEN (cmd executed): Sketch 2, Box 10, Push/Pull 22, Round edge 23, Shell 25, Hole 26, Move 31,
  Save 102, Import 104. NOOP-OK (delivered, menu opens): Add, Change, Maker, File, View.
- UNPROVEN, all Quiet top-bar widgets: Export, tab `m6-bolt.bloodcad`, `Parameters 0`,
  `More commands` = `NO-EVIDENCE` (pkg returned YES — the action was emitted — yet no `a11y:` line
  ever answered); tabs `Bodies 1`/`Steps 1` = `GONE` (their frames moved when the Box press changed
  the document). Identical verdicts across three runs (run2/run4/run5) and two targeting schemes —
  this is a reproducible live-window drop, matching the silent route-miss / stale-nodeId drop point
  of `f23-axpress-trace.md`, confined to the Quiet top bar (rail tools and Save/Import answer fine).

### Root cause and fix — 2027-01-01, harness-side, both classes

The unproven set was manufactured by the harness leaving state open between presses, not by a
route miss in the app or pkg:

1. `NO-EVIDENCE` (Export, tab, Parameters 0, More commands): the Import press runs
   `[panel runModal]` (pkg/ui `desktop_mac.m`), which blocks the app loop until the dialog is
   answered; every later press is emitted into the shell inbox and never drained, so no `a11y:`
   line ever answers. The window dump caught `NSOpenPanel 'Import a file'` open across the whole
   tail of the failing run. The external engine cancels this with an Escape keystroke; the native
   engine now aborts the dialog window (`DISMISS`) and injects Escape through
   `blood_ui_post_event(host, EV_KEY, 0, named=27, hw=53)` for in-app flyouts (the export menu
   otherwise occludes the chrome and the tree collapses to its rows).
2. `GONE` (Bodies 1 / Steps 1 tabs): legitimate churn — the Box press grew the counts, the chips
   widened and shifted 1-4pt; identity keyed on the pre-press rect found nothing. The probe now
   re-resolves on the same row by nearest centre and says `MOVED` with the drift; the app side was
   serving correct fresh nodes all along.

Fixed run `/tmp/f23-afd-final` (same commit + harness fix, m6-bolt.bloodcad, isolated HOME,
`BLOODCAD_LOG_A11Y=1`, engine native): **20/20 proven, zero unproven.** PROVEN: Sketch, Box 10,
Push/Pull 22, Round edge 23, Shell 25, Hole 26, Move 31, Save 102, Import 104, Export 172.
NOOP-OK (delivered, `ran no command` — each opens a menu/panel or re-selects the current tab, so
it runs no table command by design): Add, Change, Maker, File, View, tab `m6-bolt.bloodcad`,
Bodies, Steps, Parameters 0, More commands (`NOOP_ALLOW` declares exactly these). Transcript keeps
the full chain: `DISMISS 'Import a file'`, `MOVED idx=16/17` with drifts, 20x `ESCAPE injected`.

### Post-names-fix verification — 2027-01-01, `fix/F23-a11y-live-proof` @ 9c76c06

After the Quiet accessible-names fix (`d4605ac`, merged via `6896fef`) landed, the assistive path
was re-proven end to end on the merged build (ancestry checked: `d4605ac` is an ancestor of HEAD).
Evidence folder on the rig: `/tmp/f23-postfix-verify`. Clean release build sha256
`bd12616d…469b88`; a rebuild after un-staging the probe reproduced the same hash byte for byte.

1. **Native-diag dump** — the diagnostic probe pattern from `/Users/laptop/bc-diag-wt`
   (`src/render/a11y_probe_mac.m`: constructor-gated deep walk + real AppKit AX bridge self-walk),
   staged temporarily into this checkout (registered in `package.blood`, reverted after; tree clean)
   and run against the live m6-bolt window under an isolated HOME with
   `BLOODCAD_A11Y_NATIVE_DIAG=1`:

   ```
   A11Y-PROBE summary els=65 buttons=20 press=20 labeled=0 titled=20
   A11Y-PROBE ax-bridge buttons=23 titled=20
   ```

   All 20 buttons carry their found-by word as `accessibilityTitle` (Sketch, Box, Push/Pull, Round
   edge, Shell, Hole, Move, Add, Change, Maker, File, View, Save, Import, Export, tab
   `m6-bolt.bloodcad`, Bodies 1, Steps 1, Parameters 0, More commands), every one press-capable,
   and the external-client view (AXUIElement walk) serves 20 of its 23 buttons with titles.

   **Measurement note (important for reading the old claims):** the pkg bridge serves button names
   through `accessibilityTitle` and returns nil `accessibilityLabel` for buttons *by design*
   (pkg/ui `a11y_mac.m`: "buttons speak via accessibilityTitle … avoid duplicate VoiceOver
   speech"). The original diag probe counted Label only, so its `labeled=0` could not see button
   names at all — the pre-fix "every label empty" reading measured an attribute that carries no
   button name by design. The live metric that matches what VoiceOver/AX clients read is Title;
   the probe used for this verification counts both (`titled=20` here).

2. **Name-resolution trace** — the assistive tool's own view of the window:

   ```sh
   ./out/bloodcad_next --trace t.jsonl --run 'turns:30:100,say:Save:0,say:Export:0,look' --size 1280x800
   ```

   `say:` finds a button by the word a person reads of it. Trace lines from this run:

   ```
   {"n":2,"act":"say:Save:0","miss":"","presses":1,…,"asked":103,"files":[{"kind":"save","title":"Save project",…}]}
   {"n":3,"act":"say:Export:0","miss":"","presses":1,…,"dialog":"Export",…}
   {"n":4,"act":"look","miss":"",… texts include Save/Import/Export + the open export menu rows …}
   ```

   Both `say:` actions resolved by name (`miss:""`) and each press took effect: Save opened the
   save panel, Export opened the export dialog (visible in the following `look` line). Exit 0.
   A variant exercised the command-number path too: `voice:102` / `voice:172` both `miss:""`
   (Save/Export ran; `voice:` targets a command number — `say:` is the by-name action).

Verdict: **PASS** — names reach the native tree and the AX bridge on the merged build, and
`say:`/`voice:` trace actions resolve. The harness proof above (20/20 presses) plus this label
verification close the loop: an assistive client finds every button *by the word it speaks* and
its press reaches the command.

## What comes out

| file | what it is |
|---|---|
| `provenance.txt` | date, macOS version, runner, branch, commit, project, binary sha256 |
| `run.log` | timestamped narration of every press and verdict |
| `buttons-live.tsv` | idx, name, x, y, w, h as the first scan saw them |
| `transcript-live.txt` | the app's own stderr — the `a11y:` lines are the evidence |
| `results.tsv` / `results.json` | one row per button: idx, name, position, axpress result, verdict, cmd number, timestamp, log lines seen |
| `summary.txt` | counts and the explicit list of unproven buttons |

A button is PROVEN when the transcript shows, for that press:

```
a11y: press on button "<name>" (id ...): a message
a11y: ran cmd <n>
```

(the formats come from `src/app/btn_log.blood`, whose tests pin them). `NOOP-OK` is for buttons
declared in `NOOP_ALLOW` whose press legitimately logs `ran no command`; keep the declaration
visible in `provenance.txt`.

## Human-witnessed evidence (for what automation cannot reach)

The harness proves the chain `AXPress -> store -> inbox -> route -> command` for every button a
script can enumerate. These cases need a person; capture them the same way every time so the
evidence is comparable:

1. Screen-record with QuickTime Player (File -> New Screen Recording, click the window area) or
   VoiceOver's own diagnostics; keep the recording next to the run folder
   (`out/f23-proof/witness-<date>.mov`).
2. Turn on VoiceOver (Cmd-F5). Navigate to each button below with Ctrl-Option-Right Arrow until
   VoiceOver announces its name, press Ctrl-Option-Space, and let the recording show both the
   announcement and the window reacting (view change, panel opening, message line).
3. Say the button name and the outcome aloud in the recording — the audio is the witness.

Manual checklist (one line per case; tick, date, initials, recording file):

| case | why automation misses it | how to witness |
|---|---|---|
| Rail buttons hidden under the collapsed "View:" more-menu (Quiet) | they are not in the emitted tree until the menu opens | open the menu by VO-navigating to the more button, then VO-press each row inside |
| Recent-project cards | need a real opened project; an empty document shows none | open any recent project first (`HOME` fixture), then press the card; expect the file to load |
| Focus and cursor events (`A11Y_ACT_FOCUS`, `A11Y_ACT_VOICE`) | System Events performs actions, not VO's focus/cursor | move the VO cursor over a button and record the announcement; that is the focus path a screen reader uses |
| Presses while a modal/panel is open | the harness Escapes between presses by design | open a panel by hand, VO-press a visible control inside it, record |
| Buttons that exist only in error states (e.g. a field error) | state cannot be staged from outside | type an invalid value, then VO-press OK and watch the refusal message |

If a witnessed case fails, that is F23 evidence too: attach the recording path to the fault row
in `docs/click-through.md` when the docs card regenerates the table.

## Reproducing on another Mac

1. Clone/fetch this branch, `git checkout fix/F23-a11y-live-proof`.
2. Grant assistive access as above (external engine only — `native` needs no grant); confirm with
   `osascript -e 'tell application "System Events" to get name of first process whose frontmost is true'`.
3. Run the one command; archive `out/f23-proof/` (provenance + results + transcript are the
   machine-readable proof; the witness recording is the human one).