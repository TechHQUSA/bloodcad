#!/bin/sh
# Checks the 2D files of Bendwright (SVG, DXF) against Inkscape and FreeCAD.
# Run by hand from the repository root:  sh tools/check/i1_2d.sh
# Everything goes to out/i1/. The last lines print the areas that each program found.
set -eu
export PATH="$HOME/.blood/bin:$PATH"
INK=${INKSCAPE:-/Applications/Inkscape.app/Contents/MacOS/inkscape}
INK_RES=${INKSCAPE_RES:-/Applications/Inkscape.app/Contents/Resources}
FC=${FREECADCMD:-/Applications/FreeCAD-1.1.1.app/Contents/Resources/bin/freecadcmd}
OUT=out/i1
mkdir -p "$OUT"

# Inkscape writes a DXF through a Python extension. When the program cannot start it (it fails in
# some sandboxes), the same extension runs with the Python that Inkscape ships.
ink_dxf() {
    rm -f "$2"
    "$INK" "$1" --export-extension=org.ekips.output.dxf_outlines -o "$2" 2>/dev/null || true
    if [ ! -s "$2" ]; then
        "$INK_RES/bin/python3" "$INK_RES/share/inkscape/extensions/dxf_outlines.py" --output="$2" "$1"
    fi
}

echo "1. Bendwright writes ours.svg and ours.dxf"
BW_I1_DIR="$OUT" blood test -k "by hand: write the 2D check files"

echo "2. Inkscape opens ours.svg and writes it again"
"$INK" "$OUT/ours.svg" --export-type=svg --export-plain-svg -o "$OUT/ours_inkscape.svg"
# Reversing every path makes Inkscape write the path data in its own words.
"$INK" "$OUT/ours.svg" --actions="select-all;path-reverse;export-filename:$OUT/ours_inkscape_rev.svg;export-plain-svg;export-do"
ink_dxf "$OUT/ours.svg" "$OUT/ours_inkscape.dxf"

echo "3. Inkscape makes shapes of its own: curves, arcs and transforms"
cat > "$OUT/shapes_src.svg" <<'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="120mm" height="80mm" viewBox="0 0 120 80">
  <g transform="translate(5,5)">
    <rect x="0" y="0" width="60" height="40" rx="6" fill="none" stroke="#000"/>
    <circle cx="20" cy="20" r="8" fill="none" stroke="#000"/>
    <ellipse cx="42" cy="20" rx="10" ry="5" transform="rotate(30 42 20)" fill="none" stroke="#000"/>
  </g>
  <polygon points="80,10 110,10 95,36" fill="none" stroke="#000"/>
</svg>
EOF
"$INK" "$OUT/shapes_src.svg" --actions="select-all;object-to-path;export-filename:$OUT/inkscape_shapes.svg;export-plain-svg;export-do"
# The DXF extension of Inkscape leaves out a <polygon>, so it gets the file that holds paths only.
ink_dxf "$OUT/inkscape_shapes.svg" "$OUT/inkscape_shapes.dxf"

echo "4. FreeCAD reads ours.dxf and writes a DXF of its own"
BW_I1_DIR="$OUT" "$FC" tools/check/i1_freecad.py

echo "5. Bendwright reads the files of the other programs"
BW_I1_DIR="$OUT" blood test -k "by hand: read the 2D check files"

echo "--- areas in mm2 ---"
cat "$OUT/ours.txt" "$OUT/freecad.txt" "$OUT/result.txt"
