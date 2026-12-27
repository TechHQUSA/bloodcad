#!/usr/bin/env python3
"""Runs the scripts of tools/check/pass/*.txt and checks what a person would see after each action.

    tools/check/pass/run.sh                      every group
    tools/check/pass/run.sh change sketch        two groups
    tools/check/pass/run.sh change:22,24         two commands of a group
    tools/check/pass/run.sh --shots              also the pictures (the shot lines), into out/pass/shots
    tools/check/pass/run.sh faults               which faults of docs/click-through.md are still there
    tools/check/pass/run.sh faults:12,13         the same for two faults, after a fix

Each scenario is one run of `bloodcad --trace FILE --run SCRIPT` with its own process, so a trap costs one
scenario. The traces go into out/pass/GROUP. out/pass/findings.txt has every finding with its script,
out/pass/summary.txt the state at each mark of each scenario, out/pass/texts.txt every hint and message.
A finding is a place to look at, not always a fault.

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
docs/click-through.md. The expression after a script is true while the program has the fault.

{in} is the folder with the files to read, {out} the one for the files that a scenario writes, {id} a name of its own
for them. {face} {side} {edge} {edge2} {bed} {off} are places on the box of 40 x 30 x 20 mm that the view of the scenario
shows, {wall} is one on the round wall of a boss of 16 x 10 mm on top of it, {next} is the place of a second box that
touches it, beside it as the view sees them, and {nface} is on that box, {p:U:V} is a point of the visible
face of the box, U and V mm from the middle. A scenario whose name starts with
front, right, top or iso uses the places of that view. A `want` is a Python expression on the last kept line of
the trace: see `names`.
"""
import concurrent.futures
import glob
import json
import math
import os
import re
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
BIN = os.path.abspath(os.environ.get("BIN", os.path.join(ROOT, "out", "bloodcad_next")))
OUT = os.path.abspath(os.environ.get("OUT", os.path.join(ROOT, "out", "pass")))
SIZE = os.environ.get("SIZE", "1280x800")
# The layout of the macOS window (its three buttons take room in the top bar). LAYOUT= gives the other one.
LAYOUT = os.environ.get("LAYOUT", "--mac").split()
FILES = os.path.join(OUT, "in")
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


# The views that have a button in the top bar.
TOP_VIEWS = {121: "Front", 124: "Right", 125: "Top", 127: "Iso"}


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


class Block:
    def __init__(self, group, cmd, name):
        self.group, self.cmd, self.name = group, cmd, name
        self.keys, self.more, self.shots = {}, [], []

    def get(self, key, default=""):
        return self.keys.get(key, default)


def load(path, pieces):
    group = os.path.splitext(os.path.basename(path))[0]
    blocks, now = [], None
    for n, raw in enumerate(open(path, encoding="utf-8"), 1):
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
        if now is None:
            sys.exit(f"{path}:{n}: a line before the first command")
        if line.startswith("--"):
            part = [x.strip() for x in line[2:].split("|")] + ["", ""]
            now.more.append((part[0], part[1], part[2]))
            continue
        m = re.match(r"(\w+)\s*=\s*(.*)$", line)
        if not m:
            sys.exit(f"{path}:{n}: cannot read: {line}")
        if m.group(1) == "shot":
            name, script = [x.strip() for x in m.group(2).split("|", 1)]
            now.shots.append((name, script))
        else:
            now.keys[m.group(1)] = m.group(2)
    return blocks


def fill(text, pieces, view, block):
    """Puts the named pieces and the places of the view into a script."""
    own = {k: block.get(k) for k in ("base", "pick", "click", "use")}
    own["start"] = block.get("start", str(block.cmd))
    own["ok"] = block.get("ok", "113")
    own["in"] = FILES
    own["out"] = os.path.join(OUT, "files")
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
        sys.exit(f"{block.group} {block.cmd} {block.name}: no piece {{{k}}}")

    for _ in range(12):
        new = re.sub(r"\{([\w:.-]+)\}", put, text)
        if new == text:
            break
        text = new
    return split(text, True)


class Case:
    """One scenario: `marks` names lines of the trace by the place of their action."""

    def __init__(self, block, kind, script, marks=None, want="", view="iso"):
        self.block, self.kind, self.marks, self.want, self.view = block, kind, marks or {}, want, view
        self.name = f"{block.cmd:03d}_" + re.sub(r"[^\w.-]+", "_", kind)
        self.script = script.replace("{id}", self.name)
        self.file = os.path.join(OUT, block.group, f"{self.name}.jsonl")
        self.found, self.lines, self.no_button = [], [], False

    @property
    def id(self):
        return f"{self.block.cmd} {self.block.name} / {self.kind}"

    def bad(self, what, detail):
        self.found.append((what, detail))


def build(block, pieces, titles):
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
    for name, script, w in block.more:
        m = re.match(r"(iso|front|right|top|bed)\b", name)
        view = m.group(1) if m else ("bed" if kind == "draw" else "iso")
        # `<` marks the state that must come back, `>` the state to compare with it.
        marks, acts = {}, []
        for a in fill(script, pieces, view, block):
            if a in ("<", ">"):
                marks[a] = len(acts)
            else:
                acts.append(a)
        out.append(Case(block, name, ",".join(acts), marks, w, view))
    return out


# ---- a run ---------------------------------------------------------------------------------------------------


def run(case):
    os.makedirs(os.path.dirname(case.file), exist_ok=True)
    cmd = [BIN, "--trace", case.file, "--run", case.script, "--size", SIZE, *LAYOUT]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=600, cwd=WORK)
        code, err = p.returncode, (p.stderr + p.stdout).strip()
    except subprocess.TimeoutExpired:
        code, err = -1, "no answer after 600 s"
    raw = []
    try:
        for x in open(case.file, encoding="utf-8"):
            raw.append(json.loads(x))
    except (OSError, ValueError) as e:
        case.bad("TRAP", f"the trace cannot be read: {e}")
    acts = split(case.script)
    if code != 0 or len(raw) != len(acts) + 1:
        at = acts[len(raw) - 1] if 0 < len(raw) <= len(acts) else "?"
        case.bad("TRAP", f"exit {code} at action {len(raw)} ({at}): {err[-400:]}")
    case.lines = raw
    return case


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
    if not out and a["data"] != b["data"]:
        x, y = json.loads(a["data"]), json.loads(b["data"])
        out.append("the project data: " + ", ".join(k for k in x if x[k] != y.get(k)))
    return "; ".join(out)


def state_key(d, but=()):
    """Everything a person would see change."""
    skip = ("n", "act", "miss", "asked", "files", "seen", "hint_room") + tuple(but)
    return {k: v for k, v in d.items() if k not in skip}


def file_size(path):
    """The bytes of a file, -1 without it."""
    return os.path.getsize(path) if os.path.isfile(path) else -1


def check_fault(case):
    """A script of faults.txt: its expression is true while the program has the fault."""
    L = wrap(case.lines)
    for i, line in enumerate(L):
        if line.miss:
            case.bad("MISS", f"line {i}: {line.miss}")

    def same(body, line):
        """The body is in that line too, in the same place."""
        q = [x for x in line.doc.bodies if x.id == body.id]
        return bool(q) and all(repr(getattr(q[0], k)) == repr(getattr(body, k)) for k in ("shape", "lo", "hi", "shown", "reference", "group", "placed"))

    try:
        if eval(case.want, {"__builtins__": {}, "L": L, "near": near, "same": same, "all": all, "any": any, "len": len, "sum": sum, "abs": abs}):
            case.bad("FAULT", "still there")
    except Exception as e:  # a panel or a body that the expression reads is not there now
        case.bad("CHANGED", f"look at it: {type(e).__name__}: {e}")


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
            case.no_button = True
            return
        if d["miss"]:
            case.bad("MISS", f"{acts[i - 1]}: {d['miss']}")
        if d["hint"] == "":
            once("HINT", "", f"no hint {after(i)}")
        if i <= begin:
            continue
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
                # A sentence may take two lines, a label may not.
                if t["cut"] and not (t["cut"] == "lines" and len(t["text"]) > 48):
                    once("CUT", t["text"], f"{t['cut']}: {t['text']!r} at {t['x']:.0f} {t['y']:.0f}, {t['w']:.0f} x {t['h']:.0f}")
            for t in d["seen"]["layout"]:
                once("LAYOUT", t, t)
            drawn = {b["cmd"]: b["lit"] for b in d["seen"]["buttons"]}
            right = {cmd: d["view"]["name"] == name for cmd, name in TOP_VIEWS.items()}
            right.update({128: False, 131: d["modes"]["check"], 141: d["modes"]["photo"]})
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
            env["out"] = lambda ending: file_size(os.path.join(OUT, "files", f"{case.name}.{ending}"))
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
            if not c or not c.lines or c.no_button or c.marks["pressed"] >= len(c.lines):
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
    os.makedirs(FILES, exist_ok=True)
    os.makedirs(os.path.join(OUT, "files"), exist_ok=True)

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
    # The program writes the project, STEP and 3MF files itself.
    made = os.path.join(FILES, "part")
    script = f"10,113,reply:save:{made}.bloodcad,do:102," + ",".join(f"reply:save:{made}.{e},do:{c}" for e, c in (("step", 187), ("3mf", 106), ("igs", 188), ("brep", 189), ("glb", 190), ("obj", 107), ("dxf", 191), ("svg", 192)))
    r = subprocess.run([BIN, "--trace", os.path.join(FILES, "make.jsonl"), "--run", script], capture_output=True, text=True, timeout=300, cwd=WORK)
    if r.returncode != 0:
        sys.exit(f"the files for the scripts cannot be made: {r.stderr}")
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
    src = open(os.path.join(ROOT, "src", "app", "ses_cmds.blood"), encoding="utf-8").read()
    nums = {}
    for f in ("session.blood", "ses_core.blood", "ses_cmds.blood", "ses_curve.blood", "ses_con.blood", "ses_fx.blood"):
        for k, v in re.findall(r"const (CMD_\w+): u64 = (\d+)", open(os.path.join(ROOT, "src", "app", f), encoding="utf-8").read()):
            nums[k] = v
    out = {}
    for k, title in re.findall(r"ses_(?:cmd|key|plain)\((CMD_\w+), \"([^\"]+)\"", src):
        if k in nums:
            out[nums[k]] = title
    names = "Coincident Horizontal Vertical Parallel Perpendicular Equal Distance Angle Radius Fix Tangent Midpoint Concentric"
    for i, name in enumerate(names.split(), 221):
        out.setdefault(str(i), name + " constraint")
    return out


def report(cases):
    hints, says = {}, {}
    with open(os.path.join(OUT, "summary.txt"), "w", encoding="utf-8") as f, open(os.path.join(OUT, "findings.txt"), "w", encoding="utf-8") as g:
        for c in cases:
            f.write(f"\n{c.block.group} {c.id}: {len(c.lines)} lines, {len(c.found)} findings\n    {c.script}\n")
            for mark, n in c.marks.items():
                if n < len(c.lines):
                    f.write(f"    {mark:<10} {brief(c.lines[n])}\n")
            if c.lines and (len(c.lines) - 1) not in c.marks.values():
                f.write(f"    {'end':<10} {brief(c.lines[-1])}\n")
            for what, detail in c.found:
                g.write(f"{what:<13} {c.block.group} {c.id}: {detail}\n              {c.script}\n")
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
        f.write("HINTS: characters, text (the view shows 85 in a window 1280 wide and 38 in one 1000 wide)\n")
        for t in sorted(hints, key=lambda t: -len(t)):
            f.write(f"{len(t):4d} {t}    <- {hints[t]}\n")
        f.write("\nMESSAGES\n")
        for t in sorted(says):
            f.write(f"{len(t):4d} {t}    <- {says[t]}\n")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    pieces, groups = {}, {}
    for f in sorted(f for f in os.listdir(HERE) if f.endswith(".txt")):
        groups[f[:-4]] = load(os.path.join(HERE, f), pieces)
    wanted = {}
    for a in args:
        g, _, c = a.partition(":")
        if g not in groups:
            sys.exit(f"no group {g}: {', '.join(groups)}")
        wanted[g] = {int(x) for x in c.split(",")} if c else None
    titles = command_titles()
    cases, pictures = [], []
    for g, blocks in groups.items():
        if g not in wanted if wanted else g == "faults":
            continue
        for b in blocks:
            if wanted and wanted[g] and b.cmd not in wanted[g]:
                continue
            cases += build(b, pieces, titles)
            for name, script in b.shots:
                view = re.match(r"(iso|front|right|top|bed)\b", name)
                pictures.append((b, name, ",".join(fill(script, pieces, view.group(1) if view else "iso", b)).replace("{id}", "shot")))
    os.makedirs(WORK, exist_ok=True)
    fixtures()
    # What an earlier run left would hide a scenario that writes nothing now.
    for d, c in sorted({(d, c.block.cmd) for c in cases for d in (c.block.group, "files")}):
        for f in glob.glob(os.path.join(OUT, d, f"{c:03d}_*")):
            os.remove(f)
    for f in glob.glob(os.path.join(WORK, "bloodcad-photo-*.png")):
        os.remove(f)
    with concurrent.futures.ThreadPoolExecutor(max(2, (os.cpu_count() or 4) - 2)) as pool:
        list(pool.map(run, cases))
        for c in cases:
            check(c)
        check_ways(cases)
        if "--shots" in sys.argv:
            os.makedirs(os.path.join(OUT, "shots"), exist_ok=True)

            def shoot(p):
                b, name, script = p
                path = os.path.join(OUT, "shots", f"{b.group}_{b.cmd:03d}_{re.sub(r'[^a-zA-Z0-9]+', '_', name)}.png")
                r = subprocess.run([BIN, "--shot", path, "--run", script, "--size", SIZE, *LAYOUT, "--headless-daemon"], capture_output=True, text=True, timeout=600, cwd=WORK)
                return path if r.returncode == 0 else f"{path}: exit {r.returncode} {r.stderr[-200:]}"

            for p in pool.map(shoot, pictures):
                print(p)
    report(cases)
    for b in dict.fromkeys(c.block for c in cases if c.block.get("kind") == "fault"):
        own = [c for c in cases if c.block is b]
        bad = [c for c in own if c.found]
        what = {w for c in bad for w, _ in c.found}
        print(f"F{b.cmd} {b.name}: " + (f"{'still there' if 'FAULT' in what else 'look at it (' + ', '.join(sorted(what)) + ')'}, {len(bad)} of {len(own)} scripts" if bad else "gone"))
    bare = sorted({c.block.cmd for c in cases if c.no_button})
    if bare:
        print(f"no button in the state that they need: {' '.join(map(str, bare))}")
    by = {}
    for c in cases:
        for what, _ in c.found:
            by[what] = by.get(what, 0) + 1
    clean = sum(1 for c in cases if not c.found)
    print(f"{len(cases)} scenarios of {len({(c.block.group, c.block.cmd) for c in cases})} commands, {clean} without a finding. " + ", ".join(f"{k} {v}" for k, v in sorted(by.items())))
    print(f"findings: {os.path.join(OUT, 'findings.txt')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
