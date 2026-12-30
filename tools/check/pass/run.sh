#!/bin/sh
# Tests every command of the program without a person: runs the scripts of this folder with --trace and
# checks the traces. No window opens. See pass.py for the form of the scripts.
#   blood build bw.main -o out/bloodcad_next --release && tools/check/pass/run.sh [group[:cmd,cmd]...] [--shots] [--strict]
# BIN is the program (out/bloodcad_next), OUT the folder of the traces (out/pass), SIZE the window (1280x800).
# Two runs at the same time need two folders: OUT=out/pass2 tools/check/pass/run.sh
# The Quiet layout needs no new code here either: LAYOUT splits into arguments, so
#   LAYOUT="--mac --layout quiet" SCRIPTS=tools/check/quiet tools/check/pass/run.sh twenty
# works as it stands (see tools/check/quiet/twenty.txt).
exec python3 "$(dirname "$0")/pass.py" "$@"
