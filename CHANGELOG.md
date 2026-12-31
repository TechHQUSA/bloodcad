# Changelog

Every prebuilt set ships as a tagged release. Tags follow `vX.Y.Z` with `-preN` while the app is
pre-alpha; the manifest `Package.version` carries the base `X.Y.Z`. Each artifact consolidation
bumps `preN`; the first stable build drops the suffix.

## v0.1.0-pre1 - 2026-12-31

- macOS arm64 binary built from main 8eb23d7 (window suite 58/58).
- Linux x86_64 binary built natively from a89db79 (1612/1637; the 25 failures are the known
  renderer-less baseline set).
- Toolchain: Blood v0.0.23 pinned. SHA256SUMS.txt ships with the assets; verify before running.
