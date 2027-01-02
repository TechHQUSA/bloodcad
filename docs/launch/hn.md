# Show HN: facts and draft

**Do not paste this text into Hacker News.** An AI wrote it. The HN guidelines say: "Please don't put generated text in HN posts." They ask the same for comments, also for text that an AI only edited. Use this page as a fact sheet. Write the post and each answer in your own words.

**Do not post before people can try the program.** A Show HN needs something that people can run on their computer. A web page alone is against the Show HN rules. Link to the source or the download.

Read both pages first: <https://news.ycombinator.com/showhn.html> and <https://news.ycombinator.com/newsguidelines.html> (read on 27 December 2026).

`[...]` and `[owner]` mark what only you know. The numbers were recounted on 30 December 2026 from the current main, and the fault count on 1 January 2027 when F23 closed (`docs/handoff/f23-live-evidence.md`); `docs/click-through.md` and `docs/exact-status.md` hold the runs behind them. `README.md` in this folder has the source line of each one.

## Title

```text
Show HN: BloodCAD – a CAD program with its own kernel, written in Blood
```

## First comment (draft)

<!-- first comment: start -->
I started this because [...].

BloodCAD is a pre-alpha CAD program for 3D printing. It has its own geometry kernel, without OpenCascade. It is written in Blood, a new language that is pre-alpha too and still changes between releases. It is a hobby experiment, not a product: expect faults and file formats that change. I have no connection with the Blood project; I only use the language. I direct AI coding agents (Claude), and they write the code. It is about 118,000 lines now, tests included.

You can sketch with constraints, extrude, revolve, loft and sweep. You drag an edge in to round it and out to chamfer it. There are Gridfinity bins, threads, a print check and a path tracer. It runs locally, without an account.

To check the work of the agents, a script drove 162 of the 164 commands, 2,544 runs in all. It found 63 faults; all 63 of them are fixed. The full list is in the repository: <https://github.com/TechHQUSA/bloodcad/blob/main/docs/click-through.md>.

Other limits: solids are triangle meshes inside. An exact NURBS kernel is at stage 1 of 6. A STEP file has exact flat faces and whole cylinders, but most other round faces go out as small flat ones. Only Macs with Apple silicon are tested. I want it to be fast on old computers, but I have no measurement from one yet.

Please send me files that break the import or the booleans. Tell me where the program confused you, and what is missing before you would make a real part with it.
<!-- first comment: end -->

## Ten likely questions

### 1. An AI wrote this. Is the code any good?

Claude agents wrote the code, the tests and the documents. There are 1,637 tests. The scripted pass covers 164 commands: the 154 of the command list and 10 more buttons. It found 63 faults: 4 blockers, 20 major, 39 minor — 63 are fixed now. No run crashed, and each body that a step made was closed. The pass has a gap: 385 of its 830 extra scripts have only general checks, so they do not see a wrong size.

`[owner]` Say how long it took before somebody asks. The git history shows 851 commits from 26 December 2026 to 30 December 2026. The commits name the Claude models. Say also what you read and tried yourself.

### 2. Why not OpenCascade?

An older version of this program used it, with a C++ engine and a viewer in Rust. The rewrite has its own kernel, and no C++ of its own. Triangle meshes are exact for flat parts, need little work on a slow computer, and are what a slicer reads. The price is clear: curved faces stay triangles until the exact kernel is ready.

`[owner]` Add your own reason for this decision.

### 3. Why such a young language?

`[owner]` This answer is yours. Facts that you can use:

- Blood compiles to native code. A function shows in its signature which errors it can return and which services it needs. Tests sit beside the code.
- The window toolkit comes with the language.
- The price: Blood promises no compatibility before version 1.0. BloodCAD is built with 0.0.23. Version 0.0.25 is out, and the move to it is not done.
- Version 0.0.23 cannot catch a fault while the program runs, so a fault closes BloodCAD. Unsaved work goes to a recovery file about 10 seconds after each change.

### 4. What is the licence?

GPL 3 (the owner confirmed it on 2026-12-28). Copies and changed versions must stay open under the same licence. The repository has the GPLv3 `LICENSE` file, and the README says GPL-3.0-or-later.

### 5. Can I use it for real parts?

You can try it for a small part that you can measure after the print. STL and 3MF files come back with the same volume, within 0.05 %. Do not use it for work that you cannot lose.

### 6. Linux? Windows?

Only macOS 15 or later on Apple silicon is tested. Linux is not tested, and the buttons take their icons from macOS. Windows is not planned for the first version, because the Windows support of Blood is experimental.

### 7. How good are the STEP files?

Flat faces, whole cylinders and rounds on straight edges are exact. Each other curved face goes out as many small flat faces. For a check, the program wrote 200 generated projects as STEP, BREP and IGES. FreeCAD read all 600 files as valid closed solids, with a volume within 1 % of the mesh. Import reads the same three formats and makes triangles, 0.02 mm from the round face by default.

### 8. You want it fast on old hardware. Where is the proof?

There is none yet, and the page says so. What exists is from one Apple M4: the example project with six steps rebuilds in 4.481 ms from an empty cache, median of five. One of six later runs took 9.07 ms, and the cause is not proven. The test of the frame time has not run yet.

Anybody with the source can repeat the rebuild test: `out/bloodcad_next --exact-check out/xc`.

### 9. Why this name?

`[owner]` This answer is yours. One fact: the program was named Bendwright before. Say also that BloodCAD is not an official part of the Blood project, if that is correct. The name can look official.

### 10. How robust is the kernel?

In the scripted pass, each body that a step made was closed. The booleans cut with a BSP tree and then repair the mesh. Round and Chamfer refuse an edge that they cannot do, and say why. Two faults that made a wrong shape — a Loft that ignored the holes in a section, and a revolve of less than 360 degrees that could start on the wrong side — are fixed. A very large model is refused for STEP, IGES and BREP.
