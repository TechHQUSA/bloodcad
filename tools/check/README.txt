Check scripts for the 3D export writers (package X1). Run them by hand from the project root.

  blood test -k "x3d writes the check files"      # writes out/x/NAME.glb|.step|.brep|.igs and out/x/expect.txt
  /Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python tools/check/check_gltf.py
  /Applications/FreeCAD-1.1.1.app/Contents/Resources/bin/freecadcmd tools/check/check_export.py

Each script prints one PASS or FAIL line per file. Look at the times of the files in out/x before you trust
a result. If the test did not write them again, run it with BLOOD_NO_VERDICT_CACHE=1.
The files take about 20 MB (the sphere is the largest); out/ is not in git.

App-target gate: run `sh tools/check/app-build.sh` before every push. `blood test` loads the
*_tests.blood files but not the app target, so an unbound name inside src/app/*.blood fails the
push check while the suite stays green (main sat red for days after e21e6bf; card t_ded700e5).
