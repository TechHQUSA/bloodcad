#!/usr/bin/env python3
"""Writes tools/check/pass/faults.txt, the scripts that prove the faults, from flist.py. Run it after a change there:
    python3 -B tools/check/pass/gen/mkfaults.py
Then `tools/check/pass/run.sh faults` runs them."""
import os
import sys

sys.dont_write_bytecode = True
import flist

HERE = os.path.dirname(os.path.abspath(__file__))
HEAD = """# Made by gen/mkfaults.py from gen/flist.py: change it there.
# The proof of each fault of docs/click-through.md. The number of a block is the number in the table there.
#   tools/check/pass/run.sh faults                   which faults are still there
#   tools/check/pass/run.sh faults:12                one fault, after its fix
#   tools/check/pass/run.sh faults --expect-gone 12  the gate for the fix: only this one is gone, and it is fixed
#
# The expression after a script is true while the program has the fault. `fixed` is true only when the program does what
# the column "What should happen" says: the line before the scripts is for all of them, a line after a script for that
# one. `fixed = ?` names a question that no trace can answer. `misses` names the actions that a right fix can make
# impossible: they may have a `miss` when the script is fixed, no other one may.
#
# L is the trace: L[0] is the start and L[n] the state after action n. The expressions can use:
#   said(n), said(n, m)  the messages and the errors in the panel, in line n or in the lines n to m
#   words(line, part)    the texts on the screen that have this part (after `look` or `seen`)
#   shows(line, text)    how many times the window shows the whole text
#   shapes(line)         the shapes of the open sketch, -1 = no sketch is open
#   num(line, i)         the number in field i of the panel
#   straight(line)       the view looks straight at the plane of the sketch
#   same_view(a, b)      two lines have the same view
#   same(body, line)     the body stands unchanged in that line too
#   covers(line, body)   the bar beside the selection hides a part of the body
#   tells(text)          the message says what to do next: a part of it starts with Set, Click, Undo ...
#   near(a, b, tolerance)
"""


def text():
    out = HEAD
    for rule in flist.RIGHT:
        out += f"right = {rule}\n"
    for x in flist.F:
        out += f"\n== {flist.NUM[x['key']]} {x['key']}\nkind = fault\nfixed = {x['fixed']}\n"
        if x["misses"]:
            out += f"misses = {x['misses']}\n"
        out += "".join(f"explains = {rule}\n" for rule in x["explains"])
        if x["shot"]:
            out += "shot = {} | {}\n".format(*x["shot"])
        if not x["check"]:
            continue
        for part in [("it", x["steps"], x["check"])] + x["more"]:
            name, steps, check, fixed = (*part, x["fixed"])[:4]
            assert "|" not in steps + check, (x["key"], name)
            out += f"-- {name} | {steps} | {check}\n"
            if fixed != x["fixed"]:
                out += f"fixed = {fixed}\n"
    return out


if __name__ == "__main__":
    t = text()
    with open(os.path.join(HERE, "..", "faults.txt"), "w", encoding="utf-8") as f:
        f.write(t)
    print(t.count("\n== "), "faults,", t.count("\n-- "), "scripts,", t.count("\nfixed = "), "lines `fixed`")
