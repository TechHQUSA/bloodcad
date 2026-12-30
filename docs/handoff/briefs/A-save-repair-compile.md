# Make the save repair compile and pass

Read `AGENTS.md` and `~/.claude/skills/blood/SKILL.md` first. Blood is a new language: do not guess its syntax.
Use `export PATH="$HOME/.blood/toolchains/v0.0.23:$PATH"`. One heavy command at a time. Do not run `blood pkg` or `blood cache`.
Do not edit `package.blood` or `package.lock`. Build only `out/bloodcad_next`. Never `rm -rf`. Never `--record`.
If a command says a package tree is missing, stop and report it.

This branch repairs a fault: projects with a large mesh could not be opened. Four of its last commits were never compiled in the project (`e9984d4`, `c06e94c`, `2cc61f3`, `f9408b5`), and one change of `4d47fb3` (`shell_writer_run`).

Do: `blood check`; fix compile errors with the smallest change. Then `blood test --timeout 240 -k b2`, `-k recovery`, `-k most:`, then the whole suite, `blood lint`, `sh tools/check/big.sh`.
Do not weaken a test. If a test fails because the program is wrong, fix the program. Read each commit message with `git log 25d8732..HEAD`.
Done when: check ok, all tests pass, lint 0 errors, big.sh exit 0. One commit for each fix.
