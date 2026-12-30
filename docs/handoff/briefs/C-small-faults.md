# Small faults from the last reviews

Read `AGENTS.md` and `~/.claude/skills/blood/SKILL.md` first. Blood is a new language: do not guess its syntax.
Use `export PATH="$HOME/.blood/toolchains/v0.0.23:$PATH"`. One heavy command at a time. Do not run `blood pkg` or `blood cache`.
Do not edit `package.blood` or `package.lock`. Build only `out/bloodcad_next`. Never `rm -rf`. Never `--record`.
If a command says a package tree is missing, stop and report it.

One commit and one test for each. The test fails first.
1. `shell_short_path` (`src/app/shell.blood`): any long word with two "/" is cut as a path, so a formula or URL in an error can read wrong. Shorten only from the first word that starts with "/".
2. Same place: a file name wider than the line loses its end. Cut the middle of the name.
3. `src/app/ses_sketch.blood`: a tool change or Esc drops undone line points with no message. Add a message.
4. `geo_dragging` (`src/app/geo_link.blood`) counts any pointer press as a drag, so an orbit press waits for a heavy answer. Exempt only a value drag.
5. The retry of a lost frame runs every 0.5 s and can block 1 s. Back off to 5 s.
6. `tools/check/pass/change.txt`: an exact size check became a relation check. Make it exact again for both window sizes.
