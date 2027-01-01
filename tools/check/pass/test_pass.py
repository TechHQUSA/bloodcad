#!/usr/bin/env python3
"""Tests of pass.py and gate.sh with small stand-ins for the program: python3 -B tools/check/pass/test_pass.py

The stand-in of pass.py knows the actions of the group files below and writes the lines of a trace. The program itself has
its own tests in src/app/shell_trace.blood."""
import contextlib
import fcntl
import importlib.util
import io
import json
import math
import os
import stat
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))

# 940 adds a body, 941 changes only the data of the project, 942 stops the program, 943 misses, 944 opens a question,
# 945 opens a panel with an error, 947 has no button, 948 has one that no press reaches, 950 has a hint that a small
# window cuts. With 946 in the script the first start stops before the trace, with 949 every start. 951 makes a body
# whose message names the layout it ran in; 952 is a button that only the Quiet layout has: it works there, and the
# old run misses on it.
PROGRAM = f"#!{sys.executable} -ISB" + r'''
import json, os, sys
a = sys.argv[1:]
opt = lambda k: a[a.index(k) + 1]
script = opt("--run").split(",")
# --layout quiet is the Quiet layout; without it the real program is Quiet too (stage 3), and --layout old keeps the old one.
quiet = not any(x == "--layout" and y == "old" for x, y in zip(a, a[1:]))
if "949" in script or "946" in script and not os.path.exists(opt("--trace") + ".once"):
    open(opt("--trace") + ".once", "w").close()
    os.kill(os.getpid(), 9)
bodies, data, undo, redo, dialog = 0, 0, [], [], ""
out = open(opt("--trace"), "w")
# Every start records its arguments where the tests can read them: ARGV_LOG names the file, or the trace folder.
lg = os.environ.get("ARGV_LOG") or os.path.join(os.path.dirname(opt("--trace")), "argv.log")
open(lg, "a").write(json.dumps(a) + "\n")
def line(n, act, miss="", toast="", error="", fields=[], hint="h", room=9):
    body = lambda i: {"id": i, "name": f"Box {i}", "shown": True, "reference": False, "placed": False, "group": "", "triangles": 12, "volume": 1.0,
                      "lo": {"x": i * 9, "y": 0, "z": 0}, "hi": {"x": i * 9 + 1, "y": 1, "z": 1}, "problem": "", "gap": "", "shape": "a"}
    out.write(json.dumps({"n": n, "act": act, "miss": miss, "title": "t", "hint": hint, "hint_len": len(hint), "hint_room": [len(hint), len(hint), min(len(hint), room)], "toast": toast, "dialog": dialog,
        "tool": 1, "live": 0, "typed": "", "panel": {"title": "", "hint": "", "error": error, "fields": fields, "flags": [], "choices": [], "buttons": [], "more": []},
        "quick": [], "off": [], "lit": [], "doc": {"data": f"{data:08x}", "marker": 0, "steps": [], "bodies": [body(i) for i in range(bodies)]}, "dirty": False, "path": "",
        "undo": len(undo), "redo": len(redo), "sel": [], "readout": "", "view": {"name": "Iso", "flat": False, "w": 800, "h": 600, "target": {"x": 0, "y": 0, "z": 0}, "yaw": 0.0, "pitch": 0.5, "dist": 470.0},
        "sketch": None, "modes": {"edges": True, "snap": True, "check": False, "comb": False, "photo": False, "studio": 0, "finish": 0, "printed": False, "theme": "Steel"}, "check": [], "asked": 0, "files": [], "seen": None}) + "\n")
line(0, "")
for n, act in enumerate(script, 1):
    miss, toast, cmd, dialog = "", "", act.split(":")[-1], ""
    if act.startswith("press:947"): miss = "no button on the screen runs command 947"
    elif act.startswith("press:948"): miss = "no press reaches the button of command 948"
    elif cmd in ("940", "947", "948", "951"):
        undo.append((bodies, data)); redo = []; bodies += 1; toast = ("q" if quiet else "o") if cmd == "951" else "made"
    elif cmd == "941":
        undo.append((bodies, data)); redo = []; data += 1; toast = "data"
    elif cmd == "942": out.close(); sys.exit(3)
    elif cmd == "943": miss = "the panel has no field Width"
    elif cmd == "944": dialog = "Save changes?"
    elif cmd == "952":
        # A button that only the Quiet layout has: it works there, and the old run misses on it.
        if quiet:
            undo.append((bodies, data)); redo = []; bodies += 1; toast = "made here"
        else:
            miss = "no button on the screen runs command 952"
    elif cmd == "945":
        line(n, act, error="Too small", fields=[{"label": "Width", "value": "x", "suffix": "mm", "error": e, "enabled": True} for e in ("", "Not a number")])
        continue
    elif cmd == "950":
        line(n, act, hint="Click it twice")
        continue
    elif cmd == "110" and undo:
        redo.append((bodies, data)); bodies = undo.pop()[0]
    elif cmd == "111" and redo:
        undo.append((bodies, data)); bodies, data = redo.pop()
    line(n, act, miss, toast)
'''


def runner(groups, folder, commit=("abc1234", [])):
    """The runner as a module, with these group files and the stand-in. `commit`: what it says about the sources, None asks git."""
    scripts = os.path.join(folder, "scripts")
    os.makedirs(scripts, exist_ok=True)
    for name, text in groups.items():
        with open(os.path.join(scripts, name + ".txt"), "w", encoding="utf-8") as f:
            f.write(text)
    program = os.path.join(folder, "program")
    with open(program, "w", encoding="utf-8") as f:
        f.write(PROGRAM)
    os.chmod(program, os.stat(program).st_mode | stat.S_IXUSR)
    os.environ.update(BIN=program, OUT=os.path.join(folder, "out"), SCRIPTS=scripts)
    spec = importlib.util.spec_from_file_location("passrun", os.path.join(HERE, "pass.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if commit:
        module.commit = lambda: commit
    return module


ONE = "== 940 One\nkind = now\nundos = 0\n"
GOOD = "-- a body | 940 | n == 1\n"
WRONG = "-- no body | 940 | n == 0\n"
FAULTS = """right = WANT | 940 | the test wants it | / as it should be:
== 1 there
kind = fault
fixed = L[-1].dialog != ''
explains = WANT | 940 | / no body:
-- it | 940 | len(L[-1].doc.bodies) == 1
-- twice | 940,940 | len(L[-1].doc.bodies) == 2
== 2 gone
kind = fault
fixed = len(L[-1].doc.bodies) == 1
explains = WANT | * | / two bodies:
-- it | 940 | len(L[-1].doc.bodies) == 7
-- twice | 940,940 | len(L[-1].doc.bodies) == 7
fixed = len(L[-1].doc.bodies) == 2
== 3 half
kind = fault
fixed = len(L[-1].doc.bodies) == 9
-- it | 940 | len(L[-1].doc.bodies) == 7
-- well | 940 | len(L[-1].doc.bodies) == 7
fixed = len(L[-1].doc.bodies) == 1
== 4 open
kind = fault
fixed = ? Must it ask first?
-- it | 940 | len(L[-1].doc.bodies) == 7
== 5 unseen
kind = fault
fixed = ? Is it so in the live window?
"""
STILL = "== 1 there\nkind = fault\nfixed = L[-1].dialog != ''\n-- it | 940 | len(L[-1].doc.bodies) == 1\n"
GONE = "== 1 gone\nkind = fault\nfixed = len(L[-1].doc.bodies) == 1\n-- it | 940 | len(L[-1].doc.bodies) == 6\n"
# The run that mkdoc.py makes the document from, when fault 1 is fixed.
WHOLE = ("--strict", "--shots", "--expect-gone", "1")


def fault_list():
    """gen/flist.py as a module."""
    spec = importlib.util.spec_from_file_location("flist", os.path.join(HERE, "gen", "flist.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Pass(unittest.TestCase):
    def run_once(self, *args):
        """The exit code and what the runner prints. `findings` and `totals` are what stands in the folder then."""
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            try:
                code = self.module.main(list(args))
            except SystemExit as e:
                code = e.code
        self.findings, self.totals = "", {}
        path = os.path.join(self.module.OUT, "findings.txt")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                self.findings = f.read()
        path = os.path.join(self.module.OUT, "totals.json")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                self.totals = json.load(f)
        return code, out.getvalue()

    def go(self, groups, *args, busy=False):
        """One run in a folder of its own. `busy`: another run has the folder."""
        with tempfile.TemporaryDirectory() as folder, contextlib.ExitStack() as held:
            self.module = runner(groups, folder)
            if busy:
                os.makedirs(self.module.OUT)
                fcntl.flock(held.enter_context(open(os.path.join(self.module.OUT, "lock"), "w")), fcntl.LOCK_EX)
            return self.run_once(*args)

    def test_a_clean_run_is_0(self):
        code, out = self.go({"one": ONE + GOOD}, "one")
        self.assertEqual(code, 0, out)
        self.assertRegex(out, r"6 scenarios of 1 command: 6 without a finding, 0 skipped, 0 with findings")

    def test_findings_alone_are_0(self):
        code, out = self.go({"one": ONE + WRONG}, "one")
        self.assertEqual(code, 0, out)
        self.assertIn("WANT 1", out)

    def test_nothing_ran_is_2(self):
        for args in (["one:999"], ["one:940,999"], ["none"], ["one", "--strikt"], ["one:x"], ["one", "--expect-gone", "x"]):
            code, out = self.go({"one": ONE + GOOD, "faults": FAULTS}, *args)
            self.assertEqual(code, 2, (args, out))
        self.assertEqual(self.go({"one": "# empty\n"}, "one")[0], 2)

    def test_two_runs_do_not_share_a_folder(self):
        """Each would check traces that the other one wrote."""
        code, out = self.go({"one": ONE + GOOD}, "one", busy=True)
        self.assertEqual(code, 2, out)
        self.assertIn("another run uses", out)

    def test_a_script_that_cannot_run_is_2(self):
        for extra, what in (("-- stops | 940,942,940 |\n", "TRAP"), ("-- misses | 943 |\n", "MISS")):
            code, out = self.go({"one": ONE + extra}, "one")
            self.assertEqual(code, 2, out)
            self.assertIn(what, self.findings)

    def test_a_start_that_stops_is_tried_again(self):
        """macOS can stop the program at its first frame when many run at once. That says nothing about the script."""
        code, out = self.go({"one": ONE + "-- slow start | 946,940 | n == 1\n"}, "one")
        self.assertEqual(code, 0, out)
        self.assertRegex(out, r"started again: 1, .*one 940 One / slow start \(exit -9\)")
        code, out = self.go({"one": ONE + "-- no start | 949,940 | n == 1\n"}, "one")
        self.assertEqual(code, 2, out)
        self.assertRegex(self.findings, r"TRAP +one 940 One / no start: exit -9 before the first action, two times")
        # A stop in the script is the program's fault: no second try.
        code, out = self.go({"one": ONE + "-- stops | 940,942,940 |\n"}, "one")
        self.assertEqual(code, 2, out)
        self.assertNotIn("started again", out)

    def test_only_the_data_differs(self):
        code, out = self.go({"one": "== 941 Data\nkind = now\n"}, "one")
        self.assertEqual(code, 0, out)
        self.assertIn("UNDO          one 941 Data / main: not the earlier state: the project data differs", self.findings)

    def test_what_the_document_says_about_undo(self):
        """mkdoc.py: a run where Undo is not exact stops it, but not when an open fault of the list explains the run."""
        m = fault_list()
        data, kinds, num = "== 941 Data\nkind = now\n", {"UNDO": 1}, {"there": 1, "gone": 2}
        rule = STILL.replace("-- it", "explains = UNDO | 941 | / main:\n-- it")

        def says(kinds=kinds):
            return m.other_state(self.findings, kinds, num)

        self.go({"one": data}, "one")
        self.assertRaisesRegex(AssertionError, "UNDO one 941 Data / main: .*\n.*no open fault", says)
        self.assertRaisesRegex(AssertionError, "not from the same run", says, {})
        self.go({"one": data, "faults": rule}, "one")
        self.assertEqual(says(), [1])
        # The scripts of the faults ran too: the fault must still be there.
        self.go({"one": data, "faults": rule}, "one", "faults")
        self.assertEqual(says(), [1])
        gone = rule.replace("== 1 there", "== 2 gone").replace("doc.bodies) == 1", "doc.bodies) == 7") + STILL
        self.go({"one": data, "faults": gone}, "one", "faults")
        self.assertRaisesRegex(AssertionError, "no open fault", says)
        # No fault at all, for a reason that stands in the list.
        self.go({"one": data, "faults": "right = UNDO | 941 | the test wants it | / main:\n" + STILL}, "one")
        self.assertEqual(says(), [])
        self.go({"one": ONE + GOOD}, "one")
        self.assertEqual(says({"WANT": 3}), [])

    def test_what_the_document_says_about_a_fixed_fault(self):
        """mkdoc.py calls a fault fixed only when each of its scripts showed that in the run of the document."""
        m = fault_list()
        unread = "== 6 unread\nkind = fault\nfixed = L[-1].doc.bodies[0].id == 7\n-- it | 940 | L[-1].doc.bodies[5].id == 0\n"
        groups = {"one": ONE + GOOD, "faults": FAULTS + unread}
        code, out = self.go(groups, "one", "faults")
        self.assertEqual(code, 0, out)
        # Open: still there, gone but not fixed, gone with a question, no script, and a script that cannot say it.
        self.assertEqual(m.open_faults(self.totals, 6), {1, 3, 4, 5, 6})
        # A run without all of the faults says nothing about the others.
        for args in (("one",), ("one", "faults:2")):
            self.go(groups, *args)
            self.assertRaisesRegex(AssertionError, "--expect-gone", m.open_faults, self.totals, 6)

    def swap(self, path, old, new):
        """Changes a file of the test, as a person does between two runs."""
        with open(path, encoding="utf-8") as f:
            text = f.read()
        self.assertIn(old, text)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text.replace(old, new))

    def test_the_totals_are_those_of_the_last_run(self):
        """A run of the faults alone must not leave the totals of an earlier run, where a fault that is back was fixed."""
        with tempfile.TemporaryDirectory() as folder:
            self.module = runner({"one": ONE + GOOD, "faults": GONE}, folder)
            code, out = self.run_once(*WHOLE)
            self.assertEqual((code, self.totals["faults"]), (0, {"1": True}), out)
            self.swap(self.module.BIN, "bodies += 1", "bodies += 6")
            code, out = self.run_once("faults")
            self.assertRegex(out, "F1 gone: still there")
            self.assertEqual(self.totals["faults"], {"1": False})
            self.assertEqual(self.findings.splitlines()[0], f"run {self.totals['run']}")
            # A run that does not end leaves none.
            self.swap(self.module.BIN, "#!", "#!/no/such/")
            self.assertEqual(self.run_once("faults")[0], 2)
            self.assertEqual(self.totals, {})

    def test_the_document_needs_one_whole_run_of_today(self):
        """mkdoc.py asks stale(): the last run must have everything, and be of the program, the runner and the scripts of today."""
        with tempfile.TemporaryDirectory() as folder:
            self.module = m = runner({"one": ONE + GOOD, "two": ONE.replace("940", "941"), "faults": GONE}, folder)
            self.assertRegex("; ".join(m.stale()), "no totals.json")
            for args, why in ((("faults",), "no group one, no group two, no --strict, no --shots, no --expect-gone"), (("one:940", "two", *WHOLE), "only a part of one"), (("one", *WHOLE), "no group two"),
                              (WHOLE[:1] + WHOLE[2:], "no --shots"), (WHOLE[1:] + ("one", "two"), "no --strict"), (WHOLE[:2] + ("one", "two", "faults"), "no --expect-gone")):
                self.run_once(*args)
                self.assertEqual(m.stale(), [f"the last run was not a whole one: {why}"], args)
            self.assertEqual(self.run_once(*WHOLE[:3], "none")[0], 1)
            self.assertEqual(m.stale(), ["the last run ended with exit code 1"])

            code, out = self.run_once(*WHOLE)
            self.assertEqual((code, m.stale()), (0, []), out)
            # What is changed after the run, by name. An expression of a fault counts too.
            scripts = os.path.join(folder, "scripts")
            for name, path, old, new in (("the program", m.BIN, "bodies += 1", "bodies += 6"), ("faults.txt", os.path.join(scripts, "faults.txt"), "== 6", "== 5"), ("one.txt", os.path.join(scripts, "one.txt"), "a body", "one body")):
                self.swap(path, old, new)
                self.assertEqual(m.stale(), [f"changed after the last run: {name}"])
                self.swap(path, new, old)
                self.assertEqual(m.stale(), [])
            more = os.path.join(scripts, "more.txt")
            with open(more, "w", encoding="utf-8") as f:
                f.write(ONE)
            self.assertEqual(m.stale(), ["changed after the last run: more.txt"])
            os.remove(more)
            # The findings of another run, and a program that is older than its source.
            self.swap(os.path.join(m.OUT, "findings.txt"), "run ", "run 1")
            self.assertEqual(m.stale(), ["findings.txt is from another run"])
            self.swap(os.path.join(m.OUT, "findings.txt"), "run 1", "run ")
            os.utime(m.BIN, (1, 1))
            self.assertRegex("; ".join(m.stale()), r"^the program is older than \S+")
            # The totals of the runner before this rule.
            with open(os.path.join(m.OUT, "totals.json"), "w", encoding="utf-8") as f:
                json.dump({"scenarios": 6, "faults": {"1": True}}, f)
            self.assertEqual(m.stale(), ["totals.json is from an older runner"])

    def test_the_document_names_the_commit_of_the_run(self):
        """A later merge changes the program of "this commit", so mkdoc.py names the one that ran. It must have all sources."""
        groups = {"one": ONE + GOOD, "faults": GONE}
        with tempfile.TemporaryDirectory() as folder:
            self.module = runner(groups, folder)
            self.run_once(*WHOLE)
            self.assertEqual((self.totals["commit"], self.module.stale()), ("abc1234", []))
            self.module = runner(groups, folder, ("abc1234", ["src/a.blood", "package.blood"]))
            self.run_once(*WHOLE)
            self.assertEqual(self.module.stale(), ["the last run was not a whole one: no commit with src/a.blood, package.blood"])
        with tempfile.TemporaryDirectory() as folder:
            m = runner({}, os.path.join(folder, "run"), None)
            m.ROOT = folder
            git = lambda *a: subprocess.run(["git", "-C", folder, "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false", *a], capture_output=True, text=True, check=True).stdout

            def write(name, text):
                os.makedirs(os.path.dirname(os.path.join(folder, name)), exist_ok=True)
                with open(os.path.join(folder, name), "w", encoding="utf-8") as f:
                    f.write(text)

            git("init", "-q")
            write("src/a.blood", "1")
            write("docs/a.md", "1")
            git("add", "src", "docs")
            git("commit", "-q", "-m", "one")
            at = git("rev-parse", "--short", "HEAD").strip()
            self.assertEqual(m.commit(), (at, []))
            write("docs/a.md", "2")
            self.assertEqual(m.commit(), (at, []))
            write("src/a.blood", "2")
            write("src/new/b.blood", "1")
            write("tools/check/pass/one.txt", "1")
            self.assertEqual(m.commit(), (at, ["src/a.blood", "src/new/b.blood", "tools/check/pass/one.txt"]))

    def test_the_document_is_not_written_from_a_part(self):
        """mkdoc.py itself: it says why, and leaves the document as it is."""
        document = os.path.join(HERE, "..", "..", "..", "docs", "click-through.md")
        with open(document, encoding="utf-8") as f:
            before = f.read()
        with tempfile.TemporaryDirectory() as folder:
            self.module = runner({"one": ONE + GOOD, "faults": GONE}, folder)
            self.run_once("faults")
            run = subprocess.run([sys.executable, "-B", os.path.join(HERE, "gen", "mkdoc.py")], capture_output=True, text=True)
        self.assertEqual(run.returncode, 2, run.stderr)
        self.assertIn("no document: the last run was not a whole one: no group one", run.stderr)
        with open(document, encoding="utf-8") as f:
            self.assertEqual(f.read(), before)

    def test_the_fault_list_is_written_out(self):
        """faults.txt is what gen/flist.py says: a changed expression there does nothing before gen/mkfaults.py ran."""
        text = subprocess.run([sys.executable, "-B", "-c", "import mkfaults; print(mkfaults.text(), end='')"], cwd=os.path.join(HERE, "gen"), capture_output=True, text=True, check=True).stdout
        with open(os.path.join(HERE, "faults.txt"), encoding="utf-8") as f:
            self.assertEqual(f.read(), text)

    def test_the_document_needs_a_reason_for_each_finding(self):
        """mkdoc.py: a finding that only a fixed fault explains has no reason, as for --strict."""
        m = fault_list()
        ours = ["WANT          one 940 One / no body: n == 0"]
        there = STILL.replace("-- it", "explains = WANT | 940 | / no body:\n-- it")
        self.go({"one": ONE + WRONG, "faults": there}, "one", "faults")
        self.assertEqual(m.unexplained(self.findings, {1}), [])
        self.assertEqual(m.unexplained(self.findings, {2, 11}), ours)
        self.go({"one": ONE + WRONG, "faults": STILL}, "one", "faults")
        self.assertEqual(m.unexplained(self.findings, {1}), ours)
        self.go({"one": ONE + WRONG, "faults": "right = WANT | 940 | the test wants it, F1 too | / no body:\n" + STILL}, "one")
        self.assertEqual(m.unexplained(self.findings, set()), [])

    def test_the_words_of_the_document_for_a_command(self):
        m = fault_list()
        ours = [("Blocker", 2), ("Major", 1), ("Major", 7), ("Minor", 3)]
        self.assertEqual(m.command_state([], {1, 3, 7}), ("pass", ""))
        self.assertEqual(m.command_state(ours, {1, 3, 7}), ("FAULT", "Major F1 F7; Minor F3; fixed F2"))
        self.assertEqual(m.command_state(ours, {2, 9}), ("FAULT", "Blocker F2; fixed F1 F7 F3"))
        self.assertEqual(m.command_state(ours, {9}), ("fixed", "fixed F2 F1 F7 F3"))
        self.assertEqual(m.command_state(ours[:1], {2}), ("FAULT", "Blocker F2"))

    def test_a_command_without_a_button_is_skipped(self):
        code, out = self.go({"one": "== 947 Bare\nkind = now\nundos = 0\n"}, "one")
        self.assertEqual(code, 0, out)
        self.assertRegex(out, r"5 scenarios of 1 command: 4 without a finding, 1 skipped, 0 with findings")
        self.assertRegex(out, r"skipped: 1 by button, there is none on the screen: 947")
        # A button that no press reaches is another thing.
        code, out = self.go({"one": "== 948 Covered\nkind = now\nundos = 0\n"}, "one")
        self.assertEqual(code, 2, out)

    def test_a_hint_that_the_view_cuts(self):
        code, out = self.go({"one": "== 950 Long\nkind = now\nundos = 0\n-- it | 950 | True\n"}, "one")
        self.assertEqual(code, 0, out)
        self.assertRegex(self.findings, r"CUT +one 950 Long / it: the view shows 9 of 14 characters of the hint in a window 1000 wide: 'Click it twice'")
        self.assertEqual(self.go({"one": ONE + GOOD}, "one")[0], 0)
        self.assertNotIn("CUT", self.findings)

    def test_strict(self):
        code, out = self.go({"one": ONE + GOOD + WRONG, "faults": STILL}, "one", "--strict")
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"not explained: WANT +one 940 One / no body: n == 0")
        explains = STILL.replace("-- it", "explains = WANT | 940 | / no body:\n-- it")
        code, out = self.go({"one": ONE + GOOD + WRONG, "faults": explains}, "one", "--strict")
        self.assertEqual(code, 0, out)
        self.assertRegex(out, r"strict: 1 finding: 1 from faults that are still there \(F1\), 0 right, 0 not explained")
        # A fault of another command, of another kind, or a fault that is gone, explains nothing.
        for line in ("explains = WANT | 941 | / no body:", "explains = MISS | 940 | / no body:"):
            self.assertEqual(self.go({"one": ONE + WRONG, "faults": STILL.replace("-- it", line + "\n-- it")}, "one", "--strict")[0], 1)
        code, out = self.go({"one": ONE + "-- two bodies | 940,940 | n == 7\n", "faults": FAULTS}, "one", "--strict")
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"not explained: WANT .*two bodies.*\n.*F2 explains it, and F2 is gone")
        code, out = self.go({"one": ONE + "-- as it should be | 940 | n == 0\n", "faults": FAULTS}, "one", "--strict")
        self.assertEqual(code, 0, out)
        self.assertRegex(out, r"strict: 1 finding: 0 from faults .*1 right, 0 not explained")

    def test_the_states_of_the_faults(self):
        code, out = self.go({"faults": FAULTS}, "faults")
        self.assertEqual(code, 0, out)
        self.assertRegex(out, r"(?m)^F1 there: still there, 2 of 2 scripts$")
        self.assertRegex(out, r"(?m)^F2 gone: gone and fixed$")
        self.assertRegex(out, r"(?m)^F3 half: gone, but not fixed \(it\)$")
        self.assertRegex(out, r"(?m)^F4 open: gone. Question: Must it ask first\?$")
        self.assertRegex(out, r"(?m)^F5 unseen: no script. Question: Is it so in the live window\?$")
        self.assertRegex(out, r"5 faults: 1 still there, 1 gone and fixed, 1 gone but not fixed, 1 gone with a question, 0 to look at, 1 without a script")

    def test_a_fault_that_is_there_in_part(self):
        code, out = self.go({"faults": FAULTS.replace("len(L[-1].doc.bodies) == 2\n== 2", "len(L[-1].doc.bodies) == 7\n== 2")}, "faults:1")
        self.assertRegex(out, r"(?m)^F1 there: still there, 1 of 2 scripts \(gone: twice\)$")

    def test_expect_gone(self):
        two = FAULTS[FAULTS.index("== 1 there") : FAULTS.index("== 3 half")]
        for text, given, code, words in (
            (two, "2", 0, "as expected"), (two, "none", 1, "F2 is gone, and nobody said so"), (two, "1", 1, "F1 is still there"), (two, "1,2", 1, "F1 is still there"),
            (two, "9", 2, "no fault 9"), (FAULTS, "2,3,4", 1, "F3 is gone, but not fixed"), (FAULTS.replace("== 9\n", "== 1\n"), "2,3,4", 0, "Question: Must it ask first"),
            (FAULTS.replace("== 9\n", "== 1\n"), "2,3,4,5", 1, "F5 has no script"),
        ):
            got, out = self.go({"faults": text, "one": ONE + WRONG}, "faults", "--expect-gone", given)
            self.assertEqual(got, code, (given, out))
            self.assertIn(words, out)
        # Every fault is looked at, also when a group is named, and never only a part of them.
        self.assertEqual(self.go({"faults": two, "one": ONE + GOOD}, "--expect-gone", "2")[0], 0)
        self.assertEqual(self.go({"faults": two, "one": ONE + GOOD}, "one", "--expect-gone", "2")[0], 0)
        self.assertEqual(self.go({"faults": two}, "faults:2", "--expect-gone", "2")[0], 2)

    def test_an_expression_that_cannot_be_read(self):
        text = "== 1 changed\nkind = fault\nfixed = L[-1].doc.bodies[0].id == 7\n-- it | 940 | L[-1].doc.bodies[5].id == 0\n"
        code, out = self.go({"faults": text}, "faults")
        self.assertEqual(code, 0, out)
        self.assertRegex(out, r"F1 changed: look at it: .*IndexError")
        self.assertEqual(self.go({"faults": text}, "faults", "--expect-gone", "1")[0], 1)
        self.assertEqual(self.go({"faults": text}, "faults", "--expect-gone", "none")[0], 1)
        # An error in `fixed` is not "fixed", and both at once is a wrong line in the file.
        text = "== 1 wrong\nkind = fault\nfixed = L[-1].doc.bodies[5].id == 0\n-- it | 940 | False\n"
        self.assertRegex(self.go({"faults": text}, "faults")[1], r"F1 wrong: gone, but not fixed \(it: IndexError")
        text = "== 1 both\nkind = fault\nfixed = True\n-- it | 940 | True\n"
        self.assertRegex(self.go({"faults": text}, "faults")[1], r"F1 both: look at it: .*fixed and has the fault")

    def test_a_fault_needs_its_fixed_line(self):
        code, out = self.go({"faults": "== 1 bare\nkind = fault\n-- it | 940 | False\n"}, "faults")
        self.assertEqual(code, 2, out)
        self.assertIn("no `fixed`", out)

    def test_what_the_program_says(self):
        """said(n): the message of a line and the errors in its panel. said(n, m): the lines n to m, each text once."""
        for expression in ("said(1) == 'made'", "said(1, 2) == 'made / data'", "said(3) == 'Too small / Not a number'", "said(-1) == 'data'",
                           "said(-2, -1) == 'Too small / Not a number / data'", "said(2, -1) == 'data / Too small / Not a number'", "said(0) == ''"):
            code, out = self.go({"faults": f"== 1 says\nkind = fault\nfixed = False\n-- it | 940,941,945,941 | {expression}\n"}, "faults")
            self.assertRegex(out, r"F1 says: still there", expression)
        # A line that is not there is an error, never silence.
        for line in ("5", "-6", "1, 5"):
            self.assertRegex(self.go({"faults": f"== 1 says\nkind = fault\nfixed = said({line}) == ''\n-- it | 940,941,945,941 | False\n"}, "faults")[1], r"gone, but not fixed \(it: IndexError")

    def test_a_script_that_misses_is_not_fixed(self):
        """`fixed` can be true although an action did nothing. Only an action that the block names may miss."""
        text = "== 1 less\nkind = fault\n%sfixed = len(L[1].doc.bodies) == %d\n-- it | 940,943 | False\n"
        miss = r"F1 less: look at it: it: MISS: line 2: the panel has no field Width"
        code, out = self.go({"faults": text % ("", 1)}, "faults")
        self.assertEqual(code, 2, out)
        self.assertRegex(out, miss)
        # A right fix can take away the button or the field that the script uses.
        code, out = self.go({"faults": text % ("misses = 943\n", 1)}, "faults")
        self.assertEqual(code, 0, out)
        self.assertRegex(out, r"F1 less: gone and fixed")
        # Not another action, and not in a script that is not fixed.
        for line, bodies in (("misses = 94\n", 1), ("misses = 943\n", 7)):
            code, out = self.go({"faults": text % (line, bodies)}, "faults")
            self.assertEqual(code, 2, out)
            self.assertRegex(out, miss)
        # The other expression can then read what is not there.
        code, out = self.go({"faults": (text % ("misses = 943\n", 1)).replace("| False", "| L[2].panel.fields[0].value == '5'")}, "faults")
        self.assertRegex(out, r"F1 less: gone and fixed")

    def test_fault_blocks_get_the_layout_arguments(self):
        """run() gives LAYOUT to fault blocks too; their size stays 1280x800 (design #17)."""
        # The folder of a run is gone when go() ends, so the arguments go to a file of their own.
        log = os.path.join(tempfile.mkdtemp(prefix="argv-"), "argv.log")
        os.environ["LAYOUT"], os.environ["ARGV_LOG"] = "--mac --layout quiet", log
        try:
            code, out = self.go({"faults": STILL}, "faults")
            self.assertEqual(code, 0, out)
            calls = [json.loads(x) for x in open(log)]
            self.assertTrue(all("--layout" in c and c[c.index("--layout") + 1] == "quiet" for c in calls), calls)
            self.assertTrue(all(c[c.index("--size") + 1] == "1280x800" for c in calls if "--size" in c), calls)
        finally:
            del os.environ["LAYOUT"], os.environ["ARGV_LOG"]

    def test_without_layout_the_default_is_quiet(self):
        """Stage 3: without LAYOUT a single run is Quiet: every start carries --layout quiet."""
        log = os.path.join(tempfile.mkdtemp(prefix="argv-"), "argv.log")
        os.environ["ARGV_LOG"] = log
        try:
            code, out = self.go({"faults": STILL}, "faults")
            self.assertEqual(code, 0, out)
            calls = [json.loads(x) for x in open(log)]
            self.assertTrue(calls and all("--layout" in c and c[c.index("--layout") + 1] == "quiet" for c in calls), calls)
        finally:
            del os.environ["ARGV_LOG"]

    def test_layouts_compare_the_two_traces(self):
        """--layouts: the same script in both layouts gives no difference; a message that differs does."""
        code, out = self.go({"one": ONE + GOOD}, "one", "--layouts")
        self.assertEqual(code, 0, out)
        self.assertNotIn("LAYOUTS", self.findings)
        compared, only = self.totals["layouts"]
        self.assertTrue(compared > 0 and only == 0, self.totals["layouts"])
        code, out = self.go({"one": ONE + "-- a different message | 951 | n == 1\n"}, "one", "--layouts")
        self.assertEqual(code, 0, out)
        self.assertRegex(self.findings, r"LAYOUTS\s+one 940 One / a different message: line \d+: toast is 'o' in the old layout and 'q' in Quiet")

    def test_a_button_the_old_layout_lacks_runs_only_in_quiet(self):
        """The old run misses on the button: the scenario runs only in Quiet, and nothing is compared."""
        extra = "-- here | 952 | n == 1\n"
        code, out = self.go({"one": ONE + extra}, "one", "--layouts")
        self.assertEqual(code, 0, out)
        for what in ("MISS", "WANT", "LAYOUTS"):
            self.assertNotIn(what, self.findings)
        compared, only = self.totals["layouts"]
        self.assertTrue(compared > 0 and only == 1, self.totals["layouts"])
        # In a single run of the old layout the miss stands, as always. Stage 3 makes Quiet the default,
        # so this run names the old one itself.
        os.environ["LAYOUT"] = "--mac --layout old"
        try:
            code, out = self.go({"one": ONE + extra}, "one")
        finally:
            del os.environ["LAYOUT"]
        self.assertEqual(code, 2, out)
        self.assertIn("MISS", self.findings)

    def test_fixed_needs_an_action(self):
        """An expression that is true when the program does nothing at all proves no fix."""
        for fixed, state in (("L[-1].dialog == ''", "look at it: it: CHANGED: `fixed` is true when no action does anything"), ("len(L[-1].doc.bodies) < 2", "look at it"),
                             ("len(L[1].doc.bodies) == 1 and L[-1].dialog == ''", "gone and fixed"), ("said(1) != ''", "gone and fixed")):
            code, out = self.go({"faults": f"== 1 idle\nkind = fault\nfixed = {fixed}\n-- it | 940 | False\n"}, "faults")
            self.assertEqual(code, 0, out)
            self.assertIn(f"F1 idle: {state}", out)

    def test_the_helpers_of_the_expressions(self):
        m = runner({"one": ONE}, tempfile.mkdtemp(prefix="pass-test-"))
        half = math.pi / 2

        def line(yaw, pitch, normal=None, dist=470.0, x=0.0):
            view = {"yaw": yaw, "pitch": pitch, "dist": dist, "flat": False, "w": 780.0, "h": 706.0, "target": {"x": x, "y": 0.0, "z": 0.0}}
            return m.wrap({"view": view, "sketch": normal and {"normal": dict(zip("xyz", normal)), "shapes": 2}})

        for yaw, pitch, normal in ((0.0, half, (0, 0, 1)), (1.0, half, (0, 0, 1)), (0.0, -half, (0, 0, -1)), (0.0, 0.0, (0, -1, 0)), (half, 0.0, (1, 0, 0)), (-half, 0.0, (-1, 0, 0)), (math.pi, 0.0, (0, 1, 0))):
            self.assertTrue(m.straight(line(yaw, pitch, normal)), normal)
            self.assertTrue(m.straight(line(yaw, pitch + 0.005, normal)), normal)
            self.assertFalse(m.straight(line(yaw, pitch + 0.02, normal)), normal)
            self.assertFalse(m.straight(line(yaw, pitch, [-a for a in normal])), normal)
        self.assertFalse(m.straight(line(0.0, half)))
        self.assertEqual((m.shapes(line(0, 0, (0, 0, 1))), m.shapes(line(0, 0))), (2, -1))
        self.assertTrue(m.same_view(line(1, 0.5), line(1, 0.5)))
        for other in (line(1, 0.51), line(1.01, 0.5), line(1, 0.5, dist=480.0), line(1, 0.5, x=1.0)):
            self.assertFalse(m.same_view(line(1, 0.5), other))

        panel = m.wrap({"panel": {"fields": [{"value": "12.5"}, {"value": "x"}]}})
        self.assertEqual(m.num(panel, 0), 12.5)
        self.assertRaises(ValueError, m.num, panel, 1)

        seen = m.wrap({"seen": {"texts": [{"text": x, "cut": c} for x, c in (("The size is too la…", "end"), ("The size is", ""), ("too large", ""), ("Chamfer", "box"), ("The size is too large", "lines"))]}})
        self.assertEqual([m.shows(seen, x) for x in ("The size is too large", "Chamfer", "The size")], [2, 0, 2])

        for text in ("Set Use as to Solid first", "The lines cross. Move a point first", "Could not read a.stl. Choose another file", "This tool takes one body: select Box 1", "Too large, use 10 mm or less"):
            self.assertTrue(m.tells(text), text)
        for text in ("", "This is a reference body. A step cannot change it.", "Needs a step that was deleted", "That size does not work", "This tool cannot use what was selected.",
                     "The size is too large for this edge", "Could not open: Could not read /a/set.bloodcad", "Could not export: there is no visible body"):
            self.assertFalse(m.tells(text), text)

    def test_the_bar_beside_the_selection(self):
        m = runner({"one": ONE}, tempfile.mkdtemp(prefix="pass-test-"))
        view = {"yaw": 0.0, "pitch": math.pi / 2, "dist": 470.0, "flat": True, "w": 780.0, "h": 706.0, "target": {"x": 0.0, "y": 0.0, "z": 0.0}}
        body = m.wrap({"lo": {"x": -20, "y": -15, "z": 0}, "hi": {"x": 20, "y": 15, "z": 20}})
        # The middle of the view is 600, 421 in the window, and the body is 95 x 71 points there.
        for x, y, hides in ((600, 421, True), (640, 400, True), (650, 421, False), (600, 458, False), (560, 330, False), (560, 380, True)):
            buttons = [{"cmd": c, "x": x + k * 40.0, "y": float(y), "w": 38.0, "h": 26.0, "lit": False} for k, c in enumerate((31, 32))]
            # The same command has a button in the tool list too.
            buttons.append({"cmd": 31, "x": 16.0, "y": 390.0, "w": 90.0, "h": 28.0, "lit": False})
            line = m.wrap({"view": view, "quick": [{"cmd": 31}, {"cmd": 32}], "seen": {"view": {"x": 210.0, "y": 68.0, "w": 780.0, "h": 706.0}, "buttons": buttons}})
            self.assertEqual(m.covers(line, body), hides, (x, y))
        line.quick = []
        self.assertRaises(ValueError, m.covers, line, body)

    def test_the_size_labels(self):
        m = runner({"one": ONE}, tempfile.mkdtemp(prefix="pass-test-"))
        plate = {"x": 550.0, "y": 372.0, "w": 98.0, "h": 74.0}
        hole = {"x": 588.0, "y": 397.0, "w": 24.0, "h": 24.0}

        def line(*labels):
            return m.wrap({"seen": {"labels": [{"text": "1", "x": x, "y": y, "w": 40.0, "h": 17.0, "own": own} for x, y, own in labels]}})

        self.assertTrue(m.apart(line((580, 450, plate), (580, 425, hole))))
        self.assertTrue(m.apart(line((580, 446, plate), (580, 463, hole))))
        # On its shape, on the other label, on both.
        self.assertFalse(m.apart(line((580, 400, plate))))
        self.assertFalse(m.apart(line((580, 450, plate), (600, 460, hole))))
        self.assertFalse(m.apart(line((580, 400, plate), (590, 400, hole))))
        self.assertRaises(ValueError, m.apart, line())

    def test_split_and_places(self):
        m = runner({"one": ONE}, tempfile.mkdtemp(prefix="pass-test-"))
        self.assertEqual(m.split("a,b\\,c,,d"), ["a", "b,c", "d"])
        self.assertEqual(m.split("a,b\\,c", True), ["a", "b\\,c"])
        # The program changes files only in the folder of the trace: all that a scenario writes is there.
        for path in (m.FILES, m.WORK, m.WRITES):
            self.assertEqual(os.path.dirname(path), m.OUT)


# Stand-ins for gate.sh: the program, and the two that say how busy the machine is. The program prints the lines of
# --bench, but no turn when TURN is "no", and nothing at start number HANGS. There it also does not obey a kill.
GATE = {
    "program": r'''#!/bin/sh
while [ $# -gt 0 ]; do [ "$1" = --size ] && size=$2; shift; done
case "$size" in
1280x800) view="1560 x 1412" turn=10.5 ;;
1724x836) view="2448 x 1484" turn=11 ;;
1000x640) view="1000 x 1092" turn=6.5 ;;
1444x676) view="1888 x 1164" turn="$TURN" ;;
esac
echo $$ >>"$OUT/started"
if [ "$(wc -l <"$OUT/started")" -eq "$HANGS" ]; then trap "" TERM; exec sleep 30; fi
[ "$TURN" = no ] || echo "turn $turn ms"
echo "view $view px, scale 2.0"
exec sleep 30
''',
    "sysctl": "#!/bin/sh\necho '{ 3.10 2.00 2.00 }'\n",
    "iostat": "#!/bin/sh\necho ' us sy id   1m   5m   15m'\necho '  4  6 90  3.10 2.00 2.00'\n",
}


class Gate(unittest.TestCase):
    def start(self, turn="7", hangs=0, limit=20):
        folder = tempfile.mkdtemp(prefix="gate-test-")
        for name, text in GATE.items():
            path = os.path.join(folder, name)
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            os.chmod(path, 0o755)
        out = os.path.join(folder, "out")
        env = dict(os.environ, PATH=folder + ":" + os.environ["PATH"], BIN=os.path.join(folder, "program"), OUT=out, RUNS="1", WAIT="5", LIMIT=str(limit), TURN=turn, HANGS=str(hangs))
        run = subprocess.Popen([os.path.join(HERE, "gate.sh")], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        run.started = os.path.join(out, "started")
        return run

    def end(self, run):
        """The exit code and the text of the gate, and whether each program that it started is gone."""
        try:
            text, _ = run.communicate(timeout=25)
        except subprocess.TimeoutExpired:
            run.kill()
            self.fail("the gate does not end")
        with open(run.started, encoding="utf-8") as f:
            pids = [int(x) for x in f.read().split()]
        self.assertTrue(pids)
        for pid in pids:
            self.assertRaises(ProcessLookupError, os.kill, pid, 0)
        return run.returncode, text, len(pids)

    def test_pass_and_fail(self):
        # On slow cores the small Quiet window may need at most 1.10 times the 6.5 ms of today's.
        good, bad = self.start(turn="7.1"), self.start(turn="7.2")
        code, text, n = self.end(good)
        self.assertEqual((code, n, text.splitlines()[-1]), (0, 8, "PASS"), text)
        code, text, n = self.end(bad)
        self.assertEqual((code, n, text.splitlines()[-1]), (1, 8, "FAIL"), text)

    def test_no_turn_is_not_measured(self):
        code, text, n = self.end(self.start(turn="no"))
        self.assertEqual((code, n), (2, 1), text)

    def test_a_program_that_hangs_is_stopped(self):
        # The first start is on normal cores, the fifth one on slow cores. The limit holds for the good ones before it too:
        # on a busy machine, a start on slow cores can need more than a second.
        for hangs, run in [(k, self.start(hangs=k, limit=5)) for k in (1, 5)]:
            code, text, n = self.end(run)
            self.assertEqual((code, n), (2, hangs), text)
            self.assertIn('no line "view" in 5 s', text.splitlines()[-1])


if __name__ == "__main__":
    unittest.main()
