# Checks the STEP, BREP and IGES files of package X1 with FreeCAD (OpenCascade).
# It prints one PASS or FAIL line per file. Run from the project root, after
# `blood test -k "x3d writes the check files"`:
#   /Applications/FreeCAD-1.1.1.app/Contents/Resources/bin/freecadcmd tools/check/check_export.py
# A file passes when FreeCAD loads it, the shape is valid, it has one solid per part, and the volume is
# within 0.1 % of the body's volume (0.5 % when the body has curved faces). The body's volume is the
# volume of its triangles ("mesh"). "exact" is the volume with true cylinders, which is what the file holds.
import os
import Part

root = os.path.join(os.getcwd(), "out", "x")
bad = 0
for line in open(os.path.join(root, "expect.txt")).read().splitlines():
    w = line.split()
    name, curved, parts = w[0], int(w[1]), int(w[2])
    mesh, exact, parts = float(w[4]), float(w[12]), int(w[13])
    for ext in ("step", "brep", "igs"):
        path = os.path.join(root, name + "." + ext)
        if not os.path.exists(path):
            continue
        why = []
        note = ""
        try:
            shape = Part.Shape()
            shape.read(path)
            sewn = False
            if len(shape.Solids) == 0 and len(shape.Faces) > 0:
                # A file of loose faces: sew them, and say so.
                shell = Part.Shell(shape.Faces) if len(shape.Shells) == 0 else None
                sew = shape.copy()
                sew.sewShape()
                shape = Part.makeCompound([Part.Solid(s) for s in sew.Shells])
                sewn = True
            solids = shape.Solids
            vol = sum(s.Volume for s in solids)
            if not shape.isValid():
                why.append("not valid")
            if len(solids) != parts:
                why.append("solids %d, expected %d" % (len(solids), parts))
            if any(not s.isClosed() for s in solids):
                why.append("a solid is not closed")
            d_mesh = 100.0 * abs(vol - mesh) / mesh
            d_exact = 100.0 * abs(vol - exact) / exact
            limit = 0.5 if curved else 0.1
            if d_mesh > limit:
                why.append("volume differs from the mesh by more than %.1f %%" % limit)
            if d_exact > 0.001:
                why.append("volume differs from the exact value")
            note = "solids %d, faces %d, volume %.4f, mesh %+.3f %%, exact %+.5f %%%s" % (
                len(solids), len(shape.Faces), vol, 100.0 * (vol - mesh) / mesh, 100.0 * (vol - exact) / exact,
                ", SOLID ONLY AFTER SEWING" if sewn else "")
        except Exception as e:
            why.append("error: %s" % e)
        if why:
            bad += 1
            print("FAIL %s %s: %s [%s]" % (ext, name, "; ".join(why), note))
        else:
            print("PASS %s %s: %s" % (ext, name, note))
print("RESULT export: %d failed" % bad)
