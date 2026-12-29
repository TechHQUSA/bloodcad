The program is now named BloodCAD.

# Bendwright look: Blood theme, HUD interface, better view, Photo mode

Date: 2026-12-26. Status: reviewed (design and readiness reviewers, 19 findings, all answered in this text). Parent design: `2026-12-26-bendwright-blood-design.md`.

## Why

The owner asked for three things after the first build:

1. A Blood theme ("no blood theme? little disappointed").
2. A more futurist interface and a better 3D view.
3. A ray-trace mode that makes photo-like images of the model.

The first goals stay: fast on old hardware, easy, 3D-printer forward, no cloud.

## Goals

- The program opens in a Blood theme: near-black with arterial red. Other themes stay one click away.
- The window looks like an instrument: a HUD on the 3D view, hairlines, small caps headings, one accent.
- The 3D view has depth: three lights, a highlight, soft contact shadows, ambient occlusion, smooth edges.
- Photo mode makes a path-traced picture in the view, sharper every pass, and saves it as a PNG.
- A photo can show the layer lines of a real print ("Printed look"). No other CAD tool for makers has this by default.

## Non-goals

- No GPU. Everything stays in the software renderer and plain Blood.
- No textures, no HDRI files, no material library. Four finishes and three studios are built in.
- No animation, no turntable video.
- No change to the kernel, the document model or the file formats. Studio, finish and printed look live in the session.

## Anti-goals

- A pointer move or a drag must not get slower. Costly passes run only when the view is still.
- A theme must not change the colours of the user's bodies.
- Photo mode must not block the window: one slice of work per frame, then events.

## Parts and owners

Each part has its own files, so three workers can build at the same time, each in its own git worktree.

| Part | Files it may edit | Prefix |
|---|---|---|
| A. Path tracer | `src/render/rt.blood`, `rt_bvh.blood`, `rt_tests.blood` (all new) | `rt_` |
| B. View quality | `src/render/raster.blood`, `src/render/post.blood` (new), `src/render/post_tests.blood` (new) | `rs_`, `post_` |
| C. Themes and HUD | `src/app/theme.blood` (new), `src/app/shell.blood`, `shell_tests.blood`, all of `ses_scene.blood`, `ses_overlay.blood`; in `session.blood` only the field `pub theme: Theme` and its start value | `thm_` |
| D. Join | `session.blood`, `ses_cmds.blood`, `ses_overlay.blood`, `shell.blood`, `cli.blood` (the lead, after A to C are merged) | |

Before the workers start, the lead adds `RsLook` and `Canvas.look` to `raster.blood` (see B), so that B and C share one definition.

## A. Path tracer (`rt_`)

Input is the draw data the view already has: `RenderMesh` (positions and per-corner normals), a placement matrix and a finish per body.

```
pub struct RtError { pub msg: str }
pub struct RtMat { pub color: u32, pub rough: f64, pub metal: f64, pub coat: f64 }      // rough, metal, coat: 0..1
pub struct RtLook { pub studio: u64, pub layer_mm: f64, pub exposure: f64, pub aperture: f64, pub focus: f64 }
pub fn rt_look_default() -> RtLook              // studio 0, layer_mm 0, exposure 0, aperture 0, focus 0
pub fn rt_studio_names() -> Vec<str>            // "Blood", "Daylight", "Neon"; `studio` is an index into this list
pub fn rt_finish_names() -> Vec<str>            // "Matte", "Satin", "Gloss", "Metal"
pub fn rt_finish(name: str, color: u32) -> RtMat // unknown name gives Matte
pub fn rt_scene_new(look: RtLook) -> RtScene
pub fn RtScene.add(mut sc: RtScene, m: RenderMesh, model: M4, mat: RtMat) -> u64 fails { RtError }  // the body index; fails above RT_MAX_TRIS = 2,000,000 in all
pub fn RtScene.build(mut sc: RtScene)           // BVH; also the floor height (lowest point of the model, or 0 when empty)
pub fn RtScene.set_look(mut sc: RtScene, look: RtLook)       // no BVH rebuild
pub fn RtScene.set_mat(mut sc: RtScene, body: u64, mat: RtMat) // no BVH rebuild
pub struct RtFilm { pub w: u64, pub h: u64, pub sum: Vec<f32>, pub n: Vec<u32>, pub next_row: u64, pub passes: u64 }
pub fn rt_film(w: u64, h: u64) -> RtFilm
pub fn rt_rows(sc: RtScene, cam: Camera, mut film: RtFilm, rows: u64) needs { std.tasks.Tasks }  // the next `rows` rows; wraps to the next pass
pub fn rt_pass(sc: RtScene, cam: Camera, mut film: RtFilm) needs { std.tasks.Tasks }             // finishes the pass in work
pub fn rt_resolve(film: RtFilm, mut rgba: Vec<u8>)                    // every row; 4 bytes per pixel
pub fn rt_resolve_rows(film: RtFilm, mut rgba: Vec<u8>, y0: u64, y1: u64)
```

Film: `sum` holds 3 floats per pixel (linear red, green, blue sums). `n[y]` is the number of samples row `y` holds. `next_row` is the first row of the pass in work that is not done. `passes` counts whole passes. `rt_resolve` divides each row by its own `n`, so a half-done pass shows no bands; a row with `n == 0` has no light yet and gives black (the window shows the preview there).

Units: `layer_mm` in mm, 0 = off, the printed look uses the printer's layer height (0.2 by default). `exposure` in stops, 0 = as the studio sets it. `aperture` is the lens radius in mm, 0 = everything sharp. `focus` is the distance from the eye in mm, 0 = `cam.dist`.

Rules:

- Unidirectional path tracing, at most 5 bounces, Russian roulette from bounce 3.
- Direct light by next-event estimation: two rectangle lights and a gradient sky. Soft shadows come from the light size.
- Finishes: diffuse plus a GGX highlight. `metal` tints the highlight. `coat` adds a clear layer.
- Floor: a plane at the lowest point of the model, matte with a weak blurred reflection, fading to the backdrop.
- Studios set the lights, the backdrop and the floor colour. "Blood" is a dark red-black studio with a white key light and a red rim light.
- `layer_mm > 0` bends the shading normal with the height, period `layer_mm`, on faces that are not flat tops. The effect fades out when one layer is smaller than one pixel.
- Smooth normals come from the mesh. A corner with a zero normal uses the triangle's own normal; a triangle with no area is left out. A shading normal never lights a point from behind (the terminator rule).
- Random numbers come from a hash of pixel and pass (wrapping arithmetic). The same scene, camera and pass count give the same picture, with or without threads.
- Samples above a set brightness are clamped (no fireflies). Every value in `sum` stays finite and not negative.
- Tone map: ACES-like curve, then sRGB.
- BVH: binned surface-area split, leaves of at most 4 triangles, built once per scene. Rays use a fixed stack, no recursion. Index arithmetic must not trap on any input mesh.
- Threads: `rt_rows` uses `std.tasks.par_for_chunks_mut` over the rows of `film.sum` (one row per chunk; the closure reads the scene and the camera, and writes only its own row). The caller provides `std.tasks.PoolTasks`. If the closure rules of Blood 0.0.23 do not allow this, `rt_rows` runs the rows in a plain loop and the worker says so in the report.

First task of the worker: a spike that times one pass of 640 x 400 on a 15,000-triangle scene, before the rest. Target: one pass of 1280 x 800 on the demo in under 1.5 s on one thread. If the spike misses the target by more than 3x, the worker reports the number and cuts bounces to 3 before any other change.

Tests: the BVH hit equals a search of every triangle on 500 rays; a pass is deterministic; rows and whole passes give the same film; a box on the floor has a shadow darker than the open floor; every `film.sum` value of a lit white sphere is finite and not negative; a film of 0 x 0 does nothing; a mesh with zero-area triangles and zero normals renders without a trap; `RtScene.add` fails above the triangle limit.

## B. View quality (`rs_`, `post_`)

The lead adds this to `raster.blood` before the workers start; B fills in the use:

```
pub struct RsLook { pub hover: u32, pub select: u32, pub ink: u32, pub grid: u32, pub grid_major: u32, pub axis_x: u32, pub axis_y: u32, pub gloss: f64 }
pub fn rs_look_default() -> RsLook     // the colours of today, gloss 0
// Canvas gets: pub look: RsLook
```

- `Canvas.draw_mesh` keeps its signature. New shading: key, fill and rim light fixed to the view (as the fill light is today), sky and ground ambient, one highlight scaled by `look.gloss` (0..1). A flat (PLANE) triangle still lights once, so a flat face shows no diagonal seam. B chooses the weights by eye from pictures. Colours stay inside 0..255.
- `Canvas.grid` and the hover and select tints read `cv.look` and no constant.
- Masks. A mask has one byte per canvas pixel; 255 means no change, 0 means black.
  - `pub fn post_ao_mask(cv: Canvas, cam: Camera, strength: f64, mut mask: Vec<u8>)`: ambient occlusion from the depth buffer, for pixels with `id != 0`. Computed at half size and blurred.
  - `pub fn post_shadow_begin(cv: Canvas, cam: Camera, floor_z: f64) -> PostShadow`, `pub fn PostShadow.add(mut sh: PostShadow, m: RenderMesh, model: M4)`, `pub fn PostShadow.finish(mut sh: PostShadow, cv: Canvas, cam: Camera, strength: f64, mut mask: Vec<u8>)`: the bodies drawn flat on the floor into a small buffer, blurred; the mask darkens the pixels with `id == 0` whose view ray meets the floor under a body. The caller adds only the bodies that show.
  - `pub fn post_apply(mut cv: Canvas, mask: [u8])`: multiplies the colours. A mask of another size does nothing.
- `pub fn post_smooth(mut cv: Canvas)`: softens stair-steps where depth or id changes between neighbours.
- `pub fn post_vignette(mut cv: Canvas, strength: f64)`.
- Every pass is a no-op on an empty canvas. Every pass leaves `depth` and `id` unchanged, so picking still works.

Budget at 1280 x 800 on this machine: `post_ao_mask` 25 ms, shadow 10 ms, `post_smooth` 8 ms, `post_apply` 2 ms.

Tests (`post_tests.blood`): a box on a floor gives a mask darker under the box than away from it; a concave corner is darker than a flat wall; `depth` and `id` are the same before and after every pass; a 0 x 0 canvas and a mask of the wrong size do nothing; `draw_mesh` gives the same colour to both triangles of a flat quad.

## C. Themes and HUD (`thm_`)

```
pub struct Theme { pub name: str, pub win: u32, pub panel: u32, pub raised: u32, pub hover: u32, pub line: u32, pub text: u32, pub dim: u32, pub faint: u32,
                   pub accent: u32, pub accent_text: u32, pub glow: u32, pub ok: u32, pub warn: u32, pub bad: u32,
                   pub sky_top: u32, pub sky_bottom: u32, pub bed: u32, pub grid: u32, pub grid_major: u32, pub ink: u32,
                   pub pick_hover: u32, pub pick_select: u32, pub hud: u32, pub axis_x: u32, pub axis_y: u32, pub axis_z: u32 }
pub fn thm_list() -> Vec<Theme>       // "Blood" (default), "Slate" (the look of today), "Plasma" (cyan), "Bone" (light)
pub fn thm_named(name: str) -> Theme  // unknown name gives Blood
pub fn thm_ui(th: Theme) -> ui.Theme  // bg = win, surface = panel, border = line, text = text, muted = dim, subtle = faint, accent = accent
pub fn thm_look(th: Theme) -> RsLook  // hover, select, ink, grid and axis colours for the canvas
pub fn thm_settings_load(dir: str) -> str needs { std.sys.Fs }          // the theme name; "Blood" when the file is missing or damaged
pub fn thm_settings_save(dir: str, name: str) needs { std.sys.Fs }     // `DIR/settings.json`, `{"theme":"Blood"}`; a failure is silent
```

- `Session` gets `pub theme: Theme` (start value Blood). `ses_draw_bed`, `ses_draw_bodies`, `ses_draw_triad` and `ses_tag` gain a last parameter `th: Theme`; `ses_draw` sets `s.canvas.look = thm_look(s.theme)`. Every colour constant in `ses_scene.blood`, `ses_overlay.blood` and `shell.blood` reads the theme. The 29 uses of `ui.Theme.dark()` and `ui.tokens.Theme.Dark` in `shell.blood` become `thm_ui(s.ses.theme)`.
- Window: wordmark with a drop mark, letter-spaced small caps headings with an accent tick, hairline borders, the open tool lit in the accent, a segmented status bar with numbers in the fixed-width face.
- HUD on the view, drawn by the session: corner brackets, a chip top left (view name from the camera: Front, Right, Top, Iso or Free; triangle count; replay time), the hint as a chip at the bottom, the grid with a line every 10 mm and a brighter line every 50 mm that fades with distance, the bed outline with corner ticks and the printer name, the axis gizmo in theme colours.
- Text contrast: body text at least 4.5:1 on its ground in every theme (a test computes it).
- The shell loads the theme name at start and saves it when the theme changes. C adds no command: the lead adds `CMD_THEME` in D. C adds `--theme NAME` to the screenshot arguments so the pictures of each theme can be made.

Tests: every theme has 4.5:1 text contrast; `thm_named("nope")` is Blood; settings round-trip in `MemFs`; a damaged settings file gives Blood; the existing shell and session tests pass.

## D. Join (the lead)

- Commands: `CMD_THEME` 140 (next theme), `CMD_PHOTO` 141 (Photo mode on or off), `CMD_PHOTO_SAVE` 142, `CMD_STUDIO` 143 (next studio), `CMD_PRINTED` 144 (printed look on or off), `CMD_FINISH` 145 (next finish).
- Settle: the session keeps the masks with a key (camera, size, the tags of the bodies that show, their hidden flags). 200 ms after the last change of that key, the shell calls `Session.settle()`, which computes the masks once. Every redraw draws in this order: bed, meshes, `post_apply` of the masks when their key still fits, `post_smooth` (only in the settle redraw), edges, overlays, HUD, vignette. A hover change therefore keeps the shadows and does not compute them again.
- Photo mode: `Session.photo_step(budget_ns) -> bool` (true when the picture changed). State: the scene, a preview film at one third of the size, the main film at the view size, and a film key (camera, size, body tags, look). A new key clears the films. The preview film gets one whole pass first, so a picture appears at once. The shell calls `photo_step` with 30 ms each frame, waits 0 ms while passes remain, and uploads the picture at most 8 times a second. The HUD chip shows "PHOTO 37 passes". At 256 passes the work stops.
- Tools stay off in Photo mode; orbit, pan and zoom work. Any tool command leaves Photo mode.
- Save photo writes the film as PNG through the save dialog.
- Command line: `bendwright render FILE -o out.png --photo [--passes 64] [--size 1920x1080] [--studio Blood] [--finish Satin] [--printed]`. (`--material` keeps its meaning: the print material.)
- Screenshot mode: `--shot out.png --photo 16` runs 16 passes before the capture.

## Checks

- `blood test`, `blood check`, `blood lint` with 0 errors.
- Screenshots of every theme, the HUD, a sketch, a print check and Photo mode in each studio, viewed by the lead.
- Pointer move and field change times on the heavy document do not rise.
- The file fuzz runs again.

## Risks

| Risk | Answer |
|---|---|
| Blood's task pool does not fit the film buffer | `rt_rows` runs the rows in a plain loop; the picture still appears, slower |
| One pass is much slower than 1.5 s | The worker times a spike first; fewer bounces, then a smaller film in the view |
| A bad mesh traps inside the tracer and closes the program | No index arithmetic that can trap; a test with degenerate triangles; the file fuzz also runs `render --photo` |
| Ambient occlusion looks dirty at low sample counts | Blur it at half size; strength set by eye from screenshots |
| A dark red theme hides the red selection colour | Selection in Blood is hot orange-white, hover is pale red; checked in screenshots |
| Layer lines alias at small sizes | Fade the effect when a layer is under one pixel |
