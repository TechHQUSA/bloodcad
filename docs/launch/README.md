# Launch material

Nothing in this folder is published. Look at the page first:

```sh
open site/index.html
```

The page also works with the network off. To see it as a web server sends it, run this line and open <http://127.0.0.1:8000>. `Ctrl+C` stops it.

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory site
```

## What is ready

| File | What it is |
|---|---|
| `site/index.html`, `site/style.css` | The page. It has no script and no web font, and it loads nothing from other sites. |
| `site/img/` | 11 pictures. The program made all of them. |
| `docs/launch/hn.md` | Show HN: a title, a draft of the first comment, ten likely questions with facts. |
| `docs/launch/social.md` | One short post, a thread of five posts, one long post. Each names its picture. |
| `docs/launch/pictures.sh` | Makes all pictures again. About 6 minutes. |

## What you fill in

| Where | What |
|---|---|
| `<!-- LINK -->` in `site/index.html` | The link to the source, as a button: `<a class="btn main" href="https://...">Open the source</a>` |
| "Not released yet", "not public yet" and "Source release: soon" in `site/index.html` and `social.md` | New words on the day of the release. As they are, the posts fit only a first announcement before it. |
| `[...]` in `hn.md` | Why you started, and the link to the fault list. |
| `[owner]` in `hn.md` | Your answers to questions 1, 2, 3, 4 and 9. |
| `[link]` in `social.md` | The link to the page or to the source. |

This line finds every one of them:

```sh
grep -nE '<!-- LINK|\[(\.\.\.|owner|link)\]|elease: soon|(released|public) yet' site/index.html docs/launch/hn.md docs/launch/social.md
```

## What you decide

1. **The licence.** Decided by the owner on 2026-12-28: GPL 3 ("Copies and changed versions must stay open under the same licence"). `LICENSE` is the GPLv3 text, and `README.md` says GPL-3.0-or-later. The page and the posts say nothing about it yet.
2. **The history.** It shows 271 commits in about 29 hours, one author name, and Claude models in the commit messages. Readers will see this, so say it first. Commit `448bddf` holds a compiled Python file with the path of a home folder. The file is gone, but the history keeps it. You can publish the history as it is, or start the public repository with one new commit.
3. **The name.** It contains the name of the language, so it can look like an official Blood project. The owner decided on 2026-12-27: the page and the posts say "pre-alpha software on a pre-alpha language", "hobby project, not a product" and "no connection of any kind with the Blood project" (owner, 2026-12-27: "We also are not associated with blood in any shape"); the name can change if the Blood project objects. Hosting: free GitHub Pages, no domain. **Neutral look for everything public (owner, 2026-12-27):** pictures and the film use the theme Slate, not Blood; the Blood theme stays an option inside the program. Still to do with the picture remake after the Quiet layout: the page colours in `site/style.css` (red on black today), the logo drop, the Photo mode studio (`--studio blood` in `pictures.sh`), and the 11 pictures in `site/img`, which still show the Blood theme.
4. **FreeCAD.** `hn.md` names it one time, as the program that read the exported files in a test. It is not a comparison. Delete the sentence if you do not want it there.
5. **The address of the page.** A preview picture for links (`og:image`) needs a full address, so the page has none yet.

## Checklist

The program:

- [x] Fix F1 to F4 in `docs/click-through.md`. They lose work or make a wrong shape without a message. (Fixed, 2026-12-28.)
- [x] Run the command pass again (`tools/check/pass/`) and write the new counts in `docs/click-through.md`. (2026-12-28. After a later change of the program, run it again.)
- [x] Finish the new window layout. All pictures of the window show the old one. (Done, 2026-12-30: the Quiet layout is in, and the pictures now show it.)

The material:

- [x] Make the pictures again with `docs/launch/pictures.sh`, and look at each one. The crops fit the old layout, so change their numbers in the script. (Done, 2026-12-30: all eleven remade for the Quiet layout, crops retuned in the script, each picture looked at.)
- [ ] Change the numbers in the next table. Take the fixed faults out of "Does not work yet" on the page, out of the answers in `hn.md` and out of `social.md`.
- [ ] Read each text, and change it until it is yours. An AI wrote all of it.
- [ ] Open the page in Safari, Firefox and Chrome, and on a phone.

The release, in this order:

- [x] Choose the licence: GPL 3 (2026-12-28).
- [x] Make the source public, `docs/click-through.md` included. The page promises that list. (Public, verified 2026-12-30: the repository and the list answer.)
- [x] Fill in the link, and change each text that says "not yet" or "soon". (2026-12-30: the link is the page, https://techhqusa.github.io/bloodcad/ ; the fault list links to the repository.)
- [ ] Put the page online, then post.
- [ ] Hacker News last. Its rules do not allow generated or AI-edited text, and a Show HN needs something that people can run. Write the post and each answer yourself.

## Numbers that go out of date

This line finds each place. Do not trust an old number after a code change.

```sh
grep -nE '79,|838|13 constraints|150 commands|8 printers|\b(36|63|71|158|160|271|399)\b|num">[0-9]|2,382|0\.0\.2|[0-9] ms|[Ss]tage [12]|six stages|3,328|5\.5 mm|120 passes' site/index.html docs/launch/hn.md docs/launch/social.md
```

| Number | New value from |
|---|---|
| 63 faults (4, 20, 39), 36 commands without a fault, 158 of 160, 2,382 runs, 71 commands in eight views, 399 of 693 | `docs/click-through.md`. The page also has one small square for each fault (`grid63`). |
| 79,160 lines | `find src -name '*.blood' -print0 \| xargs -0 cat \| wc -l` |
| 838 tests | `grep -rhE --include='*.blood' '^[[:space:]]*test "' src \| wc -l` |
| 150 commands, 13 constraints | `ses_command_table()` in `src/app/ses_cmds.blood`: 139 single rows, and one loop that adds 11 |
| Speed table | `docs/exact-status.md` |
| Stage 1 of 6 | The stage table in the design of the exact kernel |
| Blood 0.0.23 | `AGENTS.md`, section Commands |
| 3,328 mm², 5.5 mm | The `.jsonl` files that `pictures.sh` leaves in `out/launch` |
| 271 commits | `git rev-list --count HEAD` |

The colours of the page are the Blood theme of today. The layout design gives that theme new colours after its stage 2. Then change the variables at the top of `site/style.css`, and the two colours in the head of `site/index.html`.

## Where each claim comes from

Line numbers are from commit `a61d0a4`. To read one: `git show a61d0a4:README.md | sed -n 8p`. The numbers of the command pass on the page and in the posts (63 faults, 36, 158 of 160, 2,382, 71, 399 of 693) are those of the first pass, so read `docs/click-through.md` in that commit too. The file of today has the numbers of the last run.

Short names: **layout** is `docs/superpowers/specs/2026-12-27-quiet-layout-design.md`, **exact** is `docs/superpowers/specs/2026-12-27-exact-kernel-design.md`, **first** is `docs/superpowers/specs/2026-12-26-bendwright-blood-design.md`.

| Claim | Source |
|---|---|
| Written from scratch in Blood. An older program used C++, OpenCascade and Rust. | first:9-11, first:16 |
| No cloud, no account, no telemetry | `README.md:8`, first:38 |
| Tested only on macOS 15 or later with Apple silicon. Linux not tested, Windows not planned. | `README.md:15`, first:34 |
| A tool builds the real part while you set it up | `docs/app-spec.md:61`. After a slow step (more than 60 ms) a drag shows lines first: `docs/app-spec.md:65` |
| 13 constraints | `src/app/ses_cmds.blood:72-74` |
| Lines, arcs, slots, text, splines, SVG and DXF in a sketch | `README.md:63-64`, `src/app/ses_cmds.blood:61-62`, `src/app/ses_cmds.blood:71`, `src/app/ses_cmds.blood:75` |
| Click a size to change it | `src/app/ses_sketch.blood:846` |
| Drag an edge in to round it, out to chamfer it | `src/app/ses_core.blood:410` |
| 3D curves, through points, bridges with the same direction and curvature | `src/doc/doc.blood:294-299`, `README.md:65` |
| 150 commands; the keys B, E and P | `src/app/ses_cmds.blood:20`, `src/app/ses_cmds.blood:24`, `src/app/ses_cmds.blood:29`, `src/app/ses_cmds.blood:31` |
| `Space` and `⌘K` open the list | `README.md:50` |
| Extrude, revolve, loft, sweep and the other solid tools | `README.md:62-68` |
| Steps, values and formulas | `README.md:33-34` |
| Opens STEP, IGES, BREP, STL, 3MF; for sketches SVG, DXF, airfoils | `src/app/shell.blood:2507` |
| Writes nine formats | `src/app/ses_export.blood:10-18` |
| Command line | `README.md:76-81` |
| Photo mode: three studios, four finishes, layer lines | `src/render/rt.blood:23-24`, `src/app/ses_cmds.blood:161` |
| 120 passes; the bolt and the nut are M10 | `docs/launch/pictures.sh` |
| Solids are triangle meshes that know their faces | first:45, `README.md:126` |
| Each solid of a step was closed, and no run crashed | `docs/click-through.md:27` |
| Six stages, stage 1 done | exact:352-366, `docs/exact-status.md:75-77`. What stage 1 does not have: `docs/exact-status.md:128-137` |
| What is exact in STEP, IGES and BREP files | `README.md:126-129` |
| Blood 0.0.23, native code, changes between releases | `README.md:15`, and the Blood documentation ("no back-compat before 1.0") |
| Window toolkit, zip and image code come with Blood | `package.blood:5` |
| The two pieces of code | `src/kernel/nurbs.blood:50-57`, `src/kernel/csg.blood:1036-1048` |
| Print check: what it covers, and that it is not a slicer | `README.md:70`, `README.md:140` |
| 8 printers, 6 materials | `src/maker/printcheck.blood:48`, `src/maker/printcheck.blood:65` |
| Lay flat | `docs/app-spec.md:93` |
| Gridfinity options, pockets for tools | `src/doc/doc.blood:317`, `src/app/ses_panel.blood:310` |
| M2 to M12, hole types, fit clearance | `src/maker/fasteners.blood:40`, `README.md:66-69` |
| Times to rebuild a project | `docs/exact-status.md:31-40`, the slow run in `docs/exact-status.md:105-110`. The document does not name the computer. The page says Apple M4, because the repository was only ever on this Mac. Confirm that. |
| The processor draws the view, and only when something changes | `README.md:5` |
| No old computer has been tested | layout:52 |
| 63 faults, 36 commands without a fault | `docs/click-through.md:11-21` |
| 158 of 160 commands, 2,382 runs | `docs/click-through.md:163-164`. The 160 are the 150 of the command list and 10 buttons outside it, such as Draw pockets and Recover. |
| 71 commands in eight views | `docs/click-through.md:169-170` |
| 399 of 693 extra scripts have only general checks | `docs/click-through.md:172` |
| All 63 faults are fixed | The section "Result" of `docs/click-through.md`, the file of today: 62 of them by a script in a run, and F23 by a live-window proof (`docs/handoff/f23-live-evidence.md`) |
| "Does not work yet": screen readers can press only one button | F23 in `docs/click-through.md`: in code three old-layout buttons are now one node with a name — Front, Print check and Commands (`src/app/btn.blood`, branch `fix/F23-a11y-live-proof`) — and every Quiet button is one node. A live-window press now has a scripted proof: `bash tools/check/a11y-live-probe.sh <out-dir>` on the Mac presses every AXButton of a real window and fails loud on any unproven one (it needs assistive access for osascript; guide and human-witness checklist: `docs/handoff/f23-live-evidence.md`). Regenerating the fault table belongs to the docs card. |
| "Does not work yet": slow with more than 500,000 triangles | The processor draws the view: `README.md:5`. No measurement in this repository gives the number. |
| "Does not work yet": STEP export of an assembly, a settings window | `docs/roadmap.md`, parts 4 and 5, the file of today |
| Same volume within 0.05 % after save and open | `docs/click-through.md:29` |
| FreeCAD read 600 files, volume within 1 % | `docs/exact-status.md:25-26` |
| A fault closes the program; recovery file | first:48, `README.md:135` |
| Built by one person who directs Claude agents | The commit messages, and your own words |

## Left out, because nothing proves it

- That it is fast on old hardware. The page says it is the goal, and that no old computer was tested.
- The time of a frame. layout:666-668 has 10.6 ms, and 41.8 ms on the slow cores, from scripted traces without a window. The speed gate with `--bench` has not run yet. Use its numbers when it has.
- That every command ran in eight views. It was 71 commands.
- That the fault list is open today. It will be public with the source.
- That STEP files are exact in general, or that OBJ files can be opened. OBJ can only be written.
- That Photo mode stops when the noise is low. Commit `a61d0a4` does not have this yet. Add it when it is there.
- Any comparison with another CAD program.

## What was checked on the page

- Chromium at seven widths from 360 to 1920 pixels, from the file and from a server, with the network off: no sideways scroll, no missing picture, no request to another site.
- Firefox and WebKit at 1440 pixels, without a window: all pictures and the same layout.
- Contrast: the lowest text value is 4.8 : 1 (AA needs 4.5). Tab order, the focus ring and reduced motion work.
- Layout shift while the page loads and scrolls: 0 at 390, 768 and 1440 pixels.
- Not checked: a real phone, a Safari window, a screen reader.

## Post for the Blood Discord (owner asked, 2026-12-27)

When the Quiet layout is done (stage 2 accepted by the owner), make these two things and tell the owner:

1. **A screenshot of the program in the Blood theme** with the Quiet layout, as a PNG in `out/discord/` (not in git). Use the demo project or a nicer part, 1440x900 points, real program, no retouching. Make also one Photo mode render of the same part.
2. **A short post draft** in `docs/launch/discord.md`: what it is, that it is pre-alpha software on a pre-alpha language, a hobby project with no connection to the Blood project, what works, and the question whether the name is acceptable to them. No personal story and no place for the owner's own words: the owner said on 2026-12-27 that it was vibecoded ("no sweat off my brow"), so the post says plainly that AI agents wrote the code.

The owner posts it. Claude does not post in any Discord. This is the one public place where the Blood theme is right: the readers are the Blood community. Everything else public stays in the neutral theme Slate.
