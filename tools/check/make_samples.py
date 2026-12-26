# Makes the sample STEP, IGES and BREP files for the import tests, with FreeCAD (OpenCascade) as the source of truth.
# Run:  /Applications/FreeCAD-1.1.1.app/Contents/Resources/bin/freecadcmd tools/check/make_samples.py
# Output: tests/data/brep/NAME.step|.igs|.brep and tests/data/brep/volumes.txt (name, volume mm3, area mm2, solids, faces).
import os
import FreeCAD, Part
from FreeCAD import Vector as V

here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd() + "/tools/check"
out = os.path.normpath(os.path.join(here, "..", "..", "tests", "data", "brep"))
os.makedirs(out, exist_ok=True)

def loft():
    a = Part.makePolygon([V(0, 0, 0), V(30, 0, 0), V(30, 20, 0), V(0, 20, 0), V(0, 0, 0)])
    b = Part.Wire(Part.makeCircle(8, V(15, 10, 25)))
    return Part.makeLoft([a, b], True, False)

def spline_prism():
    pts = [V(0, 0, 0), V(20, 5, 0), V(30, 20, 0), V(15, 30, 0), V(-5, 18, 0)]
    c = Part.BSplineCurve()
    c.interpolate(pts, PeriodicFlag=True)
    face = Part.Face(Part.Wire(c.toShape()))
    return face.extrude(V(0, 0, 12))

def box_fillet():
    b = Part.makeBox(40, 30, 20)
    return b.makeFillet(4, b.Edges)

samples = {
    "box": Part.makeBox(40, 30, 20),
    "box_hole": Part.makeBox(40, 30, 20).cut(Part.makeCylinder(5, 20, V(20, 15, 0))),
    "box_fillet": box_fillet(),
    "cylinder": Part.makeCylinder(10, 25),
    "cone": Part.makeCone(12, 4, 20),
    "sphere": Part.makeSphere(15),
    "torus": Part.makeTorus(20, 5),
    "loft": loft(),
    "spline_prism": spline_prism(),
    "two_solids": Part.makeCompound([Part.makeBox(10, 10, 10), Part.makeCylinder(4, 12, V(30, 0, 0))]),
    "bracket": Part.makeBox(50, 30, 5).fuse(Part.makeBox(5, 30, 40)).removeSplitter().cut(Part.makeCylinder(4, 5, V(30, 15, 0))),
}

lines = []
for name, shape in samples.items():
    shape.exportStep(os.path.join(out, name + ".step"))
    shape.exportIges(os.path.join(out, name + ".igs"))
    shape.exportBrep(os.path.join(out, name + ".brep"))
    lines.append("%s %.4f %.4f %d %d" % (name, shape.Volume, shape.Area, len(shape.Solids), len(shape.Faces)))
open(os.path.join(out, "volumes.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
