# Working on BloodCAD

BloodCAD (named Bendwright before) is a maker CAD program written in Blood (v0.0.23). Read
`docs/superpowers/specs/2026-12-26-bendwright-blood-design.md` for the design.

## Before you write Blood

Blood is a new language. Do not guess its syntax from Rust. Read these first:

- `~/.claude/skills/blood/SKILL.md` (the cheat sheet and `std` signatures)
- `~/.claude/skills/blood/references/language.md` (the language)
- `~/.claude/skills/blood/references/traps.md` and `errors.md` (when a check fails)
- `src/kernel/geo.blood` and `src/kernel/mesh.blood` (house style, and the types you build on)

Find a `std` or package signature with grep, never by reading the whole file:
`grep -n 'fn std.text.' ~/.claude/skills/blood/std.sig` and
`grep -n '^fn zip\.' ~/.claude/skills/blood/pkg.sig`.
`blood show --docs NAME` prints one definition's docs. `blood guide std` prints the common ones.

## Commands

```sh
export PATH="$HOME/.blood/toolchains/v0.0.23:$PATH"   # the machine default is 0.0.25 since 2026-12-27; the project pins 0.0.23
blood test            # the inner loop: checks and runs tests
blood test -k words   # only tests whose name contains "words"
blood check           # at the end
blood build bw.main -o out/bloodcad --release
out/bloodcad --shot out/app.png --demo     # a picture of the app without a person
out/bloodcad_next --exact-check out/xc     # speed and curves against the baselines; --old checks the 200 old projects
# --record and --record-curves write the baselines again: do not run them without the owner
```

## House rules

1. **One namespace.** Every file starts with `namespace bw`. Blood has no imports and a child
   namespace cannot see its parent, so one namespace keeps names short.
2. **Unique names.** A package can declare a top-level name once, even if it is `priv`. Start
   every top-level name in your module with your module prefix (given in your brief), for
   example `stl_encode`, `priv fn stl_read_u32`. Methods on your own types (`Camera.orbit`) are fine.
   Some families have their own prefix: `FK_*`, `FOP_*` and `feat_*` (steps, in `doc.blood`), `CMD_*`
   (commands, in `session.blood`), `loop_*` and `pedge_*` (profiles, in `prim.blood`).
   The code keeps `bw` and the package name `bendwright` from the old name of the program.
   A project file is `.bloodcad` or the old `.bwproj`: ask `doc_is_project(path)`, never one ending.
3. **`pub` on everything other files use**, including struct fields.
4. Units are millimetres. World is Z-up. Geometry uses `f64`.
5. Tests go beside the code as `test "what it checks" { ... }` blocks.
6. Do not edit files outside your brief. Do not edit `package.blood`.
7. Never run `rm -rf`. Remove single files by name.

## Blood facts that cost time

- `let` is already mutable. `let mut` is an error.
- No `as` casts: `x.to_u64()`, `x.to_f64()`, `x.to_f32()`, `x.to_i64()`, `x.to_u8()`, `x.to_u32()`.
- No operator overloading: `a.add(b).scale(2.0)`, not `a + b`.
- Float math: `x.sqrt()`, `x.sin()`, `x.cos()`, `x.floor()`, `x.abs()`, `std.f64.atan2(y, x)`,
  `std.f64.pow(x, y)`. There is no unary minus problem, but `0.0 - x` is always safe.
- A bare number needs a type from its slot: `let x: f64 = 0.0`, `for i in 0..3u64`.
- Index with `u64`: `v[i]`. Out of range traps. `v.len()` has parentheses.
- `Vec`: `[]`, `Vec.filled<T>(n, x)`, `Vec.with_capacity<T>(n)`, `.push(x)`, `.pop()`, `.clear()`.
- `Map<u64, V>`: `Map.new()`, `.insert(k, v)`, `.lookup(k) -> Option<V>` (clones),
  `.get_view(k) -> Option<view V>`, `.contains(k)`, `.remove(k) -> Option<V>`.
- Options: `.Some(x)`, `.None`, `if o is .Some(v) { .. }`, `o ?? fallback`.
- Parameters borrow. Write `mut` or `move` at both the definition and the call: `f(mut x)`.
  A method call supplies the receiver's `mut` itself: `v.push(x)`.
- `copy` and `clone` are reserved method names. Every plain struct already has `.clone()`.
- Update one field of a `Copy` struct in a `Vec` by writing the whole element:
  `s.faces[i] = Face { feat, ..s.faces[i] }`.
- Strings: `"$name"` and `"${expr}"`. No `+` on strings; use `s.push(t)`.
- Errors: `fn f() -> T fails { MyError }`, `fail MyError { msg: "..." }`, `f()?`, `f() ?? default`.
  Tests infer their failures, so `?` works in a test.
- Files, clock, stdout are services: `needs { std.sys.Fs }` on the function, and
  `provide { std.sys.Host } { ... }` in `main` or `provide { std.sys.MemFs } { ... }` in a test.
- Integer `+ - *` trap on overflow. Use `@overflow(wrap)` on a hash function.
- Comments are `//` and `///` only.
- One statement per line. No `;`.
- `Vec.pop()`, `.remove(i)`, `.remove_copy(i)`, `.insert(i, x)` can fail (`std.NotFound`): write `v.pop() ?? fallback`.
- `let x = 0.0` can be refused as `untyped_literal` when its first use is a comparison: write `let x: f64 = 0.0`.
  The same holds for a tuple of bare literals: bind typed values first.
- `test` is a keyword: do not name a variable `test`.
- `dbg(x)` moves `x` (pass `x.clone()`), and a test body must end in `()`: write `let _ = dbg(..)`.
- A moved value cannot be used again. `f(move v)` gives `v` away; `v.clone()` keeps a copy.
- Iterate a `Vec` of non-`Copy` structs by index (`for i in 0..v.len() { v[i].field }`), not by value.
- JSON: `@derive(std.Json)` works on structs of numbers, `bool`, `str`, `Vec`, `Option` and other derived structs
  (`V2`, `V3`, `Frame`, `Aabb` have it). Fixed arrays (`[f64; 12]`, so `M4`) do not. `std.json.encode(x) -> str`,
  `let y: T = std.json.decode(text)?` (fails `std.json.Bad`).
- Text: `std.text.push_f64_trimmed(mut s, x, decimals)` appends a float without trailing zeros.
  `'('` is a `u8` literal; `s.byte(i)` reads one byte; `s[a..b]` slices (traps inside a UTF-8 character).
- `x is .Some((d, t))` destructures a tuple inside an `Option`.

- `region` is a keyword: do not use it as a name.
- Tuples: read with `.0` / `.1`; `Option<(u64, u64)>` works; avoid tuples of non-`Copy` values (use a struct).
- Errors convert with `f() catch { MyErr { msg } => fail Other { msg } }`; `catch { _ => value }` catches anything.
  A `catch` must also cover failures raised by a `?` inside the caught expression.
- A literal cannot be a method receiver (`(2.0).sqrt()`, `3.0.sqrt()`): bind a typed value or write `2.0f64`.
  A float list literal in a `for` header has no type: bind it first.
- A shift amount must have the value's integer type: `16u8 >> col.to_u8()`.
- `move x` at a call needs `move` on that parameter in the callee. A `move` parameter is not mutable: `let y = move x` first.
- Move a non-`Copy` value out of a place with `std.mem.replace(mut place, replacement)`.
- `for p in mut v { p = ... }` assigns whole elements. `f(mut v[i])` works on an indexed element.
- `SkShape { a, b, ..sk_blank(SK_RECT) }`: a function call works as a struct-update base.
- `for c in text.chars()` yields `u32` code points. `std.text.from_utf8(bytes)` borrows its argument.
- A test can write real files inside `provide { std.sys.Host }`; use `provide { std.sys.MemFs }` for fake files.
  A test cannot `provide { std.sys.Stdio }`. `blood test` caches passing tests.
- Time: `std.perf.now_ns()`.
- A `priv` name is private to its file, not to the namespace. A test that needs it goes in the same file.
- `"""` text blocks work (source indent stripped, no trailing newline); `r"""` does not.
- `std.sys.Fs.write(path, bytes)` borrows the bytes (no `move`). `std.bytes.of_str(s)` gives the bytes of a string.
- A `view str` has `.to_owned()`, not `.to_str()`.
- `catch` cannot bind a whole error enum: list each variant. Name the failure (`catch { std.NotFound { .. } => .. }`);
  a catch-all that drops the failure is a lint warning.
- A `///` comment inside a function body is a syntax error. Use `//` there.
- `std.os.args()` does not include the program name.
- `ui`: an empty container body `{}` is rejected; a node with no `on_click`/`on_input` is never hovered; there is no
  text ellipsis (measure and cut); `Tab` in a field fires the global binding unless the field has its own `on_key`.

## Kernel map (read the file before you use it)

| File | Gives you |
|---|---|
| `src/kernel/geo.blood` | `V2`, `V3`, `M4`, `Frame`, `Aabb`, `PI`, `TAU`, `EPS`, `deg`, `minf`, `maxf`, `absf`, `clampf` |
| `src/kernel/mesh.blood` | `Solid` (closed triangle mesh + face table), `Face`, `face_plane/cyl/free`, `Welder`, `FEdge`, `NONE` |
| `src/kernel/poly.blood` | `poly_area`, `poly_contains`, `poly_triangulate` (holes), `circle_segments`, `arc_points` |
| `src/kernel/meet.blood` | Where outlines touch or cross, within `MEET_TOL`: `meet_loops` (every two outlines of a profile that meet), `meet_split` (the profile in parts that can be solids), `meet_inside`, `meet_crosses` (an outline that crosses itself). Searches take `mut left` (work budget, `MEET_MAX_WORK`): at 0 the answer does not count |
| `src/kernel/prim.blood` | `Loop2`, `Profile`, `PEdge`, `loop_rect/circle/rounded_rect/polygon/slot/points`, `prim_box/extrude/revolve/cylinder/cone/sphere/torus/loft`, `Solid.add_ring/add_band/add_cap`, `CHORD_TOL` |
| `src/render/*.blood` | `Camera`, `Canvas` (software rasterizer), `RenderMesh`, `RsTint` |
| `src/render/rt_lanes.blood`, `rt_plain.blood` | The paths of Photo mode (`rt.blood` calls them). `rl_frame`, `rl_row`: one sample for each pixel of a row, four paths at once in single precision. `rt_plain.blood` does the same with one path in double precision, only for the tests: a change of the light, the surfaces or the samples belongs in both |
| `src/io/*.blood` | `stl_encode/decode`, `obj_encode`, `tmf_encode/decode` (3MF), `png_encode_rgba`, `infer_faces`, `IoError` |
| `src/doc/expr.blood` | `expr_eval`, `Env`, `expr_fmt`, `expr_eval_params`, `ExprError` |
| `src/kernel/brl.blood` | The boundary model of the exact kernel and of the STEP, BREP and IGES readers: `BrlModel`, `BrlCurve` (`BRL_LINE/ELLIPSE/BSPLINE/POLYLINE`), `BrlSurf`, `brl_curve_at`, `brl_surf_at`, `brl_bspline`, `brl_bsurf`, `brl_model_check`, `brl_spend` |
| `src/kernel/brl_tess.blood` | `brl_mesh`: a `BrlModel` as closed meshes within a tolerance |
| `src/kernel/nurbs.blood` | `nb_*` on `BrlCurve` and `BrlSurf`: `nb_curve_d`, `nb_surf_d`, curvature, `nb_insert_knot/split/raise_degree/rebuild`, `nb_through`, `nb_catmull` (the sketch spline, exact), `nb_from_arc`, `nb_offset`, `nb_cross`, `nb_nearest_curve/surf`, `nb_bridge`, `nb_end`, `nb_comb`. Searches take `mut left` (work budget, `NB_MAX_WORK`) |
| `src/kernel/csg.blood` | `csg_union/subtract/intersect/boolean(a, b, op)`, `CSG_UNION/SUBTRACT/INTERSECT`, `CsgError`; results pass `is_closed()` |
| `src/kernel/ops.blood` | `ops_curves` (`OPS_LINE/CIRCLE/ARC/OTHER`), `ops_fillet/chamfer`, `ops_push_pull`, `ops_shell`, `ops_offset`, `ops_hole`, `ops_mirror`, `ops_pattern_linear/circular`, `ops_split`, `ops_face_shape`, `OpsError` |
| `src/doc/sketch.blood` | `Sketch`, `SkShape`, `sk_rect/circle/polygon/slot/rrect/path`, `sk_profiles`, `sk_snap`, `sk_pick`, `sk_dims`, `sk_set_dim`, `sk_from_drag`, `sk_segments` |
| `src/doc/sk_nurbs.blood` | `skn_*`: the exact curve (`BrlCurve`) of a spline, `SK_CURVE` or `SK_BRIDGE`: `skn_build`, `skn_bridge`, `skn_curve`, `skn_end`, and `skn_flat/points` for the mesh path. The 3D curve step uses `skn_build` and `skn_bridge` too |
| `src/doc/doc.blood`, `docops.blood` | `Doc` (steps, replay with cache, undo, project file), `Feature`, `FK_*`, `FOP_*`, `feat_new/slots/flags/title`, `FRef`, `ERef`, `doc_face_ref`, `doc_edge_ref`, `Body`, `DocError` |
| `src/maker/gridfinity.blood`, `thread.blood`, `fasteners.blood` | `gf_bin`, `gf_baseplate`, `GfBin`; `th_bolt/nut/tap/rod`; `fs_table`, `fs_find`, `FsSize` |
| `src/render/font.blood` | `Canvas.text2`, `Canvas.label2`, `font_width` |
| `src/app/session.blood`, `ses_*.blood` | `Session`: tools as live steps, selection, sketch mode, picking, viewport drawing (see `docs/app-spec.md`) |
| `src/app/ses_curve.blood` | `sesc_*`: the curve tools in the window: 3D curve and 3D bridge, sketch curve and bridge, control polygon, comb, Raise degree, Rebuild, the path of a sweep |
| `src/app/ses_size.blood` | `ses_size_*`: the size labels of an open sketch: `ses_size_text` (what a label says), `ses_size_place` (where it hides nothing), `ses_size_marks` (all of them), `ses_size_draft` (the one beside the pointer) |
| `src/app/btn.blood`, `btn_log.blood` | `btn_at`, `btn_drag_at`, `btn_wide`, `btn_id`: a button with one named node. A new button uses `btn_at`: a row with `on_click` is two nodes for an assistive tool. `btn_nodes`: the list that such a tool reads; `BLOODCAD_LOG_A11Y=1` prints what it sends |
| `src/app/shell_old.blood` | the first start after the rename: takes the settings from `~/.bendwright` and offers its unsaved work; only reads that folder |
| `src/app/shell.blood` | the window: panels, hotkeys, dialogs, main loop, `--shot` screenshots (`app_run`) |
| `src/app/shell_trace.blood` | `--run SCRIPT --trace FILE`: one JSON line after each action with the state that a person sees (`ShtLine`), the actions that work as a hand does (`click`, `drag`, `press`, `key`, `look` and more: the list is at the top of the file), and the files that a script may change (`sht_why`) |
| `src/app/shell_fps.blood` | `fps_*`, `FpsMeter`: the frame rate line in the 3D view (`CMD_FPS`). `shell_live` measures; a `--shot` or a trace shows dashes |
| `src/app/photo_bench.blood` | `phb_*`: `--photo-bench FOLDER`: the time of Photo mode in fixed scenes, its error against a true picture (`--ref N`), and a sum of the bits of the film: a change that is only for speed must keep it |
| `src/cli/cli.blood` | `cli_run(args)`, `cli_exec(args, mut out)`: the command line |
| `src/maker/printcheck.blood` | `pc_check`, `PrinterProfile`, `MaterialProfile`, `pc_auto_orient`, `pc_raycast`, `pc_overhang_map_at` (bridges up to `PC_BRIDGE` and ledges up to `PC_LEDGE` need no support), `pc_min_wall` |
| `tools/check/pass` | The trace runner: `run.sh [group[:cmd,cmd]] [--strict] [--shots] [--expect-gone LIST]` runs the scripts of the `*.txt` files without a window and checks the traces (`pass.py`, `test_pass.py`). The proofs of the faults come from `gen/flist.py`: `gen/mkfaults.py` writes `faults.txt`, `gen/mkdoc.py` writes `docs/click-through.md`. `gate.sh` is the speed gate |

A solid from a primitive passes `s.problem() == ""`; a boolean result passes the looser `s.is_closed()`.
A valid solid passes `s.problem() == ""`: triangles counter-clockwise seen from outside, every edge shared by
exactly two triangles, positive volume. Always assert this in tests of anything that makes a solid.
