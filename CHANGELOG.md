# Changelog

Every prebuilt set ships as a tagged release. Tags follow `vX.Y.Z` with `-preN` while the app is
pre-alpha; the manifest `Package.version` carries the base `X.Y.Z`. Each artifact consolidation
bumps `preN`; the first stable build drops the suffix.

## v0.1.0-pre2 - 2026-12-31

### Features

- Visible parametric design: parameters table, named dimensions, driven marks; dimension names
  join the step hash and the sketch identity.
- Maker wave: supports as fins or wedges under overhangs; living hinges and print-in-place piano
  hinge; texture skins and mesh bump mapping; scan mesh to solid; electronics enclosures; cable
  and wire routing with bend radius and sag; picture-to-Gridfinity cutouts from a photo.
- Animation studio: key frames on mate values, camera and visibility, exploded view, turntable,
  and film export through Photo mode.
- IGES reader: conic arcs (entity type 104) as exact ellipses; import reads placed parts — solid
  instances and assemblies put their geometry where the file says.
- Settings window, pinch zoom setting, and user-set hotkeys (roadmap 1/4).
- Quiet layout refinement: only what can run shows, the running tool's group opens by itself,
  chrome leaves the bars; top bar gains Save, Import, Export and a tab per other model.
- Budget: iPad 6 memory and speed budget with --budget-check.

### Fixes

- Shell GPU: chip calls gated by target so bw.main links on Linux.
- rt_bvh: quick-test slack built once per triangle, read as four numbers per leaf.

### Chore

- Release hygiene: changelog, tag-driven release workflow, release and merge rules.
- Prebuilt pack: Linux x86_64 binary added, SHA256SUMS reconciled, README table; macOS arm64
  binaries refreshed from main.
- Docs: mates for assemblies (six kinds on face and edge references) and the assembly group node.
- Icons read as pictures off macOS; README says so.
- Site and launch texts: owner-approved updates — prerelease binaries, stage 2 status, agents
  Claude and Qwen4, PR welcome, test count 1,754.

## v0.1.0-pre1 - 2026-12-31

- macOS arm64 binary built from main 8eb23d7 (window suite 58/58).
- Linux x86_64 binary built natively from a89db79 (1612/1637; the 25 failures are the known
  renderer-less baseline set).
- Toolchain: Blood v0.0.23 pinned. SHA256SUMS.txt ships with the assets; verify before running.
