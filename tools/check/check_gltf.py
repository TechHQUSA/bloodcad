# Checks the glTF files of package X1 with Blender. It prints one PASS or FAIL line per file.
# Run from the project root, after `blood test -k "x3d writes the check files"`:
#   /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/check/check_gltf.py
# A file passes when Blender loads it and finds the same number of parts and triangles and the same box.
import os
import sys
import bpy
from mathutils import Vector

root = os.path.join(os.getcwd(), "out", "x")
bad = 0
for line in open(os.path.join(root, "expect.txt")).read().splitlines():
    w = line.split()
    name, parts, tris = w[0], int(w[2]), int(w[3])
    lo = [float(x) for x in w[6:9]]
    hi = [float(x) for x in w[9:12]]
    why = []
    try:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=os.path.join(root, name + ".glb"))
        objs = [o for o in bpy.data.objects if o.type == "MESH"]
        got = 0
        glo = [1e30] * 3
        ghi = [-1e30] * 3
        mats = set()
        for o in objs:
            o.data.calc_loop_triangles()
            got += len(o.data.loop_triangles)
            for m in o.data.materials:
                mats.add(m.name)
            for v in o.data.vertices:
                p = o.matrix_world @ Vector(v.co)
                for k in range(3):
                    glo[k] = min(glo[k], p[k] * 1000.0)
                    ghi[k] = max(ghi[k], p[k] * 1000.0)
        if len(objs) != parts:
            why.append("parts %d, expected %d" % (len(objs), parts))
        if len(mats) != parts:
            why.append("materials %d, expected %d" % (len(mats), parts))
        if got != tris:
            why.append("triangles %d, expected %d" % (got, tris))
        err = max(max(abs(glo[k] - lo[k]), abs(ghi[k] - hi[k])) for k in range(3))
        if err > 0.001:
            why.append("box differs by %.5f mm" % err)
        note = "parts %d, triangles %d, box error %.6f mm" % (len(objs), got, err)
    except Exception as e:
        why.append("error: %s" % e)
        note = ""
    if why:
        bad += 1
        print("FAIL glb %s: %s" % (name, "; ".join(why)))
    else:
        print("PASS glb %s: %s" % (name, note))
print("RESULT glb: %d failed" % bad)
if bad:
    sys.exit(1)
