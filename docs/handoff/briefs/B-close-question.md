# Ask before a close when the recovery copy fails

Read `AGENTS.md` and `~/.claude/skills/blood/SKILL.md` first. Blood is a new language: do not guess its syntax.
Use `export PATH="$HOME/.blood/toolchains/v0.0.23:$PATH"`. One heavy command at a time. Do not run `blood pkg` or `blood cache`.
Do not edit `package.blood` or `package.lock`. Build only `out/bloodcad_next`. Never `rm -rf`. Never `--record`.
If a command says a package tree is missing, stop and report it.

The function `shell_may_close(mut s) -> bool` exists (`src/app/shell.blood` or `shell_files.blood`). `shell_live` does not call it. Without the call, a close can lose unsaved work when the recovery copy cannot be written.

Replace the lines in `shell_live` that end the loop when the window closes with:

```
        if !open {
            if bench.on { break }
            // shell_may_close writes the journal: no thread may write.
            if shell_writer_end(mut l.writer, mut s, true) { shell_recovery_delete(l.recovery) }
            open = !shell_may_close(mut s)
            if !open { break }
            shell_sync(mut s)
            w.invalidate()
        }
        shell_turn(mut l, mut s, mut w, mut sh, false)
        if s.leave || (bench.on && !tub_turn(mut bench, mut s, w, sh)) { break }
```

Keep the `shell_leave` that honours `s.leave`: discarded work must not be written again. Add a test that fails without the call.
Done when: check ok, all tests pass. Report that no live window was tried.
