#!/bin/sh
# Tests every command of the program without a person: runs the scripts of this folder with --trace and
# checks the traces. No window opens. See pass.py for the form of the scripts.
#   blood build bw.main -o out/bloodcad_next --release && tools/check/pass/run.sh [group[:cmd,cmd]...] [--shots]
# BIN is the program (out/bloodcad_next), OUT the folder of the traces (out/pass), SIZE the window (1280x800).
exec python3 "$(dirname "$0")/pass.py" "$@"
