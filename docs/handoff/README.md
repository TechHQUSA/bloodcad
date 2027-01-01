# Takeover: how to continue BloodCAD (state of 2026-12-29)

Read this file, then `AGENTS.md`. All paths are from the repository root.

## 1. If a package is missing

On 2026-12-29 Blood's automatic cache prune removed 8 of the 10 packages. The owner fetched them again the same day. If a build says "cannot read safe package tree", run (the owner, by hand):

```bash
cd ~/"Documents/Coding projects/BloodCad" && PATH="$HOME/.blood/toolchains/v0.0.23:$PATH" blood pkg fetch
```

It downloads the packages of `package.lock` from github.com/anomalyco/blood. Then raise the prune limit, or it can happen again (fish shell):

```bash
set -Ux BLOOD_CACHE_MAX_GB 100
```

The limit works only in shells that have the variable. Plain `blood` on this Mac is 0.0.25; BloodCAD builds with 0.0.23 by path.

## 2. State

| Item | State |
|---|---|
| `main` | `25d8732`, on GitHub. 1518 tests passed, 62 of 63 faults fixed (program code of `d4a7839`) |
| Site | https://techhqusa.github.io/bloodcad/ from `site/index.html` |
| Remotes | `origin` (GitHub, public). The Forgejo mirror repository does not exist yet |
| Three finished branches | Local only, not in `main`: see section 3 |

**Fault in `main` that loses work:** a project with a mesh over 64 MB (about 1.2 million triangles) saves with no error and does not open. The files on disk are whole. Branch 2 repairs it.

## 3. Merge these three branches, in this order

| # | Branch | What it holds | Checked | Review |
|---|---|---|---|---|
| 1 | `handoff/1-window-loop` (`058b507`) | One frame for each turn: a moving view goes from 30 to 60 pictures per second | 1542 tests passed before the cache loss | No Blocker, no Major |
| 2 | `handoff/2-save-repair` (`f9408b5`) | The save fault above, limits for each kind of file entry, recovery-off warning | **Only its first two commits compiled.** Run brief A first | First commit reviewed; the later five are **not reviewed** |
| 3 | `handoff/3-minor-round-2` (`548bc23`) | Undo by one point in a sketch, path messages, small window | 1540 tests passed | No Blocker, no Major |

A trial merge (1, 2, 3) has no conflict in program code. Branch 3 gives two text conflicts: `docs/app-spec.md` and `docs/faults-after-batch-1.md`. Keep both sides.

Merge one branch, then run all checks. Push only when all pass.

```bash
git merge --no-ff handoff/1-window-loop
```

### Checks after each merge

```bash
export PATH="$HOME/.blood/toolchains/v0.0.23:$PATH"
blood check
blood test --timeout 240
blood lint | grep -c ': error'    # must be 0
blood build bw.main -o out/bloodcad_next --release
out/bloodcad_next --exact-check out/xc --old      # 0 failed
out/bloodcad_next --geo-check out/gc              # no FAIL line
python3 tools/check/pass/gen/mkfaults.py
tools/check/pass/run.sh faults --expect-gone 1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,47,48,49,50,51,52,53,54,55,56,57,58,59,60,61,62,63
tools/check/pass/run.sh --strict                  # 0 not explained
python3 -m unittest tools/check/pass/test_pass.py
sh tools/check/big.sh                             # after branch 2: 47 s, 3 GB memory, 1 GB disk
```

After a merge: `git push origin main`, then correct `site/index.html` (test count, line count; after branch 1 the frame rate at 473,344 triangles is 30 to 36 per second, not "about 25"), commit, push.

## 4. Use Hermes

One brief is one task. The wrapper makes a worktree and a branch `hermes/<id>`, and blocks pushes.

```bash
~/.claude/scripts/hermes-task.sh --repo ~/"Documents/Coding projects/BloodCad" --base handoff/2-save-repair --brief ~/"Documents/Coding projects/BloodCad/docs/handoff/briefs/A-save-repair-compile.md"
```

For another brief, change `--base` and the file name. Default model: "Swift Qwen4"; add `--model "Qwen4 34B A3B"` for the harder ones. Read the diff and run the checks yourself before a merge: the wrapper cannot do that.

| Brief | Task | `--base` | When |
|---|---|---|---|
| A | Make the save repair compile and pass | `handoff/2-save-repair` | First. Merge its result in place of branch 2 |
| B | Ask "Save changes?" when the recovery copy fails on close | `main` | After all three merges |
| C | Small faults from the last reviews | `main` | After all three merges |
| D | Pipe bend without a seam gets a wrong mesh | `main` | Any time after A |
| E | IGES faces of type 104 are left out | `main` | Any time after A |

## 5. Larger work (not for a small local model without a reviewer)

| Work | State | Read |
|---|---|---|
| Kernel stage 2 (exact solids) | Plan drafted; four reviews done; **not revised**; do not build from it yet | `docs/superpowers/specs/2026-12-28-exact-kernel-stage-2.md` and `kernel-stage-2-review.md` beside this file |
| GPU view on macOS | Design reviewed and revised; waits for the owner's own review and sign-off. Next build step: stage 0 | `docs/superpowers/specs/2026-12-28-gpu-view-design.md` |
| F23: buttons for assistive tools | In code, fixed for the proof buttons (Front, Print check and Commands are one node; every Quiet row is one node): branch `fix/F23-a11y-live-proof`. The live-window re-proof is now one command that names every button with a verdict (`tools/check/a11y-live-probe.sh <out-dir>`, fails loud on any unproven one): re-allow the assistive-access grant osascript lost after 30 Dec, then run it; the human-witnessed capture for what automation cannot reach is `docs/handoff/f23-live-evidence.md`. The 30 Dec Quiet diagnostic saw no app buttons at all in System Events — that part is in the `ui` package, which this project cannot fix. | `docs/click-through.md`; full trace: `docs/handoff/f23-axpress-trace.md` |

Roadmap from the owner, not designed yet: settings window, control styles and hotkeys, real pinch; touch pad direction; units in mm and inches; visible parametric design; a view cube that looks normal to a plane; mates and animation; maker tools (picture to gridfinity cutout, 3D scan mesh to solid, reverse engineering, bump mapping on meshes, supports as wedges); living hinges; reading Plasticity and Shapr3D files; STEP assembly export; `X_T` reader; pen and stylus, small fold phones, iPad 6 speed, other systems, maybe a web version; move to Blood 0.0.25.

## 6. Rules that stay

*   No cloud, accounts or telemetry in the program. Licence GPL-3.0.
*   BloodCAD has no connection with the Blood project. The site says pre-alpha.
*   The owner posts to Discord, Hacker News and social media. An assistant does not.
*   Never touch `~/.bloodcad` or the owner's documents. Never copy the owner's files into the repository.
*   Never `--record` or `--record-curves` without the owner. Do not edit `package.lock`.
*   `package.blood` may get one new `ffi` block, for the Metal file of the GPU view. Nothing else.
*   Never `rm -rf`. Remove single files by name.
*   One heavy command at a time. Wait while the 1-minute load is over 16. Stop under 3 GB free disk.
*   `out/bloodcad` is the owner's program. Workers build `out/bloodcad_next`.
