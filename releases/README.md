# Prebuilt artifacts

Verify downloads with `sha256sum -c SHA256SUMS.txt` from this directory.

| OS | Arch | Toolchain | Date | Tests passed | Binary sha256 |
|---|---|---|---|---|---|
| macOS | arm64 | v0.0.23 | 2026-12-30 | window suite 58/58 (`blood test -k window`) | `871a78f9…e6b` |
| Linux | x86_64 | v0.0.23 | 2026-12-30 | 1612/1637; 25 fails = known renderer-less baseline set | `9b47cf76…d00d` |

Provenance: macOS built on the Mac from main 8eb23d7 (card t_5566201b, commit dbb2962);
Linux built natively on forge from origin/main a89db79 with `BLOOD_CC` clang-shim dropping
`-fno-gnu-inline-asm` (card t_601d86bd, commit ced8b76). Intel macOS slice dropped:
toolchain 0.0.23/0.0.25 ship only an arm64 std archive (finding on t_5566201b).

## Release and merge rules (owner authority 31 Dec 2026)

- One tag per artifact set: `vX.Y.Z(-preN)`; pushing the tag publishes the release with the
  binaries above via `.github/workflows/release.yml`. Keep CHANGELOG.md in step.
- Merges to main wait for review pass plus CI green (Pages workflow on the branch) plus the
  worker suite evidence in the card comments. Post a release only from a tag that passed both.
