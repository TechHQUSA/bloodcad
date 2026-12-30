# IGES faces of type 104 are left out

Read `AGENTS.md` and `~/.claude/skills/blood/SKILL.md` first. Blood is a new language: do not guess its syntax.
Use `export PATH="$HOME/.blood/toolchains/v0.0.23:$PATH"`. One heavy command at a time. Do not run `blood pkg` or `blood cache`.
Do not edit `package.blood` or `package.lock`. Build only `out/bloodcad_next`. Never `rm -rf`. Never `--record`.
If a command says a package tree is missing, stop and report it.

The IGES reader in `src/io` does not know entity type 104 (conic arc), so a face that uses it is missing. Read row D50 of `docs/superpowers/specs/2026-12-28-exact-kernel-stage-2.md`.
Read type 104, or report the left-out face in the import notes as for other unknown kinds. Test first with a small IGES text made in the test.
