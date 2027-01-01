#!/bin/sh
# App-target gate: `blood test` loads the *_tests.blood files but NOT the app target, so an unbound
# name inside src/app/*.blood ships red while the suite stays green (main sat red for days after
# e21e6bf moved the top-bar helpers; found Jan 1 on card t_ded700e5). This builds the app target
# so that class of breakage fails before push. Run from the repository root before every push:
#   sh tools/check/app-build.sh
# On Linux the C compile needs BLOOD_CC pointed at a clang shim that drops -fno-gnu-inline-asm
# (releases/README.md provenance); the script honours an exported BLOOD_CC and otherwise builds as-is.
set -eu
export PATH="$HOME/.blood/toolchains/v0.0.23:$PATH"   # the machine default is 0.0.25; the project pins 0.0.23
mkdir -p out
blood build bw.main -o out/bw_appbuild --release