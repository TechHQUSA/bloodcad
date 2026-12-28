# Road map

The order the owner set on 2026-12-28. Details are in `docs/faults-after-batch-1.md` (requests and open faults) and `docs/ideas-from-bendwright.md` (ideas with the owner's words).

## 1. First cut (in work)
- Small wins: a number in a drag, a sketch turns the view, smooth camera, arrow keys in number fields.
- Quiet layout: stage 1, the speed gate, stage 2 behind a setting. Rules for stage 2: controls large enough for a finger, no command needs a key, panels reflow at a narrow width. Proposed for stage 2: a Parameters table and a step list that reads as a feature tree.
- A faster photo mode.
- STEP assemblies come in placed.
- In the first cut (owner, 2026-12-28): touch pad direction and pinch to zoom; a title and hint for the named-values row.

## 2. Public repository
GPL 3 (decided). A clean history, Forgejo canonical and GitHub mirror, a licence line on the site.

## 3. Sharing
The site, the HN post, the social post, the Discord pictures in the Blood theme. The owner posts.

## 4. After the sharing
- **First: the GPU view on macOS** (owner, 2026-12-28: "Yes, GPU view first", with the new `ffi` block in `package.blood`). A Metal file of our own behind Blood's FFI, shown through `ui.Window.bind_external`. The software renderer stays as the fallback and as the byte-exact reference. Then Photo mode on the GPU.
- Settings window; control styles (touch pad, pinch, two-finger slide); hotkeys the user can set.
- Visible parametric design: dimensions with names, a mark on a driven field, where a name is used, a clear message when a change breaks a later step.
- A view cube that looks Normal to a plane or face.
- A group node for assemblies; then mates as in Onshape; then the animation studio.
- Maker tools: living hinges, snap fits, insert holes, dovetails; picture to Gridfinity cutouts; supports as fins or wedges with a paint mode; texture skins; scan mesh to solid and reverse engineering; cables and wires; enclosures for electronics.
- The open faults of the fault document, the placed-body family first.
- Kernel stage 2 (the exact body model) and the later kernel stages.

## 5. Files to read
- **Plasticity and Shapr3D files** (owner, 2026-12-28). To check before any work: both programs are understood to use the Parasolid kernel and to keep their own project formats (`.plasticity`, `.shapr`) closed and undocumented. If that holds, the workable route is the Parasolid text format `X_T`, which both can export, and which carries exact surfaces. A reader for `X_T` would land on `BrlModel` like the STEP reader. Reading the native project files directly would mean reverse engineering a closed format: possible in principle, fragile with every new version, and to be weighed against the licence terms of those programs.
- IGES files with copied parts (the fault found with the STEP assembly work).
- STEP export of assemblies with their structure and names.

## 6. Other systems
Linux build; touch and pen input on the Mac first; iPad build (the iPad 6 as the speed and memory target: 2 GB, no second process); a web build as the "try it" page (one thread); fold phones; Windows when the language marks it stable; move to Blood 0.0.25 with the owner.

## GPU drawing (study of 2026-12-28)

A read-only study with a test program on an Apple M4, Blood 0.0.23 and 0.0.25.
- The `gpu` package of the language has no backend in either version (only a simulator), and `shader` runs on the processor.
- The window package has a hook that takes a Metal texture from the program (`ui.Window.bind_external`), on macOS. The iOS and web hosts have no such slot yet.
- A small Objective-C file behind Blood's FFI drew 500 000 triangles with depth, colour and an id target in 1.6 ms at 1280x800, and one path-trace pass at 1560x1460 in 6.9 ms (the software tracer: 353 ms). The test drew flat shading and a simple light only, and the hook into a real window was read in the source, not run.
- Expected in the program: the view 10 to 25 times faster on a large model; Photo mode 10 to 30 times.
- The software renderer stays: the fallback, and the byte-exact reference for the picture checks.
- Work: the view on macOS 8 to 12 worker-days; Photo mode on macOS 6 to 10; Linux and Windows need their own backends.
- Decided by the owner on 2026-12-28: the GPU view is the first item after the first cut, and `package.blood` gets the one new `ffi` block for the Metal file (an exception to house rule 6, for this block only). The goal "No GPU requirement for the viewport" is kept by the fallback.
