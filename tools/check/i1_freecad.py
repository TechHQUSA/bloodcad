# FreeCAD side of the 2D file check. Run by tools/check/i1_2d.sh:
#   BW_I1_DIR=out/i1 freecadcmd tools/check/i1_freecad.py
# 1. Reads ours.dxf (written by Bendwright) and reports the area of its closed outlines.
# 2. Writes freecad.dxf with shapes of FreeCAD's own (lines, a circle, an ellipse, a spline).
# The numbers go to freecad.txt.
import os

import FreeCAD
import Part
import importDXF

OUT = os.environ.get("BW_I1_DIR", "out/i1")
V = FreeCAD.Vector
report = []


def closed_wires(doc):
    """All closed wires of a document, from the edges of every object."""
    edges = []
    for obj in doc.Objects:
        if hasattr(obj, "Shape") and not obj.Shape.isNull():
            edges.extend(obj.Shape.Edges)
    wires = []
    for group in Part.sortEdges(edges):
        wire = Part.Wire(group)
        if wire.isClosed():
            wires.append(wire)
    return wires, len(edges)


def net_area(wires):
    """Area of the material: a wire inside an odd number of other wires is a hole."""
    faces = [Part.Face(w) for w in wires]
    total = 0.0
    for i, face in enumerate(faces):
        point = wires[i].Vertexes[0].Point
        depth = 0
        for j, other in enumerate(faces):
            if j != i and other.Area > face.Area and other.isInside(point, 1e-6, True):
                depth += 1
        total += face.Area if depth % 2 == 0 else -face.Area
    return total


# 1. The DXF that Bendwright wrote.
doc = FreeCAD.newDocument("ours")
importDXF.insert(os.path.join(OUT, "ours.dxf"), "ours")
doc.recompute()
wires, count = closed_wires(doc)
report.append("freecad reads ours.dxf: %d objects, %d edges, %d closed outlines, area %.4f"
              % (len(doc.Objects), count, len(wires), net_area(wires)))

# 2. A DXF from FreeCAD: a plate with a round hole, an ellipse and a closed spline beside it.
own = FreeCAD.newDocument("own")
plate = Part.makePolygon([V(0, 0, 0), V(80, 0, 0), V(80, 50, 0), V(0, 50, 0), V(0, 0, 0)])
hole = Part.Wire([Part.Circle(V(25, 25, 0), V(0, 0, 1), 10).toShape()])
ellipse = Part.Wire([Part.Ellipse(V(110, 20, 0), 15, 8).toShape()])
spline = Part.BSplineCurve()
spline.interpolate([V(95, 45, 0), V(110, 40, 0), V(125, 48, 0), V(120, 62, 0), V(104, 64, 0)], PeriodicFlag=True)
blob = Part.Wire([spline.toShape()])
shapes = [("Plate", plate), ("Hole", hole), ("Ellipse", ellipse), ("Blob", blob)]
objects = []
for name, shape in shapes:
    obj = own.addObject("Part::Feature", name)
    obj.Shape = shape
    objects.append(obj)
own.recompute()
# FreeCAD writes ellipses and splines as coarse polylines unless this setting is off. The script
# turns it off for the export and then puts the user's value back.
prefs = FreeCAD.ParamGet("User parameter:BaseApp/Preferences/Mod/Draft")
had = prefs.GetBool("DiscretizeEllipses", True)
prefs.SetBool("DiscretizeEllipses", False)
try:
    importDXF.export(objects, os.path.join(OUT, "freecad.dxf"))
finally:
    prefs.SetBool("DiscretizeEllipses", had)
areas = dict((name, Part.Face(shape).Area) for name, shape in shapes)
expect = areas["Plate"] - areas["Hole"] + areas["Ellipse"] + areas["Blob"]
report.append("freecad writes freecad.dxf: plate %.4f, hole %.4f, ellipse %.4f, blob %.4f, area %.4f"
              % (areas["Plate"], areas["Hole"], areas["Ellipse"], areas["Blob"], expect))

with open(os.path.join(OUT, "freecad.txt"), "w") as f:
    f.write("\n".join(report) + "\n")
print("\n".join(report))
