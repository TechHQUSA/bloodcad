# Pipe bend without a seam gets a wrong mesh

Read `AGENTS.md` and `~/.claude/skills/blood/SKILL.md` first. Blood is a new language: do not guess its syntax.
Use `export PATH="$HOME/.blood/toolchains/v0.0.23:$PATH"`. One heavy command at a time. Do not run `blood pkg` or `blood cache`.
Do not edit `package.blood` or `package.lock`. Build only `out/bloodcad_next`. Never `rm -rf`. Never `--record`.
If a command says a package tree is missing, stop and report it.

A ring (torus) face whose rims go around the tube, from a STEP, IGES or BREP file, gets a wrong mesh with no error: at 350 degrees the volume is 274 instead of 9595 mm3 and `problem()` is "".
Read row D49 and appendix A.7 of `docs/superpowers/specs/2026-12-28-exact-kernel-stage-2.md`. The mesher is `src/kernel/brl_tess.blood`.
Write the failing test first with a model built in memory. Fix the mesh, or refuse with a note. A wrong body must never pass in silence. `--exact-check out/xc --old` must stay at 0 failed.
