#!/usr/bin/env python3
"""Writes docs/click-through.md from flist.py, the command table of the source, the group files and out/pass. Use:
    tools/check/pass/run.sh --strict --shots --expect-gone LIST && python3 -B tools/check/pass/gen/mkdoc.py
LIST: the faults that are fixed (the last document has the list). The numbers of the runs and the state of each fault are
those of the last run (out/pass/totals.json): a fault is "fixed" only when all its scripts showed that in this run. It
writes nothing, and says why, when that run was not the whole one, when its source or scripts are in no commit, or when the
program, the runner or a script changed since then. The document names the commit: it stays true after a merge."""
import importlib.util
import json
import os
import re
import sys

sys.dont_write_bytecode = True
import flist
import mkfaults

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("passrun", os.path.join(HERE, "..", "pass.py"))
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)
ROOT, OUT = P.ROOT, P.OUT
F, NUM = flist.F, flist.NUM
VIEWS = [v + f for v in ("front", "right", "top", "iso") for f in ("", " flat")]

# ---- what the live pass saw, by command ----
LIVE = {2: "starts the sketch mode on the bed", 10: "button and key B", 11: "works, key C", 12: "makes the body", 13: "makes the body", 14: "makes the body",
        20: "works", 23: "by a drag of an edge; stops at the largest radius with a message", 25: "works", 27: "panel only, then Cancel", 34: "panel only, then Cancel",
        35: "works", 36: "works", 40: "works", 41: "stands beside the bin", 42: "works", 43: "works",
        47: "Iso draws; Front refuses with a message; a drag in Front lifts the point", 48: "closes its own curve", 60: "works", 67: "goes on to Extrude",
        100: "asks \"Save changes?\" on the second press (F6)", 101: "a file round trip works; other file types are grey; one time only the second press worked (F6)", 102: "a file round trip works; the name has the ending two times (F5); the title shows a star after a change",
        105: "12 triangles, 684 bytes", 172: "the menu opens", 110: "works", 111: "works", 113: "works", 114: "works", 120: "key F (F24)", 121: "key 1", 124: "works", 125: "works",
        127: "key 0", 128: "key 5; the model stays in its place", 131: "works", 140: "Shift+T", 141: "works", 194: "brings the work back"}
NOT = {183: "The geometry runs inside the process in this mode, so nobody waits. The live window has a worker process.",
       193: "This mode has no home folder, so the list is empty."}
NOTE = {185: "Runs inside the scripts of Loft"}
# The commands that the table of the source does not have: panels, menus and questions run them.
EXTRA = [("Add", "One more section (panel of Loft)", 185), ("Maker", "Draw pockets (panel of Gridfinity bin)", 186), ("Sketch", "Delete a constraint (panel)", 209),
         ("Sketch", "Leave out the constraints that do not agree (panel)", 210), ("Sketch", "Raise degree (panel of a curve)", 217), ("Sketch", "Rebuild (panel of a curve)", 218),
         ("File", "Recover (at the start)", 194), ("File", "Discard the recovery (at the start)", 195), ("File", "Open a recent project (menu of Open)", 193), ("Edit", "Keep waiting (long step)", 183)]


def table():
    """(group, title, key, number) of each command, in the order of `ses_commands` in src/app/ses_cmds.blood."""
    src = P.read(os.path.join(ROOT, "src", "app", "ses_cmds.blood"))
    num = {title: int(n) for n, title in P.command_titles().items()}
    out = []
    for line in src.splitlines():
        if "for k in 1..12u8" in line:
            out += [("Sketch", P.command_titles()[str(n)], "", n) for n in range(221, 232)]
        elif "t.push(ses_plain(ses_con_cmd(" in line:
            title = re.search(r'"([^"]+)"', line)[1]
            out.append(("Sketch", title, "", num[title]))
        elif m := re.search(r't\.push\(ses_(?:cmd|key|plain)\(CMD_\w+, "([^"]+)", "([^"]+)", "([^"]*)"', line):
            out.append((m[2], m[1], m[3], num[m[1]]))
    return out


# ---- the numbers of the last full run ----
WHY = P.stale()
if P.read(os.path.join(P.HERE, "faults.txt")) != mkfaults.text():
    WHY.append("faults.txt is not what flist.py says: run mkfaults.py")
if WHY:
    P.stop("no document: " + "\n             ".join(WHY))
T = json.loads(P.read(os.path.join(OUT, "totals.json")))
FINDINGS = P.read(os.path.join(OUT, "findings.txt"))
DAY = T["run"].split()[0]
OPEN = flist.open_faults(T)
LOST = flist.unexplained(FINDINGS, OPEN)
assert not LOST, "\n".join(["these findings have no reason, and this document says that each one has (see run.sh --strict):"] + LOST)
OTHER = flist.other_state(FINDINGS, T["kinds"])

pieces, blocks, lines = {}, {}, []
for name in sorted(os.listdir(P.HERE)):
    if name.endswith(".txt") and name != "faults.txt":
        for b in P.load(os.path.join(P.HERE, name), pieces):
            blocks[b.cmd] = b
            lines += b.more
bare = [x for x in lines if not x[2]]
pairs = sum(1 for x in bare if "<" in x[1])
runs_of = {}
for c, b in blocks.items():
    cases = P.build(b, pieces, P.command_titles())
    kinds = {x.kind for x in cases}
    runs_of[c] = (len(cases), all(any(k == v or k.startswith(v + ":") for k in kinds) for v in VIEWS))
assert sum(n for n, _ in runs_of.values()) == T["scenarios"], "the group files changed after the last full run"

# ---- the state of each command ----
mine = {}
for w in flist.WEIGHTS:
    for i, x in enumerate(F, 1):
        if x["weight"] == w:
            for c in x["cmds"]:
                mine.setdefault(c, []).append((w, i))
wide = [i for i, x in enumerate(F, 1) if not x["cmds"]]
SHARED = [NUM[k] for k in ("several", "again", "miss-click", "texts", "con-text")]


def names(numbers, empty="none"):
    return ", ".join(f"F{i}" for i in numbers) or empty


def now(text):
    """What the first pass saw, with a word at each fault that is fixed since then."""
    return re.sub(r"F(\d+)\b", lambda m: m[0] if int(m[1]) in OPEN else m[0] + ", now fixed", text)


def row(group, name, key, cmd):
    if cmd in NOT:
        return "not reachable without a window", f"| {group} | {name} | {key} | not reachable without a window | {NOT[cmd]} |"
    state, note = flist.command_state(mine.get(cmd, []), OPEN)
    parts = [note] if note else []
    parts.append(f"{runs_of[cmd][0]} runs" + (", 8 views" if runs_of[cmd][1] else "") if cmd in runs_of else NOTE[cmd])
    if cmd in LIVE:
        parts.append("live: " + now(LIVE[cmd]))
    return state, f"| {group} | {name} | {key} | {state} | {'. '.join(parts)} |"


rows, states = [], {}
for group, name, key, cmd in table() + [(g, n, "", c) for g, n, c in EXTRA]:
    assert cmd not in states, name
    states[cmd], text = row(group, name, key, cmd)
    rows.append(text)
assert set(states) == set(blocks) | {183, 185} and not set(NOT) & set(mine), set(states) ^ set(blocks)
bad = {c: [(w, i) for w, i in mine[c] if i in OPEN] for c, s in states.items() if s == "FAULT"}
worst = {w: sum(1 for fs in bad.values() if fs[0][0] == w) for w in flist.WEIGHTS}
only = sum(1 for fs in bad.values() if {i for _, i in fs} <= set(SHARED))
many = f"""
{only} of the {len(bad)} FAULT rows have only a fault that many tools share ({names(i for i in SHARED if i in OPEN)}).
""" if only else ""
weights = "\n".join(f"| {w} | {len(q)} | {len(q) - len(o)} | {len(o)}{': ' + names(o) if o else ''} |" for w in flist.WEIGHTS
                    for q in [[i for i, x in enumerate(F, 1) if x["weight"] == w]] for o in [[i for i in q if i in OPEN]])
blind = [i for i, x in enumerate(F, 1) if not x["check"]]
fixed = [i for i in range(1, len(F) + 1) if i not in OPEN]
eight = sum(1 for _, views in runs_of.values() if views)


def cell(s):
    assert "|" not in s, s
    return s.replace("{in}", "out/pass/in").replace("{out}", "out/pass/files")


ftable = "\n".join(f"| F{i} | {x['weight']} | {'open' if i in OPEN else 'fixed'} | {cell(x['where'])} | `{cell(x['steps'])}` | {cell(x['happens'])} | {cell(x['should'])} | {cell(x['cause'])} | {cell(x['fix'])} | {cell(x['src'])} |" for i, x in enumerate(F, 1))
asks = [f"F{i}" for i, x in enumerate(F, 1) if x["fixed"].startswith("?")]
ask = f"""{len(asks)} faults have a question there, because no trace can show them: {', '.join(asks)}.
Look at these by hand: `--expect-gone` cannot hold when it names one of them.""" if len(asks) != 1 else f"""1 fault has a question there, because no trace can show it: {asks[0]}.
Look at it by hand: `--expect-gone` cannot hold when it names it."""
proofs = sum(1 + len(x["more"]) for x in F if x["check"])
reasons = "\n".join(dict.fromkeys("- " + x.split("|", 3)[2].strip() for x in flist.RIGHT))


def k(*keys):
    return ", ".join(f"F{NUM[q]}" for q in keys)


doc = f"""# Click-through of the window

Two passes drove the commands and wrote down what a person would see:

- Live pass, on 2026-12-27: a test copy of the program (commit 3f214aa) in a real window, with its own home folder.
- Trace pass, first on 2026-12-27 and again on {DAY}: the program of commit {T['commit']}, without a window. Scripts go
  through the real session and window code. After every action the program writes one line with all that the window
  shows (`--trace FILE`).

## Result

**{len(F)} faults were found, and {len(fixed)} of them are fixed.** A fault is "fixed" when each of its scripts shows, in the last trace pass,
that the program does what it should. Every other fault is "open", also one that no script can show ({names(blind)}).

| Weight | Found | Fixed | Open |
|---|---|---|---|
{weights}

| State | Commands |
|---|---|
| pass: no fault was found | {sum(1 for s in states.values() if s == 'pass')} |
| fixed: it had faults, and all of them are fixed | {sum(1 for s in states.values() if s == 'fixed')} |
| FAULT: a fault is open, the worst one is a Blocker | {worst['Blocker']} |
| FAULT, the worst one is Major | {worst['Major']} |
| FAULT, the worst one is Minor | {worst['Minor']} |
| not reachable without a window | {len(NOT)} |
| all | {len(states)} |
{many}
What works in all {T['scenarios']} runs:

- There is no trap, and every body that a step makes is closed.
- Cancel, Undo and Redo bring back the exact state{", except in the runs of " + names(OTHER) if OTHER else ""}.
- Save and Open give the same document. STL, 3MF, STEP, IGES and BREP files come back with the same volume (within 0.05 %).
- All drawing tools work, also on a face in Front, Right, Top and Iso. Each of the 13 constraints works{f"; two of them on one{chr(10)}  side can go wrong ({k('con-collapse')})" if NUM["con-collapse"] in OPEN else ""}.
- Only the button of the present view is lit. Eight presses of Persp/Flat give the exact earlier view.

## Run it again

```sh
blood build bw.main -o out/bloodcad_next --release
tools/check/pass/run.sh                     # every command, 3 to 6 minutes (twice that with --shots)
tools/check/pass/run.sh change:22 --shots   # one command, with its pictures
tools/check/pass/run.sh --strict            # the gate for a change: every finding needs a reason
tools/check/pass/run.sh faults              # which faults of the table are still there, 1 minute
tools/check/pass/run.sh faults --expect-gone 12,13   # the gate for a fix: these two are fixed, all others are still there
tools/check/pass/run.sh --strict --shots --expect-gone LIST   # all of it: the run that this document is made from
python3 -B tools/check/pass/test_pass.py    # the tests of the runner, 20 seconds
```

| Exit code | Meaning |
|---|---|
| 0 | The run is complete. Without a gate it says nothing about the findings |
| 1 | A gate does not hold: `--strict` has a finding without a reason, or `--expect-gone` finds another list of faults |
| 2 | The run is not valid: nothing ran, the program stopped in a script, a script could not do an action, or a picture failed |

`out/pass/findings.txt` has the places to look at and the reason of each one, `summary.txt` the states, `texts.txt` every
hint and message, `shots/` the pictures. The traces are `out/pass/GROUP_COMMAND_NAME.jsonl`. `SIZE=1000x640` runs the smallest
window (`--strict` holds in both sizes), `LAYOUT=` the top bar without the room for the macOS buttons.

Each script of `tools/check/pass/faults.txt` has two expressions. The first one is true while the program has the fault.
`fixed` is true only when the program does what the column "What should happen" says. So a fault can be gone and not
fixed; the gate refuses that. A script with an action that could not run is not fixed either (a line `misses` names the
exceptions). {ask} The LIST of the faults that are fixed today:

```
{",".join(str(i) for i in fixed) or "none"}
```

A script changes files only in the folder of its trace and below, whatever way it takes. It never changes `.bloodcad` or
`.bendwright`, the folders where the program keeps its unsaved work. An action that is refused says so in `miss`.

To change a row of the table, change `tools/check/pass/gen/flist.py`. Then run `mkfaults.py`, the pass with everything, and
`mkdoc.py`. Nobody writes "fixed" by hand: it comes from that run. `mkdoc.py` refuses a run that was not the whole one, a run
with source or scripts that are in no commit, and one that is older than the program or a script.

Today {T['clean']} of {T['scenarios']} runs have no finding, and {T['skipped']} were skipped: they press the button of a command that has none on the screen.
The other {T['scenarios'] - T['clean'] - T['skipped']} have {T['findings']} findings. {T['findings'] - T['right']} of them come from an open fault of the table. {T['right']} are no fault
(the lines `right` of `faults.txt`):

{reasons}

## Faults found

The worst fault is first. Only {k('ref-steps')} stands at the end: it was found when the numbers were in use. The row of a fixed fault
tells what was wrong, and its lines of code are those of the day when it was found. "Steps" is the script
for `--trace FILE --mac --run "STEPS"`; the head of `src/app/shell_trace.blood` explains the actions. A script that saves
a file needs a FILE in `out/pass`. All {proofs} scripts that prove a fault are in `tools/check/pass/faults.txt`, under the same
number. "Seen" says where: in the live window, in the trace, or in a picture (`--shot`).

| # | Weight | State | Where | Steps | What happens | What should happen | Cause | Fix | Seen |
|---|---|---|---|---|---|---|---|---|---|
{ftable}

The first list of the live pass had other numbers. 1 is {k('axpress')}, 2 and 8 are {k('origin')}, 3 is {k('zoom-moves')}, 4 is {k('no-steps')}, 5 is {k('no-turn')}, 6 is {k('save-name')},
7 is {k('save-folder')}, 9 is {k('palette-row')}. The cut hint that was known before is {k('hint-long')}.

## Questions for the owner

These are choices, not faults:

1. Delete with one face selected deletes the whole body (`10,113,at:-:0:0:20,112`). Undo brings it back.
2. Lay flat takes the best side and ignores a selected face. The specification says so. Must a selected face go to the bed?
3. Digits turn the view while Box or a Maker part is open (`10,key:1`). In Push/Pull and in a sketch they type a size.
4. Circle pattern turns around the middle of the bed when no axis is selected. The hint does not say so.
5. A group shows only in the list of bodies, not in the view.
6. These commands have no button, only a name in the command list (Cmd+K): Save as, Save picture, Open example, Show all, Show
   edges, Snap to grid, Printed look and the Top, Front and Side plane. Must the new layout give them a place?

## Coverage

| | Live pass | Trace pass |
|---|---|---|
| Commands | {len(LIVE)} of {len(states)} | {len(states) - len(NOT)} of {len(states)} |
| How | real clicks and keys. Each click was a drag of 1 pt, because the window ignored presses of assistive tools ({now(k('axpress'))}) | {T['scenarios']} scripts, {T['pictures']} pictures. Each full run makes the pictures again; only those of the first pass were looked at |
| Window | one window in its first size | 1280 x 800, 1000 x 640, and the layout without the macOS buttons |
| Files | through the real file panels | the answer of the file panel is in the script; the files are real |

Each tool ran from the state that it needs: panel, drag in the view, OK, Undo, Redo, Cancel, with nothing selected, with
another tool after it, with a second press, by its button, its key and its name in the list. {eight} commands take a click or a
drag in the view. They also ran in Front, Right, Top and Iso, each in perspective and flat.

**{len(bare)} of the {len(lines)} extra scripts (the `--` lines of the group files) have only the generic checks.** {pairs} of the {len(bare)} also compare two
states. The generic checks look for a trap, an open body, two bodies in one place, a body outside the view, a cut text, a
wrong light on a button, a step with an error, a press that does nothing and says nothing, and an Undo that is not exact.
They do not know what the tool must make: a wrong size or a wrong place in one of these scripts is not seen. The other
{len(lines) - len(bare)} extra scripts, and the main script of all but {sum(1 for c, b in blocks.items() if not b.get('want') and c not in NOT)} commands, check the result too (volume, place, count, message).

In the first pass, the smallest window (1000 x 640) had the same faults. Its cut hints ({now(k('hint-long'))}) and narrow faces
({now(k('thin-face'))}) were worse.

Check of the method: the trace agrees with the live window on all 35 rows of the first live pass. The width of the texts is
within 1 pt of a real picture.

The trace cannot see these, so a live pass must:

- The real file panels: the name that is offered ({now(k('save-name'))}), the first folder ({now(k('save-folder'))}), which files are grey.
- The files of the running program: unsaved work after a crash ({now(k('no-steps'))}), the list of recent projects.
- The worker process and time: Keep waiting, long steps, the first press on New ({now(k('first-press'))}).
- The trackpad, a drag that leaves the window, a start from the Finder ({now(k('photo-finder'))}).
- Assistive tools ({now(k('axpress'))}).

macOS sends no right mouse button to the program, so a right click does nothing. That agrees with the specification.

## Commands

FAULT: an open fault of the table belongs to this command. "fixed": it had faults, and all of them are fixed. The note has
the numbers. Faults of the whole window do not count here: open {names(i for i in wide if i in OPEN)}; fixed {names(i for i in wide if i not in OPEN)}.
"8 views": also in Front, Right, Top and Iso, in perspective and flat. "live": seen in the real window too. The last
{len(EXTRA)} rows have no name in the command list.

| Group | Command | Key | State | Note |
|---|---|---|---|---|
""" + "\n".join(rows) + "\n"

if __name__ == "__main__":
    with open(os.path.join(ROOT, "docs", "click-through.md"), "w", encoding="utf-8") as f:
        f.write(doc)
    print(f"{len(F)} faults, {len(fixed)} fixed, {len(states)} commands, {T['scenarios']} runs, {len(bare)} of {len(lines)} extra scripts without a check of their own")
