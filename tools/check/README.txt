Check scripts for the 3D export writers (package X1). Run them by hand from the project root.

  blood test -k "x3d writes the check files"      # writes out/x/NAME.glb|.step|.brep|.igs and out/x/expect.txt
  /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/check/check_gltf.py
  /Applications/FreeCAD-1.1.1.app/Contents/Resources/bin/freecadcmd tools/check/check_export.py

Each script prints one PASS or FAIL line per file. `blood test` does not run a test again when it passed
before and nothing changed, so look at the times of the files in out/x.
