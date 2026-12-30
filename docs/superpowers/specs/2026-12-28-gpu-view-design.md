# The GPU view on macOS: design

*   **Author:** BloodCAD owner, with Claude
*   **Status:** Second draft, for review. The first draft is commit `fa6300e`. This text was revised after four reviews
    (section 7). Stage 1a is built on its own branch and not merged. Nothing else of this document is built. Before the
    code of stage 0: the owner's own reviewer, then the owner's sign-off.
*   **Date:** 2026-12-28, revised on 2026-12-29
*   **Base:** commit `db7ce2b`. Its code is the code of `746d552`. Line numbers are of this commit, so without the
    changes of stage 1a. The toolchain is Blood 0.0.23.

Three words tell how sure a fact is:

| Word | Meaning |
|---|---|
| **measured** | A program ran on this Mac and gave the number. Section 6 names the program |
| **read** | The fact stands in a source file or a header. Nothing ran |
| **expected** | Neither. A stage must check it |

"This Mac" is an Apple M4 with 10 cores and 24 GB, macOS 27.3.1, and a built-in screen that refreshes 60 times per
second. UI-SRC is the source of the `ui` package that `package.lock` names (0.0.23, commit `f3fc22cb`). It is in the
package cache: `~/.cache/blood/v1/pkgs/2d8c5fc9a8c72a319e504cd822a4dd6c45770d2f3694f727d7c91d4114fbfb63`.

"On the glass" means: macOS counted the picture as shown on the screen (`metalperftrace`, a program of macOS).

--------------------------------------------------------------------------------

## The result in short

1.  **The hook works in 0.0.23 (measured).** A test program drew the bed, the grid, 8 bodies, edges, text and a mesh into
    a Metal texture. It showed the texture in a `ui` window on the screen with `bind_external`. With 2 million triangles
    at 2448 x 1484 px, 60 pictures per second came to the glass. That is all that this screen can show. BloodCAD's own
    window is not tested yet: that is stage 0.
2.  **The two pictures are nearly the same (measured).** By the rule of 1.4, none of 1,000 random views has a fault. In
    the worst view 0.032 % of the pixels differ from the software picture by more than 2 of 255 levels.
3.  **The change in our code is small.** All drawing goes through about 12 functions of `Canvas`. `Canvas` gets a
    second mode that writes a list. The graphics chip draws the list. The session does not change its drawing code.
4.  **The window loop halved the speed.** Each turn with an event showed two frames: first the old picture, then the new
    one. Each frame takes one refresh of the screen. So a drag moved the view at most 30 times per second on a screen of
    60, also with a small model and also with a fast chip. Stage 1a repairs this. Its builder measured 30 new pictures
    per second before and 60 after, in BloodCAD's own window (commit `e8b535b` of that branch).
5.  **The order of the work is 1a, 0, 1b, 2, 3.** Stage 1a repairs the loop: it is built on its branch, not merged. Stage
    0 is the proof in BloodCAD's own window. Stage 1b is the GPU view while the view moves, and the setting. Stage 2 is
    the view at rest. Stage 3 is the speed gate and the public numbers. Each merge can ship.
6.  **Not measured: every Intel Mac.** No Intel build of BloodCAD exists. A chip that is not from Apple gets the software
    renderer. This document gives no Intel number.

--------------------------------------------------------------------------------

## 1. The problem and the goals

### 1.1 Today

The processor draws the view, in one thread. While the view moves, it draws one pixel for each point, so a Retina
screen shows a soft picture. 200 ms after the last change it draws the sharp picture, with shadows.

Measured with `--bench` and a program of this source (window 1280x800, view 780x706 points, scale 2), three rounds on a
calm machine (load 2.6 to 3.4):

| Scene | One turn while the view moves | The view alone, soft (780x706 px) | Sharp picture (1560x1412 px) | Sharp picture again, after a hover |
|---|---|---|---|---|
| Demo model | 9.4 to 9.6 ms | 4.4 to 4.6 ms | 25.0 to 26.4 ms | 16.7 to 18.1 ms |
| 100,000 triangles | 13.9 to 16.6 ms | 8.5 to 9.6 ms | 35.6 to 37.5 ms | 23.3 to 25.2 ms |
| 500,000 triangles | 31.1 to 32.2 ms | 22.8 to 22.9 ms | 54.3 to 55.1 ms | 38.7 to 40.2 ms |

An earlier round, with other programs at work, took about twice as long: 62 ms for a turn with 500,000 triangles, and 40
ms for the view alone. The public number of today, 25 frames per second at 474,000 triangles, fits that round. Stage 3
measures it again.

The two large models are STL files with one round body, which is selected after the import.

A hover with the view at rest draws two pictures (read: `shell.blood:3280-3293`): the soft one at once, and 200 ms
later the sharp one again.

### 1.2 Goals

The renderer "GPU" on this Mac, unless a line says something else:

| # | Goal | Number | How to check it |
|---|---|---|---|
| G1 | The moving picture has all pixels of the screen | 1 pixel of the picture for each pixel of the screen; today 1 for 4 | The line `view` of `--bench` |
| G2 | 500,000 triangles, view 780x706 points | A turn takes at most 16.7 ms (median). Expected: 8 to 14 ms; today 31 to 32 ms, with a quarter of the pixels | `--bench --renderer gpu`, line `turn` |
| G3 | 2 million triangles, the same view | A turn takes at most 25 ms (median). Expected: 13 to 21 ms. The ray of a hover is not in this number | The same, with a file of 2 million triangles |
| G4 | The person sees what the chip draws | At 500,000 triangles, at least 55 new pictures per second on a screen of 60, for a drag, a swipe and its coast | The window script of stage 1a with `--renderer gpu` (4.4) |
| G5 | The larger "Quiet" view on slow cores | `gate.sh` with `RENDERER=gpu` prints PASS | `tools/check/pass/gate.sh` |
| G6 | A hover on 500,000 triangles, the view at rest | The first picture takes at most 16.7 ms; today 22.9 ms, and it is soft. The ray of the hover is not in this number | The bench line `redraw` (stage 1b) |
| G7 | The start does not get slower | The first picture of the view comes at most 20 ms later than with the renderer "Software" | The bench line `first picture` (stage 1b) |
| G8 | The software pictures do not change | Byte for byte the same | The commands in section 4 |
| G9 | A fault of the chip costs no work | The view is back in at most 0.6 s, drawn by the processor. The document does not change | The tests of 4.2 and 4.4 |

**What G3 and G6 leave out: the ray of a hover.** Before it draws, the processor looks for the face under the pointer
(2.7). That costs about 2.8 ms at 500,000 triangles and 14 to 17 ms at 2 million (computed from measured parts). So a
hover on 2 million triangles takes 27 to 38 ms in all (computed), on both renderers more than one refresh. This design
does not change that. Stage 3 measures it.

**Why G2 and G3 have these numbers.** Measured with one picture each 16.7 ms, 1560 x 1412 px, 1 sample, with the demo
scene in the same picture. From the first call to the complete picture, 500,000 triangles take 4.6 to 6.1 ms and 2
million take 7.7 to 13.1 ms. The rest of a turn (events, panels, window) takes 5 to 8 ms today (turn less view), and
partly runs while the chip draws.

G2 and G3 are for the round body of the table above. It has no edges to draw. The other end is a body of 42,875 small
boxes: 514,500 triangles and one edge for each. Measured at the same pace: 13.5 to 15.2 ms for the picture, and 17 to 19
ms with 2.1 million triangles and edges. So a turn with such a body can take longer than G2 and G3 say. The software
needs 66 ms and 195 ms for it, with a quarter of the pixels.

**Why G9 has its number.** The wait for the chip ends after 500 ms. Measured: 501 to 510 ms for the wait, 2 to 3 ms to
change back to the software picture (5 ms at load 15), and 23 ms to draw it with 500,000 triangles.

**The pace matters.** With no pause between the pictures the round body takes 2.2 ms and 3.9 ms, because the chip then
raises its clock. The 1.6 ms of the roadmap study is a number of this second kind. Every speed number of this work
says its pace.

### 1.3 Non-goals and anti-goals

**Non-goals**: these can come later and this design does not do them.

*   Photo mode on the chip. It is the next item. Section 2.9 says what this design leaves ready.
*   Picking on the chip (2.7).
*   Shadow and occlusion on the chip. The processor computes their mask, as today.
*   Linux, Windows, iPad, and chips that are not from Apple (1.5).
*   A rule for slow chips, or a picture with fewer pixels.
*   New view styles. There is no x-ray, no section view and no view cube today (read: no code for them exists).
*   A settings window.

**Anti-goals**: refuse these, also when they are easy.

*   An effect that only the GPU view has. Each picture must have a software twin, or no check can see a fault.
*   Metal, `ui` or FFI calls in the session (`session.blood`, `ses_*.blood`).
*   A ready-made library or a second FFI file. The owner allowed one block for one Metal file.
*   A machine that must have a working GPU to run the program.
*   Messages to anybody about the graphics chip. The name and the times of the chip stay on the Mac.

### 1.4 What must stay byte-exact, and what "the same picture" means

| Picture | Renderer | Rule |
|---|---|---|
| `--shot`, `--trace`, `blood test`, `run.sh --shots` | Software | Byte-exact, as today |
| Pictures of the command line, thumbnails in project files | Software | Byte-exact, as today |
| The command "Save picture..." | Software | Byte-exact, as today. It calls `render(true)` itself (`shell.blood:2692-2694`) |
| Photo mode | Its own tracer, on the processor | Byte-exact, as today |
| The view in the window | GPU, when it is on | Nearly the same: the four limits below |

**The four limits.** They compare one view, drawn by both renderers at the same size, with 1 sample for each pixel and
no smoothing. A level is 1 of 255.

| Limit | What it counts | At most | Largest in 1,000 random views |
|---|---|---|---|
| **L1** | Pixels where a channel differs by more than 2 levels | 0.04 % of the picture | 0.032 % |
| **L2** | **Lone** pixels: the difference is more than 8 levels, and no pixel in the 3 x 3 around that place in the other picture has such a colour (4 levels of play) | 40 pixels | 32 |
| **L3** | A small region: the largest part of a tile of about 16 x 16 px that L1 counts | 0.15 of the tile | 0.12 |
| **L4** | A region: the largest difference of the mean of a channel in a tile of about 32 x 32 px | 2.0 levels | 1.3 |

The tiles cut no pixel row: `nx = w / size` and `ny = h / size` in whole numbers, and pixel `x` is in the tile
`x * nx / w`. Outside the view no pixel of the window may differ.

**The rule for a view:**

1.  Compare the two pictures. No limit is over: the view is good.
2.  Else draw the view two times more, with the camera moved by a part of a pixel: `Camera.pan` by (0.37, 0.41) px, and
    by (-0.29, -0.33) px.
3.  The view has a fault when **one and the same limit** is over in all three pictures.

Measured with 1,000 random views (500 to 1,799 px wide, 400 to 1,499 px high, scale 1 and 2, with and without
perspective, 60 to 959 mm away): 22 are over a limit in the first picture, and none has a fault. The column "largest" of
the table is the smallest value of the three pictures, for the worst view.

A good view can be over a limit once, for three reasons that were found:

*   The chip rounds corners to 1/256 px. The side of a cylinder that stands exactly between two pixel columns can be one
    column wider.
*   An edge lies exactly in a face, and the camera looks along that face. Then rounding decides which of the two wins.
*   Many thin layers of the floor grid lie over each other, and each one rounds.

A small move of the camera changes all three. It does not change a fault.

**Why the pictures are not equal byte for byte:**

| Difference | Size | Reason |
|---|---|---|
| Shaded bodies | 0.8 % of the pixels by 1 or 2 levels | The two round the colour between corners in another way |
| Dark corners and shadow mask | 14 % of the pixels by 1 level | The software cuts, the chip rounds |
| Lines and edges of bodies | At most 0.011 % of the pixels by more than 2 levels, in 24 views | The chip works with 32-bit numbers, the software with 64-bit numbers |

**Each fault on purpose breaks a limit (measured).** 24 views, each at 780 x 706 and at 1560 x 1412 px, by the rule
above. A fault must show in a view to be seen, so a check always uses many views.

| Kind | Fault on purpose | Seen in views of 24, at the least |
|---|---|---|
| Missing | The outline of the selected body; the edges of one body; one grid line; one line of text; one body; the tint of two faces; the shadow mask; the dark corners | 18 |
| Depth | Edges without their depth allowance (2.5) | 12 |
| Colour | Red and blue of the outline changed; text 10 % darker; one body 4 levels brighter; one grid line 16 levels brighter | 18 |
| Order | A tag after its text; the tint of a face before the bodies; the dark corners before the text; dark edges over the outline | 12 |
| Place | All 1 px to the right; all 1 px down; bodies 1 px to the right; bodies half a pixel; text 1 px down; lines 1 px too wide; the tint also for the wrong value of the map | 19 |
| Region | One handle missing; one word of a text missing; a square of 16 points that is 4 levels off | 24 |
| Hook | The texture without its sRGB view; the picture before this one; a picture that is one pixel too small | All four limits, in each of 4 views |

*   L1 or L2 sees each of these faults in some views. L3 and L4 see some of them in more views: at 1560 x 1412 px the
    edges without their depth allowance show in 14 views, but in only 7 of them to L1 and L2. L3 and L4 also count more in
    larger pictures. The square of 16 points is 0.05 % of 1560 x 1412 px, and 0.03 % of 2448 x 1484 px.
*   The views 6, 16 and 22 of the 24 show every fault at both sizes, with the largest margins. At 1560 x 1412 px each
    fault is at least 2 times over a limit there. A good picture has at most half of a limit. Test 8 of 4.2 uses these
    three.
*   The faults are made in tests only. The program has no switch for them.

**When a limit may change.** Only when all of this stays true: each fault of the table is seen in as many views as the
table says, 1,000 random views have no fault, and the commit gives the reason. That a picture of the pass is over a limit
is no reason.

With 4 samples (stage 2) the limits do not hold, because smoothing changes the pixels at each edge. The check then still
runs with 1 sample. A person looks at the smooth pictures.

### 1.5 Intel Macs and the iPad 6

| Fact about Intel Macs with integrated graphics | How sure |
|---|---|
| The program needs macOS 15 (`minos 15.0` in `out/bloodcad`; the `ui` shaders are built for macOS 15) | read |
| So the oldest ones that can start it are from about 2018 to 2020 | from memory, not checked |
| No Intel build exists. The toolchain calls Intel macOS "a cross-compilation target only" (its `SKILL.md`, line 206) | read |

**A chip that is not from Apple gets the software renderer.** `bgx_start` asks `supportsFamily:MTLGPUFamilyApple7` (M1 and
later). When the answer is no, it gives 0 with the reason. So there is one drawing path, and it is the one that was
measured. Whoever makes an Intel build measures first and removes that line then. (The refusal is not in the test
program. It only asks the question, and this Mac says yes.)

The iPad 6 (2 GB, an A10 chip) comes later. The shaders use no function that is known to be missing there: no
primitive number in the pixel shader, no mesh shader, no ray tracing. The hook has no iOS side in 0.0.23 (read, in the
roadmap study), so the iPad needs its own way to the screen.

--------------------------------------------------------------------------------

## 2. Technical plan

### 2.1 The parts

```
  SESSION  (pure Blood: no window, no Metal)
  ses_draw ----- the same calls as today -----> Canvas
                                                  |-- s.canvas paints:   rgba, depth, id      (software, as today)
                                                  '-- s.sheet records:   DrawList             (new)
                                                            |
  ----------------------------------------------------------|-----------------------------------------
  SHELL  (the window)                                       v
  shell_gpu.blood   sends new meshes and the list ---> service ShgChip  (Blood; a test gives a fake)
       |                                                    |
       |                                               ShgChip.Live ---> ShgMetal (FFI) ---> gpu_mac.m
       |                                                                                        |
       |   bind_external(slot, texture)  <------------- texture 1 of 4 -------------------------'
       v
  v.image("img", size, s.img)      s.img = the external slot   OR   s.own, the uploaded software picture
  panels, frame rate, tips         ui nodes above the image, as today
```

*   The list has everything the view shows, in the order of today. So there is **one picture and no composite**.
*   The session knows the list, but not who draws it.
*   One field, `s.img`, says which picture the window shows. Going back to the software changes only this field.

New and changed files are in section 4.

### 2.2 The hook: `bind_external` in 0.0.23

**The signature** (the real text of `UI-SRC/window/shell.blood:1056-1067`):

```blood
/// Binds a raw native texture handle to external slot `slot` (`MacUnsafeHost`, costs `Cap.Unsafe`).
@budget(max_heap_allocs: 0)
pub fn Window.bind_external(mut sh: ui.Window, slot: ui.ExternalSlot, source: ui.ExternalSource, object: u64, premultiplied: bool) -> bool needs { ui.WindowHost, ui.MacUnsafeHost } {
    if sh.core.host_handle() == 0u64 || !sh.caps.has(ui.CAP_EXTERNAL_TEX) { return false }
    let kind: u64 = match source {
        ui.ExternalSource.MetalTexture => 0u64
        ui.ExternalSource.PixelBuffer => 1u64
        ui.ExternalSource.Surface => 2u64
    }
    ui.MacUnsafeHost.set_external_texture(sh.core.host_handle(), slot.raw.to_u64(), kind, object, ui.engine.shell_flag(premultiplied)) == 1u64
        && sh.replace_slot(slot, true)
}
```

**The slot.** `ui.ExternalSlot.new(1u32)` gives an `Option` (slots 1 to 64). `ui.ImageId.external(slot)` gives the
image for `View.image` (read: `UI-SRC/gpu/abi.blood:664-703`, `UI-SRC/view.blood:2896`). BloodCAD uses slot 1.

**The right to call it.** `ui.MacUnsafeHost` is an `extern service` with one function (read:
`UI-SRC/host/abi.blood:517-522`). `main` gives it, together with our two services (2.3):
`provide { ui.WindowHost, ui.MacUnsafeHost, ShgMetal, ShgChip.Live, ... } { ... }`. Measured: this is enough.
`package.blood` needs no entry in `caps`, and the dependency `ui` has `allow_ffi: true` already.

**In a test.** `ui.Window.headless(.Dark)`, which the tests of this project use, has no host: it refuses each bind. A
test of a real bind opens `ui.Window.open(w, h, title, theme, ui.SurfaceMode.Headless { scale: .Retina2x })`. Both
measured inside `blood test`.

**Who does what:**

| Question | Answer | How sure |
|---|---|---|
| What is `object` | The address of an `id<MTLTexture>`, as a number | measured |
| Who owns the texture | We make it. The window holds a strong reference until the next bind or `clear_external` (`UI-SRC/mac/metal_mac.m:1947-1988`, `ui_abi.h:26-29`). A frame that samples it holds it until the frame is complete (`metal_mac.m:6479`) | read; memory after 40 new sizes: 22 MB, before 17 MB (measured) |
| When is a bind refused | No window. Slot 0 or above 64. `object` 0, or not a Metal texture. Another device than the window's. No `ShaderRead` usage. Not a plain 2D texture (`metal_mac.m:1947-1957`) | read; `object` 0 is measured |
| Which device | The window has a rule of its own: the only built-in chip from the list of devices, else the default device (`metal_mac.m:5272-5286`). Our file has a copy of this rule, so both have the same device | measured on this Mac. `MTLCreateSystemDefaultDevice()` gives the same one, but takes 26 to 38 ms |
| Cost of a bind | 0.003 to 0.014 ms | measured |
| Which format | Draw into `RGBA8Unorm`. Bind a view of the same texture with `RGBA8Unorm_sRGB` (`MTLTextureUsagePixelFormatView`), `premultiplied: true`. All 256 values of each channel then arrive unchanged. Without the view the colours are wrong by up to 73 levels | measured |
| New content in the texture that is bound | The next frame shows it, when the drawing is complete before the present. Without a new frame the old picture stays | measured |
| An empty slot | Draws nothing | measured |
| Does a frame of the window wait for our drawing | **No, not always.** When the present comes before the wait, a frame now and then shows a wrong view: in 23 of 1,500 turns an old picture, and with a new texture in each turn a black view in 6 of 1,500. The picture on the chip was right each time. In the order of 2.6 (step, wait, present) 0 of 6,000 frames were wrong. So step 9 is needed for each picture, not only to find a failure | measured with `present_offscreen` in a window that is not shown; expected for `present` to the screen |

**Two image ids, so no trap.** `shell_upload` gives `s.img` to `replace_image` today (`shell.blood:2409-2416`). For an
external slot `replace_image` gives back "no image" (`UI-SRC/window/shell.blood:940-946`, read). With one field the view
would be empty after a fallback. So `Shell` gets a second field:

| Field of `Shell` | What it is | Who writes it |
|---|---|---|
| `own` (new) | The id of the uploaded software picture | Only `shell_upload`: `s.own = sh.replace_image(s.own, ...)`, then `s.img = s.own` |
| `img` | What the view shows: `s.own`, or `ui.ImageId.external(slot)` | `shell_upload` and `shg_view` (4.2) |

**Why the software picture does not go through the slot too.** `Window.upload_external`
(`UI-SRC/window/shell.blood:1046-1054`) copies pixels into the slot, so one id would do. But it makes a new texture for
each picture (`mac/metal_mac.m:1990-2014`), and `replace_image` takes a free one from its ring (`:1870-1916`). Measured,
both ways in turn, at load 4; the pixels in the window are the same:

| Size | `replace_image` | `upload_external` | More with the frame around it |
|---|---|---|---|
| 780 x 706 px | 0.06 to 0.07 ms | 0.20 to 0.21 ms | 0.3 ms |
| 1560 x 1412 px | 0.33 to 0.34 ms | 0.85 to 0.87 ms | 0.7 ms |
| 2448 x 1484 px | 0.77 ms | 1.34 to 1.37 ms | 0.8 ms |

Everybody who uses the software would pay this for each picture. A second field costs nothing.

**Back to the software.** In one turn and in this order: the software draws, `shell_upload`, `ShgChip.hide`, `bgx_stop`,
the step of the panels. `hide` calls `Window.clear_external` (`UI-SRC/window/shell.blood:1069-1077`), so the window
drops its reference to our texture. Measured: upload, `hide` and `stop` take 2.0 to 3.4 ms (5.0 ms at load 15), and the
window shows the bytes of the software.

**Size and Retina.** The texture has exactly the pixels of the view: points times `scale`, as `Session.set_viewport`
gives them (`shell.blood:2419-2434`). The window samples with a linear filter, so only a picture of exactly this size
stays sharp (`shaders.metal.inc:922-973`, read). A new size makes a new texture at the next picture. While a person
drags the window edge, the loop waits inside the poll and the old picture is stretched, as today. Measured with
`Window.set_logical_size`: 24 sizes in one window hold the limits of 1.4, no pixel outside the view differs, and the
chip holds 59 MB at the end. A window that is not shown sends no event of its size. So a test gives the scene
`ui.Input.Resize` itself.

**The order rule.** Bind **before** the `step_host_with` that makes the frame. A bind between the step and `present`
makes the frame old: "submission rechecks the exact generation" (`UI-SRC/gpu/render_queue.blood:1-3`, read).

**Threads.** Everything runs on the main thread: events, recording, `bgx_*` calls, bind, step, present. Two things run on
other threads: the shader compiler, and the notice that a picture is complete. The compiler stores the finished
pipelines under a lock. The notice signals a semaphore, and `bgx_finish` waits for it with a limit. No thread calls
Blood, so our block needs no `allow_callbacks`.

**A ring of 4 textures.** The window has at most 3 frames in work (`metal_mac.m:45-49`, read). We draw into the
fourth, so we never draw into a texture that a frame still shows.

### 2.3 The FFI surface

`src/app/shell_gpu.blood` declares two services. Two are needed, because Blood refuses a `layer` that stands in for an
`extern service` (read: `references/language.md:275-286` of the toolchain). `ui` does the same with `HostTextProbe`.

| Service | Kind | Who uses it |
|---|---|---|
| `ShgMetal` | `extern service`: the C functions of the table below | Only the layer `ShgChip.Live` |
| `ShgChip` | A Blood `service` with the same steps in Blood types, and `show` and `hide` for the slot | The shell. A test gives its own layer, for example one whose `finish` fails |

```blood
pub service ShgChip {
    fn start() -> bool
    fn state() -> u64
    fn mesh(m: RenderMesh) -> bool
    fn draw(l: DrawList, w: u64, h: u64, samples: u64) -> u64              // the texture, 0 = no
    fn show(mut sh: ui.Window, slot: ui.ExternalSlot, texture: u64) -> bool
    fn hide(mut sh: ui.Window, slot: ui.ExternalSlot)
    fn finish(limit_ms: u64) -> bool
    fn text() -> str
    fn stop()
    // From stage 1b on:
    fn keep(keys: [u64]) -> u64
    fn mask(px: [u8], w: u64, h: u64) -> bool
    fn read(mut px: Vec<u8>) -> u64
    fn number(what: u64) -> u64
}
pub layer ShgChip.Live: ShgChip needs { ShgMetal, ui.WindowHost, ui.MacUnsafeHost } { ... }
pub layer ShgChip.Off: ShgChip { ... }                                      // no chip: every call says no
```

Measured: both services, the layers `Live` and `Off`, and a scripted layer in a test. Only `hide` was not a function of
the service there: the test program called `clear_external` itself. A function that draws needs only `ShgChip` in its
`needs` row, not the right of `ui.MacUnsafeHost`.

**The names start with `bgx_`** (classes of Objective-C with `Bgx`). The language has a package `gpu` already
(`gpu.Gpu`, read), so C names with `gpu_` could meet its names later. These are all functions of `ShgMetal`:

| Function | Stage | Arguments | Gives | What it does |
|---|---|---|---|---|
| `bgx_start` | 0 | - | 1, or 0 with a reason | Makes the device and the queue. 0 without a device, and for a chip that is not from Apple. Starts the shader compiler on another thread. With an open window it returns after 0.2 ms |
| `bgx_state` | 0 | - | 0 off, 1 compiles, 2 ready, 3 failed | A look at one number. The loop asks once each turn while it is 1 |
| `bgx_mesh` | 0 | `key: u64, pos: [f32], nrm: [f32], face: [u32], ends: [f32]` | 1, or 0 without room | Copies the draw data of one body. Called once for each key |
| `bgx_draw` | 0 | `w: u64, h: u64, samples: u64, cmds: [u32], items: [f32], draws: [f32], states: [u8], keys: [u64]` | the texture for `bind_external`, or 0 | Checks the list, encodes one pass, commits. Does not wait |
| `bgx_finish` | 0 | `limit_ms: u64` | 1 complete, 0 error or too late | Waits for the last `bgx_draw`, at most this long |
| `bgx_text` | 0 | `mut out: [u8]` | length | The last error, or the name of the chip |
| `bgx_stop` | 0 | - | - | Lets go of everything and never waits. `bgx_start` works again after it |
| `bgx_keep` | 1b | `keys: [u64]` | bytes still held | Frees every body that is not in `keys` |
| `bgx_mask` | 1b | `px: [u8], w: u64, h: u64` | 1 or 0 | Copies the mask of shadow and occlusion |
| `bgx_read` | 1b | `mut px: [u8]` | bytes, 0 = none | Reads the last picture. Only for the start test |
| `bgx_number` | 1b | `what: u64` | a number | For the bench: 0 microseconds on the chip, 1 microseconds of the call, 2 bytes of this process on the chip, 3 limit for the draw data |

A Blood slice arrives in C as a pointer and a length (measured for `[u8]`, `[u32]`, `[u64]` and `[f32]`). C must copy
the data before it returns, because Blood frees a buffer after its last use (`blood guide ffi`).

**`bgx_draw` trusts no number of the list.** It checks each range, each mesh key and each offset against the sizes of
the slices before it encodes. A wrong list gives 0 and a text, and the view falls back. Measured: 15 lists with one wrong
number each, a list with a part of a command, and a mask mark without a mask all give 0. The next right list draws.

**No call can hold the window.** `bgx_finish` has its limit. `bgx_stop` waits for nothing: a picture in work holds what it
uses, and its memory goes when the chip is done. Measured with a picture that takes much too long: `bgx_finish(500)`
gives 0 after 501 to 510 ms, `bgx_stop` returns after 0.1 to 0.3 ms, a new `bgx_start` works at once, and its first
picture is complete after 5 to 31 ms (load 5 to 15).

**Two traps in the start.** Metal accepts a pipeline whose pixel function is missing. It then draws nothing and says
nothing (measured). So the start checks each function by name. And the call of the compiler blocks, so it must not run
on the main thread.

**The list.** `cmds` has 6 numbers for each command, in drawing order:

| Number | Marks | Body | Edges of a body | Tint of a body (stage 1b) |
|---|---|---|---|---|
| 0 kind | 0 | 1 | 2 | 3 |
| 1 first | first mark in `items` | place in `draws` | place in `draws` | place in `draws` |
| 2 count | number of marks | triangles | segments | triangles |
| 3 mesh | - | place in `keys` | place in `keys` | place in `keys` |
| 4 flags | - | 1 = ghost, 2 = mirrored | - | 0 = the triangles of one face, 1 = the triangles whose byte in `states` is 1 |
| 5 states | - | first byte in `states`, a multiple of 256: one byte for each face | - | the same, with one byte for each triangle |

`items` has 16 numbers for each mark: kind, colour, alpha, run width, then 12 for the kind:

| Kind | From | The 12 numbers |
|---|---|---|
| 0 triangle, 1 light | `tri3`, `glow3` | 3 times (x, y, depth), then the part of the light at each corner |
| 2 stroke | `line2`, `line3` | first pixel and last pixel + 1 along the line, middle at both ends, depth at both ends, steep or not, exact width, then the line itself: `m0`, `major`, `n0`, `minor` (2.5) |
| 3 ring | `disc2`, `ring2` | centre, inner and outer radius |
| 4 rectangle | `rect2`, all text | first and last pixel in x and y |
| 5 sky | `clear` | the lower colour |
| 6 mask (stage 1b) | `ses_fx_passes` | - |
| 7 corners | `post_vignette` | the strength |

`draws` has 48 numbers for each body or its edges: the 3 x 4 matrix from the body to the view, the 3 x 3 matrix of the
normals, scale, width, height, perspective or not, the three depth numbers (2.5), colour, then for a body the look
(world up in the view, gloss, two tint colours, tint of the body, alpha, number of face states), or for edges the
width and their three depth numbers. A tint has the alpha, its three depth numbers and the
face number (-1 = the map in `states`).

The processor computes the matrices in 64-bit numbers and sends them in 32-bit numbers. All kinds of commands and marks
are in the test program.

**Meshes stay in the graphics memory, by a key of their content.** `RenderMesh` gets the field `key: u64 = 0`; 0 means
"not computed". `record()` (2.4) computes it for each mesh without one, in `s.meshes` and in `s.live.base_meshes`. All
bodies and edges of the window come from these two (read: `ses_scene.blood:379-392`, `ses_overlay.blood:164, 545`). A
clone keeps the key. No code changes a `RenderMesh` after it is built (read). The key covers exactly what `bgx_mesh`
sends:

```blood
/// Equal draw data, equal key. Never 0.
@overflow(wrap)
pub fn rs_mesh_key(m: RenderMesh) -> u64 {
    let h: u64 = 0x9E3779B97F4A7C15 ^ m.face.len()
    let k: u64 = 0xA0761D6478BD642F
    // Two numbers in each step. `pos` and `nrm` have 9 for each triangle, so the count can be odd.
    for i in 0..m.pos.len() / 2 { h = std.hash.wymix(h ^ (m.pos[i * 2].to_bits().to_u64() | (m.pos[i * 2 + 1].to_bits().to_u64() << 32)), k) }
    if m.pos.len() % 2 == 1 { h = std.hash.wymix(h ^ m.pos[m.pos.len() - 1].to_bits().to_u64(), k) }
    // The same two lines for `m.nrm`, then:
    for i in 0..m.face.len() { h = std.hash.wymix(h ^ m.face[i].to_u64(), k) }
    for i in 0..m.edges.len() / 2 { h = std.hash.wymix(h ^ (m.edges[i * 2].to_bits().to_u64() | (m.edges[i * 2 + 1].to_bits().to_u64() << 32)), k) }
    h = h ^ (m.edges.len() * 0x100000001B3)
    if h == 0 { 1 } else { h }
}
```

| Other key | Why not |
|---|---|
| A new number for each new `RenderMesh` | A tool that opens builds the draw data of the same bodies again (`ses_build_meshes`, `ses_scene.blood:15-19`, called at `ses_live.blood:274, 318, 334` and `geo_session.blood:69`). The chip would get and hold each body two times |
| The tag of `ses_meshes` (`ses_core.blood:586-612`) | 0 means "not known", the base bodies have none, and a body without its mesh has the same tag as with it |

*   The normals are in the key. `RenderMesh.build` smooths by the kind of a face, so equal corners can have other normals.
*   Measured: 6.5 ms for 500,000 triangles and 26 ms for 2 million. To build the draw data takes 37 ms and 750 ms. Two
    builds of one solid give one key. 5,887 meshes that differ by one or two signs have 5,887 keys.
*   Only `record()` computes keys. Who uses the software pays nothing.

**Which bodies are on the chip.** `shg_view` sends a mesh when the list names a key that the chip does not have.

*   Stage 0 frees no single mesh. When the memory limit is reached, `bgx_mesh` gives 0 and the software draws. For a
    hidden switch that is enough.
*   Stage 1b must free. A live tool makes new draw data at each move of the pointer (read: `ses_meshes` runs for each new
    `doc.rev`). So in each turn that draws, `shg_view` makes the list of the keys that are needed: all bodies, hidden ones
    too, and `s.live.base_meshes`. When it is not the list of the last call, it calls `bgx_keep`.

**Memory:**

| Item | Size | How sure |
|---|---|---|
| Draw data | 76 bytes for each triangle, 24 for each edge segment | read |
| 500,000 triangles | 37 MB, sent in 3 to 6 ms | measured |
| 2 million triangles | 151 MB, sent in 18 to 45 ms | measured |
| Ring of 4 at 2448 x 1484 px | 58 MB | computed |
| 4 samples, Apple chip | nothing more | measured |
| Limit for the draw data | A quarter of `recommendedMaxWorkingSetSize`, at most 2 GB. This Mac: 18,186 MB, so 2 GB | a choice |

Over the limit the view uses the software, and says so once. The draw data also stays in the main memory, because the
software and the picking need it.

### 2.4 Everything the view draws, and who draws it

The order is the one of `ses_draw` (`ses_overlay.blood:630-668`). "List" means: `Canvas` records it and the chip draws
it, at the same place in the order. The column "View moves" is stage 0 and stage 1b.

| # | What | Code | Canvas call | View moves | View at rest, stage 1b | Stage 2 |
|---|---|---|---|---|---|---|
| 1 | Sky | `ses_draw_bed` | `clear` | List | Software | List |
| 2 | Bed, grid, outline, corner marks, axes, bed label | `ses_scene.blood:321-371` | `tri3`, `line3`, `text2` | List | Software | List |
| 3 | Light on the floor | `ses_fx_floor_light` | `glow3` | List | Software | List |
| 4 | Bodies: hover, selection, tinted faces, ghosts, mirrored ones | `ses_draw_bodies`, `ses_tints` | `draw_mesh` | List, from kept meshes | Software | List |
| 5 | Shadow and occlusion | `ses_fx_passes` | `post_apply`; for a mask of another size `ses_fx_apply_scaled` (`ses_fx.blood:150-168, 214`), which writes `rgba` itself | None while the camera moves, as today. See the note | Software | Mask from the processor, multiplied by the chip |
| 6 | Smoothing of edges | `ses_fx_passes` | `post_smooth` | None, as today | Software | 4 samples |
| 7 | Edges of the bodies | `ses_draw_edges` | `draw_edges` | List, from kept meshes | Software | List |
| 8 | Outline of selected bodies | `ses_draw_selected_edges` | `draw_edges` | List | Software | List |
| 9 | Hovered and selected edges | `ses_draw_curve`, `ses_stroke3` | `line3` | List | Software | List |
| 10 | Tinted faces: the hovered face, the faces of the open step | `ses_overlay.blood:155`; `:99` and `:104` through `ses_tint_base_face` | one `tri3` for each triangle | List. See the note | Software | List |
| 11 | Print check: overhangs; warning at the bed | `ses_draw_overhang` (`ses_overlay.blood:232-248`) | one `tri3` for each triangle; `line3` | List. See the note | Software | List |
| 12 | Planes and axes, 3D curves, comb, control points | `ses_planes.blood`, `ses_curve.blood` | `tri3`, `line3`, `disc2`, `ring2` | List | Software | List |
| 13 | Sketch: grid, fills, outlines, points, snaps | `ses_draw_sketch` | `line3`, `tri3`, `disc2` | List | Software | List |
| 14 | Sizes and names on tags | `ses_tag` | `rect2`, `text2` | List | Software | List |
| 15 | Marks of the open tool, gizmo, arrow | `ses_draw_live_marks`, `ses_draw_gizmo`, `ses_draw_arrow` | `line2`, `line3`, `disc2` | List | Software | List |
| 16 | The XYZ sign at the corner | `ses_draw_triad` | `disc2`, `ring2`, `line2`, `text2` | List | Software | List |
| 17 | View name, scale bar, hint | `ses_hud` | `rect2`, `text2` | List | Software | List |
| 18 | Dark corners | `ses_fx_vignette` | `post_vignette` | List | Software | List |
| 19 | Frame rate, slow-step box, tips, panels | `shell_fps.blood`, `shell.blood` | none: `ui` nodes | `ui`, as today | `ui` | `ui` |
| 20 | Photo mode | `ses_photo_show` | writes `rgba` itself | Software, as today | Software | Software |
| - | X-ray, section view, view cube | do not exist | - | When they come they must use `Canvas` calls. Then both renderers have them | | |

**How the session records.** `Session` gets a second canvas, `sheet: Canvas`, with `rec = true` from the start. The
software canvas never records, so it keeps its size and its pixels.

```blood
/// Writes the view as a list for the chip into `s.sheet.dl`. False when there is nothing new to draw.
pub fn Session.record(mut s: Session) -> bool {
    if s.fx.photo || !s.view_dirty { return false }
    ses_meshes(mut s)
    ses_keys(mut s)                                    // `rs_mesh_key` for each mesh without a key
    let cam = s.cam
    s.cam = ses_shown(s)
    std.mem.swap(mut s.canvas, mut s.sheet)
    ses_draw(mut s, s.scale)
    std.mem.swap(mut s.canvas, mut s.sheet)
    s.cam = cam
    s.drawn_q = 0.0                                    // the software canvas is old now
    s.view_dirty = false
    true
}
```

(Measured: two canvases that are fields of one struct change places in this way.)

| State | What `record()` does | Why |
|---|---|---|
| `view_dirty` | Needs `true`, leaves `false` | The change is drawn, as after `render` |
| `drawn_q` | Sets 0.0 | "The software canvas shows nothing of now." `ses_settle` already draws again when `drawn_q < s.scale` (`ses_fx.blood:231`) |
| `s.fx.smoothed`, `s.fx.mask`, `s.fx.mask_key` | Nothing | They belong to the software canvas and to the last settle. The branch below returns before `ses_fx.blood:189` |
| `s.canvas` | Nothing | It was not there during the drawing |

`Session.render` (`session.blood:384-398`) needs one more condition, or it would call an old canvas fresh:

```blood
    if !s.view_dirty && s.drawn_q > 0.0 && !(full && s.drawn_q < s.scale) { return false }
```

With the software nothing changes: `drawn_q` is 0 there only at the start and after Photo mode, and `view_dirty` is true
in both cases (read: `session.blood:343`, `ses_fx.blood:318-320`).

**Save picture after a turn of the chip** draws with `render(true)`, so its bytes are right. But it also sets
`view_dirty = false`, and then the chip would miss a change of the same turn. So `shell_export` keeps the old value of
`view_dirty` and puts it back, only when the chip draws the view.

**Shadow and smoothing on a recording canvas.** `ses_fx_passes` gets a branch as its first lines:

```blood
    if s.canvas.rec {
        // Stage 1b: the kept mask as one mark. Stage 0 has only the `return`.
        if ses_fx_settle_key(s) == s.fx.mask_key { dl_mask(mut s.canvas.dl) }
        return
    }
```

*   So a list never computes a mask, never smooths, and never calls `post_apply`, `ses_fx_apply_scaled` or `post_smooth`.
    (Read: all three return at once on a canvas without pixels. So a call by mistake loses the shadow but breaks nothing.)
*   The one mark stands for both software functions. The shader takes the nearest pixel of the mask, `x * mw / w` and
    `y * mh / h` in whole numbers. With a mask of the size of the picture this is `post_apply`, else
    `ses_fx_apply_scaled`. Measured with masks of another size, by the rule of 1.4: 96 views and no fault.
*   `post_vignette` gets its own record branch, before its test of the size of `rgba`.

**A redraw while the camera stands still** (a hover, an open tool) counts as "moves" in stage 1b. The kept mask then
multiplies the GPU picture, as today for the soft picture. Without that the shadow would vanish at each hover. Stage 0
has no mask, so there the shadow does vanish until the settle.

**The note to lines 10 and 11.** Today four places add one `tri3` for each triangle. As single marks this is slow
(measured): 100,000 triangles take 9.0 ms to write into the list, 500,000 take 45 ms. An imported mesh can have one face
with all its triangles. So stage 1b adds the command "Tint". It draws the kept mesh of the body again, in one colour:
only the triangles of one face, or the triangles whose byte in a map is 1. The map of the print check also has the value
2, for a triangle that rests on the bed (`printcheck.blood:80`): it gets no tint. The draw data keeps the order of the
triangles of the solid (read: `raster.blood:349`), so the map of today fits.

| Whole picture at 1560 x 1412 px (measured) | 100,000 triangles | 500,000 | 2 million |
|---|---|---|---|
| Each triangle as a mark | 11.4 ms | 55 ms | - |
| One tint of a face that has all triangles | 4.6 to 4.7 ms | 6.4 to 9.3 ms | 14 to 15 ms |
| One tint with a map | 4.6 to 4.9 ms | 7.7 to 8.1 ms | 19 to 21 ms |

The call is `Canvas.tint_tris`. The four places ask `canvas.rec`. When the canvas paints, today's loop runs, so the
software pictures stay byte-exact.

| Place | Body and mesh of the tint | Colour, alpha |
|---|---|---|
| `ses_overlay.blood:155`, hovered face | `s.doc.bodies[i]`, `s.meshes[i].mesh` | `pick_hover`, 60 |
| `ses_overlay.blood:99`, faces of the open step | `s.live.base[i]`, `s.live.base_meshes[i].mesh` | `pick_select`, 80 |
| `ses_overlay.blood:104`, hovered face while a tool is open | the same | `pick_hover`, 70 |
| `ses_overlay.blood:232-248`, overhangs | `s.doc.bodies[i]`, `s.meshes[i].mesh`, with the map | `bad`, 160 |

### 2.5 The drawing rules

The test program used these rules and gave the numbers of 1.4. The builder uses them as they are. `f`, `r` and `u` are
the directions of `rs_view` in `camera.blood`, `near` is its near distance, `scale` its pixels for each mm at
distance 1.

| Topic | Rule |
|---|---|
| Target | `RGBA8Unorm`, `Depth32Float`. The depth is not stored |
| Position with perspective | `clip = (2 * scale / w * lx, 2 * scale / h * ly, near, lz)`. The chip then cuts at `near`, exactly where the software cuts |
| Position without perspective | `depth = a - b * lz`, with `b = 1 / (far - near)` and `a = 1 + near * b`. `far` is the farthest corner of the box of all bodies, and 1 mm more |
| Depth of a body | Reversed: 1 is near, 0 is far, cleared to 0. Test `Greater`, writes. So of two equal depths the first one wins, as in the software |
| Depth of a mark | Test `GreaterEqual`, does not write. The software lets a mark win when it is a little behind: `rs_fill` (`raster.blood:223-230`) and `rs_stroke` (`:749`) test with the factor 1.0005 and an addition. The mark gets this allowance in its depth: with perspective `near / z * 1.0005 / (1 - k)`, without `a - b * (z - k) / 1.0005`. `k` is `max(width, 1) / scale` for lines and `1 / scale` for triangles and light |
| Marks without a depth test | Depth 1 |
| Depth clip | `Clip` for bodies, `Clamp` for marks and edges |
| Which side shows | Counter-clockwise in front, back faces culled. A mirrored body swaps the winding |
| Light | `rs_shade` (`raster.blood:451-486`) for each corner, in the vertex shader. Its colour depends only on the normal. So a flat triangle, which the software lights once (`:582-592`), gets one colour here too. The colour between the corners is linear on the screen: `center_no_perspective` |
| Tint | The byte of the face, or the byte of the body when it is 0. Hover mixes 0.25, selection 0.55, as `rs_shade` |
| Ghost | Alpha 128/255, blends, and writes its depth |
| Blending | In the sRGB numbers, as the software: the target is plain `RGBA8Unorm` |
| A line | Two triangles. Its ends are whole pixels along the long axis: `floor(min)` and `floor(max) + 1`. Its width across is `max(1, floor(width * stretch + 0.5))`, and the two triangles are 2 px wider |
| **The pixels of a line** | The pixel shader decides, with the rule of `rs_stroke`: see below the table |
| The depth of a line | Taken at the centres of the first and last pixel. It stops at the ends of the line. The middle of the two triangles does **not** stop there: it follows the line itself. (The first test program stopped both, and all long lines were tilted.) |
| Ring and disc | A square around it. The pixel shader computes the same cover as `rs_annulus`, from the pixel centre |
| Text and rectangles | Whole pixels, computed on the processor as today |
| Light on the floor | Added, not blended. `floor(colour * part + 0.5 + noise)` with the 4 x 4 table of `raster.blood` |
| Mask | One pair of triangles over the picture, drawn with blending. `m` is the byte of the nearest mask pixel. The picture is multiplied by `(m + 1) / 256`; 255 changes nothing |
| Corners | The same pair. The picture is multiplied by `floor(256 - 256 * strength * s + 0.5) / 256` with the ramp `s` of `post_vignette`. Then `max(0, noise / 256 - 0.5) / 255` is added, with the 4 x 4 table of `post.blood:876` |
| Shader text | Stored as text in the program (2.8, "The start") |

**The pixels of a line.** The chip rounds the corners of a triangle to 1/256 px. So two triangles alone can put a line
into the next row of pixels, for its whole length. The pixel shader computes the row again, from the same numbers as the
software (`raster.blood:738-745`):

```metal
// `line`: m0, major, n0, minor. `run`: the width in whole pixels.
static bool on_stroke(float2 px, float4 line, float run, bool steep) {
    float k = steep ? px.y : px.x, n = floor(steep ? px.x : px.y);
    float t = line.y == 0.0 ? 0.0 : clamp((k - line.x) / line.y, 0.0, 1.0);
    float first = floor(line.z + line.w * t - run * 0.5 + 0.5);
    return n >= first && n < first + run;
}
```

*   A pixel that is not on the line shows nothing. The shader for marks gives colour and alpha 0. The shader for edges
    calls `discard_fragment()`, because edges do not blend.
*   Measured in 24 views: with this rule the clean pictures have at most 0.011 % of the pixels over 2 levels and 4 lone
    pixels. Without it 0.072 % and, in one view of a larger set, 57 lone pixels.
*   The price (measured at 1560 x 1412 px, at the pace of a window): with 514,500 edges the picture takes 13.5 to 15.2 ms,
    and 6.9 to 11.3 ms without the rule. A body without edges has no price. Three other forms did not help:
    `[[early_fragment_tests]]`, blending in place of `discard_fragment()`, and narrower triangles.
*   With 4 samples the rule does not count. The lines have their true width there. That needs a second pixel function
    without `discard_fragment()`: 14.7 to 15.4 ms in place of 17.8 to 18.8 ms with 2.1 million edges (measured).

Three rules for the code that the test program broke. Metal's own checks found the first two:

1.  A buffer offset must be smaller than the buffer. A body without face states uses offset 0.
2.  Each texture that a shader names must be set. A list without a mask gets a white one of 1 x 1.
3.  That small texture is only there for rule 2. A list without a mask must not have a mask mark, or the picture is not
    multiplied by the right mask. `bgx_draw` refuses a mask mark when no mask was sent.

The kind "Tint" uses the vertices of a body, both sides, the depth clip `Clip`, the depth allowance of a triangle mark,
no depth write, and the blending of a mark. The vertex shader puts all other triangles outside the picture.

**A note to section 2.6.** Sections 2.6 and 4.3 belong to the builder of stage 1a, so this revision did not change them.
2.6 still has names of the first draft: read `gpu_mesh` as `bgx_mesh`, `gpu_draw` as `bgx_draw`, and `gpu_finish(2000)`
as `bgx_finish(500)`. Step 9 and its fallback are the function `shg_done` (4.2). Stage 0 adds it, not stage 1b.

### 2.6 One turn of the loop

Before stage 1a a moving turn with an event showed two frames (read: a message makes the scene "Rebuild", so the first
step of such a turn is never idle: `UI-SRC/step.blood:1628-1630`). Each `present` waits for the screen. Measured in a
`ui` window on the screen, which reads its events in each turn, with `bind_external`:

| Order of one turn | 1,944 triangles, 1560 x 1412 px | 497,664 triangles, 1560 x 1412 px | 1,997,574 triangles, 2448 x 1484 px, 4 samples |
|---|---|---|---|
| Step, present the old picture, draw, step, present (before stage 1a) | 30.0 turns per second | 29.9 | 30.0 |
| Step, draw, step, present | 60.0 | 59.7 | 60.0 |

The system counted 58.5 to 60.0 frames per second on the glass in each run, and at most 2 that were skipped. With the
old order every second frame is the old picture. With the new order at most 2 of 240 turns took more than 20 ms,
and the longest took 32 ms. An earlier round, with other programs at work, gave 47 to 51 turns per second with the new
order and 28 with the old one.

BloodCAD itself had the same limit: 30 new pictures per second before stage 1a, 60 after it (4.3). A turn of a camera
move without events had one frame already.

So the new turn is (`shell_turn` in `shell.blood`):

```
 main thread                                                          the chip
 -----------                                                          --------
 1  poll: events go to shell_on
 2  step 1: the panels as the events left them. Do not present.
    Only when slow work follows in this turn, present first: `shell_slow`, `shell_waits`, `photo_slow` (4.3)
 3  command, geometry process, size of the view, move of the camera
    A long answer of the process waits to be read: present before it (`geo_heavy`, 4.3)
 4  record the list                          0.2 to 0.4 ms
 5  bgx_mesh for each new body                3 to 6 ms for 500,000 triangles, once
 6  bgx_draw: check, encode, commit           0.2 to 0.5 ms ------->  draws the picture
 7  bind_external                             0.003 to 0.014 ms            |
 8  step 2 (only when something changed)      the panels                   |
 9  bgx_finish(500)                           waits  <---------------------'
10  present once, when a frame waits (`shell_show`)
```

*   The panels and the chip work at the same time (steps 8 and 9).
*   Step 9 comes before `present`. So no frame shows a picture that is not complete, and a fault is known before the
    window shows it.
*   When step 9 gives 0: draw with the software, `replace_image`, invalidate, step again, present. Measured: in the same
    turn, after a step with the texture of the chip, the window shows the software picture with no differing pixel. With
    500,000 triangles such a turn takes 41 to 44 ms.
*   When nothing changes, the loop draws nothing, as today.
*   Step 2 is the function `shell_turn_open`, steps 8 and 10 are `shell_turn_close` (4.3). `shell_turn` and `sht_turn_one`
    of `shell_trace.blood` both call them, so the order that matters is written once. What stands between them is still a
    copy in `sht_turn_one`, and it says so.
*   `shell_live` opens the window and calls `shell_turn` until it closes. What lives as long as the loop (the geometry
    process, the writer of the journal, the settings that are on the disk) is in `ShellLoop`. So a test can run the turn
    of the real loop.
*   Step 9 and its fallback are the function `shg_done`, which stage 0 adds (4.2). It stands between the second step of
    the panels and the present, so `shell_turn_close` calls it, before `shell_show`. Code that runs between
    `shell_turn_open` and `shell_turn_close` comes too early for it.
*   A step without a present is allowed in `ui`. Each step writes the whole frame again, and the window keeps the kind of
    a frame that waits and joins it with the next one (read: `UI-SRC/window/core.blood:273-338`). So nothing of step 1
    is lost, and step 10 also shows a frame when only a panel changed. `present` gets the kind `Idle`, and the window
    joins it with the kind that waits. Measured for the picture: the pixels are right.
*   The window keeps two records of a frame that waits: one for the screen (`has_pending_submit`, `present`) and one for
    a picture without a place on the screen (`has_pending_offscreen`, `present_offscreen`). Each step fills both, each
    present empties its own. The loop of a script uses the second one, so the two functions take `offscreen: bool`.
*   A change of a panel shows together with the picture of its turn, so it waits for that picture. Before stage 1a it
    showed first. It still does when slow work follows in the same turn (4.3).
*   The last frame shows again in two cases, both in `shell_show`. The system had no place for it (`present` gives 0 and
    `ui` forgets the frame: `UI-SRC/window/shell.blood:1308-1322`): again after 0.5 s, until the window takes it. Or it
    said that something still moves, and now nothing does: one more frame says so, because the screen wakes the loop at
    each refresh until then. `ui` has the second rule in its own loop only (`UI-SRC/window/run.blood:66-71`).

**A window that nobody sees.** macOS shows a window only when the program reads its events. A window that is not shown
takes about 120 frames per second and none comes to the glass (measured). `--shot` opens such a window. So a loop that
counts its own frames proves nothing. Only the count on the glass does (4.4).

### 2.7 Picking stays on the processor

**The reasons:**

1.  Picking does not use the id buffer today. It sends a ray through the triangles (`ses_pick_face`,
    `ses_core.blood:116-138`; `pc_raycast`, `printcheck.blood:317-329`). Only the shadow and occlusion passes and the
    tests read `Canvas.id` and `Canvas.depth`.
2.  The ray gives a point on the exact plane, and it finds the edge under a pointer that is a little beside it. An id
    buffer gives only the triangle.
3.  Both renderers then select the same thing, and the tests need no chip.
4.  Reading an id back costs a wait of one picture, and a second target in the graphics memory.

**The cost (measured):** one ray through all triangles takes 1.4 ms at 500,000 triangles and 6.8 to 8.7 ms at 2 million.
A hover needs one ray for the face, and one for each edge near the pointer until one shows, mostly one
(`ses_pick_any`, `ses_core.blood:234-248`). So a hover near an edge costs about 2.8 ms and 14 to 17 ms (computed). At 2
million triangles the ray takes longer than the picture. A tree of boxes makes it short; Photo mode has one
(`rt_bvh.blood`). That is a separate item. Stage 3 measures whether it is needed.

### 2.8 Which renderer draws, and what happens when it fails

**The setting.** `settings.json` gets the field `renderer`: `"auto"`, `"gpu"` or `"software"`. Like the others, the
field is there only after the person changed it (`theme.blood:223-241`). Without it: Auto. **Auto equals GPU on a Mac
whose start test passes.** They differ in one point. When the chip cannot draw from the start, GPU says the reason in the
window, and Auto writes it only to the error stream.

**The rule** is three pure functions in `shell_gpu.blood`, so a test checks each line of it without a chip:

```blood
// The setting, and the value of `--renderer`.
pub const SHG_AUTO: u8 = 0
pub const SHG_GPU: u8 = 1
pub const SHG_SOFT: u8 = 2
// What the window knows about the chip.
pub const SHG_OFF: u8 = 0       // not started
pub const SHG_STARTS: u8 = 1    // the shader compiler works
pub const SHG_GOOD: u8 = 2      // the start test passed
pub const SHG_NONE: u8 = 3      // no chip, a chip that is not from Apple, refused shaders, or a wrong test picture
pub const SHG_LOST: u8 = 4      // failed once. A second try comes
pub const SHG_GONE: u8 = 5      // failed twice

/// The setting of this run: the argument, else the software for a script, else the saved setting.
pub fn shg_set(saved: u8, arg: Option<u8>, script: bool) -> u8

/// True when the chip draws the view. `room`: the draw data of all bodies is under the limit of 2.3.
pub fn shg_choose(set: u8, chip: u8, room: bool) -> bool { set != SHG_SOFT && chip == SHG_GOOD && room }

/// What the window says when one of these changes, "" = nothing. `asked`: the person just used "Next renderer".
pub fn shg_note(set: u8, chip: u8, room: bool, asked: bool, why: str) -> str
```

| Where | Renderer |
|---|---|
| The window | The saved setting |
| `--shot` and `--trace`, so all checks with scripts | Software |
| `blood test`, the command line, the geometry process | Software |
| `--renderer auto`, `gpu` or `software` in the arguments | That one, for this run. It is not saved. Another name gives an error and the exit code 2 |

*   **No Metal device.** The `ui` window itself needs Metal, so such a Mac has no window at all today (read:
    `ui_metal_create` gives NULL). The command line works there. This design changes nothing about it.
*   **A remote session.** With Screen Sharing the program runs on its Mac and uses the chip there. So there is no
    special rule. Over SSH there is no window. Not measured.
*   **A virtual Mac.** `bgx_start` and the start test decide. Not measured.

**"Next renderer"** (command 135, group View) goes through three states:

| From | To | Saved as | What happens |
|---|---|---|---|
| Auto | GPU | `"gpu"` | The chip goes on to draw. When it does not draw, it starts again |
| GPU | Software | `"software"` | The software draws. The chip stops and its memory is free |
| Software | Auto | `"auto"` | The chip starts. The software draws until the start test is good |

*   Each change forgets an earlier failure. So the command is the way out of each state, also of `SHG_GONE`.
*   The command is newer than the argument `--renderer`. After it the argument does not count any more.
*   The session only changes its field `renderer`. The shell sees that in the same turn, starts or stops the chip, says
    the message, and (only in `shell_live`) saves the setting.

**The start.** The shader text is compiled on the person's Mac, because this Mac has no Metal compiler to do it before
(`xcrun -f metal`: "not a developer tool or in PATH", measured). The first start took up to 0.74 s. Later ones took 1 to 3
ms, because macOS keeps the result (measured). The software draws until `bgx_state` is 2. The person sees no difference,
because the pictures are the same. Measured: a mistake in the shader text and a missing function both give the state 3
and the reason in `bgx_text`.

**The start test (stage 1b).** When the state is 2, and before the first real picture, both renderers draw a small scene
of 160 x 120 px: a box, a round body, edges, a line, a ring and a text. The program reads the picture back and compares.
Measured with 24 views of the test scene at this size: 1.5 ms for one view, up to 5.8 ms for the first one; at most 0.53 %
of the pixels over 2 levels and at most 7 lone pixels. Lines are a larger part of a small picture, so L1 does not fit
here. The limits of the start test are 2 % over 2 levels and 30 lone pixels. It protects against a driver that draws
wrong pictures.

**The marker (stage 1b).** A fault in the driver can stop the program itself. Then the next start would do the same
again, and a person who only has the window has no way out. So a small file marks the two moments with the most risk: the
start test, and the first picture of the view.

1.  `shell_live` takes the lock `~/.bloodcad/chip_test.lock` (as `shell_journals` does, `shell_files.blood:60-109`) and
    writes the file `~/.bloodcad/chip_test`.
2.  It starts the chip and makes the start test. Then it removes the file.
3.  It writes the file again before the first picture of the view, and removes it when that picture is complete. Then it
    gives the lock back. A normal end of the program also removes the file.

| At the start, with the setting Auto or GPU | What happens |
|---|---|
| There is no marker | The three steps |
| There is a marker, and its lock is free. So a program stopped there | The chip does not start. The setting is saved as Software, the marker is removed, and the window says message 5 |
| The lock is taken. So another window makes its start test now | The chip starts, without a marker |
| `--renderer gpu` or `--renderer auto` is in the arguments | An old marker does not count. The three steps |

*   Only `shell_live` writes the marker and the setting. Scripts, tests and `--compare` never do.
*   With the setting Software nobody looks at the marker.
*   Measured in the test program: the file and the lock, also after `kill -9`.
*   The marker does not see a program that stops in a later picture. When the same model opens again at the next start,
    its first picture has the marker. Else the way out is `bloodcad --renderer software`.

**Failures at run time:**

| What fails | How the program knows | What happens |
|---|---|---|
| A picture takes too long | `bgx_finish(500)` gives 0 after 500 ms | A failure |
| An error of the chip (no memory, a hang) | `bgx_finish` gives 0, from the status of the command buffer | A failure |
| The list is wrong (our fault), or a mesh does not get its memory | `bgx_draw` or `bgx_mesh` gives 0 | A failure |
| The window refuses the bind | `ShgChip.show` gives false | A failure, with message 2 |
| The model is over the limit | The sum of the draw data, before anything is sent | No failure. The software draws until the document needs less |
| The program itself stops in the driver | The marker, at the next start | See above |

*   **The first failure of a run.** The software draws the same view in the same turn (2.2, "Back to the software"). The
    chip stops. The state is `SHG_LOST`. 30 seconds later, when the view rests, the chip starts again with the marker and
    the start test. When that is good, the chip draws from the next change on. After 1,000 good pictures the first
    failure is forgotten. So a late picture now and then has no lasting effect.
*   **The second failure.** The state is `SHG_GONE`: no more tries until "Next renderer" or the next start. So a chip that
    hangs holds the window two times, for half a second each.
*   **Why 500 ms.** The three time files of `review/` (section 6) hold 9,120 pictures, with each form of the shader that
    was tried. One took 262 ms (a form that is not used, 4 samples, 2.1 million edges) and one 92 ms. All others took less
    than 52 ms (measured). The cause of the late one is not known. A shorter wait would call a late picture a fault.
*   **No failure can lose work.** The document is in the session, the chip has only copies, and the journal does not
    depend on the renderer.
*   A failure does not change the setting. Only the marker does.

**The messages.** Each is one line and shows for 2.5 s, like all others (`shell.blood:580-592`). Messages 1 to 5 come with
Auto and with GPU:

| # | When | Text |
|---|---|---|
| 1 | The first failure | `The graphics chip could not draw the view. The processor draws it now` |
| 2 | The first failure, when the window refused the bind | `The window did not take the picture of the chip. The processor draws the view now` |
| 3 | The second failure | `The graphics chip failed again. The processor draws the view. "Next renderer" tries the chip` |
| 4 | The model is over the limit | `This model is too large for the graphics chip. The processor draws the view` |
| 5 | A marker was there at the start | `The program stopped while it tested the graphics chip. The processor draws now. "Next renderer" tries again` |
| 6 | "Next renderer", and the chip draws | `Renderer: GPU. The graphics chip draws the view` |
| 7 | "Next renderer", and the chip starts | `Renderer: Auto. The graphics chip starts now` (or `GPU`) |
| 8 | "Next renderer" to Software | `Renderer: Software. The processor draws the view` |
| 9 | The chip cannot draw: after "Next renderer", and at each start with GPU | `Renderer: GPU. The processor draws the view: REASON` (or `Auto`) |

REASON is one of these: `this Mac shows no graphics chip`, `this view needs a chip from Apple`,
`macOS refused the drawing program`, `the test picture of the chip was wrong`, `this model is too large for the chip`,
`a script runs`. The technical text of `bgx_text` goes to the error stream, in a line that begins with `chip:`.

**What the person sees all the time.** The frame rate readout gets one word at its end, `GPU` or `CPU`:
`60 fps · 9.1 ms · 498k tri · 1560x1412 · GPU`. In scripts the readout has no numbers
(`shell_fps.blood`: `fps_text`). It gets no word there, so their pictures do not change.

### 2.9 What stays ready for Photo mode on the GPU

The device, the kept meshes, the ring of textures, the bind, the setting and the fallback do not depend on `bgx_draw`, so
Photo mode can use them. The meshes keep three corners for each triangle, without an index, and that is the input that
the ray tracing of Metal takes (expected). Until then Photo mode works as today: it writes `Canvas.rgba`,
`shell_upload` shows it, and the chip does not draw.

--------------------------------------------------------------------------------

## 3. Alternatives

| Alternative | Good | Why not, or when |
|---|---|---|
| **A. Wait for the `gpu` package of Blood** | No Objective-C; all systems | It has no backend in 0.0.23 and 0.0.25, only a simulator (roadmap study). Nobody knows when it comes. The list and the drawing rules can move to it later, so nothing is lost |
| **B. Our own Metal layer beside the `ui` window** | Full control of the display | Two layers must change size and appear together. `ui` nodes over the view (frame rate, tips, messages) then lie under or over a foreign layer. A window with a native view turns off the live layout while a person drags its edge (`UI-SRC/window/shell.blood:471-476`, read). The hook works, so this costs more and gives less |
| **C. The post pass of `ui`** (`blood_mac_set_post_pass`) | One command buffer | It draws after all panels, so it covers them (read). Only C code can reach it |
| **D. More threads for the software rasterizer** | Every system; byte-exact is possible with bands | It helps by the number of cores: at most 4 to 6 times on this Mac (expected), less on an old Mac with 2 or 4 cores. A Retina picture needs 4 times the pixels, so the gain is gone. It makes the machine hot. **Kept as a separate item**: it helps `--shot`, other systems, and Macs without a chip from Apple |
| **E. The chip draws the bodies only; the processor draws the rest on a clear picture above** | A small Metal file | The upper picture needs a clear, a draw and a copy of 9 to 15 MB for each frame. Grid lines, sketch lines and tints test against the depth of the bodies, so the depth must come back from the chip. The full list costs 7 more kinds of marks in one shader, and those are written and measured |
| **F. Draw on the chip, read back, `replace_image`** | Needs no hook | One wait and two copies for each picture. **Kept as plan B of stage 0** |
| **G. An IOSurface in place of a Metal texture** | Not tied to the device of the window (read) | One more object and no gain here. **Kept as the first try when stage 0 finds that the bind is refused** |
| **H. Light for each pixel in place of each corner** | Smoother round bodies | Another picture than the software's: the compare tool would be blind |
| **I. A shader library that is compiled before** | No compiler at the start | The compiler comes with Xcode, which this Mac does not have. The start in the background costs nothing |

--------------------------------------------------------------------------------

## 4. Stages

Each stage is a branch from `main` and ends with one merge. **The order is 1a, 0, 1b, 2, 3.** The section numbers are
older than this order. After each merge the program is complete and can ship.

| Stage | What the person gets | Setting | Done when |
|---|---|---|---|
| **1a. One frame for each turn** (4.3; built, not merged) | The view moves up to twice as often, with the software too | none | A moving view makes one frame for each turn |
| **0. Proof** (4.2) | Nothing. A hidden switch, `--renderer gpu` | none | Six rules with numbers, all by script. Go or no-go |
| **1b. The moving view** (4.4) | A sharp and fast view while it moves; the setting | Auto = GPU | The checks of 4.4 |
| **2. The view at rest** (4.5) | Smooth edges, no change of the picture when the view stops | Auto = GPU | The checks of 4.5 |
| **3. The gate and the public numbers** (4.6) | True numbers | Auto = GPU | The checks of 4.6 |

All tests and checks of the project must pass at each merge:

```sh
export PATH="$HOME/.blood/toolchains/v0.0.23:$PATH"
blood test
blood check
blood build bw.main -o out/bloodcad_next --release
tools/check/pass/run.sh --shots --strict            # ends with 0
out/bloodcad_next --exact-check out/xc              # speed and curves against the baselines
```

**"The software pictures are unchanged"** in a done-when means that these commands end with that sentence:

```sh
# With the program of the commit before the stage. The folder out/shots_before must not exist yet.
tools/check/pass/run.sh --shots && cp -R out/pass/shots out/shots_before
# With the program of the stage.
tools/check/pass/run.sh --shots && diff -r out/shots_before out/pass/shots && echo "the software pictures are unchanged"
```

The picture of Photo mode counts too: since `746d552` a script traces by a clock of its own (read). Stage 1b adds a
command. A picture that shows the command list can change then, and the commit names it.

An **owner checkpoint** needs a person at the screen. It is never a condition for a merge.

### 4.1 The block for `package.blood`

House rule 6 of `AGENTS.md` says: do not edit `package.blood`. **This block is the one exception, and the owner approved
it on 2026-12-28.** It goes before the closing brace:

```blood
    ffi: .Some { value: Ffi {
        symbols: ["bgx_*"]
        macos: Link {
            c_sources: ["src/render/gpu_mac.m"]
            c_flags: ["-std=gnu23", "-fobjc-arc", "-O2"]
            frameworks: ["Metal", "Foundation"]
        }
    } }
```

*   Measured: this block checks, tests and builds in a test package on macOS, together with `ui`.
*   The shader is its own file, `src/render/gpu_view.metal`. `gpu_mac.m` takes it with `#embed "gpu_view.metal"`, which
    needs `-std=gnu23`. Measured: a change of the shader file alone gets into the next build.
*   There is no entry for Linux and Windows, because `package.blood` has no such targets today. Whoever adds one also adds
    a file whose functions give 0.
*   No other line changes. `package.lock` stays the same, because there is no new package.

### 4.2 Stage 0: the proof

**The question:** does the hook work in BloodCAD's window, with its panels, its sizes and its loop? The test programs
answered it for a window with one image only.

**Before the start:**

1.  Stage 1a is merged. This stage uses its `shell_turn_close`.
2.  The sources of the last test program are in the archive: `tar -tzf docs/superpowers/specs/gpu-view-probe.tar.gz` lists
    a folder `review/`. Start from that folder and not from `final/`: the line rule of `final/` cannot hold the limits
    of 1.4. Section 6 says what is in it.

**Not in this stage:** the setting, the messages, the start test, the marker, the second try, the mask, the command
"Tint", `bgx_keep`, `bgx_mask`, `bgx_read` and `bgx_number`. The hidden switch works without them: all tints are single
marks, the shadow goes away while the view moves or a hover changes it, and a failure ends the use of the chip for this
run.

| File | Change | Why |
|---|---|---|
| `package.blood` | The block of 4.1 | The Metal file |
| `src/render/gpu_mac.m` (new) | The 7 functions of 2.3 that have a 0 in the column "Stage" | The drawing |
| `src/render/gpu_view.metal` (new) | The shaders for bodies, edges and marks, by the rules of 2.5 | |
| `src/render/draw_list.blood` (new) | `DrawList`, `dl_new`, `dl_mark`, `dl_mesh`, `dl_edges`, the layout of 2.3 | The list |
| `src/render/raster.blood` | `Canvas` gets `rec: bool` and `dl: DrawList`. `RenderMesh` gets `key: u64 = 0`. `rs_mesh_key` (2.3). The branch "record" in `resize`, `clear`, `draw_mesh`, `draw_edges`, `rs_tri`, `rs_stroke`, `rs_annulus`, `rect2`, `glow3` | The one place where drawing splits |
| `src/render/post.blood` | The record branch in `post_vignette` | |
| `src/app/session.blood` | The canvas `sheet`, `Session.record()`, `ses_keys`, one more condition in `render` (2.4) | The session gives a list |
| `src/app/ses_fx.blood` | `if s.canvas.rec { return }` as the first line of `ses_fx_passes` | 2.4 |
| `src/app/shell_gpu.blood` (new) | The services `ShgMetal` and `ShgChip` with the functions of this stage, the layers `Live` and `Off`, `ShgView`, `shg_start`, `shg_view`, `shg_done` | The window side |
| `src/app/gpu_check.blood` (new) | `gck_compare` (the four limits), `gck_fault` (the rule of 1.4), `--compare`. In its tests: the scene and the faults on purpose | The compare tool |
| `src/app/shell.blood` | The fields `own` (2.2) and `chip: ShgView`. `app_opts`. `shell_live` calls `shg_view` in place of `render(false)` and `shell_upload`. `shell_turn_close` calls `shg_done`. `--renderer` and `--compare` in `shell_shot_args`. `shell_export` keeps `view_dirty` (2.4) | |
| `src/app/shell_trace.blood` | `sht_turn_one` and `sht_bench_swipe` call `shg_view` in the same way | The scripts take the same path |
| `src/app/shell_fps.blood` | While the chip draws the view, a readout with numbers shows the size of `sheet` and ends with ` · GPU`. In scripts it has no numbers, so nothing changes there | Rule 4 and the owner checkpoint see who draws |
| The tests that run a turn (`shell_trace`, `shell_tests`, `shell_b2_tests`, `shell_nudge` and others) | `ShgChip.Off` in their `provide`. `blood check` names each place | A new service in a `needs` row |
| `src/main.blood` | `ui.MacUnsafeHost`, `ShgMetal` and `ShgChip.Live` in `provide`. The line that sends unknown words to the command line lets `--renderer` through | The rights and the switch |
| `AGENTS.md` | The kernel map: the new files. House rule 6: its exception. A new house rule: a new drawing call goes through `Canvas`, so the list has it | |

**The two functions of the shell.** They are the only places that know both renderers:

```blood
/// What the window knows about the chip: the field `chip` of `Shell`.
pub struct ShgView {
    /// The chip draws the view.
    pub on: bool = false
    /// The keys of the meshes on the chip.
    pub sent: Vec<u64> = []
    /// The picture of this turn is not complete yet.
    pub waits: bool = false
    /// Why the chip failed, for the error stream. "" = it did not.
    pub why: str = ""
}

/// The view, by the renderer of this run. True when `s.img` is a new picture.
pub fn shg_view(mut s: Shell, mut sh: ui.Window) -> bool needs { ShgChip, ui.WindowHost } {
    if !s.chip.on {
        if !s.ses.render(false) { return false }          // the software, as today
        shell_upload(mut s, mut sh)
        return true
    }
    if !s.ses.record() { return false }
    if shg_send(mut s, mut sh) {                          // the new meshes, `draw`, `show`
        s.img = ui.ImageId.external(shg_slot())
        s.has_img = true
        s.n_img += 1
        s.chip.waits = true
    } else {
        shg_fall(mut s, mut sh)
    }
    true
}

/// Waits for the picture of this turn. True when it failed: the software picture is in `s.img` then, and the panels need
/// one more step. `shell_turn_close` calls it after its step and before `shell_show`.
pub fn shg_done(mut s: Shell, mut sh: ui.Window) -> bool needs { ShgChip, ui.WindowHost } {
    if !s.chip.waits { return false }
    s.chip.waits = false
    if ShgChip.finish(SHG_WAIT_MS) { return false }       // 500
    shg_fall(mut s, mut sh)
    true
}

/// Back to the software in the same turn (2.2).
priv fn shg_fall(mut s: Shell, mut sh: ui.Window) needs { ShgChip, ui.WindowHost } {
    s.chip.why = ShgChip.text()
    s.chip.on = false
    s.chip.sent.clear()
    s.ses.view_dirty = true
    let _ = s.ses.render(false)
    shell_upload(mut s, mut sh)
    ShgChip.hide(mut sh, shg_slot())
    ShgChip.stop()
}
```

In `shell_turn_close`, between its step and `shell_show`:

```blood
    // The window does not always wait for the chip. A frame before this line can show an old view, or a black one.
    if shg_done(mut s, mut sh) {
        w.invalidate()
        let _ = w.step_host_with(s, mut sh, shell_draw)
    }
```

**Nothing shows a frame while `s.chip.waits` is true.** The order alone gives this (read, in the code of stage 1a):
`shg_view` runs only between `shell_turn_open` and `shell_turn_close`, and nothing between them presents. All other
frames (the early one of `shell_turn_open`, `shell_frame`, `sht_present`) come before `shg_view` or after `shg_done`. New
code that calls `shg_view` calls `shg_done` before the next present. The compare tool does this too.

`shell_live` and `shell_shot` write `why` to the error stream, in one line that begins with `chip:`. (A test cannot give
`std.sys.Stdio`, so these functions do not use it.) The software path has no new upload, no new frame and no new count.

**The switch.** `app_run` looks only at `args[0]` today (`shell.blood:3334-3340`). The new pure function `app_opts(args)`
takes the options in front of the project file, in any order:

| Arguments | Result |
|---|---|
| none, or one project file | The window, as today |
| `--no-worker`, `--renderer gpu`, or both in any order, then at most one project file | Both options count. `--no-worker` decides about the geometry process, `--renderer` about the view. Neither changes the other |
| `--renderer software` | The software |
| `--renderer` without a name, or with another one | An error, `--renderer needs gpu or software`, and the exit code 2. Stage 1b adds `auto` |
| `--shot` or `--trace` first | `--renderer NAME` is an option there too, at any place |

With `--renderer gpu` the window starts the chip and draws with the software until `bgx_state` is 2. In `--shot` and
`--trace` the program waits for that before the script, at most 5 seconds.

**The compare tool.** `--compare` is an option of `--shot PATH`. It uses the window, so it tests the whole way of the
picture: list, chip, sRGB view, bind, sampling, frame.

1.  The script runs, and the PNG of `--shot` is written as always. `shell_frame` makes that picture with `settle()`
    (`shell.blood:2888`), so the software draws it. The file is byte-exact, also with `--renderer gpu` and `--compare`.
2.  The software draws the view without mask and smoothing: `mask_key = ""`, then `render(true)`. The picture goes through
    `shell_upload`, a step and `present_offscreen` into the window. `Window.read_pixels`
    (`UI-SRC/window/shell.blood:973-980`) gives the pixels of the whole window, in the order BGRA.
3.  The chip draws the same view through `shg_view` and `shg_done`. Step and `read_pixels` as before.
4.  Inside the view the four limits of 1.4 count, with their rule: over a limit, two more pictures of each renderer with
    the camera moved by a part of a pixel. Outside the view no pixel may differ.

```
compare 1560 x 1412 px: over 2 levels 0.008 %, lone 3, tile 0.03, mean 0.6, outside 0: ok
```

*   It ends with 1 when there is a fault, and names the limit. It ends with 2 when there is no chip.
*   Measured with the test program, in windows of the mode `Headless` and `Standard`, with and without
    `--headless-daemon`: the window shows the software picture with 0 changed pixels, and the picture of the chip holds
    the limits. `--shot PATH` opens the mode `Standard`.
*   A panel that lies over the view hides that part in both pictures. So the tool says nothing about that part.
*   When the script ends in Photo mode, the tool prints `compare: Photo mode has no GPU picture` and ends with 0.

**Tests** (they fail first, because the names do not exist):

1.  A recording `Canvas` gives the expected marks for each of its functions: number, kind, colour, order. It writes
    nothing to `rgba`, `depth` and `id`. A point that is not a number, or is infinite, adds no mark.
2.  **"Render after record with a moved camera is fresh":** `record()`, move the camera, `render(false)`: the bytes of a
    session that never recorded. The same with `render(true)`, and with `settle()` directly after `record()`.
3.  **"Save picture after a GPU turn is byte-exact":** a turn with a layer that says yes to everything, a move of the
    camera, then the picture of `shell_export`: the bytes of the same script with `ShgChip.Off`. `view_dirty` is then
    still true, so the next turn draws the move.
4.  `rs_mesh_key`: two builds of one solid give one key. One changed sign in a position or in a normal gives another key.
    A clone has the key of its source. After turns with the software all keys are 0.
5.  `app_opts`: one assert for each line of the table above.
6.  **A layer that says no:** once for each of `mesh`, `draw`, `show` and `finish`. The turn ends with the software
    picture, `s.img` is `s.own` and not "no image", `hide` and `stop` were called, the document and the undo list are
    unchanged, and the next turn uses the software. **For `finish` also the place of the wait:** the turn shows one frame
    (`n_frame`), and a square in the middle of the view has the pixels of `canvas.rgba` in it (`read_pixels`). The layer
    binds no texture. So with the present before the wait this fails each time (expected). A test with the real chip
    would find it in about 1 of 100 turns.
7.  The chip itself (these end early when `start` gives false):
    *   Sky and **one triangle**, in the window of BloodCAD with all its panels, in the mode `Headless`: the rule of 1.4,
        and 0 changed pixels outside the view.
    *   **20 sizes** of that window with the demo model, by `set_logical_size` and `ui.Input.Resize`: the same, for each.
    *   A wrong list gives 0 and a reason, and the next right list draws. The 15 wrong lists are in the archive.
    *   A picture that takes too long: `finish` gives false after its limit, `stop` returns, and a new start draws. No
        special function is needed: 120,000 discs with a radius of 2,000 px on 4096 x 4096 px (`wv_stop` in the archive).
8.  **The faults on purpose:** the 25 of 1.4 that need no mask and no map, in the views 6, 16 and 22 at 1560 x 1412 px.
    Each breaks a limit in each of the three views, by the rule. The same views without a fault break none. (Measured
    with this scene: a fault is at least 2.0 times over a limit, a good picture has at most 0.42 of one.) The picture
    of the chip comes back through a small window with only the image: draw, bind, `finish`, then the frame and
    `read_pixels`, as `wv_hook` in the archive does. (`bgx_read` comes in stage 1b.) The software draws each of the 9
    cameras once, so the test stays short.

**Go when all six are true.** Each is a command, and no person needs to look:

| # | Command | Number |
|---|---|---|
| 1 | `blood test` | All pass, with the triangle, the 20 sizes and the faults (tests 7 and 8), on a Mac where `start` gives true |
| 2 | `out/bloodcad_next --shot out/s0.png --demo --compare --renderer gpu --headless-daemon` | Ends with 0 |
| 3 | The same with `--size 1000x640`, `1444x676` and `1724x836` | Each ends with 0 |
| 4 | `HOME="$PWD/out/home" BLOODCAD_TURN_BENCH=1 out/bloodcad_next --renderer gpu` (4.3: a screen that is on, 25 seconds, no hand on the mouse) | At least 55 new pictures per second for the drag, the swipe and the coast. The readout in each of these three lines ends with `GPU`: without it the software drew. No line begins with `chip:` |
| 5 | Command 2 with `MTL_DEBUG_LAYER=1 MTL_SHADER_VALIDATION=1` in front | Metal prints its two lines "Validation Enabled" and no other |
| 6 | The checks at the head of section 4 | All pass without the switch, and the software pictures are unchanged |

**Owner checkpoint** (no condition for the merge): `HOME="$PWD/out/home" out/bloodcad_next --renderer gpu`, then "Open
example". Turn the view, drag the edge of the window, move the window to a second screen.

**No-go**, in this order:

| If | Then |
|---|---|
| `bind_external` gives false | Try the source `Surface` with an IOSurface (alternative G) |
| The picture is wrong, or late by a frame | Check the order of 2.6 first. Then plan B: read the picture back and use `replace_image` (alternative F). Go only if a turn with 500,000 triangles takes at most 16.7 ms |
| Plan B is too slow | Stop. Tell the owner. The software stays, and alternative D (more threads) is next. Remove the `ffi` block |

### 4.3 Stage 1a: one frame for each turn

This stage needs no Metal and helps both renderers. Without it the GPU view shows at most 30 new pictures per second on a
screen of 60 (2.6).

| File | Change |
|---|---|
| `src/app/shell.blood` | `shell_turn_open(mut s, mut w, mut sh, offscreen, slow, mut changed) -> u64`: step 1, a present only when slow work follows, then `shell_next_action`. It gives the command to run, or 0 |
| | `shell_turn_close(mut s, mut w, mut sh, offscreen, changed) -> bool`: sync and step 2 when something changed, then one present when a frame waits. True when the window took it |
| | `shell_show(mut s, mut w, mut sh, offscreen) -> bool`: the only place of these loops that presents, and the only one that counts |
| | `Shell.n_frame`: the counter of shown frames, beside `n_img` |
| | `shell_waits(s) -> u64`: the file command that would run now, or 0. It only reads. `shell_take_request` uses it too, so the condition is written once |
| | `shell_turn(mut l, mut s, mut w, mut sh, offscreen)`: one turn of the window, from step 2 to step 10. It calls the first two. `ShellLoop` holds what lives as long as the loop, and `shell_live` only opens, waits for events, calls `shell_turn` and closes |
| | `shell_slow(s, rests) -> bool`: the first picture of the window, or the sharp picture, comes in this turn. It only reads |
| `src/app/geo_link.blood` | `geo_heavy(mut l, ses) -> bool`: a whole answer with more than 2.5 million bytes is here, and the hand does not pull. It takes nothing from the answer |
| `src/app/ses_fx.blood` | `Session.photo_builds(s) -> bool`: the next step of Photo mode builds its scene first. `Session.photo_slow(s) -> bool`: it does, or it works on the picture and not only the view moves. They only read |
| `src/app/shell_trace.blood` | `sht_turn_one` calls the same two |
| `src/app/shell_turn_tests.blood` | The tests that run `shell_turn` itself, with a geometry process |
| `src/app/turn_bench.blood` | The scripted measure in the real window: `BLOODCAD_TURN_BENCH=1` with the example, `=large` with 471,968 triangles |
| `docs/app-spec.md` | "Shell duties": the new order. "Frame rate": what one frame is |

**Decisions:**

*   **`offscreen: bool`.** `shell_live` presents to the screen, the loop of a script and the tests do not. The window
    keeps a record of the frame that waits for each of the two (2.6). `offscreen` picks the record and the present that
    belong together.
*   **Step 1 shows first when slow work follows in the same turn**, so the light of a press does not wait for it:

    | Slow work | Time | Rule |
    |---|---|---|
    | A file command | Until the person closes the panel | `shell_waits(s) != 0` |
    | Photo mode builds its scene | 140 to 250 ms (473,344 triangles) | `photo_slow` |
    | Photo mode starts another look, or adds passes | 14 to 54 ms, 30 ms as a rule | `photo_slow` |
    | The first picture of the window, the sharp picture 200 ms after the last move | 16 to 20 ms, 38 to 82 ms with 473,344 triangles | `shell_slow` |
    | An answer of the geometry process | 66 to 75 ms for 219,126 triangles, 139 to 224 ms for 462,726 | `geo_heavy`, directly before the answer is read |

*   **The rule for a command is not `s.todo != 0 || s.ses.request != 0`:** that is also true in the turn that only opens
    "Save changes?", where nothing holds the loop.
*   **Photo mode builds its scene** when it starts, and when a body comes or goes. `photo_builds` is also true while the
    geometry process owes an answer: a body can then come in this turn, after the condition was read.
*   **A moving view in Photo mode shows one frame.** `ses_fx` keeps the camera of the last film (`film_cam`), so
    `photo_slow` can tell a new look from a new place of the camera. Studio, Finish and Quality set `view_dirty` as a move
    does, so `photo_busy() && !view_dirty` does not find them.
*   **The early frame in Photo mode costs no passes.** Three runs of three programs in turn, pointer over the top bar: 20.1
    passes per second with the rule, 20.1 without it, 19.2 with the old order.
*   **An ordinary picture of the view does not show step 1 first:** then each picture of a move would cost two frames
    again. The price: a press that changes the view lights its button together with the picture. With 473,344 triangles
    that is 27 to 43 ms after the press, not 1 to 2 ms as before ("Measured"). A rule for only the first picture after a
    rest would give that back for one more frame at the start of a move: `l.soft_since == 0`, the view changed, and the
    last picture took longer than `MOT_SLOW_NS`. It is not built.
*   **The limit of 2.5 million bytes** is an answer of about 90,000 triangles. It takes 19 to 25 ms to read, and a pull of
    the hand has no early frame, so that it keeps one frame for each turn.
*   **`n_frame` counts a frame that the window took** (`present` gives its time in microseconds, or 0). A frame that the
    window refused does not count, and shows again (2.6).
*   **The script never touches a project of a person.** It drags in the window, so it has a model of its own. It refuses a
    project on the command line, a missing `HOME`, and a `HOME` that holds anything but `.bloodcad`. Its window has no
    folder, so it keeps no settings, no recent projects and no journal.
*   **`run_present` of `ui` (`UI-SRC/window/run.blood:66-71`) does the same job, but it is `priv`** and knows only the frame
    for the screen. So `shell_show` does it.

**Tests** (in `shell_trace.blood` and `shell_turn_tests.blood`; `frames/new pictures of the view` for one turn):

| Test | Order before | Now |
|---|---|---|
| A turn that changes the view: Fit, Zoom in, Check, a drag, a swipe, its coast | 2/1, fails | 1/1 |
| A camera move, without events and while the pointer moves | 1/1 and 2/1, fails | 1/1 |
| A turn that changes only a panel: a message, a tip, a question, a menu | 2/0 with a message or a tip, fails | 1/0 |
| A turn without a change | 0/0 | 0/0 |
| A file command: the frame of step 1, then the command, then the frame of its result | 2/0 | 2/0 |
| Photo mode: a press on Photo, on Undo or Redo of a step, on the eye of a body | 2/1 | 2/1 |
| Photo mode: a swipe | 2/1, fails | 1/1 |
| Photo mode: Studio, Finish, Quality, Printed look, a light in the panels | shows before the work | shows before the work |
| `shell_turn`: an answer of the geometry process, and a light in the panels at the same time | 2/1, fails | 1/1 |
| `shell_turn`: the same with a large answer, or in Photo mode | 2/1 | 2/1 |
| `shell_turn`: a light in the panels in the turn of the first picture, or of the sharp picture | 2/1 | 2/1 |

More tests hold what only the new functions have:

*   The file is not there yet when the first frame shows, and the two records of a frame that waits do not mix.
*   A frame that the window lost shows again, not in each turn, and once. The last frame of a move says that it is the
    last.
*   `shell_waits` changes nothing and names the command that then runs (`shell_tests.blood`).
*   The script refuses the project and the home folder of a person, and keeps no file (`turn_bench.blood`).

**Check commands:** the ones of the project, and the script. It needs a screen that is on and about 25 seconds without a
hand on the mouse:

```sh
mkdir -p out/home
HOME="$PWD/out/home" BLOODCAD_TURN_BENCH=1 out/bloodcad_next
HOME="$PWD/out/home" BLOODCAD_TURN_BENCH=large out/bloodcad_next
metalperftrace collect --last 1m out/glass_a && metalperftrace overview --predicate 'processName == "bloodcad_next"' out/glass_a/*.atrc
```

**Measured** (picture of 780 x 706 px while it moves, screen of 60 Hz, load of the Mac 4 to 7, both orders in turn, lowest
and highest of 3 runs with the example and of 2 runs with the large model):

| New pictures of the view per second | Example, 15,000 triangles: before | Now | 473,344 triangles: before | Now |
|---|---|---|---|---|
| Drag | 30.0 | 59.9 | 28.9 to 29.1 | 29.9 to 30.9 |
| Swipe | 30.4 to 30.6 | 60.8 to 61.0 | 25.6 to 28.3 | 31.2 to 32.5 |
| Coast after a swipe | 30.3 | 60.0 to 60.5 | 23.1 to 27.8 | 28.6 to 30.9 |
| Camera move without events | 62.6 to 64.2 | 62.6 to 63.8 | 24.8 to 38.5 | 34.2 to 35.2 |
| Camera move while the pointer moves | 31.9 to 35.2 | 63.8 to 64.5 | 22.6 to 32.6 | 28.2 to 33.3 |
| Pull of the arrow of a step (a box, one run) | 29.8 | 59.9 | | |
| Arrow key held in a field (a box, one run) | 30.0 | 60.3 | | |

*   A large model gains little: the processor needs most of the turn for the picture. That is the work of stage 1b.
*   The readout says "30 fps · 33 ms" before and "60 fps · 16 ms" or "17 ms" now, with the example.
*   The glass shows a frame each 16.67 ms in both orders while the example turns. Before, every second one was the old
    picture.
*   Before, a camera move ended after 4 pictures (84 to 91 ms) when the pointer moved, because its turns took more than
    `MOT_SLOW_NS`. Now it has 17 to 20 pictures (241 to 293 ms) with the example.
*   A camera move starts with two or three frames that do not wait for the screen. So it says a little more than 60.
*   The table is from the first version of this stage. The final program, merged with `main` 25d8732, gave for the first
    five rows 59.8, 60.6, 60.0, 63.6 and 63.6 with the example. A test build of the same code, which lets the script open
    a project, gave 32.5, 29.8, 30.8, 35.2 and 35.5 with 473,344 triangles. (One run each, load 10.)
*   The glass, one run of 21 seconds of the first version with the example, with its rests: 721 frames, 6 skipped.
*   `BLOODCAD_TURN_BENCH=large` has another model, a ball, so its numbers do not compare with the table: 46.1, 45.4 and
    45.6 for the drag, the swipe and the coast in the quietest of seven runs (load 8). The software draws on all cores,
    so other programs count for much: the six other runs gave 17 to 38 at a load of 9 to 18.

**The first frame after an event**, in ms, when slow work is due in the same turn (8 to 13 events for each number).
`c0cd9eb` is the first version, which showed first only before a file command and the scene of a photo. "Now" is
`490a2d5`, before the last merge of `main`. The load was 6 to 10 in the first three rows, and 15 to 37 in the last two:

| Slow work in the turn | Before stage 1a | `c0cd9eb` | Now |
|---|---|---|---|
| The sharp picture, example | 0.3 to 2.5 | 16 to 20 | 0.4 to 3.8 |
| The sharp picture, 473,344 triangles | 0.3 to 2.2 | 51 to 82 | 0.3 to 4.0 |
| An answer with 462,726 triangles | 0.4 to 2.2 | 76 to 100 | 0.3 to 2.2 |
| Photo mode at work, example | 0.4 to 4.0 | 0.7 to 52, 11 of 13 over 12 | 0.5 to 3.9 |
| Photo mode at work, 473,344 triangles | 0.5 to 3.8 | 24 to 50 | 0.4 to 4.9 |

*   One event of nine in the first three rows changes nothing in the panels (an open menu covers the button). Its first
    frame is the one with the picture, in all three programs. The table leaves it out.
*   The window opens with its panels first again: 57 to 60 ms after the start of the loop, the picture 7 to 22 ms later.
*   An arrow key held in a field with 462,726 triangles has 1.11 frames for each turn (at most 2), because the field shows
    before a large answer. One run gave 25.7 new pictures per second, one run without the rule 26.7. That proves no cost
    and does not exclude one. A pull of the arrow has one frame.
*   The end value of a pull does not change: 23 mm with a box, in two runs of each of the three programs. With 462,726
    triangles the script gives 19 or 19.5 mm, and one program gave both. So there it decides nothing.

**A press that itself makes the slow work**, with 473,344 triangles: the first frame, and in brackets the first frame with
the new picture, in ms (one run of each program, load 9 to 11):

| Press | Before stage 1a | `c0cd9eb` | Final code |
|---|---|---|---|
| Fit | 2 (33) | 39 (39) | 34 (34) |
| Check on | 59 (95) | 92 (92) | 116 (116) |
| Check off | 1 (30) | 27 (27) | 41 (41) |
| Photo on, two presses | 6 and 2 (322 and 263) | 4 and 2 (190 and 260) | 7 and 2 (334 and 271) |
| Photo off, two presses | 2 and 2 (43 and 43) | 43 and 39 (the same) | 43 and 43 (the same) |
| Undo, two presses | 91 and 71 (119 and 91) | 128 and 93 (the same) | 129 and 176 (the same) |
| Redo | 1 (6) | 8 (8) | 6 (6) |

*   The old order showed a frame directly after the events. For "Check on" and Undo that was 59 to 91 ms after the press,
    so their work is in the event itself. No order of the turn can show their light before that. Now it comes with the
    picture.
*   One run says little about the pictures: the two presses on Undo are 129 and 176 ms in the same run.

**Frames that the window loses, and rest:**

*   A test aid took the places for frames away from 1 second before one change of the view to 3 seconds after it. Before
    the rule of 2.6 no frame came in the 9 seconds after the change (2 runs). Now the picture came 2.8 to 3.9 s after it,
    when there was a place again (3 runs).
*   Hidden, in the Dock, or taken off the screen by the program, the window lost no frame: neither with a new picture in
    each turn, nor with one change in the middle. The count says that the window took the frames. What the glass showed
    after the return was not looked at.
*   At rest the loop turns 9.8 to 9.9 times per second and shows no frame, and the last frame said that nothing moves (13
    states). An idle window uses 0.03 to 0.04 s of processor time in 20 s, on the screen, hidden and in the Dock.

**Done when:** the tests pass; the software pictures are unchanged; the script says 55 or more new pictures per second for
the drag, the swipe and the coast, and the glass says the same number of frames.

### 4.4 Stage 1b: the moving view

| File | Change | Why |
|---|---|---|
| `src/render/gpu_mac.m`, `gpu_view.metal`, `draw_list.blood` | `bgx_keep`, `bgx_mask`, `bgx_read`, `bgx_number`; the command "Tint"; the mark "Mask" | 2.3 |
| `src/render/raster.blood` | `Canvas.tint_tris`: one command when `rec`, else the loop of today | A face or an overhang with many triangles |
| `src/app/shell_gpu.blood` | `shg_set`, `shg_choose`, `shg_note` (2.8). `shg_tick(now)`: once each turn, before the view is drawn, it looks at the setting, the compiler, the start test and the second try. The marker. The memory limit and the list of needed meshes (2.3) | The whole rule in one file |
| `src/app/shell.blood` | `shell_live`: loads and saves the setting, writes the marker, calls `shg_tick`. The new lines of `shell_bench`. `--compare-out`. `app_opts` takes `auto` | |
| `src/app/shell_trace.blood` | `sht_turn_one` calls `shg_tick` | The scripts take the same path |
| `src/app/session.blood` | `CMD_RENDERER: u64 = 135` (free today), the field `renderer` | The setting |
| `src/app/ses_cmds.blood` | The command "Next renderer", group View. It changes the field and nothing else | |
| `src/app/ses_fx.blood` | The record branch adds the mask mark (2.4). The field `plain`: no smoothing, for the compare tool | No flicker of the shadow |
| `src/app/ses_overlay.blood` | `Canvas.tint_tris` at the four places of 2.4 | |
| `src/app/theme.blood` | `ThmSettings.renderer: Option<str>`, `thm_renderer_load`, `thm_renderer_save` | The file |
| `src/app/shell_fps.blood` | `CPU` at the end of a readout with numbers when the processor draws (2.8) | |
| `src/app/gpu_check.blood` | The scene and the limits of the start test. `--compare` with the mask. The faults that need a mask or a map | |
| `tools/check/pass/pass.py`, `run.sh` | The option `--gpu`: each picture of `--shots` runs with `--renderer gpu --compare` too. An exit code that is not 0 is a finding | The scripts of all 146 pictures check the GPU view |
| `tools/check/pass/view.txt`, `test_pass.py` | The block for command 135; a test of `--gpu` with a report over a limit | Each command has a script |
| `tools/check/pass/gen/mkmesh.py` (new) | The generator of the two test models | No file in the repository has 500,000 triangles |
| `docs/app-spec.md` | "Viewport drawing", "Shell duties", "Frame rate" and the third goal: the two renderers, the setting | |
| `AGENTS.md` | The kernel map: the setting and `run.sh --shots --gpu` | |
| `docs/click-through.md` | Made again with `tools/check/pass/gen/mkdoc.py` from a whole run: 165 commands | The total changes |
| `site/index.html:91, 276, 286` | The totals "164 commands" | The same |
| `site/index.html:250, 310`, `README.md:5`, `docs/launch/README.md:133, 141` | "The processor draws the view" and "Software renderer, no GPU needed" become: the graphics chip draws the view when it can; else the processor draws the same view. The number of 25 frames per second stays until stage 3, with the words "on the processor" | These sentences are false from this merge on |

**The compare tool gets the mask.** The software draws with `fx.plain = true`: with the mask that the PNG has just
computed, but without smoothing. The list has the mask mark then, because the camera stands still. `--compare-out DIR`
writes the two pictures and their difference.

**The test models.** The generator makes a closed ring with waves, as a binary STL file. It is in the archive
(`review/mkmesh.py`):

```sh
python3 -I tools/check/pass/gen/mkmesh.py 500000 out/t500k.stl         # 497,664 triangles, 25 MB
python3 -I tools/check/pass/gen/mkmesh.py 2000000 out/t2m.stl          # 1,997,574 triangles, 100 MB
```

**The bench lines.** `--bench` prints these. The first line and `turn` come with both renderers, the lines with `gpu` only
with `--renderer gpu`. Each time names its pace:

```
first picture 96 ms
gpu: Apple M4, start 0.2 ms, ready after 3 ms, start test 5.8 ms
turn 9.1 ms
view 1560 x 1412 px, scale 2.0
gpu picture 6.0 ms at one each 16.7 ms: list 0.2 ms, call 0.4 ms, chip 4.3 ms (497664 triangles, 1601 marks)
gpu picture 2.2 ms without a pause
gpu redraw 6.0 ms with the kept mask
gpu upload 3.3 ms for 37 MB; memory 59 MB
```

(The numbers are examples.) `first picture` is the time from the start of `app_run` to the first frame that has a picture
of the view. The chip starts before that frame, as in the window. For G7 run it five times with each renderer in turn and
compare the medians. `turn` stays before `view`, because `gate.sh` stops the program at `view`.

**Tests** (each fails first):

1.  `shg_set`, `shg_choose`, `shg_note`: one assert for each line of the tables in 2.8, and for each text.
2.  The states, with a layer that follows a script and a clock of the test: the first failure gives the software and
    message 1. A refused bind gives message 2, also with Auto. After 30 s at rest the chip starts and draws again. A
    second failure gives message 3 and no third try. After 1,000 good pictures the first failure is forgotten. "Next
    renderer" leaves each state.
3.  The marker, with real files in a folder of the test: the four lines of the table in 2.8.
4.  `renderer` in `settings.json`: load and save. A wrong value costs only this setting. An argument is not saved.
5.  A model over the limit: message 4, and nothing was sent. The body is deleted: the chip draws again.
6.  **A tool that opens sends no mesh again.** A step whose value changes 20 times: the chip has only the meshes of now.
7.  A hover with the camera at rest records the mask mark. A move records none. Without a mask there is none. A mask of
    another size than the picture holds the limits.
8.  Each of the four tints of 2.4 is one command, and holds the limits. A triangle with the value 2 in the map gets no
    tint. The software pictures of the four have the same bytes as before.
9.  The faults of 1.4 that need the mask or the map, as test 8 of stage 0.

**Check commands:**

```sh
# The four limits for each picture, and the PNG files are the ones of the software.
tools/check/pass/run.sh --shots --gpu && diff -r out/shots_before out/pass/shots
# G1, G2, G3, G6, G7. The line "view" must say 1560 x 1412 px.
out/bloodcad_next --shot out/b.png --mac --size 1280x800 --run "i:out/t500k.stl" --bench --renderer gpu --headless-daemon
out/bloodcad_next --shot out/b.png --mac --size 1280x800 --run "i:out/t2m.stl" --bench --renderer gpu --headless-daemon
# G4: a project with 500,000 triangles in the real window. A screen that is on, 25 seconds, no hand on the mouse.
mkdir -p out/m out/home
out/bloodcad_next --trace out/m/t.jsonl --run "i:out/t500k.stl,reply:save:out/m/t500k.bloodcad,do:102" --headless-daemon
HOME="$PWD/out/home" BLOODCAD_TURN_BENCH=1 out/bloodcad_next --renderer gpu out/m/t500k.bloodcad
metalperftrace collect --last 1m out/glass_b
metalperftrace overview --predicate 'processName == "bloodcad_next"' out/glass_b/*.atrc
```

*   `--run` takes a script (`shell.blood:2828`): `i:FILE` imports a file, `reply:save:FILE` answers the next file panel,
    and `do:102` is Save. Measured with a program of today: the first model prints the line
    `view 1560 x 1412 px, scale 2.0`, both models import, and the project file has 10 MB.
*   The project file must be in the folder of the trace file. A script writes to no other folder (read).
*   Take a new folder for each `collect`. `overview` counts all files that it gets.
*   A speed number counts only on a calm machine: a load under 6, and the pace beside it.

**Done when:**

1.  G1 to G4, G6, G7 and G9 hold. The numbers go into the commit message.
2.  `run.sh --shots --gpu` has no finding, and its PNG files are the ones of the software.
3.  The software pictures are unchanged (G8), except the ones that show the command list.

**Owner checkpoint** (no condition for the merge): work for 10 minutes with Auto. Turn, select, sketch, and use "Next
renderer".

### 4.5 Stage 2: the view at rest

**First, before other work:**

1.  Measure the time of the masks when the software draws only the bodies. Go on when it is under 45 ms at 500,000
    triangles, on a calm machine.
2.  Make two pictures side by side: today's still picture, and the picture of the chip with 4 samples. **The owner says
    here whether the new look is right** (section 5, question 2). The merge does not ask again.

| File | Change | Why |
|---|---|---|
| `src/app/ses_fx.blood` | `ses_settle_masks`: the software draws only the bodies (depth and id), then computes the mask as today. No picture | The masks stay byte-exact, and the chip needs no id target and no read-back |
| `src/app/session.blood` | New: `settle_list()` computes the masks, then records a list with the mask mark. `settle()` stays the still picture of the software | The PNG files of the scripts are the reference |
| `src/app/shell.blood` | `shell_live` (`:3288`) calls `settle_list()` when the chip draws, else `settle()`. `shell_frame` (`:2888`) and the still view of a trace (`shell_trace.blood:1168`) keep `settle()` | The PNG files of `run.sh --shots --gpu` stay the ones of the software |
| `src/app/shell_gpu.blood` | Sends the mask once for each settle. 4 samples | |
| `src/render/gpu_mac.m`, `gpu_view.metal` | 4 samples with tile memory; lines with their true width | |
| `docs/app-spec.md` | "Viewport drawing": the still view | |

What it gives: today a stop of the view changes the picture from soft to sharp. In stage 1b it changes from the GPU
picture to the software picture, also 200 ms after a hover. In stage 2 only the shadow comes in, and a hover changes
nothing but its colour.

Expected cost of a settle at 500,000 triangles, 1560 x 1412 px: 21 to 23 ms for the bodies (measured), 11 to 12 ms for the
masks (measured), and the picture of the chip. So about 40 ms in place of 55 ms, and a hover after it costs one picture.

**Tests:** (1) the mask of `ses_settle_masks` is equal, byte for byte, to the mask of today's `settle`; (2) a hover after
a settle computes no mask; (3) a settle in Photo mode does nothing, as today.

**Done when:** the tests pass; the line `gpu redraw` says at most 16.7 ms with 4 samples at 500,000 triangles;
`run.sh --shots --gpu` has no finding (with 1 sample); the software pictures are unchanged.

### 4.6 Stage 3: the gate and the public numbers

| File | Change | Why |
|---|---|---|
| `tools/check/pass/gate.sh` | `RENDERER=gpu` adds `--renderer gpu` | G5 |
| `docs/superpowers/specs/2026-12-27-quiet-layout-design.md` | The result of the gate with the GPU view | The gate of the Quiet layout |
| `site/index.html:250, 310`, `docs/launch/README.md:141` | The new numbers for both renderers, with the Mac and the pace, measured on a calm machine | The number of today fits a busy machine (1.1) |
| `docs/roadmap.md` | The item is done; what stays open | |

**The gate.** Measured with the test program on the slow cores (`taskpolicy -c background`): one picture with 500,000
triangles takes 5.7 to 7.7 ms at 1560 x 1412 and 2448 x 1484 px, about the same as on the fast cores. The software needs
62 ms there for the body alone, at a quarter of the pixels. So the panels decide the slow half of the gate, and not the
view (expected).

This stage also measures a hover on 500,000 and on 2 million triangles, with its ray (1.2, 2.7). The number goes into the
roadmap. When it is over 16.7 ms at 500,000 triangles, the tree of boxes for picking becomes the next item.

**Done when:** `RENDERER=gpu tools/check/pass/gate.sh` prints PASS, or the owner decides; the public numbers come from
that run; `grep -rn "25 frames per second" site README.md docs/launch` finds nothing.

--------------------------------------------------------------------------------

## 5. Risks and open questions

| # | Risk or question | How the builder settles it |
|---|---|---|
| 1 | The hook behaves in another way in BloodCAD's window | Stage 0. The no-go table says what comes next |
| 2 | A chip or a driver draws a wrong picture | The start test (2.8) and `--renderer software` |
| 3 | The two pictures drift apart when somebody adds a drawing call that skips `Canvas`, or paints `rgba` by hand | `run.sh --shots --gpu` runs at each merge. The rule goes into `AGENTS.md` |
| 4 | One frame for each turn hides a step that a person must see, for example before a file panel opens | Stage 1a has a rule and a test for it (4.3) |
| 5 | The picture changes when the view stops (stage 1b) | Stage 2 |
| 6 | Many small marks are slow (measured: 9 ms for 100,000 triangles) | The command "Tint" for faces and overhangs (2.4). For all other marks: the number `list` of the bench on the largest sketch of the examples |
| 7 | A body with one edge for each triangle is slower than G2 and G3 say (1.2, 2.5) | Known. The exact rule for lines costs this, and the software is much slower there |
| 8 | A later macOS refuses the shader text | `bgx_state` is 3, so the software draws. `run.sh --shots --gpu` finds it at the next check |
| 9 | Blood 0.0.25 changes the hook | Read: `Window.bind_external` has the same signature in 0.0.25. The move to 0.0.25 is a separate item with the owner |
| 10 | Other work uses the chip at the same time (a video, a browser), and one picture comes late | The wait ends after 500 ms, and the software draws. Measured: of 9,120 pictures one took 262 ms and one 92 ms, all others less than 52 ms. One late picture has no lasting effect (2.8) |
| 11 | A hover on 2 million triangles is slow | Known (2.7): the ray, not the picture. A separate item |
| 12 | A time depends on the clock of the chip | The bench says its pace. `gate.sh` waits for a quiet machine |
| 13 | A covered or hidden window gives false numbers | Count on the glass (2.6). A run with "0 Frames" or many "Skipped" does not count |
| 14 | The limits come from the test scene. The 146 real pictures are not compared yet | Run `run.sh --shots --gpu` early in stage 1b. When a picture without a fault has a fault by the rule, find the cause first. The rule for a new limit is in 1.4 |
| 15 | The Mac loses its power in the moment of the start test, so the marker says "stopped" without a fault | The software draws, and the message names "Next renderer" |
| 16 | `metalperftrace` is not on older systems | It is only a tool for the checks on this Mac. The program does not use it |

**Questions that only the owner can answer:**

1.  **Is an Intel build wanted, and is there an Intel Mac to measure on?** The program needs macOS 15, and today only
    Apple chips can run it. A chip that is not from Apple gets the software renderer (1.5). So this work does not make an
    old Intel Mac faster. Recommended: decide after stage 1b. No stage waits for the answer.
2.  **Is the look of the still picture with 4 samples right?** Edges and lines are smoother than in the software picture,
    which stays the reference of the checks. The builder shows two pictures side by side at the head of stage 2.
    Recommended: yes. Only stage 2 waits for the answer.

Everything else in this document the builder can decide or measure.

--------------------------------------------------------------------------------

## 6. What was measured, and with what

The test programs and their result files are in the repository, in `docs/superpowers/specs/gpu-view-probe.tar.gz`:

```sh
mkdir -p out/probe && tar -xzf docs/superpowers/specs/gpu-view-probe.tar.gz -C out/probe
```

The archive of commit `db7ce2b` has 127 files, in the state of the first draft. **This revision needs one more folder in
it: `review/`.** The folder is made, and it goes into the archive together with this text. Stage 0 does not start before
the archive has it (4.2).

| Program | What it is | What it showed |
|---|---|---|
| `review/` | **The tested form of this design.** `final/` with the changes of the next table | The limits, the rule and the faults of 1.4; the uploads, 24 sizes and the way back of 2.2; the keys of 2.3; the price of the line rule of 2.5; the wait and the stop; the order of the wait and the frame |
| `hook/` | A `ui` window that binds a Metal texture: once in the mode `Headless`, once in the mode `Standard`, which macOS did not show | The table of 2.2: formats, rights, device, resize, refusals |
| `same/` | A copy of `raster.blood`, `post.blood` and `font.blood` with a record mode, and one Metal file | The differences of the shaded bodies in 1.4; the speed of 1.2; the memory of 2.3; one ray of 2.7; the start test of 2.8; the single marks of 2.4 |
| `glass/` | Both together in a `ui` window on the screen | The table of 2.6; the fallback in the same turn |
| `final/` | The tested form of the first draft: window, pictures, speed, tests | The start (0.2 ms), the shader faults and the 15 wrong lists of 2.3; the tints of 2.4 |
| `perf/pace.js` | A small window without `ui`, with the same settings of the Metal layer | The same rule: one present for each turn gives 60 turns per second, two give 30, with 0, 8 and 12 ms of work |
| A program of commit `746d552`, built by other work of the session | `--bench`, three rounds; the command forms of 4.4 | The table of 1.1 |

**What `review/` changes against `final/`:**

| File in `review/` | Change |
|---|---|
| `package.blood` | `bgx_*`; only macOS. `gpu_none.c` is gone |
| `src/render/gpu_mac.m` | The names. `bgx_stop` never waits. A mask mark without a mask is refused. A pixel function of its own for edges with 4 samples. `bgx_wrong` is only for the test program: do not take it |
| `src/render/gpu_view.metal` | `on_stroke` (2.5), triangles that are 2 px wider than the line, the mask by its nearest pixel |
| `src/render/raster.blood` | A stroke has 12 numbers: the line itself is the last 4 |
| `src/app/chip.blood` | The two services with the names of 2.3, three layers, 5 tests. `hide` is not a function there |
| `src/review.blood` | The test scene `rv_scene(.., f)` with the 27 faults, 24 cameras, the four limits, the rule |
| `src/window.blood` | The window: faults of the hook, sizes, uploads, stop, keys (`wv_key` is `rs_mesh_key` of 2.3), marker, the order of the wait and the frame (`wv_flip`), and the test of the two canvases that change places |
| `mkmesh.py` | The generator of 4.4 |
| `floor.txt`, `rule.txt`, `seen.txt`, `proof.txt`, `mask.txt` | The results for 1.4: 1,000 clean views (the smallest value of three pictures), the rule on them, the faults, the scene of stage 0, masks of another size |
| `hook.txt`, `flip.txt`, `resize_r2.txt`, `uploads_r3.txt`, `stop.txt`, `marker.txt` | The results for 2.2, 2.3 and 2.8: the faults of the hook, the wait and the frame, 24 sizes, the two ways to upload with the keys of the meshes, a picture that takes too long, the marker |
| `boxes_r3.txt`, `forms_r1.txt`, `slim_r1.txt` | The price of the line rule. The lines "old rule", "early", "blend" and "slim", and "new rule" with 4 samples, are trial forms that the program does not have any more |

The names must get the prefixes of this project (`DlList` there is `DrawList` here). To run it:

```sh
cd out/probe/review && blood build bw.main -o probe --release
./probe rule 300          # good views by the rule of 1.4
./probe proof             # test 8 of stage 0
./probe hook 2            # the way through a window, with the three faults of the hook
```

Other modes: `floor N`, `seen 0`, `standard N`, `resize N`, `uploads`, `stop`, `keys`, `mask`, `pace`, `boxes`,
`marker hold FILE`, `marker look FILE`, and `flip N FIRST FRESH` (1 or 0: the wait before the present; a new texture for
each picture). Each line goes to the error stream.

**The speed at the pace of a window** (one picture each 16.7 ms, load 3 to 7). The number is the time from the first call
to the complete picture, and in brackets the time of the chip alone. Each picture has the demo scene and one large body:

| Triangles | 1560 x 1412 px, 1 sample | 1560 x 1412 px, 4 samples | 2448 x 1484 px, 1 sample | 2448 x 1484 px, 4 samples |
|---|---|---|---|---|
| 497,664, round (4 rounds) | 4.6 to 6.1 ms (3.4 to 4.3) | 4.1 to 6.9 ms (2.8 to 5.1) | 5.7 to 6.8 ms (4.9 to 5.1) | 5.6 to 7.9 ms (4.0 to 6.4) |
| 1,997,574, round (4 rounds) | 7.7 to 13.1 ms (6.5 to 11.8) | 14.0 to 16.6 ms (7.4 to 13.5) | 8.3 to 14.2 ms (7.0 to 12.9) | 12.7 to 14.6 ms (11.6 to 13.4) |
| 514,500 in boxes, with 514,500 edges (6 rounds, 4 with 4 samples) | 13.5 to 15.2 ms (12.5 to 14.0) | 8.1 to 11.9 ms (6.8 to 11.3) | 14.4 to 15.2 ms (13.4 to 14.2) | 8.4 to 13.6 ms (7.3 to 12.9) |
| 2,107,392 in boxes, with 2,107,392 edges (the same) | 17.1 to 19.2 ms (16.5 to 18.1) | 14.7 to 15.4 ms (13.9 to 14.0) | 17.3 to 32.7 ms (16.9 to 28.5) | 14.5 to 15.6 ms (12.6 to 14.5) |

The time does not grow in step with the triangles, because the chip changes its clock with the load. The software needs
14 to 15 ms and 45 to 55 ms for the round bodies alone at 780 x 706 px, and 21 to 23 ms and 62 to 66 ms at 1560 x 1412
px. The rounds with round bodies are in `same/pace_63_1.txt` to `pace_63_3.txt` and `review/boxes_r3.txt`.

**Not measured:** BloodCAD's own window with the hook (stage 0). Any Intel Mac, any iPad, any Mac with two chips. A remote
session and a virtual Mac. The look of the still picture with 4 samples. A Mac under macOS 15 or 26. Another screen than
the built-in one.

**Only design, not run:** the functions for the session and the shell in 2.4, 2.8, 4.2, 4.4 and 4.5. They were checked
against the source. The refusal of a chip that is not from Apple. `hide` as a function of the service. The second try
and the messages. The list of needed meshes of stage 1b (the call `bgx_keep` itself is tested).

--------------------------------------------------------------------------------

## 7. Changes after review

Four reviews read the first draft (`fa6300e`), and the coordinator of the work gave their findings as the points A to F.
Each point was checked against the code of `db7ce2b`.

| Point | Finding | Result |
|---|---|---|
| A | The order 1a, 0, 1b; stage 0 as a small, real proof | Taken. Stage 0 is a new text (4.2): 7 functions, 6 rules with numbers, all by script. What needs a person is an "owner checkpoint". The three names that stood in the text before their stage (`keep`, the mask, `tint_tris`) are in 1b only |
| A | The `ffi` block is an exception to house rule 6 | Taken (4.1) |
| A | `--renderer` together with `--no-worker` | Taken: `app_opts` (4.2) |
| B | Cut the time rule, fewer pixels, the path for other chips, the stub, most of the Photo mode section, the fault switch | Taken. A chip that is not from Apple gets the software (1.5). The faults are in tests only |
| B | Stage 3 is the gate and the public numbers | Taken. It also measures the hover, because 1.2 leaves it out |
| B | Keep the setting | Kept. Auto equals GPU on a Mac whose start test passes (2.8) |
| C1 | `record()` shares state with the software canvas | Taken: a second canvas, `drawn_q = 0`, one more condition in `render`, two tests (2.4, 4.2). `Save picture` also needed a line: it would hide a change of the same turn from the chip |
| C2 | `ses_fx_apply_scaled` writes `rgba` itself | Taken: it is in the table of 2.4, and one mark stands for both functions. But no shadow was lost: a list has the full size, and the key of the mask holds that size (`ses_fx.blood:134-142`). So a list never reaches the scaled path |
| C3 | `post_smooth` and `ses_fx_passes` on a recording canvas | Taken: a branch at the head of `ses_fx_passes`. `post_smooth` itself does no harm: it returns at once on a canvas without pixels |
| C4 | Two more places with one `tri3` for each triangle | Taken: four places (2.4) |
| C5 | Keys for the base bodies, and no second upload when a tool opens | Taken: a key of the content (2.3), measured. It is computed only when the chip draws |
| C6 | `ShgChip` needs `clear_external` | Taken: `hide` (2.2, 2.3) |
| C7 | `upload_external` for the software pixels | **Refused, measured** (2.2): 0.3 to 0.8 ms more for each software picture, because it makes a new texture each time. Two fields, `own` and `img`, remove the trap at no cost |
| D | The wait of 2 s, one stall for the whole run, a crash at each start, no way out | Taken (2.8): 500 ms, a second try after 30 s, a marker, a message also with Auto, "Next renderer" as the way out of each state. All texts, `shg_choose` and the three states are there. The wait is 500 ms and not less, because one of 9,120 good pictures took 262 ms |
| E | `--compare` never tests the bind, the sRGB view and the sampling | Taken: it goes through the window (4.2). Measured: a missing sRGB view, the picture before, and a picture that is one pixel too small each break all four limits |
| E | Faults of colour, order and place; limits for regions; limits that each fault breaks | Taken (1.4): 27 faults and 3 of the hook, L3 and L4, all measured. L1 is 0.04 % in place of 0.15 %. L2 is 40 in place of 30, because good views have up to 32. The sentence that a commit may raise L1 to 0.3 % is gone. For this the shader needed the exact rule for lines (2.5): with the old one a clean view had 57 lone pixels |
| E | Test models, the command form, `first picture`, the commands for "unchanged" | Taken (4.4, head of section 4). The forms ran with a program of today |
| F | The depth allowance is in `rs_fill` and `rs_stroke`; flat triangles light once | Corrected (2.5) |
| F | The quoted `bind_external` was shortened; more refusals | Corrected: the real text (2.2) |
| F | The lines of the hover are 3280 to 3293 | Corrected (1.1) |
| F | `step.blood:1573` is `note_measure_stale` | True. 2.6 names the lines 1573 and 1630. The second one is right: it is in `dispatch_prepare`. This revision does not touch 2.6, so the builder of stage 1a gets this point |
| F | "Two frames per turn" is shown only for turns with events | True for the first draft. Stage 1a has measured it since then: a turn of a camera move without events had one frame already (commit `e8b535b`) |
| F | The goals leave out the hover ray | Taken (1.2) |
| F | The names `gpu_*` can meet the names of the language | Taken: `bgx_` |
| F | The grep of stage 3 finds this document | Taken: it looks at `site`, `README.md` and `docs/launch` |
| F | The header says no state | Taken |

**A mistake of the first draft that no review found:** 2.2 said that a frame of the window waits for our drawing. That is
wrong (measured). The order of the plan was right already, because it has its own wait. New are the reason in 2.2, the
comment at `shg_done`, and the test for the place of the wait (test 6 of 4.2).

**Changes that no review asked for:** the exact rule for lines in the pixel shader; a second pixel function for 4
samples; a mask mark without a mask is refused; the marker also around the first picture of the view; a failure is
forgotten after 1,000 good pictures; the comparison of the PNG files of `--shots --gpu`.
