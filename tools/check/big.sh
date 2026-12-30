#!/bin/sh
# Large files: a project over 64 MB in one mesh, over 128 MB in all and over 256 MB on the disk is saved and opened again,
# and 5,638,080 triangles go to an STL and a 3MF file. It takes about one minute, 3 GB of memory and 1 GB on the disk, so
# the tests skip it. Run it from the repository root after each change of the save, the reader or the zip limits:
#   sh tools/check/big.sh
set -eu
export PATH="$HOME/.blood/toolchains/v0.0.23:$PATH"
OUT=${OUT:-out/big}
mkdir -p "$OUT"
code=0
BW_BIG_DIR="$OUT" blood test --timeout 600 -k "by hand: a project over 64 MB" || code=$?
rm -f "$OUT/a.stl" "$OUT/a.bloodcad" "$OUT/b.stl" "$OUT/b.3mf" "$OUT/b.bloodcad"
exit $code
