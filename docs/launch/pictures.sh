#!/bin/sh
# Makes every picture of the page with the real program. No window opens and nothing goes online.
#
#   docs/launch/pictures.sh                        uses out/bloodcad_next, writes site/img
#   docs/launch/pictures.sh BIN OUT_DIR WORK_DIR   another program, another place
#
# The program runs with a home folder of its own inside WORK_DIR, so it cannot touch your settings.
# The full size PNG files stay in WORK_DIR (useful for the video). Needs macOS: sips makes the small files.
# About 6 minutes on an Apple M4, nearly all of it for the Photo mode picture. Do not build anything at the same
# time: the view label shows how long the last step took, and a busy computer puts a wrong time in the picture.
# Look at every picture afterwards: the crops below fit the Quiet layout (stage 3, January 2027), measured off the
# full-size captures in WORK_DIR. The commands shot runs taller (1440x1080) so the whole palette clears the status line.
set -eu

ROOT=$(cd "$(dirname "$0")/../.." && pwd)
BIN=${1:-$ROOT/out/bloodcad_next}
OUT=${2:-$ROOT/site/img}
WORK=${3:-$ROOT/out/launch}
mkdir -p "$OUT" "$WORK/home"
# Public pictures use a neutral theme (owner, 2026-12-27): the Blood theme looks like the Blood project's own brand.
THEME=${THEME:-Slate}
export HOME="$WORK/home"

# shot NAME ARGS...   a picture of the window, 2880 x 1800 pixels (the commands shot asks for a taller one).
# Without --headless-daemon a real window opens.
shot() {
    name=$1
    shift
    "$BIN" --shot "$WORK/$name.png" --trace "$WORK/$name.jsonl" --mac --size 1440x900 --headless-daemon --theme "$THEME" "$@"
}

# small NAME FROM WIDTH HEIGHT X Y OUT_WIDTH OUT_HEIGHT [QUALITY]   cuts a part out of FROM.png, writes NAME.jpg
# JPEG on purpose: sips stores an AVIF file in tiles, and Firefox does not draw that kind.
small() {
    cut="$WORK/$1.cut.png"
    sips -c "$4" "$3" --cropOffset "$6" "$5" "$WORK/$2.png" --out "$cut" >/dev/null
    sips -z "$8" "$7" -s format jpeg -s formatOptions "${9:-62}" "$cut" --out "$OUT/$1.jpg" >/dev/null
    echo "$1"
}

# The example project, two steps closer.
shot window --demo --run "129,129"
small window window 2880 1800 0 0 2240 1400 50

# A plate with three sizes and two equal circles.
shot sketch --run "2,at:-:-45:-45:0,125,128,129,129,129,\
65,at:-:-36:-22:0,at:-:36:-22:0,at:-:36:4:0,at:-:12:22:0,at:-:-36:22:0,at:-:-36:-22:0,\
61,pull:-:-20:0:0:-12:0:0,61,pull:-:14:-6:0:22:-6:0,\
66,at:-:0:-22:0,227,66,at:-:-36:-14:0,227,66,at:-:24:13:0,227,\
66,at:-:-12:0:0,at:s:22:-6:0,226,at:-:-60:-34:0"
small sketch sketch 1350 900 654 522 1200 800

# One edge, dragged in and dragged out.
BOX="10,set:Width:60,set:Depth:40,set:Height:24,113,114,120,130"
shot edge-round --run "$BOX,tug:-:0:-20:24:0:30"
small edge-round edge-round 1350 900 690 520 1200 800
shot edge-chamfer --run "$BOX,tug:-:0:-20:24:0:-30"
small edge-chamfer edge-chamfer 1350 900 690 520 1200 800

# A curve with four control points and its curvature comb.
shot curve --run "47,at:-:-45:-20:0,at:-:-15:35:0,at:-:15:-35:0,at:-:45:20:0,134,120,wait:9000,look"
small curve curve 900 600 820 680 1200 800

# The list of commands. Taller than the rest: the palette reaches down to the status line.
shot commands --demo --palette --size 1440x1080 --run "130"
small commands commands 1965 1310 0 850 1200 800

# A bench on its two legs under Print check, then after Lay flat.
BENCH="20,at:-:-60:-60:0,60,pull:-:-40:-26:0:40:26:0,67,set:Distance:6,113,114,\
10,at:-:-26:0:6,set:Width:8,set:Depth:52,set:Height:30,way:Result:Add,113,114,\
10,at:-:26:0:6,set:Width:8,set:Depth:52,set:Height:30,way:Result:Add,113,114,\
twice:0:0:6,32,set:Turn X:180,113,114,131"
shot print-before --run "$BENCH,120,wheel:-:470:400:-10:-88,wait:9000,look"
small print-before print-before 1350 900 940 460 1200 800
shot print-after --run "$BENCH,twice:0:0:36,46,114,120,wheel:-:470:400:-10:-8,wait:9000,look"
small print-after print-after 1650 1100 775 445 1200 800

# A Gridfinity bin of 3 x 2 cells.
shot bin --run "40,set:Cells X:3,set:Cells Y:2,set:Height units:4,flag:Magnet holes,set:Compartments X:2"
small bin bin 1500 875 760 400 2160 1260 55

# An M10 bolt and its nut, drawn in the window. The project is kept for the next picture.
shot bolt --run "42,way:Thread size:M10,113,43,way:Thread size:M10,113,114,120,look,\
reply:save:$WORK/bolt.bloodcad,do:102,wait:9000,look"
small bolt bolt 1350 900 668 562 1200 800

# The same two parts in Photo mode: 120 passes at 3840 x 2160. The dark floor needs a higher quality.
"$BIN" render "$WORK/bolt.bloodcad" -o "$WORK/photo.png" --size 3840x2160 --photo --passes 120 --studio blood --finish metal
small photo photo 2640 1320 240 600 2400 1200 70

ls -l "$OUT" | awk '{ n += $5 } END { print n " bytes in all" }'
