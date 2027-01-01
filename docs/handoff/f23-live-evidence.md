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
  every press the tree is re-walked and the element is re-found by frame (±1pt). A rect that no
  longer exists is a loud `GONE`; a name that moved between enumeration and press is `CHANGED`.
  Index alone is never trusted — mid-run the tree grows (toolbars appear), and index-targeted
  presses would hit the wrong widget silently.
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