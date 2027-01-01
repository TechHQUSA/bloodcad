# Changelog

Every prebuilt set ships as a tagged release. Tags follow `vX.Y.Z` with `-preN` while the app is
pre-alpha; the manifest `Package.version` carries the base `X.Y.Z`. Each artifact consolidation
bumps `preN`; the first stable build drops the suffix.

## v0.1.0-pre3 - 2027-01-01

- First release built by the fixed two-OS matrix workflow: distinct assets
  `bloodcad-macos-arm64` and `bloodcad-linux-x86_64`, SHA256SUMS computed from the
  built artifacts. Supersedes the v0.1.0-pre2 asset set, which the tag-time run
  republished from committed files instead of building.
- Content since pre1: the 31 Dec green wave merged in four lanes (IO/import,
  shell/UI/settings, maker/print tools, platform builds), including the Quiet UI
  sidebar pass 2 (darker sheet, muted sheen, icons-only rail), visible parametric
  tips, animation studio, scan-to-solid, Gridfinity picture cutouts, enclosure,
  hinge, cables, supports and texture work; IGES reader expanded.
- Toolchain: Blood v0.0.23 pinned. Verify with SHA256SUMS.txt before running.

## v0.1.0-pre1 - 2026-12-31

- macOS arm64 binary built from main 8eb23d7 (window suite 58/58).
- Linux x86_64 binary built natively from a89db79 (1612/1637; the 25 failures are the known
  renderer-less baseline set).
- Toolchain: Blood v0.0.23 pinned. SHA256SUMS.txt ships with the assets; verify before running.
