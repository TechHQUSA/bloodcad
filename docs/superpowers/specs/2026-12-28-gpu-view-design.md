# The GPU view on macOS: design

*   **Author:** BloodCAD owner, with Claude
*   **Status:** Draft. Before any code: the plan review (reviewers and the owner's own reviewer), then the owner's
    sign-off.
*   **Date:** 2026-12-28
*   **Base:** commit `3b07cb6`. Line numbers are of this commit. The toolchain is Blood 0.0.23.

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
2.  **The pictures are the same (measured).** In the worst of 96 views, 0.08 % of the pixels differ from the software
    picture by more than 2 of 255 levels.
3.  **The change in our code is small.** All drawing goes through about 12 functions of `Canvas`. `Canvas` gets a
    second mode that writes a list. The graphics chip draws the list. The session does not change its drawing code.
4.  **The window loop halves the speed today (measured in the test window).** Each turn of a moving view shows two
    frames: first the old picture, then the new one. Each frame takes one refresh of the screen. So the view moves at
    most 30 times per second on a screen of 60, also with a small model and also with a fast chip. One frame for each
    turn gives 60. This repair is small, needs no Metal, and is the first merge after the proof (stage 1a).
5.  **The stages.** Stage 0 is the proof in BloodCAD's own window. Stage 1a repairs the loop. Stage 1b is the GPU view.
    Stages 2 and 3 are better pictures and slow machines. Each merge can ship.
6.  **Not measured: every Intel Mac.** No Intel build of BloodCAD exists. This document gives no Intel number.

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

A hover with the view at rest draws two pictures (read: `shell.blood:3281-3296`): the soft one at once, and 200 ms
later the sharp one again.

### 1.2 Goals

The renderer "GPU" on this Mac, unless a line says something else:

| # | Goal | Number | How to check it |
|---|---|---|---|
| G1 | The moving picture has all pixels of the screen | 1 pixel of the picture for each pixel of the screen; today 1 for 4 | The line `view` of `--bench` |
| G2 | 500,000 triangles, view 780x706 points | A turn takes at most 16.7 ms (median). Expected: 8 to 14 ms; today 31 to 32 ms, with a quarter of the pixels | `--bench --renderer gpu` |
| G3 | 2 million triangles, the same view | A turn takes at most 25 ms (median). Expected: 13 to 21 ms | The same, with a file of 2 million triangles |
| G4 | The person sees what the chip draws | At 500,000 triangles, at least 54 new pictures per second on a screen of 60. Today: at most 30 (expected, 2.6) | `--bench --window`, counted on the glass (4.4) |
| G5 | The larger "Quiet" view on slow cores | `gate.sh` with `RENDERER=gpu` prints PASS | `tools/check/pass/gate.sh` |
| G6 | A hover on 500,000 triangles, the view at rest | The first picture takes at most 16.7 ms; today 22.9 ms, and it is soft | The bench line `redraw` (stage 1b) |
| G7 | The start does not get slower | The first picture comes at most 20 ms later than with the renderer "Software" | `--bench` (stage 1b) |
| G8 | The software pictures do not change | Byte for byte the same | See 1.4 |
| G9 | A fault of the chip costs no work | The view is back in at most 2.5 s, drawn by the processor. The document does not change | The tests of 2.8 |

Why G2 and G3 have these numbers: measured in three rounds, one picture each 16.7 ms, 1560 x 1412 px, 1 sample, with the
demo scene in the same picture. From the first call to the complete picture, 500,000 triangles take 5.5 to 6.1 ms and 2
million take 12.8 to 13.1 ms. The rest of a turn (events, panels, window) takes 5 to 8 ms today (turn less view), and
partly runs while the chip draws.

G2 and G3 hold for the round body of the table above. It has no edges to draw. The other end is a body of 42,875 small
boxes: 514,500 triangles and one edge for each. Measured at the same pace: 8 to 13 ms for the picture, and 15 ms with 2.1
million triangles and edges. The software needs 66 ms and 195 ms for this body, with a quarter of the pixels.

**The pace matters.** With no pause between the pictures the round body takes 2.2 ms and 3.9 ms, because the chip then
raises its clock. The 1.6 ms of the roadmap study is a number of this second kind. Every speed number of this work
says its pace.

### 1.3 Non-goals and anti-goals

**Non-goals**: these can come later and this design does not do them.

*   Photo mode on the chip. It is the next item. Section 2.9 says what this design leaves ready.
*   Picking on the chip (2.7).
*   Shadow and occlusion on the chip. The processor computes their mask, as today.
*   Linux, Windows, iPad.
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
| The view in the window | GPU, when it is on | Nearly the same: the two limits below |

**The two limits.** They hold for one picture, drawn by both renderers with the same list, the same size, 1 sample for
each pixel, and no smoothing:

| Limit | What it counts | Limit | Worst view measured |
|---|---|---|---|
| **L1** | Pixels where a channel differs by more than 2 levels of 255 | 0.15 % of the pixels, for pictures of 500,000 pixels and more | 0.076 % |
| **L2** | **Lone** pixels: the difference is more than 8 levels, and no pixel in the 3 x 3 around that place in the other picture has such a colour (4 levels of play) | 30 pixels, at any size | 12 pixels |

The numbers come from 24 views at 780 x 706 px and 24 at 1560 x 1412 px, with and without perspective, near and far.
Each had the bed, the grid, 8 bodies (flat, round, moved, turned, stretched, mirrored, ghost), tints, edges, an
outline, sketch lines, rings, text, the shadow mask and the dark corners. 48 more views had tints by face and by map
(2.4).

Why the pictures are not equal byte for byte:

| Difference | Size | Reason |
|---|---|---|
| Shaded bodies | 0.8 % of the pixels by 1 or 2 levels | The two round the colour between corners in another way |
| Dark corners and shadow mask | 14 % of the pixels by 1 level | The software cuts, the chip rounds |
| Lines and edges of bodies | Up to 0.08 % of the pixels, each moved by 1 pixel | The chip works with 1/256 pixel, the software with 64-bit numbers. Ties fall to the other side |

**The limits see real faults (measured).** Faults were put into the GPU list on purpose. The worst of the 24 views:

| Fault on purpose | L1 at 780x706 | L2 at 780x706 | L2 at 1560x1412 |
|---|---|---|---|
| None | 0.072 % | 8 | 5 |
| No outline of the selected body | 0.462 % | 2,523 | 8,305 |
| No edges of one body | 0.445 % | 2,350 | 9,425 |
| One grid line is missing | 0.139 % | 429 | 2,684 |
| One line of text is missing | 0.126 % | 306 | 1,197 |
| One body is missing | 2.928 % | 15,840 | 63,371 |
| Edges without their depth allowance (2.5) | 0.153 % | 278 | 213 |
| Two faces without their tint | 22.859 % | 125,775 | 502,938 |

L1 alone does not see two of the seven faults. L2 sees all seven. A fault must show in a view to be seen, so a check
always uses many views.

With 4 samples (stage 2) both limits do not hold, because smoothing changes the pixels at each edge. The check then
still runs with 1 sample. A person looks at the smooth pictures.

### 1.5 Intel Macs and the iPad 6

What is known about Intel Macs with integrated graphics:

| Fact | How sure |
|---|---|
| The program needs macOS 15 (`minos 15.0` in `out/bloodcad`; the `ui` shaders are built for macOS 15) | read |
| So the oldest Intel Macs that can start it are from about 2018 to 2020 | from memory, not checked |
| No Intel build exists. The program is for Apple chips only. The toolchain calls Intel macOS "a cross-compilation target only" (its `SKILL.md`, line 206) | read |
| Tile memory without main memory (`MTLStorageModeMemoryless`) is for "TBDR devices" (`MTLResource.h:76-80`), so for Apple chips | read |
| Without it, 4 samples for each pixel take 122 MB in place of 49 MB at 1560 x 1412 px, with 500,000 triangles | measured, on the M4 |

**So this document promises no Intel speed.** It gives four rules that keep an unknown chip safe:

1.  The software renderer stays complete.
2.  A small test picture runs at the start. When it is wrong, the view stays with the software (2.8).
3.  Chips that are not from Apple use 1 sample, so they need no tile memory.
4.  Auto measures the time of the pictures. It uses fewer pixels first and then the software (stage 3).

A person with such a Mac can measure it with one command, when an Intel build exists:
`bloodcad --shot out.png --demo --bench --renderer gpu`.

The iPad 6 (2 GB, an A10 chip) comes later. The shaders use no function that is known to be missing there: no
primitive number in the pixel shader, no mesh shader, no ray tracing. The hook has no iOS side in 0.0.23 (read, in the
roadmap study), so the iPad needs its own way to the screen.

--------------------------------------------------------------------------------

## 2. Technical plan

### 2.1 The parts

```
  SESSION  (pure Blood: no window, no Metal)
  ses_draw ----- the same calls as today -----> Canvas
                                                  |-- paints:  rgba, depth, id      (software, as today)
                                                  '-- records: DrawList             (new)
                                                            |
  ----------------------------------------------------------|-----------------------------------------
  SHELL  (the window)                                       v
  shell_gpu.blood   sends new meshes and the list ---> service ShgChip  (Blood; a test gives a fake)
       |                                                    |
       |                                               ShgChip.Live ---> ShgMetal (FFI) ---> gpu_mac.m
       |                                                                                        |
       |   bind_external(slot, texture)  <------------- texture 1 of 4 -------------------------'
       v
  v.image("img", size, s.img)      s.img = the external slot   OR   the uploaded software picture
  panels, frame rate, tips         ui nodes above the image, as today
```

*   The list has everything the view shows, in the order of today. So there is **one picture and no composite**.
*   The session knows the list, but not who draws it.
*   One field, `s.img`, says which picture the window shows. Going back to the software changes only this field.

New and changed files are in section 4.

### 2.2 The hook: `bind_external` in 0.0.23

**The signature** (read: `UI-SRC/window/shell.blood:1056-1067`):

```blood
/// Binds a raw native texture handle to external slot `slot` (`MacUnsafeHost`, costs `Cap.Unsafe`).
@budget(max_heap_allocs: 0)
pub fn Window.bind_external(mut sh: ui.Window, slot: ui.ExternalSlot, source: ui.ExternalSource, object: u64, premultiplied: bool) -> bool needs { ui.WindowHost, ui.MacUnsafeHost } {
    if sh.core.host_handle() == 0u64 || !sh.caps.has(ui.CAP_EXTERNAL_TEX) { return false }
    let kind: u64 = match source { MetalTexture => 0u64, PixelBuffer => 1u64, Surface => 2u64 }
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
| When is a bind refused | `object` 0; another device than the window's; no `ShaderRead` usage; not a plain 2D texture; no window (`metal_mac.m:1947-1988`) | read; `object` 0 is measured |
| Which device | The window has a rule of its own: the only built-in chip from the list of devices, else the default device (`metal_mac.m:5272-5286`). Our file has a copy of this rule, so both have the same device | measured on this Mac. `MTLCreateSystemDefaultDevice()` gives the same one, but takes 26 to 38 ms |
| Cost of a bind | 0.003 to 0.014 ms | measured |
| Which format | Draw into `RGBA8Unorm`. Bind a view of the same texture with `RGBA8Unorm_sRGB` (`MTLTextureUsagePixelFormatView`), `premultiplied: true`. All 256 values of each channel then arrive unchanged. Without the view the colours are wrong by up to 73 levels | measured |
| New content in the texture that is bound | The next frame shows it. Without a new frame the old picture stays | measured |
| An empty slot | Draws nothing | measured |
| Do two queues wait for each other | Yes on this Mac: the window's frame waited for our drawing. No document that was read promises it. **The plan does not use it**: we wait ourselves (2.6) | measured, on one Mac |

**A trap in today's code.** `shell_upload` gives `s.img` to `replace_image`. For an external slot `replace_image` gives
back "no image" (`UI-SRC/window/shell.blood:940-946`, read), so the view would be empty after a fallback. The shell must
keep the id of its uploaded picture in a field of its own, and set `s.img` to one of the two.

**Size and Retina.** The texture has exactly the pixels of the view: points times `scale`, as `Session.set_viewport`
gives them (`shell.blood:2419-2434`). The window samples with a linear filter, so only a picture of exactly this size
stays sharp (`shaders.metal.inc:922-973`, read). A new size makes a new texture at the next picture. While a person
drags the window edge, the loop waits inside the poll and the old picture is stretched, as today.

**The order rule.** Bind **before** the `step_host_with` that makes the frame. A bind between the step and `present`
makes the frame old: "submission rechecks the exact generation" (`UI-SRC/gpu/render_queue.blood:1-3`, read).

**Threads.** Everything runs on the main thread: events, recording, `gpu_*` calls, bind, step, present. Two things run on
other threads: the shader compiler, and the notice that a picture is complete. The compiler stores the finished
pipelines under a lock. The notice signals a semaphore, and `gpu_finish` waits for it with a limit. No thread calls
Blood, so our block needs no `allow_callbacks`.

**A ring of 4 textures.** The window has at most 3 frames in work (`metal_mac.m:45-49`, read). We draw into the
fourth, so we never draw into a texture that a frame still shows.

### 2.3 The FFI surface

`src/app/shell_gpu.blood` declares two services. Two are needed, because Blood refuses a `layer` that stands in for an
`extern service` (read: `references/language.md:275-286` of the toolchain). `ui` does the same with `HostTextProbe`.

| Service | Kind | Who uses it |
|---|---|---|
| `ShgMetal` | `extern service`: the C functions of the table below | Only the layer `ShgChip.Live` |
| `ShgChip` | A Blood `service` with the same steps in Blood types, and `show` for the bind | The shell. A test gives its own layer, for example one whose `finish` fails |

```blood
pub service ShgChip {
    fn start() -> bool
    fn state() -> u64
    fn mesh(m: RenderMesh) -> bool
    fn keep(keys: [u64]) -> u64
    fn mask(px: [u8], w: u64, h: u64) -> bool
    fn draw(l: DrawList, w: u64, h: u64, samples: u64) -> u64              // the texture, 0 = no
    fn show(mut sh: ui.Window, slot: ui.ExternalSlot, texture: u64) -> bool
    fn finish(limit_ms: u64) -> bool
    fn read(mut px: Vec<u8>) -> u64
    fn number(what: u64) -> u64
    fn text() -> str
    fn stop()
}
pub layer ShgChip.Live: ShgChip needs { ShgMetal, ui.WindowHost, ui.MacUnsafeHost } { ... }
pub layer ShgChip.Off: ShgChip { ... }                                      // no chip: every call says no
```

Measured: both services with all their functions, the layers `Live` and `Off`, and a scripted layer in a test. A function
that draws needs only `ShgChip` in its `needs` row, not the right of `ui.MacUnsafeHost`.

These are all functions of `ShgMetal`:

| Function | Arguments | Gives | What it does |
|---|---|---|---|
| `gpu_start` | - | 1, or 0 without a device | Makes the device and the queue. Starts the shader compiler on another thread. With an open window it returns after 0.2 ms |
| `gpu_state` | - | 0 off, 1 compiles, 2 ready, 3 failed | A look at one number. The loop asks once each turn while it is 1 |
| `gpu_mesh` | `key: u64, pos: [f32], nrm: [f32], face: [u32], ends: [f32]` | 1, or 0 without room | Copies the draw data of one body. Called once for each key |
| `gpu_keep` | `keys: [u64]` | bytes still held | Frees every body that is not in `keys` |
| `gpu_mask` | `px: [u8], w: u64, h: u64` | 1 or 0 | Copies the mask of shadow and occlusion. It must have the size of the picture |
| `gpu_draw` | `w: u64, h: u64, samples: u64, cmds: [u32], items: [f32], draws: [f32], states: [u8], keys: [u64]` | the texture for `bind_external`, or 0 | Checks the list, encodes one pass, commits. Does not wait |
| `gpu_finish` | `limit_ms: u64` | 1 complete, 0 error or too late | Waits for the last `gpu_draw` |
| `gpu_read` | `mut px: [u8]` | bytes, 0 = none | Reads the last picture. Only for the start test and the compare tool |
| `gpu_number` | `what: u64` | a number | 0 microseconds on the chip, 1 microseconds of the call, 2 bytes of this process on the chip, 3 limit for the draw data, 4 = 1 for an Apple chip |
| `gpu_text` | `mut out: [u8]` | length | The last error, or the name of the chip |
| `gpu_stop` | - | - | Frees everything. The shell calls it after a fallback. `gpu_start` works again after it |

A Blood slice arrives in C as a pointer and a length (measured for `[u8]`, `[u32]`, `[u64]` and `[f32]`). C must copy
the data before it returns, because Blood frees a buffer after its last use (`blood guide ffi`).

**`gpu_draw` trusts no number of the list.** It checks each range, each mesh key and each offset against the sizes of
the slices before it encodes. A wrong list gives 0 and a text, and the view falls back. Measured: 15 lists with one wrong
number each, a list with a part of a command, and a mask of another size all give 0. The next right list draws.

**`gpu_finish` has a limit.** Measured: a picture that takes much longer gives 0 after its limit of 20 ms.

**Two traps in the start.** Metal accepts a pipeline whose pixel function is missing. It then draws nothing and says
nothing (measured). So the start checks each function by name. And the call of the compiler blocks, so it must not run
on the main thread.

**The list.** `cmds` has 6 numbers for each command, in drawing order:

| Number | Marks | Body | Edges of a body | Tint of a body |
|---|---|---|---|---|
| 0 kind | 0 | 1 | 2 | 3 |
| 1 first | first mark in `items` | place in `draws` | place in `draws` | place in `draws` |
| 2 count | number of marks | triangles | segments | triangles |
| 3 mesh | - | place in `keys` | place in `keys` | place in `keys` |
| 4 flags | - | 1 = ghost, 2 = mirrored | - | 0 = the triangles of one face, 1 = the triangles whose byte in `states` is 1 |
| 5 states | - | first byte in `states`, a multiple of 256: one byte for each face | - | the same, with one byte for each triangle |

All four kinds are in the test program.

`items` has 16 numbers for each mark: kind, colour, alpha, run width, then 12 for the kind:

| Kind | From | The 12 numbers |
|---|---|---|
| 0 triangle, 1 light | `tri3`, `glow3` | 3 times (x, y, depth), then the part of the light at each corner |
| 2 stroke | `line2`, `line3`, `draw_edge_pair` | first and last pixel along the line, middle at both ends, depth at both ends, steep or not, exact width |
| 3 ring | `disc2`, `ring2` | centre, inner and outer radius |
| 4 rectangle | `rect2`, all text | first and last pixel in x and y |
| 5 sky | `clear` | the lower colour |
| 6 mask, 7 corners | `post_apply`, `post_vignette` | the strength |

`draws` has 48 numbers for each body or its edges: the 3 x 4 matrix from the body to the view, the 3 x 3 matrix of the
normals, scale, width, height, perspective or not, the three depth numbers (2.5), colour, then for a body the look
(world up in the view, gloss, two tint colours, tint of the body, alpha, number of face states), or for edges the
width and their three depth numbers. A tint has the alpha, its three depth numbers and the
face number (-1 = the map in `states`).

The processor computes the matrices in 64-bit numbers and sends them in 32-bit numbers.

**Meshes stay in the graphics memory.** Today `ses_meshes` keeps the draw data of each body by the tag of its geometry
(`ses_core.blood:586-612`). A copy of a body shares the tag, and a tag of 0 means "not known". So the tag is no safe
key. Instead `RenderMesh` gets a field `key`. The session gives each new `RenderMesh` the next number, from 1. A clone
keeps the number, because its data is the same. No code changes a `RenderMesh` after it is built (read).

Before each `gpu_draw` the shell looks through `keys`. It sends the ones that are not there yet. When the document
changed, it calls `gpu_keep` with the keys of all bodies, hidden ones too, and of the bodies that a live tool starts
from (`s.live.base_meshes`).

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
it, at the same place in the order.

| # | What | Code | Canvas call | View moves | View at rest, stage 1b | Stage 2 |
|---|---|---|---|---|---|---|
| 1 | Sky | `ses_draw_bed` | `clear` | List | Software | List |
| 2 | Bed, grid, outline, corner marks, axes, bed label | `ses_scene.blood:321-371` | `tri3`, `line3`, `text2` | List | Software | List |
| 3 | Light on the floor | `ses_fx_floor_light` | `glow3` | List | Software | List |
| 4 | Bodies: hover, selection, tinted faces, ghosts, mirrored ones | `ses_draw_bodies`, `ses_tints` | `draw_mesh` | List, from kept meshes | Software | List |
| 5 | Shadow and occlusion | `ses_fx_passes` | `post_apply` | None, as today | Software | Mask from the processor, multiplied by the chip |
| 6 | Smoothing of edges | `ses_fx_passes` | `post_smooth` | None, as today | Software | 4 samples (Apple chips) |
| 7 | Edges of the bodies | `ses_draw_edges` | `draw_edges` | List, from kept meshes | Software | List |
| 8 | Outline of selected bodies | `ses_draw_selected_edges` | `draw_edges` | List | Software | List |
| 9 | Hovered and selected edges | the same | `draw_edge_pair`, `line3` | List | Software | List |
| 10 | Hovered face | the same | one `tri3` for each triangle | List, as a tint. See the note | Software | List |
| 11 | Print check: overhangs; warning at the bed | `ses_draw_overhang` | one `tri3` for each triangle; `line3` | List, as a tint. See the note | Software | List |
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

*   **A redraw while the camera stands still** (a hover, an open tool) counts as "moves" in stage 1b. The kept mask then
    multiplies the GPU picture, as today for the soft picture. Without that the shadow would vanish at each hover.
*   **The note to lines 10 and 11.** Today these two add one `tri3` for each triangle. As single marks this is slow
    (measured): 100,000 triangles take 9.0 ms to write into the list, 500,000 take 45 ms. An imported mesh can have one
    face with all its triangles. So the list has the command "Tint". It draws the kept mesh of the body again, in one
    colour: only the triangles of one face, or the triangles whose byte in a map is 1. The map of the print check also has
    the value 2, for a triangle that rests on the bed (`printcheck.blood:80`): it gets no tint. The draw data keeps the
    order of the triangles of the solid (read: `raster.blood:349`), so the map of today fits.

    | Whole picture at 1560 x 1412 px (measured) | 100,000 triangles | 500,000 | 2 million |
    |---|---|---|---|
    | Each triangle as a mark | 11.4 ms | 55 ms | - |
    | One tint of a face that has all triangles | 4.6 to 4.7 ms | 6.4 to 9.3 ms | 14 to 15 ms |
    | One tint with a map | 4.6 to 4.9 ms | 7.7 to 8.1 ms | 19 to 21 ms |

    The pixels hold both limits of 1.4: at most 0.071 % and 12 lone pixels in 24 views. The call is `Canvas.tint_tris`.
    `ses_overlay.blood` asks `canvas.rec` at these two places. When the canvas paints, today's loop runs, so the
    software pictures stay byte-exact.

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
| Depth of a mark | Test `GreaterEqual`, does not write. The software lets a mark win when it is a little behind (`rs_put` tests with the factor 1.0005 and an addition). The mark gets this allowance in its depth: with perspective `near / z * 1.0005 / (1 - k)`, without `a - b * (z - k) / 1.0005`. `k` is `max(width, 1) / scale` for lines and `1 / scale` for triangles and light |
| Marks without a depth test | Depth 1 |
| Depth clip | `Clip` for bodies, `Clamp` for marks and edges |
| Which side shows | Counter-clockwise in front, back faces culled. A mirrored body swaps the winding |
| Light | `rs_shade` (`raster.blood:451-486`) for each corner, in the vertex shader. The colour between the corners is linear on the screen: `center_no_perspective` |
| Tint | The byte of the face, or the byte of the body when it is 0. Hover mixes 0.25, selection 0.55, as `rs_shade` |
| Ghost | Alpha 128/255, blends, and writes its depth |
| Blending | In the sRGB numbers, as the software: the target is plain `RGBA8Unorm` |
| A line | Two triangles. Its ends are whole pixels along the long axis: `floor(min)` and `floor(max) + 1`. Its width across is `max(1, floor(width * stretch + 0.5))` |
| **The middle of a line** | Take it from the line itself at the centres of the first and last pixel, **also outside the ends of the line**. Only the depth stops at the ends. The first test program stopped both, and all long lines were tilted: ten times more wrong pixels |
| The tie of a line | Move the middle by +1/256 pixel. The software gives a tie to the upper pixel |
| Ring and disc | A square around it. The pixel shader computes the same cover as `rs_annulus`, from the pixel centre |
| Text and rectangles | Whole pixels, computed on the processor as today |
| Light on the floor | Added, not blended. `floor(colour * part + 0.5 + noise)` with the 4 x 4 table of `raster.blood` |
| Mask | One pair of triangles over the picture, drawn with blending. `m` is the byte of the mask at this pixel. The picture is multiplied by `(m + 1) / 256`; 255 changes nothing |
| Corners | The same pair. The picture is multiplied by `floor(256 - 256 * strength * s + 0.5) / 256` with the ramp `s` of `post_vignette`. Then `max(0, noise / 256 - 0.5) / 255` is added, with the 4 x 4 table of `post.blood:876` |
| Shader text | Stored as text in the program (2.8, "The start") |

Three rules for the code that the test program broke. Metal's own checks found the first two:

1.  A buffer offset must be smaller than the buffer. A body without face states uses offset 0.
2.  Each texture that a shader names must be set. A list without a mask gets a white one of 1 x 1.
3.  That small texture is only there for rule 2. A read outside it gives 0, so the picture becomes black. A list without
    a mask must not have a mask mark: `post_apply` records nothing when its mask is empty or has another size.

The kind "Tint" uses the vertices of a body, both sides, the depth clip `Clip`, the depth allowance of a triangle mark,
no depth write, and the blending of a mark. The vertex shader puts all other triangles outside the picture.

### 2.6 One turn of the loop

Before stage 1a a moving turn with an event showed two frames (read: a message makes the scene "Rebuild", so the first
step of such a turn is never idle: `UI-SRC/step.blood:1573, 1630`). Each `present` waits for the screen. Measured in a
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

So the new turn is:

```
 main thread                                                          the chip
 -----------                                                          --------
 1  poll: events go to shell_on
 2  step 1: the panels as the events left them. Do not present.
    Only when the loop can stand for long now, present: a file command runs, or Photo mode builds its scene (4.3)
 3  command, geometry process, size of the view, move of the camera
 4  record the list                          0.2 to 0.4 ms
 5  gpu_mesh for each new body                3 to 6 ms for 500,000 triangles, once
 6  gpu_draw: check, encode, commit           0.2 to 0.5 ms ------->  draws the picture
 7  bind_external                             0.003 to 0.014 ms            |
 8  step 2 (only when something changed)      the panels                   |
 9  gpu_finish(2000)                          waits  <---------------------'
10  present once, when a frame waits (`shell_show`)
```

*   The panels and the chip work at the same time (steps 8 and 9).
*   Step 9 comes before `present`. So no frame shows a picture that is not complete, and a fault is known before the
    window shows it.
*   When step 9 gives 0: draw with the software, `replace_image`, invalidate, step again, present. Measured: in the same
    turn, after a step with the texture of the chip, the window shows the software picture with no differing pixel. With
    500,000 triangles such a turn takes 41 to 44 ms.
*   When nothing changes, the loop draws nothing, as today.
*   Step 2 is the function `shell_turn_open`, steps 8 and 10 are `shell_turn_close` (4.3). `shell_live` and `sht_turn_one`
    of `shell_trace.blood` both call them, so the order that matters is written once. What stands between them is still a
    copy in `sht_turn_one`, and it says so.
*   Step 9 stands between the second step of the panels and the present. So stage 1b must add it inside
    `shell_turn_close`, before `shell_show`. Code that runs between the two functions comes too early for it.
*   A step without a present is allowed in `ui`. Each step writes the whole frame again, and the window keeps the kind of
    a frame that waits and joins it with the next one (read: `UI-SRC/window/core.blood:273-338`). So nothing of step 1
    is lost, and step 10 also shows a frame when only a panel changed. `present` gets the kind `Idle`, and the window
    joins it with the kind that waits. Measured for the picture: the pixels are right.
*   The window keeps two records of a frame that waits: one for the screen (`has_pending_submit`, `present`) and one for
    a picture without a place on the screen (`has_pending_offscreen`, `present_offscreen`). Each step fills both, each
    present empties its own. The loop of a script uses the second one, so the two functions take `offscreen: bool`.
*   A change of a panel shows together with the picture of its turn. So it waits for that picture, and in Photo mode for
    the step of the photo (30 ms as a rule, 45 ms in 95 % of the turns). Before stage 1a it showed first.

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
4.  Reading an id back costs a wait of one picture, and a second target that some chips do not store cheaply.

**The cost (measured):** one ray through all triangles takes 1.4 ms at 500,000 triangles and 6.8 to 8.7 ms at 2 million.
A hover needs one ray for the face, and one for each edge near the pointer until one shows, mostly one
(`ses_pick_any`, `ses_core.blood:234-248`). So a hover near an edge costs about 2.8 ms and 14 to 17 ms (computed). The
picture is not the limit there: the ray is. A tree of boxes makes it short; Photo mode has one (`rt_bvh.blood`). That
is a separate item. Stage 3 measures if it is needed.

### 2.8 Which renderer draws, and what happens when it fails

**The setting.** `settings.json` gets the field `renderer`: `"auto"`, `"gpu"` or `"software"`. Like the others, the
field is there only after the person changed it (`theme.blood:223-241`). Without it: Auto. The command "Next renderer"
(number 135, group View) goes from Auto to GPU to Software. It works like "Next photo quality" and says what draws now:
`Renderer: Auto. The graphics chip draws the view`.

**The rule.** One pure function, `shg_choose`, has the whole rule, so a test can check every line:

| Condition | Auto | GPU | Software |
|---|---|---|---|
| `--shot`, `--trace`, `blood test`, the command line, the geometry process | Software | Software | Software |
| The same with `--renderer gpu` in the arguments | GPU | GPU | GPU |
| Not macOS | Software | Software | Software |
| `gpu_state` is 1 (the compiler works) | Software until it is ready | the same | Software |
| `gpu_state` is 3 (no device, or the compiler failed) | Software | Software, and a message | Software |
| The start test is wrong | Software | Software, and a message | Software |
| `bind_external` gives false | Software | Software, and a message | Software |
| The draw data is over the limit | Software, and a message | the same | Software |
| A picture failed in this run | Software, and a message | the same | Software |
| The pictures are too slow (stage 3) | Fewer pixels, then Software | GPU | Software |
| Else | **GPU** | **GPU** | **Software** |

*   **No Metal device.** The `ui` window itself needs Metal, so such a Mac has no window at all today (read:
    `ui_metal_create` gives NULL). The command line works there. This design changes nothing about it.
*   **A remote session.** With Screen Sharing the program runs on its Mac and uses the chip there. So there is no
    special rule. If that is slow, the rule about slow pictures holds. Over SSH there is no window. Not measured.
*   **A virtual Mac.** The start test and the time rule decide. Not measured.

**The start.** The shader text is compiled on the person's Mac, because this Mac has no Metal compiler to do it before
(`xcrun -f metal`: "not a developer tool or in PATH", measured). The first start took up to 0.74 s. Later ones took 1 to 3
ms, because macOS keeps the result (measured). The software draws until `gpu_state` is 2. Expected: the person sees no
difference, because the first pictures are the same. Measured: a mistake in the shader text and a missing function both
give `gpu_state` 3 and the reason in `gpu_text`.

**The start test.** When the state is 2, and before the first real picture, both renderers draw a small scene of
160 x 120 px: a box, a round body, edges, a line, a ring and a text. The program reads the picture back and compares.
Measured with 24 views of the demo scene at this size: 1.5 ms for one view, up to 5.8 ms for the first one; at most 102
pixels (0.53 %) over 2 levels and at most 7 lone pixels. Lines are a larger part of a small picture, so L1 does not fit
here. The limits of the start test are 2 % over 2 levels and 30 lone pixels. It protects against a driver that draws
wrong pictures, on the chips that nobody could test.

**Failures at run time:**

| What fails | How the program knows | What happens |
|---|---|---|
| A picture takes too long | `gpu_finish` gives 0 after 2 s | Software for this run |
| An error of the chip (no memory, a hang, a removed device) | The status of the command buffer | Software for this run |
| A bind is refused | `bind_external` gives false | Software for this run |
| The list is wrong (our fault) | `gpu_draw` gives 0 | Software for this run; the text of the error goes to stderr |
| No room for a mesh | `gpu_mesh` gives 0 | Software until the document needs less |
| The program itself stops in the driver | It cannot know | The journal has the work, as after any crash. `bloodcad --renderer software` starts without the chip |

No failure can lose work. The document is in the session, the chip has only copies, and the journal does not depend on
the renderer. The turn that fails draws the same view with the software and shows that. The person sees one message:

> The graphics chip did not answer. The processor draws the view now.

After a failure the setting does not change. The next start tries again. "Next renderer" tries again at once.

**What the person sees.** The frame rate readout gets one word at its end, `GPU` or `CPU`:
`60 fps · 9.1 ms · 497,664 tri · 1560x1412 · GPU`.

### 2.9 What stays ready for Photo mode on the GPU

| Ready | Use for Photo mode |
|---|---|
| The device, the queue, the start, the fallback, the setting | The same |
| `gpu_mesh`: positions, normals and face numbers of each body in the graphics memory, by key | The input for the ray tracing structures |
| The ring of 4 textures, the sRGB view, the bind, `shg_turn` | A photo picture goes the same way to the window |
| The list | The HUD of the photo is a list too, drawn over the film |
| The compare code, `gpu_read` | Compare with the software tracer |

Two rules keep it open. Mesh buffers keep three corners for each triangle, without an index. And nothing in
`gpu_mac.m` assumes that each picture has a list: the device, the meshes and the ring are separate from `gpu_draw`.

Until then Photo mode works as today. It writes `Canvas.rgba` and calls `shell_upload`. `shg_turn` sees that Photo mode
is on and gives the window the uploaded picture.

--------------------------------------------------------------------------------

## 3. Alternatives

| Alternative | Good | Why not, or when |
|---|---|---|
| **A. Wait for the `gpu` package of Blood** | No Objective-C; all systems | It has no backend in 0.0.23 and 0.0.25, only a simulator (roadmap study). Nobody knows when it comes. The list and the shader rules can move to it later, so nothing is lost |
| **B. Our own Metal layer beside the `ui` window** | Full control of the display | Two layers must change size and appear together. `ui` nodes over the view (frame rate, tips, messages) then lie under or over a foreign layer. A window with a native view turns off the live layout while a person drags its edge (`UI-SRC/window/shell.blood:471-476`, read). The hook works, so this costs more and gives less |
| **C. The post pass of `ui`** (`blood_mac_set_post_pass`) | One command buffer | It draws after all panels, so it covers them (read). Only C code can reach it |
| **D. More threads for the software rasterizer** | Every system; byte-exact is possible with bands | It helps by the number of cores: at most 4 to 6 times on this Mac (expected), less on an old Mac with 2 or 4 cores. A Retina picture needs 4 times the pixels, so the gain is gone. It makes the machine hot. **Kept as a separate item**: it helps `--shot`, Linux, and Macs where Auto takes the software |
| **E. The chip draws the bodies only; the processor draws the rest on a clear picture above** | A small Metal file | The upper picture needs a clear, a draw and a copy of 9 to 15 MB for each frame. Grid lines, sketch lines and tints test against the depth of the bodies, so the depth must come back from the chip. The full list costs 7 more kinds of marks in one shader, and those are written and measured |
| **F. Draw on the chip, read back, `replace_image`** | Needs no hook | One wait and two copies for each picture. **Kept as plan B of stage 0** |
| **G. An IOSurface in place of a Metal texture** | Not tied to the device of the window (read) | One more object and no gain here. **Kept** for a Mac with two chips where the bind is refused |
| **H. Light for each pixel in place of each corner** | Smoother round bodies | Another picture than the software's: the compare tool would be blind |
| **I. A shader library that is compiled before** | No compiler at the start | The compiler comes with Xcode, which this Mac does not have. The start in the background costs nothing |

--------------------------------------------------------------------------------

## 4. Stages

Each stage (0, 1a, 1b, 2, 3) is a branch from `main` and ends with one merge. Stage 1a does not depend on stage 0: it
can go first. After each merge the program is complete and can ship. All
tests and checks of the project must pass at each merge:

```sh
export PATH="$HOME/.blood/toolchains/v0.0.23:$PATH"
blood test
blood check
blood build bw.main -o out/bloodcad_next --release
tools/check/pass/run.sh --shots --strict            # ends with 0
out/bloodcad_next --exact-check out/xc              # speed and curves against the baselines
```

**"The software pictures are unchanged"** in a done-when means: two runs of `run.sh --shots`, one with the program
before the stage and one after it, give the same pictures byte for byte. The pictures of Photo mode count too: since
`746d552` a script traces by a clock of its own (read).

| Stage | What the person gets | Setting | Done when |
|---|---|---|---|
| **0. Proof** | Nothing. A hidden switch, `--renderer gpu` | none | A triangle and then the demo model show in BloodCAD's own window. Go or no-go |
| **1a. One frame for each turn** | The view moves up to twice as often, with the software too | none | A moving view makes one frame for each turn |
| **1b. The moving view** | A sharp and fast view while it moves; the setting | Auto = GPU | The checks of stage 1b |
| **2. The view at rest** | Smooth edges, no change of the picture when the view stops | Auto = GPU | The checks of stage 2 |
| **3. Slow chips** | A safe Auto on unknown chips; the speed gate; the public numbers | Auto = GPU | The checks of stage 3 |

### 4.1 The block for `package.blood`

This is the one change that the owner allowed. It goes before the closing brace:

```blood
    ffi: .Some { value: Ffi {
        symbols: ["gpu_*"]
        macos: Link {
            c_sources: ["src/render/gpu_mac.m"]
            c_flags: ["-std=gnu23", "-fobjc-arc", "-O2"]
            frameworks: ["Metal", "Foundation"]
        }
        linux: Link { c_sources: ["src/render/gpu_none.c"] }
        windows: Link { c_sources: ["src/render/gpu_none.c"] }
    } }
```

*   Measured: this block, with these three paths, checks, tests and builds in a test package on macOS, together with
    `ui`.
*   The shader is its own file, `src/render/gpu_view.metal`. `gpu_mac.m` takes it with `#embed "gpu_view.metal"`, which
    needs `-std=gnu23`. Measured: a change of the shader file alone gets into the next build.
*   `gpu_none.c` has the same functions and gives 0 for all. It is for Linux and Windows. Measured: it compiles on this
    Mac (`clang -std=c99 -Wall`) and has the same 11 names. On Linux and Windows it is not measured.
*   `package.lock` does not change: no new package.

### 4.2 Stage 0: the proof

**The question:** does the hook work in BloodCAD's window, with its panels, its sizes and its loop? The test programs
answered it for a window with one image only.

**Start from the test package `final/`** (section 6). It has the finished `gpu_mac.m`, `gpu_view.metal`, `gpu_none.c`, the
record mode of `raster.blood` and `post.blood`, the two services, and tests. The names must get the prefixes of this
project (`DlList` there is `DrawList` here).

| File | Change | Why |
|---|---|---|
| `package.blood` | The block of 4.1 | The Metal file |
| `src/render/gpu_mac.m` (new) | `gpu_start`, `gpu_state`, `gpu_mesh`, `gpu_draw`, `gpu_finish`, `gpu_read`, `gpu_number`, `gpu_text`, `gpu_stop`. First show one triangle, then the list | The drawing |
| `src/render/gpu_view.metal` (new) | The shaders, by the rules of 2.5 | |
| `src/render/gpu_none.c` (new) | The same names, all give 0 | Other systems still link |
| `src/render/draw_list.blood` (new) | `DrawList`, `dl_new`, `dl_mark`, `dl_mesh`, `dl_edges`, the layout of 2.3, tests | The list |
| `src/render/raster.blood` | `Canvas` gets `rec: bool` and `dl: DrawList`; `RenderMesh` gets `key: u64`. The branch "record" in `resize`, `clear`, `draw_mesh`, `draw_edges`, `rs_tri`, `rs_stroke`, `rs_annulus`, `rect2`, `glow3` | The one place where drawing splits |
| `src/render/post.blood` | The same branch in `post_apply` and `post_vignette` | |
| `src/app/session.blood` | `Session.record()`: like `render(true)`, but into the list. It swaps `s.canvas` with a second `Canvas` that records, and swaps back. So the software canvas keeps its sizes and its pixels | The session gives a list |
| `src/app/ses_core.blood` | Each new `RenderMesh` gets the next `key` | 2.3 |
| `src/app/shell_gpu.blood` (new) | The services `ShgMetal` and `ShgChip`, the layers `ShgChip.Live` and `ShgChip.Off`, `shg_*`: send meshes, draw, bind, show | The window side |
| `src/app/shell.blood` | `app_run` takes `--renderer NAME` before the project file, as it takes `--no-worker`. With `gpu` the live loop calls `shg_*` in place of `render(false)` and `shell_upload`. The uploaded picture gets a field of its own (2.2, the trap) | Behind the switch only |
| `src/main.blood` | `ui.MacUnsafeHost`, `ShgMetal` and `ShgChip.Live` in `provide`. Line 16 lets `--renderer` through to `app_run`: today each unknown word goes to the command line and gives an error | The rights and the switch |

**Tests** (they fail first, because the names do not exist):

1.  A recording `Canvas` gives the expected marks for each of its functions: number, kind, colour, order.
2.  Recording writes nothing to `rgba`, `depth` and `id`.
3.  After `Session.record()`, `render(true)` gives the same bytes as without it.
4.  Two `RenderMesh` of different bodies have different keys. A clone has the key of its source.
5.  A point that is not a number, or infinite, adds no mark.
6.  The five tests of `final/src/app/chip.blood`. They pass in the test package, where `blood test` runs the C code too:
    *   `start` does not wait for the compiler. A draw before the state is 2 gives 0. `stop` frees everything.
    *   A wrong list gives 0 and a reason, and the next right list draws. `keep` frees the other bodies.
    *   A picture that takes too long gives 0 after the limit.
    *   The chip draws into a window that is not shown, and `read` gives the right pixels.
    *   Each of `draw`, `show` and `finish` that says no gives the software picture. A scripted layer does this without a
        chip.

    The first four end early on a machine where `start` gives false.

**Check commands.** The normal window writes its settings into `HOME`. Give it another folder:

```sh
mkdir -p out/home
HOME="$PWD/out/home" out/bloodcad_next --renderer gpu                      # the triangle; later: the command "Open example"
HOME="$PWD/out/home" MTL_DEBUG_LAYER=1 out/bloodcad_next --renderer gpu    # Metal checks each call
metalperftrace collect --last 30s out/glass_1                              # right after turning the view for 20 seconds
metalperftrace overview --predicate 'processName == "bloodcad_next"' out/glass_1/*.atrc   # FPS and Skipped
```

*   The program reads `HOME` and puts its folder `.bloodcad` there (read: `shell.blood:2523-2526`). So these commands do
    not touch the settings of the person.
*   Take a new folder for each `collect` (`out/glass_2`, ...). Each run adds a file, and `overview` counts all files that
    it gets. The form with `--last` is measured.

**Go when all are true:**

1.  The triangle shows at the place of the view, with the panels around it and over it.
2.  The demo model shows. Turn it by hand for 60 seconds: 0 failed pictures, and `metalperftrace` counts frames on the
    glass.
3.  Change the size of the window 20 times, and move it to a second screen if there is one: the picture stays right.
4.  The pixels of the window (`read_pixels`) inside the view hold L1 and L2 against the software.
5.  `MTL_DEBUG_LAYER=1` prints no message.
6.  Without the switch nothing changed: the software pictures are unchanged, and `blood test` passes.

**No-go**, in this order:

| If | Then |
|---|---|
| `bind_external` gives false | Try the source `Surface` with an IOSurface (alternative G) |
| The picture is wrong, or late by a frame | Check the order of 2.6 first. Then plan B: read the picture back and use `replace_image` (alternative F). Measure it: go only if a turn with 500,000 triangles takes at most 16.7 ms |
| Plan B is too slow | Stop. Tell the owner. The software stays, and alternative D (more threads) is next. Remove the `ffi` block |

### 4.3 Stage 1a: one frame for each turn

This stage needs no Metal and helps both renderers. Without it the GPU view shows at most 30 new pictures per second on a
screen of 60 (2.6).

| File | Change |
|---|---|
| `src/app/shell.blood` | `shell_turn_open(mut s, mut w, mut sh, offscreen, mut changed) -> u64`: step 1, a present only when the loop can stand for long now, then `shell_next_action`. It gives the command to run, or 0 |
| | `shell_turn_close(mut s, mut w, mut sh, offscreen, changed) -> bool`: sync and step 2 when something changed, then one present when a frame waits. True when the window took it |
| | `shell_show(mut s, mut w, mut sh, offscreen) -> bool`: the only place of these loops that presents, and the only one that counts |
| | `Shell.n_frame`: the counter of shown frames, beside `n_img` |
| | `shell_waits(s) -> u64`: the file command that would run now, or 0. It only reads. `shell_take_request` uses it too, so the condition is written once |
| | `shell_live` calls the first two |
| `src/app/ses_fx.blood` | `Session.photo_builds(s) -> bool`: the next step of Photo mode builds its scene first. It only reads |
| `src/app/shell_trace.blood` | `sht_turn_one` and the swipe of `--bench` call the same two |
| `src/app/turn_bench.blood` | The scripted measure in the real window: `BLOODCAD_TURN_BENCH=1` |
| `docs/app-spec.md` | "Shell duties": the new order. "Frame rate": what one frame is |

**Decisions:**

*   **`offscreen: bool`.** `shell_live` presents to the screen, the loop of a script does not. The window keeps a record of
    the frame that waits for each of the two (2.6). `offscreen` picks the record and the present that belong together.
*   **Step 1 shows first when `shell_waits(s) != 0 || s.ses.photo_builds()`.** A file panel stays open until the person
    closes it, and the scene of a photo took up to 256 ms. The condition for a command is not
    `s.todo != 0 || s.ses.request != 0`: that is also true in the turn that only opens "Save changes?", where nothing holds
    the loop.
*   **Photo mode builds its scene** when it starts, and when a body comes or goes. That takes 140 to 250 ms for 473,344
    triangles, outside the limit of a step. Without the second part of the condition a press on Photo got no answer for so
    long (measured). It is also true while the geometry process owes an answer: a body can then come in this turn, after
    the condition was read. Another studio, finish or quality does not build the scene. In every other turn of Photo mode
    a change of a panel waits for the step of the photo.
*   **Other work without a limit does not show step 1 first:** the picture of the view (20 to 35 ms with 473,344
    triangles), and the sharp picture 200 ms after the last move (40 to 65 ms). The turn shows their result.
*   **`n_frame` counts a frame that the window took** (`present` gives its time in microseconds, or 0). A frame that the
    window refused does not count.
*   **`run_present` of `ui` (`UI-SRC/window/run.blood:66-71`) does the same job, but it is `priv`** and knows only the frame
    for the screen. So `shell_show` does it.

**Tests** (in `shell_trace.blood`; `frames/new pictures of the view` for one turn):

| Test | Order before | Now |
|---|---|---|
| A turn that changes the view: Fit, Zoom in, Check, a drag, a swipe, its coast | 2/1, fails | 1/1 |
| A camera move, without events and while the pointer moves | 1/1 and 2/1, fails | 1/1 |
| A turn that changes only a panel: a message, a tip, a question, a menu | 2/0 with a message or a tip, fails | 1/0 |
| A turn without a change | 0/0 | 0/0 |
| A file command: the frame of step 1, then the command, then the frame of its result | 2/0 | 2/0 |
| Photo mode: a press on Photo, on Undo or Redo of a step, on the eye of a body | 2/1 | 2/1 |
| Photo mode: a swipe | 2/1, fails | 1/1 |

Two more tests hold what only the new functions have: the file is not there yet when the first frame shows, and the two
records of a frame that waits do not mix. A test in `shell_tests.blood` holds that `shell_waits` changes nothing and names
the command that `shell_take_request` gives.

**Check commands:** the ones of the project, and the script. It needs a screen that is on and about 25 seconds without a
hand on the mouse:

```sh
HOME="$PWD/out/home" BLOODCAD_TURN_BENCH=1 out/bloodcad_next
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
*   The answer to a press that changes the view comes with the picture. With the large model a press on Fit shows after 23
    ms, where the button lit up after 1 ms before. The picture itself comes at the same time as before (23 to 24 ms).
*   The three runs of the example were made before the rule for the scene of a photo came in. The program as committed
    gave 59.8, 60.8, 60.5, 64.1 and 62.2 for the first five rows. In that run of 21 seconds, with its rests, 721 frames
    came to the glass and 6 were skipped.
*   A press on Photo with the large model shows its light after 1 to 3 ms, and its first picture after 148 to 155 ms.
*   With other programs at work (load 10 to 16) one run of the new order with the example gave 33 to 41.

**Done when:** the tests pass; the software pictures are unchanged; the script says 55 or more new pictures per second for
the drag, the swipe and the coast, and the glass says the same number of frames.

### 4.4 Stage 1b: the moving view

| File | Change | Why |
|---|---|---|
| `src/app/shell_gpu.blood` | `shg_choose` (2.8), the start test, the fallback, `shg_turn` (steps 4 to 9 of 2.6), `gpu_keep`, `gpu_mask` | The whole rule in one file |
| `src/app/shell.blood` | `shell_live` uses `shg_turn` between the two functions of stage 1a. `--compare`, `--compare-out`, `--compare-fault`, `--renderer` and `--window` in `shell_shot_args`. The new lines of `shell_bench` | |
| `src/app/shell_trace.blood` | `sht_turn_one` calls `shg_turn` too, with the layer `ShgChip.Off` | The trace stays on the software |
| `src/app/session.blood` | `CMD_RENDERER: u64 = 135`; the field `renderer`; `record()` takes the kept mask when the camera stands still | The setting; 2.4 |
| `src/app/ses_cmds.blood` | The command "Next renderer", group View, and its message | |
| `src/app/ses_fx.blood` | `ses_fx_passes` records the kept mask (one mark), and never computes a mask for a list | No flicker of the shadow |
| `src/app/theme.blood` | The field `renderer: Option<str>`, `thm_renderer_load`, `thm_renderer_save` | The file |
| `src/app/shell_fps.blood` | `GPU` or `CPU` at the end of the readout; the size of the recorded picture | |
| `src/render/draw_list.blood`, `gpu_view.metal`, `gpu_mac.m` | The command "Tint" (2.3) | A face or an overhang with many triangles |
| `src/app/ses_overlay.blood` | The hovered face and the overhangs: a tint when `canvas.rec`, else today's loop | The same |
| `src/app/gpu_check.blood` (new) | `gck_compare` (L1 and L2), `gck_report`, the faults on purpose, the picture of the differences | The compare tool |
| `tools/check/pass/pass.py` | The option `--gpu`: each picture of `--shots` also runs with `--compare`. A line over a limit is a finding | All 146 pictures of the pass check the GPU view, except the ones of Photo mode |
| `tools/check/pass/view.txt` | The block for command 135 | Each command has a script |
| `tools/check/pass/test_pass.py` | A test of `--gpu` with a report that is over the limit | |
| `docs/app-spec.md` | "Viewport drawing", "Shell duties", "Frame rate" and the third goal: the two renderers | |
| `AGENTS.md` | The kernel map: `draw_list.blood`, `gpu_mac.m`, `shell_gpu.blood`, `gpu_check.blood`. House rule: a new drawing call goes through `Canvas`, so the list has it. The `ffi` block | |
| `docs/click-through.md` | Made again with `tools/check/pass/gen/mkdoc.py` from a whole run: 165 commands | The total changes |
| `site/index.html:91, 276, 286` | The totals "164 commands" | The same |
| `site/index.html:250, 310`, `README.md:5`, `docs/launch/README.md:133, 141` | "The processor draws the view" and "Software renderer, no GPU needed" become: the graphics chip draws the view when it can; else the processor draws the same view. The number of 25 frames per second stays until stage 3, with the words "on the processor" | These sentences are false from this merge on |

**The compare tool.** `--compare` is an option of `--shot`. After the script of `--run`, the program draws the view at
full size with both renderers, without smoothing, and prints one line. It ends with 1 when a limit is over:

```
compare 1560 x 1412 px: over 2 levels 0.021 %, lone pixels 3, largest 226: ok
```

With `--compare-out DIR` it writes the two pictures and their difference. With `--compare-fault N` it leaves out one
thing of the list (the 7 faults of 1.4) and must then end with 1. The tool uses its own texture and `gpu_read`. It needs
no window on the screen. When the script ends in Photo mode, the tool prints `compare: Photo mode has no GPU picture` and
ends with 0.

**The bench lines.** `--bench --renderer gpu` prints these. Each time names its pace:

```
renderer gpu: Apple M4, 1 sample
turn 9.1 ms
view 1560 x 1412 px, scale 2
gpu picture 6.0 ms at one each 16.7 ms: list 0.2 ms, call 0.4 ms, chip 4.3 ms (497664 triangles, 1601 marks)
gpu picture 2.2 ms without a pause
gpu redraw 6.0 ms with the kept mask
gpu upload 3.3 ms for 37 MB; memory 59 MB
```

(The numbers are examples from the test program. `turn` is an example too.)

`--shot` opens a window that macOS does not show, because it reads no events. `--bench --window` reads them, so the
window comes to the screen. It turns the view for 5 seconds and adds the line below. The count on the glass must say
the same:

```
window 60 turns per second (300 turns, longest 24.1 ms)
```

**Tests** (each fails first):

1.  `shg_choose`: one assert for each line of the table in 2.8.
2.  A layer of `ShgChip` whose `finish` says no: the turn shows the software picture, one message comes, the document and
    the undo list are unchanged, and the next turn uses the software.
3.  The same for `draw`, `mesh` and `show`.
4.  After a fallback `s.img` is the uploaded picture and not "no image" (2.2, the trap).
5.  `renderer` in `settings.json`: load, save, a wrong value costs only this setting, the other settings stay.
6.  `gck_compare` finds each of the 7 faults and accepts the picture without a fault. It needs the chip, so it ends early
    where `gpu_start` gives 0. The check commands below do the same work and do not end early.
7.  A hover with the camera at rest records the mask mark. A move does not. A canvas without a mask records none.
8.  The software pictures of a hovered face and of overhangs have the same bytes as before.

**Check commands:**

```sh
tools/check/pass/run.sh --shots --gpu                                              # L1 and L2 for all pictures
for n in 1 2 3 4 5 6 7; do out/bloodcad_next --shot out/f.png --demo --compare --compare-fault $n && echo "fault $n not seen"; done
out/bloodcad_next --shot out/b.png --run "FILE" --bench --renderer gpu --headless-daemon
out/bloodcad_next --shot out/b.png --demo --bench --window --renderer gpu           # do not cover this window
metalperftrace collect --last 20s out/glass_b && metalperftrace overview --predicate 'processName == "bloodcad_next"' out/glass_b/*.atrc
MTL_DEBUG_LAYER=1 MTL_SHADER_VALIDATION=1 out/bloodcad_next --shot out/v.png --demo --compare      # no message of Metal
```

**Done when:**

1.  G1, G2, G3, G4, G6, G7 and G9 hold. The numbers go into the commit message.
2.  `run.sh --shots --gpu` has no picture over L1 or L2, and each of the 7 faults is seen.
3.  The software pictures are unchanged (G8).
4.  A person turned, selected and sketched for 10 minutes in the window, with Auto and with Software.

### 4.5 Stage 2: the view at rest

**Not measured: head of the stage.** The first task measures two things before other work. (a) The time of the masks
when the software draws only the bodies. (b) Two pictures side by side, today's still picture and the GPU's with 4
samples, for the owner. Go when (a) is under 45 ms at 500,000 triangles, on a calm machine.

| File | Change | Why |
|---|---|---|
| `src/app/ses_fx.blood` | `ses_settle_masks`: the software draws only the bodies (depth and id), then computes the mask as today. No picture | The masks stay byte-exact, and the chip needs no id target and no read-back |
| `src/app/session.blood` | `settle()` with the GPU: masks, then a list with the mask mark | |
| `src/app/shell_gpu.blood` | Sends the mask once for each settle. 4 samples on Apple chips | |
| `src/render/gpu_mac.m`, `gpu_view.metal` | 4 samples with tile memory; lines with their true width when smooth | |
| `src/render/post.blood` | `post_smooth` does nothing in a list | The 4 samples smooth |
| `docs/app-spec.md` | "Viewport drawing": the still view | |

What it gives: today a stop of the view changes the picture from soft to sharp. In stage 1b it changes from the GPU
picture to the software picture, also 200 ms after a hover. In stage 2 only the shadow comes in, and a hover changes
nothing but its colour.

Expected cost of a settle at 500,000 triangles, 1560 x 1412 px: 21 to 23 ms for the bodies (measured), 11 to 12 ms for the
masks (measured), and the picture of the chip. So about 40 ms in place of 55 ms, and a hover after it costs one picture.

Chips that are not from Apple keep the still picture of stage 1b.

**Tests:** (1) the mask of `ses_settle_masks` is equal, byte for byte, to the mask of today's `settle`; (2) a hover after
a settle computes no mask; (3) a settle in Photo mode does nothing, as today.

**Done when:** the tests pass; a hover on 500,000 triangles with the view at rest takes at most 16.7 ms; the software
pictures are unchanged; the owner has seen the side-by-side pictures.

### 4.6 Stage 3: slow chips, the gate and the public numbers

| File | Change | Why |
|---|---|---|
| `src/app/shell_gpu.blood` | The time rule. When the median of 20 moving pictures is over 25 ms: draw 1 pixel for each point. When it is still over 25 ms: draw 5 pictures with the software and take the faster one for this run | Unknown chips |
| `tools/check/pass/gate.sh` | `RENDERER=gpu` adds `--renderer gpu` | G5 |
| `docs/superpowers/specs/2026-12-27-quiet-layout-design.md` | The result of the gate with the GPU view | The gate of the Quiet layout |
| `site/index.html:250, 310`, `docs/launch/README.md:141` | The new numbers for both renderers, with the Mac and the pace, measured on a calm machine | The number of today fits a busy machine (1.1) |
| `docs/roadmap.md` | The item is done; what stays open | |

The time rule is tested with a fake clock and a fake service. The rule for slow chips cannot be measured here. It says
so in the code and in `docs/app-spec.md`.

**The gate.** Measured with the test program on the slow cores (`taskpolicy -c background`): one picture with 500,000
triangles takes 5.7 to 7.7 ms at 1560 x 1412 and 2448 x 1484 px, about the same as on the fast cores. The software needs
62 ms there for the body alone, at a quarter of the pixels. So the panels decide the slow half of the gate, and not the
view (expected).

This stage also measures the cost of a hover on 500,000 and 2 million triangles (2.7). If a hover takes more than 16.7
ms, the tree of boxes for picking becomes the next item.

**Done when:** `RENDERER=gpu tools/check/pass/gate.sh` prints PASS, or the owner decides; the public numbers come from
that run; `grep -rn "25 frames per second" site docs README.md` finds nothing.

--------------------------------------------------------------------------------

## 5. Risks and open questions

| # | Risk or question | How the builder settles it |
|---|---|---|
| 1 | The hook behaves in another way in BloodCAD's window | Stage 0. The no-go table says what comes next |
| 2 | An unknown chip or driver draws a wrong picture | The start test (2.8) and `--renderer software` |
| 3 | The two pictures drift apart when somebody adds a drawing call that skips `Canvas`, or paints `rgba` by hand | `run.sh --shots --gpu` runs at each merge. The rule goes into `AGENTS.md` |
| 4 | One frame for each turn hides a step that a person must see, for example before a file panel opens | The rule in step 2 of 2.6 and test 3 of stage 1a |
| 5 | The picture changes when the view stops (stage 1b) | Stage 2 |
| 6 | Many small marks are slow (measured: 9 ms for 100,000 triangles) | The command "Tint" for faces and overhangs (2.4). For all other marks: the line `list` of the bench on the largest sketch of the examples |
| 7 | A Mac with two chips refuses the bind | Alternative G. No such Mac is here, so only the fallback is sure |
| 8 | A Mac with a separate graphics chip reads the meshes over a slow bus | The time rule of stage 3. Not measured |
| 9 | A later macOS refuses the shader text | `gpu_state` = 3, so the software draws. `run.sh --shots --gpu` finds it at the next check |
| 10 | Blood 0.0.25 changes the hook | Read: `Window.bind_external` has the same signature in 0.0.25. The move to 0.0.25 is a separate item with the owner |
| 11 | Other work uses the chip at the same time (a video, a browser) | `gpu_finish` waits at most 2 s. Then the software draws |
| 12 | A hover on 2 million triangles is slow | Known (2.7): the ray, not the picture. A separate item |
| 13 | The 16.7 ms pace of the bench depends on the clock of the chip | The bench says its pace. `gate.sh` waits for a quiet machine |
| 14 | A covered or hidden window gives false numbers | Count on the glass (2.6). A run with "0 Frames" or many "Skipped" does not count |
| 15 | L1 and L2 come from the test scene. The 146 real pictures are not compared yet | Run `run.sh --shots --gpu` early in stage 1b. When a picture without a fault is over L1, look at the picture of the differences. When only lines moved by one pixel and L2 holds, raise L1 to at most 0.3 %, with the reason in the commit. L2 does not change without a cause that is found |
| 16 | `metalperftrace` is not on older systems | It is only a tool for the checks on this Mac. The program does not use it |

**Questions that only the owner can answer:**

1.  **Is there an Intel Mac to measure on, and is an Intel build wanted?** The program needs macOS 15, and today only
    Apple chips can run it. Without both, "fast on old Intel Macs" stays a goal that nobody checks. Recommended: borrow
    one Mac with integrated graphics (2018 to 2020) after stage 1b, and make an Intel build for the test.
2.  **Is the look of stage 2 right?** Edges and lines are smoother than in the software picture, which stays the
    reference of the checks. The builder shows two pictures side by side at the head of stage 2. Recommended: yes.

Everything else in this document the builder can decide or measure.

--------------------------------------------------------------------------------

## 6. What was measured, and with what

The test programs are in a temporary folder of the session that wrote this document:
`/private/tmp/claude-501/s/714301544984/scratchpad/gpu_design/` (17 MB). A restart of the Mac can delete it. **Copy the
folder before stage 0.** The tested form of this design is in `final/`:

| File in `final/` | The tested form of |
|---|---|
| `src/render/gpu_mac.m`, `gpu_view.metal`, `gpu_none.c` | 2.3 and 2.5: all 11 functions, all 4 kinds of commands |
| The end of `src/render/raster.blood`, and `post.blood` | The record mode of `Canvas`, the list, `Canvas.tint_tris` |
| `src/app/chip.blood` | The two services, the layers, the wait for the compiler, 5 tests |
| `package.blood` | The block of 4.1 |

| Program | What it is | What it showed |
|---|---|---|
| `hook/` | A `ui` window that binds a Metal texture: once in the mode `Headless`, once in the mode `Standard`, which macOS did not show | The table of 2.2: formats, rights, device, resize, refusals |
| `same/` | A copy of `raster.blood`, `post.blood` and `font.blood` with a record mode, and one Metal file | The tables of 1.4; the speed of 1.2; the memory of 2.3; one ray of 2.7; the start test of 2.8; the single marks of 2.4 |
| `glass/` | Both together in a `ui` window on the screen | The table of 2.6; the fallback in the same turn; pixels of the window against the software: at most 0.022 % over 2 levels and 3 lone pixels; no message of Metal's checks |
| `final/` | The files above in one program: window, pictures, speed, tests | The start (0.2 ms), the shader faults and the 15 wrong lists of 2.3; the tints of 2.4; the pictures and the window once more, with the same results |
| `perf/pace.js` | A small window without `ui`, with the same settings of the Metal layer | The same rule: one present for each turn gives 60 turns per second, two give 30, with 0, 8 and 12 ms of work |
| A program of commit `746d552`, built by other work of the session. Later commits changed only documents | `--bench`, three rounds | The table of 1.1 |

The speed at the pace of a window (three rounds, load 3 to 5). The number is the time from the first call to the complete
picture, and in brackets the time of the chip alone. Each picture has the demo scene and one large round body:

| Triangles | 1560 x 1412 px, 1 sample | 1560 x 1412 px, 4 samples | 2448 x 1484 px, 1 sample | 2448 x 1484 px, 4 samples |
|---|---|---|---|---|
| 497,664 | 5.5 to 6.1 ms (4.2 to 4.3) | 4.1 to 6.9 ms (2.8 to 5.1) | 6.1 to 6.8 ms (4.9 to 5.1) | 5.6 to 7.9 ms (4.0 to 6.4) |
| 1,997,574 | 12.8 to 13.1 ms (11.4 to 11.8) | 14.0 to 15.2 ms (12.7 to 13.5) | 12.8 to 14.2 ms (11.3 to 12.9) | 13.9 to 14.6 ms (12.7 to 13.4) |
| 514,500 in boxes, with 514,500 edges (one round) | 11.7 ms (10.4) | 8.2 ms (6.6) | 13.3 ms (11.6) | 13.4 ms (11.6) |
| 2,107,392 in boxes, with 2,107,392 edges (one round) | 15.4 ms (14.1) | 15.4 ms (14.0) | 15.3 ms (14.0) | 15.2 ms (13.8) |

The time does not grow in step with the triangles, because the chip changes its clock with the load. The slowest single
picture of a run was 7 to 20 ms. The software needs 14 to 15 ms and 45 to 55 ms for the round bodies alone at 780 x 706
px, and 21 to 23 ms and 62 to 66 ms at 1560 x 1412 px.

**Not measured:** BloodCAD's own window with the hook (stage 0), and its loop on the glass (stage 1a). Any Intel Mac,
any iPad, any Mac with two chips. A remote session and a virtual Mac. The look of the still picture with 4 samples.
The stub for Linux and Windows. A Mac under macOS 15 or 26. Another screen than the built-in one.
