#!/usr/bin/env python3
"""Runs the scripts of tools/check/pass/*.txt and checks what a person would see after each action.

    tools/check/pass/run.sh                      every group
    tools/check/pass/run.sh change sketch        two groups
    tools/check/pass/run.sh change:22,24         two commands of a group
    tools/check/pass/run.sh --shots              also the pictures (the shot lines), into out/pass/shots
    tools/check/pass/run.sh --strict             the gate for a change: every finding needs an explanation
    tools/check/pass/run.sh --layouts            every script in the old layout and in Quiet, the traces compared
    tools/check/pass/run.sh faults               which faults of docs/click-through.md are still there
    tools/check/pass/run.sh faults:12,13         the same for two faults, after a fix
    tools/check/pass/run.sh faults --expect-gone 12,13   the gate for a fix: these two are gone, all others are there
                                                 (--expect-gone none: no fault is gone)
    tools/check/pass/run.sh --strict --shots --expect-gone 12,13   every group, every fault, the pictures and both gates:
                                                 the run that gen/mkdoc.py makes docs/click-through.md from

--layouts runs every script twice, once in the old layout (its own side, whatever LAYOUT says) and once with
``--layout quiet``, and compares the two
traces line by line. These fields must be equal: title, hint, toast, tool, live, typed, panel, quick, lit, doc,
dirty, copy, path, undo, redo, sel, readout, sketch, modes, check, asked, files, and the name, flat, yaw and pitch
of the view. Not compared: off, hint_room, seen, dialog, presses, miss, and the width, height, target and dist of
the view. A scenario that presses a button the old layout does not have runs only in Quiet: one whose old run
misses on such a button, or whose `want` holds only in Quiet. A scenario whose name starts with "in Quiet " or
"in the old layout " belongs to that layout alone, also in a single run, which follows LAYOUT. Stage 3: a single
run is Quiet unless LAYOUT names the old layout. The numbers of both
kinds go into totals.json as "layouts".

Exit code: 0. 1 when --strict or --expect-gone does not hold. 2 when nothing ran or a script could not run (the program
stopped, an action has a `miss` that no fault explains, a picture failed), so the run says nothing about the program.

Each scenario is one run of `bloodcad --trace FILE --run SCRIPT` with its own process, so a trap costs one
scenario. The traces are out/pass/GROUP_COMMAND_NAME.jsonl: the program changes files only in the folder of its trace.
out/pass/findings.txt has every finding with its script and what explains it, out/pass/summary.txt the state at each
mark of each scenario, out/pass/texts.txt every hint and message. A finding is a place to look at, not always a fault.
A scenario is skipped when its command has no button in the state that it needs. out/pass/totals.json has the numbers of
the last run, what it left out, its commit, and a hash of the program, of this file and of each file with scripts:
gen/mkdoc.py writes no document when one of them changed since then (`stale`). Its `run` is the first line of
findings.txt too, so that line is another one in each run.

A group file has blocks:

    @name = SCRIPT              a piece that other lines use as {name}
    == 22 Push/Pull             a command (its number in ses_cmds.blood and its name)
    kind = step                 step (the default): makes a step. now: works at once. mode: a switch.
                                draw: a tool of the sketch
    keep = no                   (draw) it makes no closed shape: the scenario ends in the sketch
    key = p                     its hotkey, as `key:` takes it
    base = {box}                the model that it needs
    pick = at:-:{face}          what is selected before the start
    click = at:-:{face}         the clicks that the tool asks for when nothing is selected
    use = set:Distance:7        its panel and its drag
    start = do:102              how it starts, when its number alone is not enough
    ok = 113                    how it is kept
    undos = 1                   how many undo steps it makes
    want = n == 2               what must be true when it is kept
    views = yes                 also in Front, Right, Top and Iso, each in perspective and flat
    vbase, vpick, vclick, vuse, vwant     the same for these eight, where they differ
    vfirst = SCRIPT             (draw) the shapes that the tool needs, drawn before it starts
    -- name | SCRIPT | want     one more scenario. {base} {pick} {click} {use} {start} {ok} can be used. In it
                                `<` marks a state that the state at `>` must equal
    shot = name | SCRIPT        a picture

faults.txt runs only when it is named. A block of it has kind = fault and the number of the fault in the table of
docs/click-through.md. gen/mkfaults.py writes it from gen/flist.py; its head lists what the expressions can use. The
expression after a script is true while the program has the fault. More lines of a block:

    fixed = EXPRESSION          true only when the program does what the column "What should happen" says. Before the
                                first script it is for all scripts of the block, after a script for this one.
                                "gone" is not "fixed": the program can do another wrong thing now. It must need an
                                action: the runner refuses one that is also true when the program does nothing
    misses = ACTION,ACTION      these actions may have a `miss` when the script is fixed: a right fix takes away the
                                button or the field that they use. Every other miss says that the script did not run
    fixed = ? QUESTION          nobody has decided what is right, or a trace cannot show it
    explains = KIND | COMMANDS | PART     the findings of the other groups that come from this fault: KIND as in
                                findings.txt, COMMANDS 20,22 or *, PART a regular expression in "group command / scenario:
                                detail". --strict takes them only while the fault is still there
    right = KIND | COMMANDS | REASON | PART     (before the first block) findings that are no fault

{in} is the folder with the files to read, {out} the one for the files that a scenario writes, {id} a name of its own
for them. {face} {side} {edge} {edge2} {bed} {off} are places on the box of 40 x 30 x 20 mm that the view of the scenario
shows, {wall} is one on the round wall of a boss of 16 x 10 mm on top of it, {next} is the place of a second box that
touches it, beside it as the view sees them, and {nface} is on that box, {p:U:V} is a point of the visible
face of the box, U and V mm from the middle. A scenario whose name starts with
front, right, top or iso uses the places of that view. A `want` is a Python expression on the last kept line of
the trace: see `names`.
"""
import argparse
import concurrent.futures
import fcntl
import glob
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import time
import zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
# The folder of the group files: test_pass.py has its own.
HERE = os.environ.get("SCRIPTS", os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.abspath(os.environ.get("BIN", os.path.join(ROOT, "out", "bloodcad_next")))
OUT = os.path.abspath(os.environ.get("OUT", os.path.join(ROOT, "out", "pass")))
# The window of the scripts of faults.txt.
NORMAL = ("1280x800", ["--mac"])
SIZE = os.environ.get("SIZE", NORMAL[0])
# The layout of the macOS window (its three buttons take room in the top bar). Stage 3: a single run is
# Quiet unless LAYOUT says otherwise; LAYOUT="--mac --layout old" gives the old one.
LAYOUT = os.environ.get("LAYOUT", "--mac --layout quiet").split()
# The two fixed sides: --layouts compares the old layout (its own side, whatever LAYOUT says) with Quiet.
OLD_LAYOUT = ["--mac", "--layout", "old"]
QUIET_LAYOUT = ["--mac", "--layout", "quiet"]
QUIET_RUN = "quiet" in LAYOUT
# A script may change files only in the folder of its trace, which is OUT: all of these are in it.
FILES = os.path.join(OUT, "in")
WRITES = os.path.join(OUT, "files")
# The working folder of the program: Save photo writes there when the project has no file yet.
WORK = os.path.join(OUT, "work")

# Places on the box of 40 x 30 x 20 mm at the origin, as each view shows them. "bed" is the empty bed.
VIEWS = {
    "iso": (127, {"face": "0:0:20", "side": "-20:0:10", "edge": "0:-15:20", "edge2": "-20:0:20", "bed": "-45:-45:0", "off": "40:-40:0", "wall": "-4.52:-6.6:25", "next": "40:0:0", "nface": "40:0:20"}),
    "front": (121, {"face": "0:-15:10", "side": "0:-15:10", "edge": "0:-15:20", "edge2": "-20:-15:10", "bed": "-45:0:0", "off": "45:0:0", "wall": "0:-8:25", "next": "40:0:0", "nface": "40:-15:10"}),
    "right": (124, {"face": "20:0:10", "side": "20:0:10", "edge": "20:0:20", "edge2": "20:-15:10", "bed": "0:-45:0", "off": "0:45:0", "wall": "8:0:25", "next": "0:-30:0", "nface": "20:-30:10"}),
    "top": (125, {"face": "0:0:20", "side": "0:0:20", "edge": "0:-15:20", "edge2": "-20:0:20", "bed": "-45:-45:0", "off": "45:45:0", "wall": "0:-8:30", "next": "40:0:0", "nface": "40:0:20"}),
    "bed": (127, {"face": "0:0:0", "side": "0:0:0", "edge": "0:0:0", "edge2": "0:0:0", "bed": "-45:-45:0", "off": "40:-40:0", "wall": "0:0:0", "next": "40:0:0", "nface": "40:0:0"}),
}


# The views that have a button in the top bar. Back, Left and Bottom stand in the View group of the rail.
TOP_VIEWS = {121: "Front", 122: "Back", 123: "Left", 124: "Right", 125: "Top", 126: "Bottom", 127: "Iso"}


def in_face(view, u, v):
    """The point U, V mm from the middle of the visible face, as X:Y:Z."""
    if view == "front":
        p = (u, -15, 10 + v)
    elif view == "right":
        p = (20, u, 10 + v)
    elif view == "bed":
        p = (u, v, 0)
    else:
        p = (u, v, 20)
    return ":".join(f"{x:g}" for x in p)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def stop(text):
    """The run says nothing about the program."""
    print(text, file=sys.stderr)
    sys.exit(2)


def numbers(text):
    """12,13 as a set."""
    if not re.fullmatch(r"\d+(,\d+)*", text):
        stop(f"cannot read the numbers: {text}")
    return {int(x) for x in text.split(",")}


def count(n, what):
    return f"{n} {what}" + ("" if n == 1 else "s")


# ---- a line of the trace -------------------------------------------------------------------------------------


class Obj:
    """Attribute access on a line of the trace."""

    def __init__(self, d):
        self.__dict__.update({k: wrap(v) for k, v in d.items()})

    def __repr__(self):
        return repr(self.__dict__)


def wrap(v):
    if isinstance(v, dict):
        return Obj(v)
    if isinstance(v, list):
        return [wrap(x) for x in v]
    return v


def near(a, b, tol=0.01):
    return abs(a - b) <= tol


def names(line, before, view):
    """What a `want` can use: the parts of the last kept line, n0 bodies and v0 mm3 before the start."""
    b = line.doc.bodies
    shown = [x for x in b if x.shown]
    was = [x for x in before.doc.bodies if x.shown] if before else []

    def on_face(q, u=0.0, v=0.0, tol=0.6):
        """The body stands on the visible face, its middle over the point u, v."""
        c = [(q.lo.x + q.hi.x) / 2, (q.lo.y + q.hi.y) / 2, (q.lo.z + q.hi.z) / 2]
        if view == "front":
            return near(q.hi.y, -15) and near(c[0], u, tol) and near(c[2], 10 + v, tol)
        if view == "right":
            return near(q.lo.x, 20) and near(c[1], u, tol) and near(c[2], 10 + v, tol)
        return near(q.lo.z, 20) and near(c[0], u, tol) and near(c[1], v, tol)

    def size(q):
        return (round(q.hi.x - q.lo.x, 3), round(q.hi.y - q.lo.y, 3), round(q.hi.z - q.lo.z, 3))

    return {
        "line": line, "steps": line.doc.steps, "bodies": b, "toast": line.toast, "hint": line.hint, "tool": line.tool,
        "live": line.live, "panel": line.panel, "sel": line.sel, "view": line.view, "sketch": line.sketch, "V": view,
        "modes": line.modes, "undo": line.undo, "redo": line.redo, "dialog": line.dialog, "asked": line.asked,
        "files": line.files, "path": line.path, "dirty": line.dirty, "title": line.title, "readout": line.readout,
        "seen": line.seen, "check": line.check, "near": near, "miss": line.miss, "on_face": on_face, "size": size,
        "n": len(shown), "n0": len(was), "vol": sum(x.volume for x in shown), "v0": sum(x.volume for x in was),
        "last": b[-1] if b else None, "pi": math.pi,
        "abs": abs, "len": len, "any": any, "all": all, "sum": sum, "max": max, "min": min, "round": round, "sorted": sorted, "str": str, "set": set,
        "fields": {f.label: f.value for f in line.panel.fields}, "flags": {f.label: f.on for f in line.panel.flags},
        "ways": {c.label: c.current for c in line.panel.choices}, "buttons": [x.label for x in line.panel.buttons],
        "off": [x.cmd for x in line.off],
    }


def project(view, p):
    """Where the view shows a point (Camera.project of the program)."""
    yaw, pitch, dist = view["yaw"], view["pitch"], view["dist"]
    f = (-math.sin(yaw) * math.cos(pitch), math.cos(yaw) * math.cos(pitch), -math.sin(pitch))
    r = (math.cos(yaw), math.sin(yaw), 0.0)
    u = (r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0])
    t = view["target"]
    d = tuple(p[i] - (t[k] - f[i] * dist) for i, k in enumerate("xyz"))
    x, y, z = (sum(d[i] * a[i] for i in range(3)) for a in (r, u, f))
    tan = math.tan(math.radians(17.5))
    if view["flat"]:
        k = view["h"] * 0.5 / (dist * tan)
    else:
        if z <= 0.05:
            return None
        k = view["h"] * 0.5 / tan / z
    return view["w"] / 2 + x * k, view["h"] / 2 - y * k


# ---- the group files -----------------------------------------------------------------------------------------


def split(script, keep=False):
    """The actions of a script, as sht_actions splits them. `keep` leaves the `\\,` as it is."""
    out, now, bar = [], "", False
    for c in script:
        if bar:
            now += "\\" + c if keep or c != "," else c
            bar = False
        elif c == "\\":
            bar = True
        elif c == ",":
            out.append(now.strip())
            now = ""
        else:
            now += c
    if bar:
        now += "\\"
    out.append(now.strip())
    return [x for x in out if x]


def escape(text):
    return text.replace("\\", "\\\\").replace(",", "\\,")


def join(*parts):
    return ",".join(p for p in parts if p)


class Rule:
    """A line `explains` or `right`: the findings that have this reason."""

    def __init__(self, where, text, block=None):
        part = [x.strip() for x in text.split("|", 2 if block else 3)]
        if len(part) != (3 if block else 4):
            stop(f"{where}: cannot read: {text}")
        self.kind, self.cmds, self.part = part[0], None if part[1] == "*" else numbers(part[1]), re.compile(part[-1])
        self.fault = block.cmd if block else None
        self.reason = f"F{block.cmd} {block.name}" if block else f"right: {part[2]}"

    def fits(self, case, what, detail):
        return what == self.kind and (self.cmds is None or case.block.cmd in self.cmds) and bool(self.part.search(f"{case.block.group} {case.id}: {detail}"))


class Block:
    def __init__(self, group, cmd, name):
        self.group, self.cmd, self.name = group, cmd, name
        self.keys, self.more, self.shots, self.rules = {}, [], [], []

    def get(self, key, default=""):
        return self.keys.get(key, default)


def load(path, pieces, right=None):
    """The blocks of a group file. `right` takes the rules that stand before the first one."""
    group = os.path.splitext(os.path.basename(path))[0]
    blocks, now = [], None
    for n, raw in enumerate(read(path).splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r"@(\w+)\s*=\s*(.*)$", line)
        if m:
            pieces[m.group(1)] = m.group(2)
            continue
        m = re.match(r"==\s*(\d+)\s+(.*)$", line)
        if m:
            now = Block(group, int(m.group(1)), m.group(2))
            blocks.append(now)
            continue
        m = re.match(r"right\s*=\s*(.*)$", line)
        if m and now is None and right is not None:
            right.append(Rule(f"{path}:{n}", m.group(1)))
            continue
        if now is None:
            stop(f"{path}:{n}: a line before the first command")
        if line.startswith("--"):
            part = [x.strip() for x in line[2:].split("|")] + ["", ""]
            now.more.append([part[0], part[1], part[2], ""])
            continue
        m = re.match(r"(\w+)\s*=\s*(.*)$", line)
        if not m:
            stop(f"{path}:{n}: cannot read: {line}")
        key, text = m.groups()
        if key == "shot":
            name, script = [x.strip() for x in text.split("|", 1)]
            now.shots.append((name, script))
        elif key == "explains":
            now.rules.append(Rule(f"{path}:{n}", text, now))
        elif key == "fixed" and now.more:
            now.more[-1][3] = text
        else:
            now.keys[key] = text
    return blocks


def fill(text, pieces, view, block):
    """Puts the named pieces and the places of the view into a script."""
    own = {k: block.get(k) for k in ("base", "pick", "click", "use")}
    own["start"] = block.get("start", str(block.cmd))
    own["ok"] = block.get("ok", "113")
    own["in"] = FILES
    own["out"] = WRITES
    own["turn"] = str(VIEWS[view][0])

    def put(m):
        k = m.group(1)
        if k == "id":
            return "{id}"
        if k.startswith("p:"):
            _, u, v = k.split(":")
            return in_face(view, float(u), float(v))
        for where in (VIEWS[view][1], own, pieces):
            if k in where:
                return where[k]
        stop(f"{block.group} {block.cmd} {block.name}: no piece {{{k}}}")

    for _ in range(12):
        new = re.sub(r"\{([\w:.-]+)\}", put, text)
        if new == text:
            break
        text = new
    return split(text, True)


class Case:
    """One scenario: `marks` names lines of the trace by the place of their action."""

    def __init__(self, block, kind, script, marks=None, want="", view="iso", fixed=""):
        self.block, self.kind, self.marks, self.want, self.view, self.fixed = block, kind, marks or {}, want, view, fixed
        self.name = f"{block.cmd:03d}_" + re.sub(r"[^\w.-]+", "_", kind)
        self.script = script.replace("{id}", self.name)
        self.file = os.path.join(OUT, f"{block.group}_{self.name}.jsonl")
        self.found, self.lines, self.skipped = [], [], False
        # The exit codes of the starts that failed before the script began.
        self.lost = []
        # (faults) What `fixed` gives now, and why it could not be read.
        self.is_fixed, self.why = None, ""
        # --layouts: whether to run this scenario in both layouts, which trace the Quiet one gave, and which
        # layout the scenario is written for, from its name ("in Quiet ..." / "in the old layout ...").
        self.layouts, self.quiet_side, self.quiet_only = False, False, False
        self.alt_lines = []
        self.only = "quiet" if kind.startswith("in Quiet ") else ("old" if kind.startswith("in the old layout ") else "")

    @property
    def id(self):
        return f"{self.block.cmd} {self.block.name} / {self.kind}"

    def bad(self, what, detail):
        self.found.append((what, detail))


def build(block, pieces, titles, layouts=False):
    """The scenarios of a command."""
    out = []
    kind = block.get("kind", "step")
    start = block.get("start", str(block.cmd))
    ok = block.get("ok", "113")
    undos = int(block.get("undos", "1"))
    want = block.get("want")
    back = [("undone", ",".join(["110"] * undos)), ("redone", ",".join(["111"] * undos))] if undos else []

    def case(name, parts, view="iso", want=""):
        """`parts` is a list of (mark or None, script)."""
        script, marks = [], {}
        for mark, text in parts:
            script += fill(text, pieces, view, block)
            if mark:
                marks[mark] = len(script)
        out.append(Case(block, name, ",".join(script), marks, want, view))

    def ways(base):
        """Its button, its hotkey and its name in the command list do what the command does."""
        case("by command", [("before", base), ("started", f"do:{block.cmd}")])
        if block.get("button", "yes") == "yes":
            case("by button", [("before", base), ("pressed", f"press:{block.cmd}")])
        if block.get("key"):
            case("by key", [("before", base), ("pressed", f"key:{block.get('key')}")])
        if str(block.cmd) in titles:
            case("by name", [("before", base), ("pressed", f"key:k:c,type:{escape(titles[str(block.cmd)])},key:enter")])

    if kind in ("step", "draw"):
        first = "bed" if kind == "draw" else "iso"
        base, pick, click, use = "{base}", "{pick}", "{click}", "{use}"
        if kind == "draw":
            base = block.get("base", "2,at:-:{bed}")
        body = [("before", join(base, pick)), ("started", start)]
        if not block.get("pick") and block.get("click"):
            body.append(("clicked", click))
        if kind == "step":
            case("main", body + [("used", use), ("kept", ok)] + back + [(None, "look")], first, want)
            case("cancel", body + [("used", use), ("cancelled", block.get("cancel", "114"))], first)
            case("another tool", body + [("used", use), ("other", block.get("other", "11" if start != "11" else "10")), (None, "look")], first)
        else:
            end = [] if block.get("keep") == "no" else [(None, block.get("finish", "67")), ("kept", ok), ("undone", "110"), ("redone", "111")]
            case("main", body + [("used", use), ("back", "110"), ("forth", "111"), (None, "look")] + end, first, want)
            case("cancel", body + [("used", use), ("dropped", "114"), (None, "look"), ("dropped2", "114"), ("dropped3", "114")], first)
            case("another tool", body + [("used", use), ("other", block.get("other", "61" if start != "61" else "60")), (None, "look")], first)
        case("empty", [("before", ""), ("started", start), (None, "look"), ("left", "114,114,114")])
        if block.get("base") and (block.get("pick") or block.get("click")):
            rest = [("clicked", click), ("used", use), ("kept", ok)] if block.get("click") else [("left", "114")]
            case("nothing picked", [("before", join(base, "114" if kind == "step" else "")), ("started", start), (None, "look")] + rest, first, want if block.get("click") else "")
        case("again", body + [("used", use), ("again", start), (None, "look")], first)
        ways(join(base, pick))
        if block.get("views") == "yes":
            for v in ("front", "right", "top", "iso"):
                for flat in (False, True):
                    turn = join(str(VIEWS[v][0]), "128" if flat else "")
                    vb = block.get("vbase", base if kind == "step" else "10,113,114")
                    vp, vc = block.get("vpick", pick), block.get("vclick", "" if block.get("vpick") else (click if not block.get("pick") else ""))
                    vu = block.get("vuse", use)
                    if kind == "step":
                        parts = [("before", join(vb, turn, vp)), ("started", start)] + ([("clicked", vc)] if vc else []) + [("used", vu), ("kept", block.get("vok", ok))] + back
                    else:
                        parts = [("before", join(vb, turn)), (None, join("2,at:-:{face}", block.get("vfirst"))), ("started", start), ("used", vu), ("back", "110"), ("forth", "111"), (None, "look")] + end
                    case(f"{v}{' flat' if flat else ''}", parts, v, block.get("vwant", want))
    elif kind == "now":
        body = [("before", "{base},{pick}"), ("kept", start)]
        case("main", body + back + [(None, "look")], want=want)
        case("empty", [("before", ""), ("started", start), (None, "look")])
        if block.get("pick"):
            case("nothing picked", [("before", "{base},114"), ("started", start), (None, "look")])
        case("again", body + [("again", start)])
        ways("{base},{pick}")
    elif kind == "mode":
        case("main", [("before", "{base},{pick}"), ("kept", start), (None, "look")], want=want)
        case("again", [("before", "{base},{pick}"), (None, start), ("kept", start)], want=block.get("back"))
        case("empty", [("before", ""), ("started", start), (None, "look")])
        ways("{base},{pick}")
    for name, script, w, fixed in block.more:
        if not layouts and not side_ok(name):
            continue  # this scenario is written for the other layout
        m = re.match(r"(iso|front|right|top|bed)\b", name)
        view = m.group(1) if m else ("bed" if kind == "draw" else "iso")
        # `<` marks the state that must come back, `>` the state to compare with it.
        marks, acts = {}, []
        for a in fill(script, pieces, view, block):
            if a in ("<", ">"):
                marks[a] = len(acts)
            else:
                acts.append(a)
        out.append(Case(block, name, ",".join(acts), marks, w, view, fixed or block.get("fixed")))
    return out


# ---- a run ---------------------------------------------------------------------------------------------------


def start(args, trace):
    """Runs the program: its exit code (None: no answer), its output, and the exit codes of the starts that failed.

    With many programs at once macOS can stop one at its first frame (seen: a SIGSEGV in its cache of shaders). There is no
    trace then, so the script did not begin: a second start is fair."""
    lost = []
    while True:
        try:
            p = subprocess.run([BIN, "--trace", trace, *args], capture_output=True, text=True, timeout=600, cwd=WORK)
        except subprocess.TimeoutExpired:
            return None, "no answer after 600 s", lost
        except OSError as e:
            stop(f"the program cannot run: {e}")
        if p.returncode >= 0 or os.path.exists(trace) or lost:
            return p.returncode, (p.stderr + p.stdout).strip(), lost
        lost.append(p.returncode)


def run(case):
    # Fault blocks keep their own size, but take LAYOUT like every other block (design #17). With --layouts the
    # primary side is the old one whatever LAYOUT says: the comparison is old against Quiet.
    side = OLD_LAYOUT if case.layouts else LAYOUT
    size, layout = (NORMAL[0], side) if case.block.get("kind") == "fault" else (SIZE, side)
    code, err, case.lost = start(["--run", case.script, "--size", size, *layout], case.file)
    if not os.path.exists(case.file):
        case.bad("TRAP", f"exit {code} before the first action, {'two times' if case.lost else 'no trace'}: {err[-400:]}")
        return case
    raw = []
    try:
        for x in read(case.file).splitlines():
            raw.append(json.loads(x))
    except ValueError as e:
        case.bad("TRAP", f"the trace cannot be read: {e}")
    acts = split(case.script)
    if code != 0 or len(raw) != len(acts) + 1:
        at = acts[len(raw) - 1] if 0 < len(raw) <= len(acts) else "?"
        case.bad("TRAP", f"exit {code} at action {len(raw)} ({at}): {err[-400:]}")
    case.lines = raw
    return case


# ---- --layouts: the same script in the Quiet layout, beside the old one ----


QUIET_MISS = ("no button on the screen runs command", "no press reaches the button of command", "the window does not show", "0 nodes have this name")
# The fields of a line that both layouts must give the same, and the view fields beside them.
EQ_FIELDS = ("title", "hint", "toast", "tool", "live", "typed", "panel", "quick", "lit", "doc", "dirty", "copy", "path", "undo", "redo", "sel", "readout", "sketch", "modes", "check", "asked", "files")
VIEW_EQ = ("name", "flat", "yaw", "pitch")


def side_ok(name):
    """False when the scenario is written for the other layout: its name says which one."""
    if name.startswith("in Quiet "):
        return QUIET_RUN
    if name.startswith("in the old layout "):
        return not QUIET_RUN
    return True


def short_val(x):
    """A value short enough for a finding line."""
    s = repr(x)
    return s if len(s) <= 60 else s[:57] + "..."


def want_says(case, L):
    """True or False when `want` holds on these lines; None when there is no want, or it cannot be read."""
    if not case.want or not L:
        return None
    acts = split(case.script)
    own = [i for i, a in enumerate(acts, 1) if a.split(":")[-1] == str(case.block.cmd) and (a.isdigit() or a[:3] in ("do:", "pre"))]
    begin = case.marks.get("before", own[0] - 1 if own else 0)
    m = {k: L[n] for k, n in case.marks.items() if n < len(L)}
    kept, before = m.get("kept"), m.get("before")
    try:
        env = names(wrap(kept if kept is not None else L[-1]), wrap(before or L[min(begin, len(L) - 1)]), case.view)
        env["L"] = wrap(L)
        env["out"] = lambda ending: file_size(os.path.join(WRITES, f"{case.name}.{ending}"))
        env["m"] = Obj(m)
        env["said"] = " / ".join(d["toast"] for d in L[begin:] if d["toast"])
        return bool(eval(case.want, {"__builtins__": {}, **env}))
    except Exception:
        return None


def layout_diff(case):
    """The lines where the two layouts show a different state, as LAYOUTS findings."""
    old, quiet = case.lines, case.alt_lines
    if len(old) != len(quiet):
        case.bad("LAYOUTS", f"{len(old)} lines in the old layout, {len(quiet)} in Quiet")
        return
    for i, (a, b) in enumerate(zip(old, quiet)):
        for f in EQ_FIELDS:
            if a.get(f) != b.get(f):
                case.bad("LAYOUTS", f"line {i}: {f} is {short_val(a.get(f))} in the old layout and {short_val(b.get(f))} in Quiet")
        va, vb = a["view"], b["view"]
        for f in ("name", "flat"):
            if va[f] != vb[f]:
                case.bad("LAYOUTS", f"line {i}: view {f} is {va[f]!r} in the old layout and {vb[f]!r} in Quiet")
        for f in ("yaw", "pitch"):
            if not near(va[f], vb[f]):
                case.bad("LAYOUTS", f"line {i}: view {f} is {va[f]} in the old layout and {vb[f]} in Quiet")


def run_alt(case):
    """The same script with the Quiet layout, into a trace of its own beside the old one."""
    size, layout = ("1280x800", QUIET_LAYOUT) if case.block.get("kind") == "fault" else (SIZE, QUIET_LAYOUT)
    path = case.file[: -len(".jsonl")] + "_quiet.jsonl"
    case.alt_file = path
    code, err, _ = start(["--run", case.script, "--size", size, *layout], path)
    raw = []
    if os.path.exists(path):
        try:
            for x in read(path).splitlines():
                raw.append(json.loads(x))
        except ValueError as e:
            case.bad("TRAP", f"the Quiet trace cannot be read: {e}")
    acts = split(case.script)
    if code != 0 or len(raw) != len(acts) + 1:
        case.bad("TRAP", f"the Quiet run exited {code} at line {len(raw)}: {err[-400:]}")
    case.alt_lines = raw
    return case


def pair(case):
    """One scenario: its own layout, and with --layouts the other one beside it for the comparison."""
    if case.only == "quiet":
        # Written for a place of the Quiet view: with --layouts it runs there alone.
        if case.layouts:
            run_alt(case)
            case.lines, case.alt_lines = case.alt_lines, []
            case.quiet_side = True
        else:
            run(case)
        return
    run(case)
    if not case.layouts or case.only == "old":
        return
    run_alt(case)
    # The old layout has no button this script presses, or wants what only Quiet shows: it runs only in Quiet.
    if any(str(d.get("miss", "")).startswith(QUIET_MISS) for d in case.lines) or (want_says(case, case.lines) is False and want_says(case, case.alt_lines) is True):
        case.quiet_only = True
    if case.quiet_only:
        case.lines, case.alt_lines = case.alt_lines, []
        case.quiet_side = True
    else:
        layout_diff(case)


def shut(doc):
    """The document without the mark of the step that is open: that is a state of the window."""
    return {**doc, "steps": [{k: v for k, v in s.items() if k != "open"} for s in doc["steps"]]}


def same_doc(a, b):
    return shut(a["doc"]) == shut(b["doc"])


def doc_diff(a, b):
    a, b = shut(a["doc"]), shut(b["doc"])
    out = []
    if len(a["steps"]) != len(b["steps"]):
        out.append(f"{len(a['steps'])} steps against {len(b['steps'])}")
    if len(a["bodies"]) != len(b["bodies"]):
        out.append(f"{len(a['bodies'])} bodies against {len(b['bodies'])}")
    for what, name in (("bodies", "name"), ("steps", "title")):
        for x, y in zip(a[what], b[what]):
            if x != y:
                out.append(f"{x[name]}: " + ", ".join(k for k in x if x[k] != y.get(k)))
    if a["marker"] != b["marker"]:
        out.append("the marker")
    # The trace has only a mark of the data (ShtDoc.data).
    if not out and a["data"] != b["data"]:
        out.append("the project data differs")
    return "; ".join(out)


def state_key(d, but=()):
    """Everything a person would see change."""
    skip = ("n", "act", "miss", "presses", "asked", "files", "seen", "hint_room", "shown") + tuple(but)
    return {k: v for k, v in d.items() if k not in skip}


def file_size(path):
    """The bytes of a file, -1 without it."""
    return os.path.getsize(path) if os.path.isfile(path) else -1


# ---- what the expressions of faults.txt can use, beside L, near, same and said (check_fault) ----


def words(line, part=""):
    """The texts that the window shows (after `look` or `seen`), only those with `part`."""
    return [t.text for t in line.seen.texts if part in t.text]


def shows(line, text):
    """How many times the window shows the whole text, in one piece or in lines."""
    return " ".join(t.text for t in line.seen.texts if t.cut in ("", "lines")).count(text)


def shapes(line):
    """The shapes of the open sketch, -1 when none is open."""
    return line.sketch.shapes if line.sketch else -1


def num(line, i):
    """The number in field i of the panel."""
    return float(line.panel.fields[i].value)


def straight(line):
    """The view looks straight at the plane of the open sketch, within 0.01 rad."""
    if not line.sketch:
        return False
    n, yaw, pitch = line.sketch.normal, line.view.yaw, line.view.pitch
    return n.x * math.sin(yaw) * math.cos(pitch) - n.y * math.cos(yaw) * math.cos(pitch) + n.z * math.sin(pitch) > math.cos(0.01)


def same_view(a, b):
    a, b = a.view, b.view
    return a.flat == b.flat and math.cos(a.yaw - b.yaw) > 1 - 1e-6 and near(a.pitch, b.pitch, 0.001) and near(a.dist, b.dist, 0.1) and all(near(getattr(a.target, k), getattr(b.target, k), 0.1) for k in "xyz")


# How a sentence starts that says what to do.
ACTS = set("add change choose click close delete draw drag export finish give hide keep lay make move open pick place press put remove rename save select set show start switch take try turn type undo use zoom".split())


def tells(text):
    """The message names the next action: a part of it starts with a word like Set, Click or Undo."""
    return any(part.split()[0].lower() in ACTS for part in re.split(r"[.:;,!]\s+", text) if part.split())


def covers(line, body):
    """The bar beside the selection hides a part of the box that the body has on the screen."""
    area = line.seen.view
    cmds = {b.cmd for b in line.quick}
    bar = [b for b in line.seen.buttons if b.cmd in cmds and area.x <= b.x < area.x + area.w and area.y <= b.y < area.y + area.h]
    if not bar:
        raise ValueError("no bar beside the selection")
    view = {**vars(line.view), "target": vars(line.view.target)}
    at = [project(view, (x, y, z)) for x in (body.lo.x, body.hi.x) for y in (body.lo.y, body.hi.y) for z in (body.lo.z, body.hi.z)]
    xs, ys = [p[0] + area.x for p in at], [p[1] + area.y for p in at]
    return min(b.x for b in bar) < max(xs) and max(b.x + b.w for b in bar) > min(xs) and min(b.y for b in bar) < max(ys) and max(b.y + b.h for b in bar) > min(ys)


def apart(line):
    """Each size label of the open sketch stands beside its shape, and no two of them touch."""
    if not line.seen.labels:
        raise ValueError("no size label")

    def touch(a, b):
        return a.x < b.x + b.w and a.x + a.w > b.x and a.y < b.y + b.h and a.y + a.h > b.y

    all_ = line.seen.labels
    return not any(touch(a, a.own) or any(touch(a, b) for b in all_[:i]) for i, a in enumerate(all_))


def reader(lines):
    """Gives the value of an expression of faults.txt for these lines, or why it has none: what it reads is not there."""
    L = wrap(lines)

    def same(body, line):
        """The body is in that line too, in the same place."""
        q = [x for x in line.doc.bodies if x.id == body.id]
        return bool(q) and all(repr(getattr(q[0], k)) == repr(getattr(body, k)) for k in ("shape", "lo", "hi", "shown", "reference", "group", "placed"))

    def said(a, b=None):
        """What the program says in line a, or in the lines a to b: its messages and the errors in the panel, each text once."""
        a, b = (n + len(L) if n < 0 else n for n in (a, a if b is None else b))
        if not 0 <= a <= b < len(L):
            raise IndexError(f"no lines {a} to {b}")
        out = [x for line in L[a : b + 1] for x in [line.toast, line.panel.error] + [f.error for f in line.panel.fields] if x]
        return " / ".join(dict.fromkeys(out))

    env = {f.__name__: f for f in (near, same, said, words, shows, shapes, num, straight, same_view, tells, covers, apart, abs, all, any, len, max, min, round, set, sorted, str, sum)}
    env.update(__builtins__={}, L=L)

    def value(text):
        try:
            return bool(eval(text, env)), ""
        except Exception as e:
            return False, f"{type(e).__name__}: {e}"

    return value


def check_fault(case):
    """A script of faults.txt: its expression is true while the program has the fault, `fixed` when it does what it should."""
    value = reader(case.lines)
    if case.fixed and not case.fixed.startswith("?"):
        case.is_fixed, case.why = value(case.fixed)
    there, why = value(case.want)
    if there:
        case.bad("FAULT", "still there")
        if case.is_fixed:
            case.bad("CHANGED", "the script is fixed and has the fault: one of the two expressions is wrong")
    may = split(case.block.get("misses")) if case.is_fixed else []
    for i, line in enumerate(case.lines):
        if line["miss"] and line["act"] not in may:
            case.bad("MISS", f"line {i}: {line['miss']}")
    if not case.is_fixed:
        if why:
            case.bad("CHANGED", why)
    elif reader(case.lines[:1] * len(case.lines))(case.fixed)[0]:
        case.bad("CHANGED", "`fixed` is true when no action does anything, so it proves nothing")


class Fault:
    """A block of faults.txt and what its scripts show now."""

    def __init__(self, block, cases):
        self.block, self.cases, self.name = block, cases, f"F{block.cmd}"
        asked = [c.fixed for c in cases if c.fixed.startswith("?")] + [block.get("fixed")]
        self.question = next((x[1:].strip() for x in asked if x.startswith("?")), "")

    @property
    def state(self):
        """there, gone, look (a script does not show it), none (no script)."""
        what = {w for c in self.cases for w, _ in c.found}
        return "none" if not self.cases else "look" if "CHANGED" in what and "FAULT" in what else "there" if "FAULT" in what else "look" if what else "gone"

    @property
    def unfixed(self):
        """The scripts that do not do what they should."""
        return [c for c in self.cases if c.is_fixed is False]

    @property
    def fixed(self):
        """Each script shows that the program does what it should, and there is no question."""
        return self.state == "gone" and not self.unfixed and not self.question

    def text(self):
        asks = f" Question: {self.question}" if self.question else ""
        if self.state == "none":
            return f"no script.{asks}"
        if self.state == "there":
            gone = [c.kind for c in self.cases if not c.found]
            return f"still there, {len(self.cases) - len(gone)} of {len(self.cases)} scripts" + (f" (gone: {', '.join(gone)})" if gone else "")
        if self.state == "look":
            return "look at it: " + "; ".join(f"{c.kind}: {what}: {detail}" for c in self.cases for what, detail in c.found if what != "FAULT")
        if self.unfixed:
            return "gone, but not fixed (" + ", ".join(c.kind + (f": {c.why}" if c.why else "") for c in self.unfixed) + ")"
        return f"gone.{asks}" if asks else "gone and fixed"


def check(case):
    L = case.lines
    if not L:
        return
    acts = split(case.script)
    kind = case.block.get("kind", "step")
    if kind == "fault":
        return check_fault(case)
    after = lambda i: f"after {acts[i - 1]}" if i else "at the start"
    seen = set()
    # The set-up comes before this line: what it shows is not a finding of this command.
    own = [i for i, a in enumerate(acts, 1) if a.split(":")[-1] == str(case.block.cmd) and (a.isdigit() or a[:3] in ("do:", "pre"))]
    begin = case.marks.get("before", own[0] - 1 if own else 0)

    def once(what, key, detail):
        if (what, key) not in seen:
            seen.add((what, key))
            case.bad(what, detail)

    for i, d in enumerate(L):
        if case.kind == "by button" and d["miss"].endswith(f"no button on the screen runs command {case.block.cmd}"):
            case.skipped = True
            return
        if d["miss"]:
            case.bad("MISS", f"{acts[i - 1]}: {d['miss']}")
        if d["hint"] == "":
            once("HINT", "", f"no hint {after(i)}")
        if i <= begin:
            continue
        for room, where in zip(d["hint_room"], ("in this window", "in a window 1280 wide", "in a window 1000 wide")):
            if room < d["hint_len"]:
                once("CUT", d["hint"], f"the view shows {room} of {d['hint_len']} characters of the hint {where}: {d['hint']!r}")
        places = {}
        old = {b["id"]: b for b in L[i - 1]["doc"]["bodies"]}
        stood = {(b["shape"], json.dumps(b["lo"]), json.dumps(b["hi"])) for b in L[begin]["doc"]["bodies"]}
        for b in d["doc"]["bodies"]:
            if b["gap"] and not b["reference"]:
                once("OPEN BODY", (b["name"], b["gap"]), f"{after(i)}: {b['name']}: {b['gap']}")
            if not b["shown"] or not b["triangles"]:
                continue
            places.setdefault((b["shape"], json.dumps(b["lo"]), json.dumps(b["hi"])), []).append(b["name"])
            was = old.get(b["id"])
            if (was is None or was["lo"] != b["lo"] or was["hi"] != b["hi"]) and d["view"] == L[i - 1]["view"]:
                mid = [(b["lo"][k] + b["hi"][k]) / 2 for k in "xyz"]
                at = project(d["view"], mid)
                if at is None or not (0 <= at[0] <= d["view"]["w"] and 0 <= at[1] <= d["view"]["h"]):
                    once("OFF SCREEN", b["name"], f"{after(i)}: {b['name']} is at {mid[0]:.0f} {mid[1]:.0f} {mid[2]:.0f}, outside the {d['view']['name']} view")
        for key, who in places.items():
            if len(who) > 1 and (len(who) > 2 or key not in stood or len(d["doc"]["bodies"]) > len(L[begin]["doc"]["bodies"])):
                once("SAME PLACE", tuple(who), f"{after(i)}: {' and '.join(who)} are the same shape in the same place")
        if d["seen"]:
            for t in d["seen"]["texts"]:
                # A sentence may take two lines, a label may not. The side panel scrolls, so it may end inside a row.
                if t["cut"] and not (t["cut"] == "lines" and len(t["text"]) > 48) and not (t["cut"] == "all" and not d["dialog"]):
                    once("CUT", t["text"], f"{t['cut']}: {t['text']!r} at {t['x']:.0f} {t['y']:.0f}, {t['w']:.0f} x {t['h']:.0f}")
            for t in d["seen"]["layout"]:
                once("LAYOUT", t, t)
            drawn = {b["cmd"]: b["lit"] for b in d["seen"]["buttons"]}
            right = {cmd: d["view"]["name"] == name for cmd, name in TOP_VIEWS.items()}
            # In Quiet the row Flat of the View group is lit in a flat view (design #17); the old top bar draws
            # its Persp/Flat switch as it is, so there the button stays "off".
            quiet = case.quiet_side or (not case.layouts and QUIET_RUN)
            right.update({128: d["view"]["flat"] if quiet else False, 131: d["modes"]["check"], 141: d["modes"]["photo"]})
            right.update({c: True for c in d["lit"]})
            for cmd, on in right.items():
                if cmd in drawn and drawn[cmd] != on and not d["dialog"]:
                    once("HIGHLIGHT", cmd, f"{after(i)}: button {cmd} is drawn {'on' if drawn[cmd] else 'off'}, but it is {'on' if on else 'off'}")
    m = {k: L[n] for k, n in case.marks.items() if n < len(L)}
    before, kept, used, start = m.get("before"), m.get("kept"), m.get("used"), m.get("started")
    if kept is not None and before is not None:
        old = {x["id"]: x["state"] for x in before["doc"]["steps"]}
        for s in kept["doc"]["steps"]:
            if s["state"] == "error" and old.get(s["id"]) != "error":
                case.bad("STEP ERROR", f"{s['title']}: {s['error']}")
        if kind in ("step", "draw"):
            if kept["live"] or kept["tool"] != 1 or kept["sketch"]:
                case.bad("NOT KEPT", f"the tool is still open: {kept['panel']['error'] or kept['toast'] or kept['hint']}")
            elif same_doc(kept, before):
                case.bad("NOTHING MADE", f"the document did not change. Message: {kept['toast'] or '(none)'}")
        if "undone" in m:
            if not same_doc(m["undone"], before):
                case.bad("UNDO", "not the earlier state: " + doc_diff(before, m["undone"]))
            if m["undone"]["undo"] != before["undo"]:
                case.bad("UNDO", f"undo depth {m['undone']['undo']}, it was {before['undo']}")
        if "redone" in m and not same_doc(m["redone"], kept):
            case.bad("REDO", "not the state before the undo: " + doc_diff(kept, m["redone"]))
    if kind == "step" and used is not None and case.marks["used"] - 1 < len(L):
        n = case.marks["used"]
        use = acts[max(v for k, v in case.marks.items() if v < n) : n]
        for j, a in enumerate(use, n - len(use) + 1):
            if a.split(":")[0] in ("arrow", "pull", "tug", "drag") and state_key(L[j]) == state_key(L[j - 1]):
                case.bad("NO EFFECT", f"{a} changes nothing and nothing is said")
    if kind == "draw" and "back" in m and used is not None and start is not None:
        a, b, c = (x["sketch"] for x in (used, m["back"], m["forth"]))
        if not a or not b or not c:
            case.bad("SKETCH UNDO", "the sketch closed")
        else:
            if a["shapes"] == (start["sketch"] or {}).get("shapes") and a["data"] == start["sketch"]["data"]:
                case.bad("NOTHING DRAWN", f"the sketch did not change. Message: {used['toast'] or '(none)'}")
            elif b["data"] == a["data"]:
                case.bad("SKETCH UNDO", "undo does not change the sketch")
            if c["data"] != a["data"]:
                case.bad("SKETCH REDO", "redo does not bring the shape back")
    if "<" in m and ">" in m and not same_doc(m["<"], m[">"]):
        case.bad("NOT THE SAME", doc_diff(m["<"], m[">"]))
    if "cancelled" in m and before:
        c = m["cancelled"]
        if not same_doc(c, before):
            case.bad("CANCEL", "not the earlier state: " + doc_diff(before, c))
        for k in ("undo", "redo", "dirty"):
            if c[k] != before[k]:
                case.bad("CANCEL", f"{k} is {c[k]}, it was {before[k]}")
        if c["tool"] != 1 or c["live"] or c["sketch"]:
            case.bad("CANCEL", f"the tool is still open: {c['hint']}")
    if start is not None and before is not None and "by" not in case.kind:
        if case.block.cmd in [x["cmd"] for x in before["off"]]:
            if not same_doc(start, before) or start["tool"] != before["tool"]:
                case.bad("DISABLED", "a tool that is off in the toolbar changed something")
            if not start["toast"]:
                case.bad("SILENT", "a tool that is off says nothing")
        elif state_key(start) == state_key(before) and not start["asked"] and not (before["sketch"] and before["sketch"]["tool"] == case.block.cmd):
            case.bad("SILENT", "nothing changes and nothing is said")
    if "other" in m and used is not None and used["live"]:
        ids = {s["id"] for s in used["doc"]["steps"]} - {s["id"] for s in m["other"]["doc"]["steps"]}
        if ids and not m["other"]["toast"]:
            case.bad("LOST", "the step of the first tool is gone and nothing is said")
    if kind != "draw" and "again" in m and used is not None and state_key(m["again"]) == state_key(used) and not m["again"]["asked"]:
        case.bad("AGAIN", "the second press changes nothing and says nothing")
    if case.want:
        try:
            env = names(wrap(kept if kept is not None else L[-1]), wrap(before or L[min(begin, len(L) - 1)]), case.view)
            env["L"] = wrap(L)
            env["out"] = lambda ending: file_size(os.path.join(WRITES, f"{case.name}.{ending}"))
            env["m"] = Obj(m)
            env["said"] = " / ".join(d["toast"] for d in L[begin:] if d["toast"])
            if not eval(case.want, {"__builtins__": {}, **env}):
                case.bad("WANT", case.want)
        except Exception as e:  # a want that cannot be read is a finding, not a stop
            case.bad("WANT", f"{case.want}: {type(e).__name__}: {e}")


def plain(case, d):
    """A line without the names of the files that the scenario wrote."""
    return json.loads(re.sub(r"photo-\d+", "photo", json.dumps(d).replace(case.name, "FILE")))


def check_ways(cases):
    """The button, the hotkey and the name in the list give the state that the command gives."""
    by = {}
    for c in cases:
        by.setdefault((c.block.group, c.block.cmd), {})[c.kind] = c
    for d in by.values():
        ref = d.get("by command")
        if not ref or "started" not in ref.marks or not ref.lines or ref.marks["started"] >= len(ref.lines):
            continue
        want = state_key(plain(ref, ref.lines[ref.marks["started"]]), ("view", "readout"))
        for k in ("by button", "by key", "by name"):
            c = d.get(k)
            if not c or not c.lines or c.skipped or c.marks["pressed"] >= len(c.lines):
                continue
            got = state_key(plain(c, c.lines[c.marks["pressed"]]), ("view", "readout"))
            if got != want:
                case_diff = ", ".join(f"{x} {str(got[x])[:60]!r} against {str(want[x])[:60]!r}" for x in want if got[x] != want[x] and x != "doc")
                c.bad("WAY", f"{k[3:]} is not the command: {'the document, ' if got['doc'] != want['doc'] else ''}{case_diff}")


def brief(d):
    """One line about a state."""
    b = " ".join(f"{x['name']}[{x['lo']['x']:.4g} {x['lo']['y']:.4g} {x['lo']['z']:.4g}..{x['hi']['x']:.4g} {x['hi']['y']:.4g} {x['hi']['z']:.4g} v{x['volume']:.6g}{'' if x['shown'] else ' hidden'}{' placed' if x['placed'] else ''}{' ref' if x['reference'] else ''}]" for x in d["doc"]["bodies"])
    s = " ".join(x["title"].replace(" ", "") + ("!" if x["state"] == "error" else "" if x["state"] == "ok" else f"({x['state']})") for x in d["doc"]["steps"])
    k = d["sketch"]
    sk = f" SKETCH tool {k['tool']} shapes {k['shapes']} cons {k['constraints']} clicked {k['clicked']} sel {k['selected']} undo {k['undo']}/{k['redo']}" if k else ""
    out = f"tool {d['tool']} live {d['live']} undo {d['undo']}/{d['redo']} {d['view']['name']}{' flat' if d['view']['flat'] else ''} ({s}) {b}{sk}"
    said = [("SAYS", d["toast"]), ("ERROR", d["panel"]["error"]), ("DIALOG", d["dialog"]), ("TYPED", d["typed"])]
    said += [(f"FIELD {f['label']}={f['value']}", f["error"]) for f in d["panel"]["fields"]] + [(f"NOTE {s['title']}", s["note"]) for s in d["doc"]["steps"]]
    for name, text in said:
        if text:
            out += f" {name} {text!r}"
    return out


def fixtures():
    """The files that some scripts read."""

    def box(x0, y0, z0, x1, y1, z1, skip=()):
        q = {
            "x0": [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], "x1": [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)],
            "y0": [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], "y1": [(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)],
            "z0": [(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)], "z1": [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)],
        }
        return [t for k, f in q.items() if k not in skip for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))]

    def stl(name, tris):
        with open(os.path.join(FILES, name), "w") as f:
            f.write("solid a\n")
            for t in tris:
                f.write("facet normal 0 0 0\nouter loop\n" + "".join(f"vertex {p[0]} {p[1]} {p[2]}\n" for p in t) + "endloop\nendfacet\n")
            f.write("endsolid a\n")

    stl("open.stl", box(-20, -15, 0, 20, 15, 20, ("z1",)))
    stl("left.stl", box(-20, -15, 0, 0, 15, 20, ("x1",)))
    stl("right.stl", box(0, -15, 0, 20, 15, 20, ("x0",)))
    stl("two.stl", box(0, 0, 0, 10, 10, 10) + box(30, 0, 0, 40, 10, 10))
    stl("solid.stl", box(-10, -10, 0, 10, 10, 20))
    # One file with two open surfaces that touch: they keep their places.
    parts = [box(-20, -15, 0, 0, 15, 20, ("x1",)), box(0, -15, 0, 20, 15, 20, ("x0",))]
    model = '<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources>'
    for i, tris in enumerate(parts, 1):
        pts = sorted({p for t in tris for p in t})
        model += f'<object id="{i}" type="model" name="half {i}"><mesh><vertices>' + "".join(f'<vertex x="{p[0]}" y="{p[1]}" z="{p[2]}"/>' for p in pts)
        model += "</vertices><triangles>" + "".join('<triangle v1="{}" v2="{}" v3="{}"/>'.format(*(pts.index(p) for p in t)) for t in tris) + "</triangles></mesh></object>"
    model += '</resources><build><item objectid="1"/><item objectid="2"/></build></model>'
    with zipfile.ZipFile(os.path.join(FILES, "halves.3mf"), "w") as z:
        z.writestr("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr("3D/3dmodel.model", model)
    text = {
        "plate.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="40mm" height="30mm" viewBox="0 0 40 30"><rect x="0" y="0" width="40" height="30"/><circle cx="20" cy="15" r="5"/></svg>\n',
        "plate.dxf": "0\nSECTION\n2\nENTITIES\n0\nLWPOLYLINE\n8\n0\n90\n4\n70\n1\n10\n0\n20\n0\n10\n40\n20\n0\n10\n40\n20\n30\n10\n0\n20\n30\n0\nCIRCLE\n8\n0\n10\n20\n20\n15\n40\n5\n0\nENDSEC\n0\nEOF\n",
        "bad.stl": "this is not a model\n", "bad.svg": "this is not a drawing\n", "bad.dat": "no airfoil here\n", "bad.bloodcad": "not a project\n",
        "notes.txt": "a text file\n",
    }
    pts = [0.5 * (1 - math.cos(math.pi * i / 20)) for i in range(21)]
    y = lambda x: 0.6 * (0.2969 * math.sqrt(x) - 0.126 * x - 0.3516 * x**2 + 0.2843 * x**3 - 0.1036 * x**4)
    text["foil.dat"] = "NACA 0012\n" + "".join(f"{x:.5f} {y(x):.5f}\n" for x in reversed(pts)) + "".join(f"{x:.5f} {-y(x):.5f}\n" for x in pts[1:])
    for name, body in text.items():
        with open(os.path.join(FILES, name), "w") as f:
            f.write(body)
    # A folder that nobody may write to.
    locked = os.path.join(FILES, "locked")
    os.makedirs(locked, exist_ok=True)
    os.chmod(locked, 0o555)
    # The program writes the project, STEP and 3MF files itself.
    made = os.path.join(FILES, "part")
    script = f"10,113,reply:save:{made}.bloodcad,do:102," + ",".join(f"reply:save:{made}.{e},do:{c}" for e, c in (("step", 187), ("3mf", 106), ("igs", 188), ("brep", 189), ("glb", 190), ("obj", 107), ("dxf", 191), ("svg", 192)))
    try:
        r = subprocess.run([BIN, "--trace", os.path.join(OUT, "make.jsonl"), "--run", script], capture_output=True, text=True, timeout=300, cwd=WORK)
    except (OSError, subprocess.TimeoutExpired) as e:
        stop(f"the program cannot run: {e}")
    if r.returncode != 0 or r.stderr:
        stop(f"the files for the scripts cannot be made: {r.stderr}")
    # What a stopped window leaves: the journal of its document. A scenario can remove its own.
    doc = zipfile.ZipFile(f"{made}.bloodcad").read("doc.json").decode()
    bare = json.dumps({**json.loads(doc), "features": [], "cursor": 0, "next_id": 1})
    for name, data, of in (("left", doc, ""), ("left_drop", doc, ""), ("left_part", doc, f"{made}.bloodcad"), ("left_empty", bare, ""), ("left_bad", "{", "")):
        d = os.path.join(FILES, name)
        os.makedirs(os.path.join(d, "assets"), exist_ok=True)
        with open(os.path.join(d, "doc.json"), "w") as f:
            f.write(f'{{"doc":{data},"meshes":[]}}')
        with open(os.path.join(d, "path.txt"), "w") as f:
            f.write(of)


def command_titles():
    """Number and title of each command, from the table in ses_cmds.blood."""
    src = read(os.path.join(ROOT, "src", "app", "ses_cmds.blood"))
    nums = {}
    for f in ("session.blood", "ses_core.blood", "ses_cmds.blood", "ses_curve.blood", "ses_con.blood", "ses_fx.blood"):
        for k, v in re.findall(r"const (CMD_\w+): u64 = (\d+)", read(os.path.join(ROOT, "src", "app", f))):
            nums[k] = v
    out = {}
    for k, title in re.findall(r"ses_(?:cmd|key|plain)\((CMD_\w+), \"([^\"]+)\"", src):
        if k in nums:
            out[nums[k]] = title
    names = "Coincident Horizontal Vertical Parallel Perpendicular Equal Distance Angle Radius Fix Tangent Midpoint Concentric"
    for i, name in enumerate(names.split(), 221):
        out.setdefault(str(i), name + " constraint")
    return out


def report(run, cases, reasons):
    hints, says = {}, {}
    with open(os.path.join(OUT, "summary.txt"), "w", encoding="utf-8") as f, open(os.path.join(OUT, "findings.txt"), "w", encoding="utf-8") as g:
        g.write(f"run {run}\n\n")
        for c in cases:
            f.write(f"\n{c.block.group} {c.id}: {len(c.lines)} lines, {len(c.found)} findings{', skipped' if c.skipped else ''}\n    {c.script}\n")
            for mark, n in c.marks.items():
                if n < len(c.lines):
                    f.write(f"    {mark:<10} {brief(c.lines[n])}\n")
            if c.lines and (len(c.lines) - 1) not in c.marks.values():
                f.write(f"    {'end':<10} {brief(c.lines[-1])}\n")
            for what, detail in c.found:
                why = reasons.get((c, what, detail), "")
                g.write(f"{what:<13} {c.block.group} {c.id}: {detail}\n              {c.script}\n" + (f"              <- {why}\n" if why else ""))
                f.write(f"    FINDING {what}: {detail}\n")
            for d in c.lines:
                hints.setdefault(d["hint"], c.id)
                if d["panel"]["hint"]:
                    hints.setdefault("(panel) " + d["panel"]["hint"], c.id)
                said = [("", d["toast"]), ("(panel) ", d["panel"]["error"])] + [("(field) ", x["error"]) for x in d["panel"]["fields"]]
                said += [("(step) ", s["error"]) for s in d["doc"]["steps"]] + [("(note) ", s["note"]) for s in d["doc"]["steps"]] + [("(tip) ", x["tip"]) for x in d["off"]]
                for where, text in said:
                    if text:
                        says.setdefault(where + text, c.id)
    with open(os.path.join(OUT, "texts.txt"), "w", encoding="utf-8") as f:
        f.write("HINTS: characters, text (the view shows two lines, of 85 in a window 1280 wide and of 38 in one 1000 wide)\n")
        for t in sorted(hints, key=lambda t: -len(t)):
            f.write(f"{len(t):4d} {t}    <- {hints[t]}\n")
        f.write("\nMESSAGES\n")
        for t in sorted(says):
            f.write(f"{len(t):4d} {t}    <- {says[t]}\n")


def play(cases, pool):
    """Runs and checks the scenarios."""
    if any(FILES in c.script for c in cases) and not os.path.exists(os.path.join(OUT, "make.jsonl")):
        fixtures()
    # What an earlier run left would hide a scenario that writes nothing now.
    for group, cmd in sorted({(c.block.group, c.block.cmd) for c in cases}):
        for f in glob.glob(os.path.join(OUT, f"{group}_{cmd:03d}_*.jsonl")) + glob.glob(os.path.join(WRITES, f"{cmd:03d}_*")):
            os.remove(f)
    list(pool.map(pair, cases))
    for c in cases:
        check(c)
    check_ways(cases)


def shoot(picture):
    """Makes a picture. "" or why it does not show what its script says."""
    block, name, script = picture
    base = f"{block.group}_{block.cmd:03d}_{re.sub(r'[^a-zA-Z0-9]+', '_', name)}"
    path, trace = os.path.join(OUT, "shots", base + ".png"), os.path.join(OUT, f"shot_{base}.jsonl")
    for f in (path, trace):
        if os.path.exists(f):
            os.remove(f)
    code, err, _ = start(["--shot", path, "--run", script, "--size", SIZE, *LAYOUT, "--headless-daemon"], trace)
    if code != 0 or not os.path.exists(path) or not os.path.exists(trace):
        return path, f"exit {code} {err[-200:]}"
    return path, "; ".join(f"{d['act']}: {d['miss']}" for d in map(json.loads, read(trace).splitlines()) if d["miss"])


def take_folder():
    """The lock of OUT until this program ends: a second run would check traces that the first one wrote."""
    f = open(os.path.join(OUT, "lock"), "w")
    try:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        stop(f"another run uses {OUT}: wait for it, or give this one its own folder with OUT=FOLDER")
    return f


def inputs():
    """What decides the result of a run, by name: a hash of the program, of this file and of each file with scripts."""
    files = {"the program": BIN, "pass.py": os.path.abspath(__file__), **{f: os.path.join(HERE, f) for f in sorted(os.listdir(HERE)) if f.endswith(".txt")}}
    out = {}
    for name, path in files.items():
        with open(path, "rb") as f:
            out[name] = hashlib.sha256(f.read()).hexdigest()
    return out


def commit():
    """The commit of the sources, and the files that decide the result of a run and are not in it as they are now."""
    git = lambda *a: subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True).stdout.splitlines()
    return "".join(git("rev-parse", "--short", "HEAD")), [x[3:] for x in git("status", "--porcelain", "-uall", "--", "src", "package.blood", "package.lock", "tools/check/pass")]


def lacks(o, groups, wanted, loose):
    """What gen/mkdoc.py needs and this run does not have."""
    out = [f"no group {g}" for g in groups if g not in wanted] + [f"only a part of {g}" for g in groups if wanted.get(g)]
    out += [f"no --{k}" for k, v in (("strict", o.strict), ("shots", o.shots), ("expect-gone", o.expect_gone)) if not v]
    out += [f"no commit with {', '.join(loose)}"] if loose else []
    return out + ([] if (SIZE, LAYOUT) == (NORMAL[0], QUIET_LAYOUT) else [f"another window: {SIZE} {' '.join(LAYOUT)}"])


def stale():
    """Why the last run in OUT does not say what is fixed today. Empty when it does."""
    path = os.path.join(OUT, "totals.json")
    if not os.path.exists(path):
        return ["there is no totals.json: no run ended"]
    t, out = json.loads(read(path)), []
    if "commit" not in t:
        return ["totals.json is from an older runner"]
    if t["lacks"]:
        out.append(f"the last run was not a whole one: {', '.join(t['lacks'])}")
    elif t["exit"]:
        out.append(f"the last run ended with exit code {t['exit']}")
    if read(os.path.join(OUT, "findings.txt")).partition("\n")[0] != f"run {t['run']}":
        out.append("findings.txt is from another run")
    now = inputs()
    changed = [k for k in {**t["inputs"], **now} if t["inputs"].get(k) != now.get(k)]
    if changed:
        out.append(f"changed after the last run: {', '.join(changed)}")
    # The hash cannot say this: somebody changed the source and did not build. The same source gives the same program.
    source = glob.glob(os.path.join(ROOT, "src", "**", "*.blood"), recursive=True) + glob.glob(os.path.join(ROOT, "package.*"))
    last = max(source, key=os.path.getmtime)
    if os.path.getmtime(BIN) < os.path.getmtime(last):
        out.append(f"the program is older than {os.path.relpath(last, ROOT)}: remove it and build it. When it comes out the same, the run still holds")
    return out


def options(argv):
    p = argparse.ArgumentParser(prog="tools/check/pass/run.sh", allow_abbrev=False, description="Runs the scripts of the groups and checks what a person would see. The head of pass.py has the details.",
                                epilog="exit code: 0, 1 when --strict or --expect-gone does not hold, 2 when nothing ran or a script could not run")
    p.add_argument("groups", nargs="*", metavar="group[:cmd,cmd]", help="without one: every group but faults")
    p.add_argument("--shots", action="store_true", help="also the pictures")
    p.add_argument("--layouts", action="store_true", help="run every script in the old layout and in Quiet, and compare the two traces")
    p.add_argument("--strict", action="store_true", help="every finding must come from a fault that is still there, or be right")
    p.add_argument("--expect-gone", metavar="N[,N]", help="exactly these faults must be gone and fixed, all others still there (none: no fault is gone)")
    return p.parse_args(argv)


def choose(o, groups, faults):
    """The groups with their commands (None = all), and the faults that must be gone (None = not asked)."""
    wanted = {}
    for a in o.groups:
        g, _, c = a.partition(":")
        if g not in groups:
            stop(f"no group {g}: {', '.join(groups)}")
        cmds = numbers(c) if c else None
        odd = sorted((cmds or set()) - {b.cmd for b in groups[g]})
        if odd:
            stop(f"no {'fault' if g == 'faults' else 'command'} {odd[0]} in {g}")
        wanted[g] = wanted.get(g, set()) | cmds if cmds and wanted.get(g, 0) is not None else None
    if o.expect_gone is None:
        return wanted or {g: None for g in groups if g != "faults"}, None
    gone = set() if o.expect_gone == "none" else numbers(o.expect_gone)
    if gone - set(faults):
        stop(f"no fault {min(gone - set(faults))} in faults")
    if wanted.get("faults"):
        stop("--expect-gone looks at every fault: name the group faults without numbers")
    if not wanted and o.strict:
        wanted = {g: None for g in groups}
    return {**wanted, "faults": None}, gone


def judge(faults, gone):
    """What is not as --expect-gone says."""
    out = []
    for f in faults:
        here = f.block.cmd in gone
        if f.state == "none" and here:
            out.append(f"{f.name} has no script: look at it by hand")
        elif f.state == "look":
            out.append(f"{f.name}: look at it")
        elif f.state == "there" and here:
            out.append(f"{f.name} is still there")
        elif f.state == "gone" and not here:
            out.append(f"{f.name} is gone, and nobody said so")
        elif f.state == "gone" and f.unfixed:
            out.append(f"{f.name} is gone, but not fixed")
    return out


def main(argv):
    o = options(argv)
    pieces, groups, right = {}, {}, []
    for f in sorted(f for f in os.listdir(HERE) if f.endswith(".txt")):
        groups[f[:-4]] = load(os.path.join(HERE, f), pieces, right)
    faults = {b.cmd: b for b in groups.get("faults", [])}
    for b in faults.values():
        if not b.get("fixed") and not (b.more and all(x[3] for x in b.more)):
            stop(f"faults.txt: F{b.cmd} {b.name} has no `fixed`")
    wanted, gone = choose(o, groups, faults)
    titles = command_titles()
    blocks = [b for g in groups if g in wanted for b in groups[g] if not wanted[g] or b.cmd in wanted[g]]
    cases, pictures = [], []
    for b in blocks:
        built = build(b, pieces, titles, o.layouts)
        for c in built:
            c.layouts = o.layouts
        cases += built
        for name, script in b.shots if o.shots else []:
            view = re.match(r"(iso|front|right|top|bed)\b", name)
            pictures.append((b, name, ",".join(fill(script, pieces, view.group(1) if view else "iso", b)).replace("{id}", "shot")))
    if not cases:
        stop("no script ran: " + (", ".join(o.groups) or "the group files are empty"))
    for d in (FILES, WRITES, WORK, os.path.join(OUT, "shots")):
        os.makedirs(d, exist_ok=True)
    held = take_folder()  # until main ends
    # The old totals go first: a run that does not end must leave none.
    for f in glob.glob(os.path.join(OUT, "totals.json")) + glob.glob(os.path.join(WORK, "bloodcad-photo-*.png")) + glob.glob(os.path.join(OUT, "make.jsonl")):
        os.remove(f)
    if not os.path.exists(BIN):
        stop(f"there is no program {BIN}: build it")
    this, made_of, (at, loose) = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {os.getpid()}", inputs(), commit()

    # What explains a finding.
    rules = right + [r for b in faults.values() for r in b.rules]
    with concurrent.futures.ThreadPoolExecutor(max(2, (os.cpu_count() or 4) - 2)) as pool:
        play(cases, pool)
        found = [(c, what, detail, [r for r in rules if r.fits(c, what, detail)]) for c in cases if c.block.get("kind") != "fault" for what, detail in c.found]
        ran = {b.cmd: b for b in blocks if b.get("kind") == "fault"}
        proofs = []
        if o.strict:
            # A fault explains a finding only while it is there.
            for n in sorted({r.fault for *_, fits in found for r in fits if r.fault} - set(ran)):
                ran[n] = faults[n]
                proofs += build(faults[n], pieces, titles)
            play(proofs, pool)
        made = list(pool.map(shoot, pictures))
    state = {n: Fault(b, [c for c in cases + proofs if c.block is b]) for n, b in ran.items()}
    report(this, cases, {(c, what, detail): ", ".join(r.reason for r in fits) or "not explained" for c, what, detail, fits in found})

    for path, why in made:
        print(path + (f": {why}" if why else ""))
    shown = [state[b.cmd] for b in blocks if b.get("kind") == "fault"]
    for f in shown:
        print(f"{f.name} {f.block.name}: {f.text()}")
    if shown:
        k = [f.state for f in shown]
        done = [f for f in shown if f.state == "gone"]
        print(f"{count(len(shown), 'fault')}: {k.count('there')} still there, {sum(1 for f in shown if f.fixed)} gone and fixed, {sum(1 for f in done if f.unfixed)} gone but not fixed, "
              f"{sum(1 for f in done if f.question and not f.unfixed)} gone with a question, {k.count('look')} to look at, {k.count('none')} without a script")
    mine = [c for c in cases if c.block.get("kind") != "fault"]
    by, bare = {}, sorted({c.block.cmd for c in mine if c.skipped})
    for _, what, _, _ in found:
        by[what] = by.get(what, 0) + 1
    clean = sum(1 for c in mine if not c.found and not c.skipped)
    commands = len({(c.block.group, c.block.cmd) for c in mine})
    if bare:
        print(f"skipped: {len(bare)} by button, there is none on the screen: {' '.join(map(str, bare))}")
    if mine:
        print(f"{count(len(mine), 'scenario')} of {count(commands, 'command')}: {clean} without a finding, {len(bare)} skipped, {len(mine) - clean - len(bare)} with findings. " + ", ".join(f"{k} {v}" for k, v in sorted(by.items())))
    if any(c.layouts for c in cases):
        print(f"layouts: {sum(1 for c in cases if c.layouts and not c.quiet_only)} compared, {sum(1 for c in cases if c.quiet_only)} ran only in Quiet")
    lost = [f"{c.block.group} {c.id} (exit {c.lost[0]})" for c in cases + proofs if c.lost]
    if lost:
        print(f"started again: {len(lost)}, the program stopped before its first action: {'; '.join(lost)}")
    print(f"findings: {os.path.join(OUT, 'findings.txt')}")

    code = 0
    if o.strict:
        open_ = [(c, what, detail, fits) for c, what, detail, fits in found if not any(r.fault is None or state[r.fault].state in ("there", "none") for r in fits)]
        for c, what, detail, fits in open_:
            print(f"not explained: {what:<13} {c.block.group} {c.id}: {detail}")
            for r in fits:
                print(f"    F{r.fault} explains it, and F{r.fault} is {'gone' if state[r.fault].state == 'gone' else 'not to be seen: look at it'}")
        ok = sum(1 for *_, fits in found if any(r.fault is None for r in fits))
        there = sorted({r.fault for *_, fits in found for r in fits if r.fault and state[r.fault].state in ("there", "none")})
        print(f"strict: {count(len(found), 'finding')}: {len(found) - len(open_) - ok} from faults that are still there ({' '.join(f'F{n}' for n in there) or 'none'}), {ok} right, {len(open_)} not explained")
        code = 1 if open_ else code
    if gone is not None:
        wrong = judge(shown, gone)
        for text in wrong:
            print(f"not as expected: {text}")
        if not wrong:
            print(f"as expected: {' '.join(f'F{n}' for n in sorted(gone)) or 'no fault'} gone, every other one still there")
        code = 1 if wrong else code
    broken = [f"{c.block.group} {c.id}: {detail}" for c, what, detail, fits in found if what == "TRAP" or what == "MISS" and not fits]
    broken += [f"{c.block.group} {c.id}: {detail}" for c in cases + proofs if c.block.get("kind") == "fault" for what, detail in c.found if what in ("TRAP", "MISS")]
    broken += [f"{path}: {why}" for path, why in made if why]
    for text in broken:
        print(f"could not run: {text}")
    code = 2 if broken else code
    with open(os.path.join(OUT, "totals.json"), "w", encoding="utf-8") as f:
        json.dump({"run": this, "commit": at, "exit": code, "lacks": lacks(o, groups, wanted, loose), "inputs": made_of, "scenarios": len(mine), "commands": commands, "clean": clean, "skipped": len(bare), "findings": len(found), "kinds": by,
                   "right": sum(1 for *_, fits in found if fits and fits[0].fault is None), "pictures": len(made), "layouts": [sum(1 for c in cases if c.layouts and not c.quiet_only), sum(1 for c in cases if c.quiet_only)], "faults": {f.block.cmd: f.fixed for f in shown}}, f)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
