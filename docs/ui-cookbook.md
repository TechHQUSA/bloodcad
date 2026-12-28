# Blood `ui` cookbook for BloodCAD (Blood v0.0.23, macOS)

These notes come from a small probe window (`src/spike/probe.blood`, namespace `bw.probe`). The probe is
no longer in the tree, because `src/app/shell.blood` now does all of this for real. To read it, run
`git show eb37bab:src/spike/probe.blood`. Names like `probe_live` below are functions of that file.

Labels: **[ran]** = observed here. **[source]** = read in the `ui` source, not run.

## 0. Main loop skeleton [ran: `probe_live`]

Same as `probe_live`, with `probe_` names shortened and test output removed.

```blood
let sh = ui.Window.open(1200.0, 800.0, "BloodCAD", ui.tokens.Theme.Dark, ui.SurfaceMode.Standard {})
if !sh.is_open() { return 2u8 }
let w = ui.Scene.open<Msg>(512, 1200.0, 800.0)
let ev: buf<ui.engine.HostEvent> = std.buf.filled<ui.engine.HostEvent>(64, ui.engine.HostEvent { kind: 0u32, mods: 0u32, a: 0, b: 0, t_ns: 0u64 })
let unused = ui.OutlineText {}   // ignored by the real window
let app = probe_app(ui.ImageId.none())
let px: Vec<u8> = []
let size: (u64, u64) = (0, 0)
let open = true
w.invalidate()
while open {
    let wait = wait_ms(w, w.now_ns, 100)                      // section 10
    open = {
        let into: [ui.engine.HostEvent] = std.buf.slice_mut<ui.engine.HostEvent>(mut ev, 0u64, 64u64)
        sh.poll_inputs_with(wait, mut into, mut w, mut app, unused, draw, on)
    }
    if !open { break }
    let kind = w.step_host_with(app, mut sh, draw)            // NOT step_with
    if !(kind is ui.engine.FrameKind.Idle) { let _ = sh.present(mut w, kind, w.wants_frame()) }
    if fit(mut app, mut w, mut sh, mut px, mut size) {        // section 2
        let k = w.step_host_with(app, mut sh, draw)
        if !(k is ui.engine.FrameKind.Idle) { let _ = sh.present(mut w, k, w.wants_frame()) }
    }
}
sh.close()
```

Signatures:

```blood
pub fn draw(s: App, mut v: ui.View<Msg>)
pub fn on(mut s: App, move msg: Msg, move cmds: ui.Cmds<Msg>) -> ui.Cmds<Msg> { match move msg { .. } move cmds }
```

`main` (only `main` / `<ns>.main` gets the std services wired; a `main` whose `provide` also
listed `std.sys.*` services failed with `unsupported construct: provide`) [ran]:

```blood
pub fn main() -> u8 needs { std.sys.Env, std.sys.Fs, std.sys.Stdio } {
    provide { ui.WindowHost, ui.desktop.Host.Live } {
        probe_dispatch(std.os.args())
    }
}
```

## 1. Shell layout [ran, screenshot checked]

`stack` (layers) > `col` (root) > top `row` h 40 / mid `row` h Fill / status `row` h 24.

```blood
v.stack("app", ui.Box { h: .Fill }) { mut v =>
    let root = v.style(ui.Style { bg: .Some(t.bg), color: .Some(t.text) })   // t = ui.Theme.dark()
    v.col("root", ui.Box { h: .Fill, style: root }) { mut v =>   // bg applies; text color does not inherit
        probe_keys(mut v)
        v.row("top", ui.Box { h: .Fixed { pt: 40.0 }, gap: 4.0, align: .Center, style: bar }) { .. }
        v.row("mid", ui.Box { h: .Fill }) { mut v =>
            v.col("left", ui.Box { w: .Fixed { pt: 240.0 }, h: .Fill, gap: 6.0, style: panel }) { .. }
            v.col("vp", ui.Box { w: .Fill, h: .Fill, style: clip }) { mut v =>
                v.image("img", ui.Size { w: s.vw, h: s.vh }, s.img)
            }
            v.col("right", ui.Box { w: .Fixed { pt: 280.0 }, h: .Fill, gap: 8.0, style: panel }) { .. }
        }
        v.row("status", ui.Box { h: .Fixed { pt: 24.0 }, align: .Center, style: st }) { .. }
    }
    probe_palette(s, mut v)   // overlays are later siblings of "root"
}
```

`clip` = `ui.Style { clip_children: true, bg: .. }`. At 1200x800 the viewport is `240,40 680x736`.
A stale, too-large image does **not** stop the Fill column from shrinking [ran].

## 2. Viewport rect, scale, resize [ran]

`v.image` takes a fixed `ui.Size`. Copy the rect from the last layout into app state.

```blood
// ids follow the key path: ui.key("app").child("root").child("mid").child("vp")
let .Some(r) = w.rect_of(probe_vp_id()) else { return false }   // points
let vp = w.vp()                                                 // window, points
let ps = sh.pixel_size()                                        // window, pixels
let scale = ps.w.to_f32() / vp.w
let pw = (r.w * scale).to_u64()
let ph = (r.h * scale).to_u64()
if pw == 0 || ph == 0 || (pw == size.0 && ph == size.1 && r.w == app.vw && r.h == app.vh) { return false }
size = (pw, ph)
app.vw = r.w
app.vh = r.h
probe_paint(mut px, pw, ph, 0)                  // your renderer: RGBA8, pw*ph*4 bytes
app.img = sh.replace_image(app.img, px.view_of(), pw, ph)       // ImageId.none() is fine first time
w.invalidate()
```

- **Pixel order:** `upload_image` / `replace_image` take straight-alpha sRGB **RGBA8**.
  `read_pixels` returns **BGRA8**. `upload_external` takes the `ui.PixelOrder` that you pass.
- Run it after every step. The size compare makes it cheap.
- Step and present again at once. Do not wait for the next event.
- A user resize arrives through `poll_inputs_with` [source]. Not proven with a real drag.
- **Trap [ran]:** `sh.set_logical_size` changes `pixel_size()` but the Scene keeps the old `vp()`. Post the event too:

```blood
sh.set_logical_size(900, 600)
let _ = sh.post_event(ui.engine.EV_RESIZE, 0u32, 900 * 16, 600 * 16)   // units: 1/16 pt
```

- `sh.set_min_size(800.0, 500.0)` sets the minimum.
- Do not call `v.width()` / `v.height()` in `draw`: it disables synchronous live-resize relayout [source].

## 3. Mouse on the viewport [ran headless; macOS facts from source]

Put `on_input` **after** the container closes. It attaches to the node just closed.

```blood
v.on_input { move e =>
    match e.kind {
        .Down { .. } | .Up { .. } | .Wheel { .. } | .Cancel => .Send(ProbeMsg.Vp { ev: move e })
        .Move => .Send(ProbeMsg.Vp { ev: move e })
        _ => .Pass          // keys/text must Pass, or hotkeys die once the viewport has focus
    }
}
```

| Need | What arrives |
|---|---|
| Position | `e.x`, `e.y`: points, relative to the node. Negative / outside while captured |
| Button down/up | `.Down { button, clicks }`, `.Up { button }` |
| Drag | `.Move` (same kind as hover). Track "button held" yourself. `on_drag` not needed |
| Double click | `clicks` = 1, 2, 3 (within 400 ms / 4 pt) |
| Wheel | `.Wheel { dx, dy, precise }`. Mouse notch: `dy=±40 precise=false`. Trackpad: `precise=true`, pt. +dy = down |
| Modifiers | `e.mods.cmd/shift/opt/ctrl` |

- **macOS sends no right or middle button events** [source: `mac/shell_mac.m`]. The decoder
  supports `Button.Right/Middle` [ran], but the Mac shell never emits them.
  Use Alt/Shift + left drag and the wheel for orbit/pan. Ctrl+click arrives as Left with `ctrl`.
- **`Move` and `Up` carry no modifiers** [ran: `opt=true` on Down only; source for mac]. Latch at `Down`.
- No pinch/magnify event found in the mac shell [source].
- `Wheel` does not say if the fingers are still on the trackpad. The raw `HostEvent.mods` does
  (`ui.engine.wheel_phase`, `wheel_momentum_phase`): read the event buffer after `poll_inputs_with` (`shp_seen`).

Return value on `Down` [ran, `probe_cap_draw` test]:

| On `Down` | Later Move/Up outside the node | Focus |
|---|---|---|
| `.Send(msg)` | delivered (captured) | moves to node |
| `.Take` | delivered (captured), no Down msg | moves to node |
| `.Pass` | **not** delivered | still moved to node |

You also get `.Focus`, `.Blur`, `.Leave` kinds. `Cancel` = capture lost.

## 4. Hotkeys [ran headless]

Declare `v.key` inside the root container. It does not fire while a text field is focused (typing keys).

```blood
for c in "grsefxyz0123456789".chars() {
    v.key(ui.KeyIn.Char { ch: c }, ui.Mods {}, ProbeMsg.Hot { name: .. })
}
v.key(ui.KeyIn.Char { ch: 'R' }, ui.Mods { shift: true }, ..)   // shift+r is UPPERCASE + shift
v.key(ui.KeyIn.Space, ui.Mods {}, ..)      // also Escape, Enter, Backspace, Delete, Tab
v.key(ui.KeyIn.Char { ch: 'z' }, ui.Mods { cmd: true }, ..)     // chords are lowercase
v.key(ui.KeyIn.Char { ch: 'z' }, ui.Mods { cmd: true, shift: true }, ..)
```

- Plain letters are lowercase. `'g'` does **not** match shift+g.
- Mac "Delete" key = `KeyIn.Backspace`. `KeyIn.Delete` is forward delete. Bind both [source].
- With a **button** focused, `v.key(Space)` wins over button activation [ran].
- In a focused field: letters, space, Backspace, Delete, Cmd+Z stay in the field [ran].
  **Cmd+S still fires the global hotkey** [ran].
- Global Enter/Escape/Tab bindings are overridden per field with `v.on_key` (section 5) [ran for that setup].
- With the dialog open, Cmd+S did not fire [ran].
- Do not bind Cmd+Q, Cmd+W, Cmd+M: the Mac menu bar takes them [source]. Cmd+X/C/V/A/Z reach Blood [source].
- Not proven: a real keyboard (all key tests are synthetic host events), non-US layouts.

## 5. Text fields [ran headless]

Two forms:

```blood
// A. engine-held caret: sends the whole new string on each change
v.field("name", "Name", s.name, spec, { move x => ProbeMsg.Name { value: move x } })

// B. app-owned ui.TextField: select-all, set, revert. Use this for N fields.
v.col_at("f", i, ui.Box { gap: 3.0 }) { mut v =>
    v.text_field("expr", label, s.fields[i], spec, { move c => ProbeMsg.Field { ix: i, change: move c } })
    v.on_key(ui.KeyIn.Enter, ui.Mods {}, ProbeMsg.FieldCommit { ix: i })
    v.on_key(ui.KeyIn.Escape, ui.Mods {}, ProbeMsg.FieldRevert { ix: i })
    v.on_key(ui.KeyIn.Tab, ui.Mods {}, ProbeMsg.Edit { ix: (i + 1) % 3 })
    v.on_input { move e =>
        if e.kind is .Blur { .Send(ProbeMsg.FieldBlur { ix: i }) } else { .Pass }
    }
}
let spec = ui.FieldSpec { h: .Fixed { pt: 30.0 }, style: box }
```

```blood
// Msg: Field { ix: u64, change: ui.FieldChange }, FieldCommit/Revert/Blur/Edit { ix: u64 }
.Field { ix, change } => probe_apply(mut s, ix, change)   // let _ = s.fields[ix].apply_change(change)
.FieldCommit { ix } => { s.saved[ix] = s.fields[ix].value.clone(); cmds.focus(probe_vp_id()) }
.FieldRevert { ix } => { let old = s.saved[ix].clone(); s.fields[ix].set(old); cmds.focus(probe_vp_id()) }
.FieldBlur { ix } => {
    if s.fields[ix].value != s.saved[ix] { s.saved[ix] = s.fields[ix].value.clone() }
}
.Edit { ix } => { s.fields[ix].select_all(); cmds.focus(probe_field_id(ix)) }   // focus from code
```

- Setup: `let f = ui.TextField {}; f.set("40"); app.fields.push(move f)`.
- Field id: `...child("right").child("f").index(ix).child("expr")`.
- **Click-away sends nothing** unless you watch `.Blur` as above. Tab also blurs, so it commits.
- A click puts the caret where you click. It does not select all. Select-all on focus by
  click: not proven (`.Focus` + `select_all` not tried). From code it works.
- On a live Mac, typed text in a focused field arrives through IME commit [source].
  The tests use `w.input_with(mut app, .Commit { text }, draw, on)`.

## 6. Buttons, palette, lists [ran]

```blood
let off = v.style(ui.Style { pad: ui.Insets.xy(10.0, 5.0), radius: 5.0, color: .Some(t.muted), bg: .Some(t.surface), hover_bg: .Some(t.border) })
let on = v.style(ui.Style { pad: ui.Insets.xy(10.0, 5.0), radius: 5.0, color: .Some(t.text), bg: .Some(t.accent) })
for i in 0..5u64 {
    v.row_ix(i, ui.Box { w: .Hug }) { mut v =>        // row_ix gives each button a unique id
        v.button_styled("tool", probe_tool_name(i), if s.tool == i { on } else { off }, ProbeMsg.Tool { ix: i })
        v.describe(if s.tool == i { ui.SELECTED } else { 0u8 }, "")   // accessibility
    }
}
ui.kit.icon_button(mut v, "cmd", "Command palette", "magnifyingglass", ui.kit.ButtonSize.Sm, ui.kit.ButtonKind.Ghost, ui.tokens.Theme.Dark, msg)
```

Feature timeline (row click selects; nested eye click toggles only) [ran: both messages single]:

```blood
ui.kit.section_heading(mut v, "head", "Timeline", ui.tokens.Theme.Dark)
v.scroll("tl", ui.Box { h: .Fill, gap: 2.0 }) { mut v =>
    for i in 0..6u64 {
        v.row_at("row", i, ui.Box { gap: 6.0, align: .Center, style: if s.sel == i { picked } else { plain } }) { mut v =>
            v.on_click(ProbeMsg.Select { ix: i })
            v.text("name", "Feature ${i + 1}", ui.StyleId.none())
            v.spacer("sp", .Fill, .Fixed { pt: 1.0 })
            v.stack("eye", ui.Box { w: .Hug, style: eye }) { mut v =>
                v.on_click(ProbeMsg.Eye { ix: i })
                v.system_symbol("ic", if s.hidden[i] { "eye.slash" } else { "eye" }, 18.0, 12.0, 2u8, tint)
            }
        }
    }
}
```

`tint` = `ui.IconTint.Color { color: t.text }`. `on_click` goes **inside** the container here.
Row id: `...child("left").child("tl").child("row").index(ix)`.

**A button of BloodCAD is a `btn_at`** (`src/app/btn.blood`) [ran: tests with a surface]. A row with `on_click`
and a text is two nodes for an assistive tool: a button and a text with the same name. A press on the text runs
nothing. `btn_at` is a stack: at the back `v.button_box("hit", name, .Fill, .Fill, st, msg)`, in front a row with
`v.decorative()` that draws the picture. What `button_box` does, and what `btn_at` does about it:

1. It paints its label. So `st` has a clear text colour (also `hover_color` and `pressed_color`), a font of 1 point
   and no padding.
2. The label still takes room: no font below 6 points is measured, so 29 characters give 94 points where 45 are
   there. The width of the button must not be `.Hug`. `btn_wide` measures the word that shows.
3. It paints a background of its own when the style has none. So `st` gets a clear one then.
4. On a row that drags, `v.on_input(grab)` stands directly after `v.describe(..)`, before the picture. The pointer
   then sends only what `grab` returns, and an assistive tool only `msg`.
5. `ui.DISABLED` makes a node that takes no press and is never hovered, so it can have no tip. `btn_at` says why the
   button cannot run in the value of the node (`Btn.why`), and the message shows it.
6. The package draws letters a little bolder or thinner after the background of the nodes **around** them. The face
   of a `btn_at` is beside its picture. This shows only for dark letters on a bright face in a dark theme (the main
   button of a dialog in Plasma: 1 of 40 cases in the test).

The node under the pointer is `btn_id(parent, key, ix)`, not the row of the picture.

`ui.kit` widgets [source; only the marked ones ran]:

- `accordion`, `accordion_section`: collapsible sections
- `avatar_initials`, `avatar_image`, `badge`, `kbd`: small chips
- `button`, `icon_button` (ran): themed buttons
- `card`, `card_toned`, `card_titled`, `panel`: boxes
- `divider_h`, `divider_v`: rules. `section_heading` (ran)
- `checkbox`, `switch`, `switch_compact`, `radio_row`, `radio_group`, `segments`, `tabs`: toggles
- `field`, `select`, `slider`: inputs
- `dialog` (ran), `drawer`, `popover`, `menu`, `menu_with`: overlays
- `toast` (ran), `callout`, `tooltip` (ran), `empty_state`: feedback
- `progress_bar`, `meter`, `spinner`, `skeleton`, `skeleton_lines`, `rolling_number`: progress

## 7. Command palette and toast [ran, screenshot checked]

```blood
ui.kit.dialog(mut v, "pal", s.palette, "Commands", ui.tokens.Theme.Dark, ProbeMsg.Palette { open: false }) { mut v =>
    v.text_field("query", "Search commands", s.query, ui.FieldSpec {}, { move c => ProbeMsg.Query { change: move c } })
    v.on_key(ui.KeyIn.Enter, ui.Mods {}, ProbeMsg.Run { ix: 0 })
    // filtered rows: if name.contains(s.query.value) { v.row_at(..) { v.on_click(Run); v.text(..) } }
}
// on:
.Palette { open } => { s.palette = open; if open { s.query.set(""); cmds.focus(probe_query_id()) } }
.Query { change } => { let _ = s.query.apply_change(change) }
```

- Escape and a click on the dimmed area send the close message. No extra code.
- Query id: `ui.key("app").child("pal").child("center").child("middle").child("panel").child("query")`.
- The sample's Enter runs command 0, not the first filtered one. Fix that in the app.
- The sample filter `name.contains(..)` is case-sensitive: "fil" does not match "Fillet".
  No test checks the filtered rows.

Toast (click-through layer, auto-clear):

```blood
let layer = v.style(ui.Style { overlay: true, blocks_input: false })
v.col("toast", ui.Box { w: .Fill, h: .Fill, align: .Center, justify: .End, style: layer, pad: ui.Insets { bottom: 40.0 } }) { mut v =>
    ui.kit.toast(mut v, "t", ui.kit.FeedbackTone.Info, s.toast, "Close", ui.tokens.Theme.Dark, .Some(ProbeMsg.ToastClear))
}
// on:
.Toast { text } => { s.toast = move text; cmds.after(std.time.seconds(2), ProbeMsg.ToastClear) }
```

Assumed, not run: a new toast does not cancel the old timer. Add a sequence number if that matters.

## 8. Tooltip and cursor

```blood
// tooltip [ran, screenshot checked]: later sibling of root
if !v.is_hovered(probe_cmd_id()) { return }      // id = ...child("top").child("cmd").child("action")
let layer = v.style(ui.Style { overlay: true, blocks_input: false })
v.col("tip", ui.Box { w: .Fill, h: .Fill, align: .End, style: layer, pad: ui.Insets { top: 42.0, right: 8.0 } }) { mut v =>
    ui.kit.tooltip(mut v, "t", "Command palette (Space)", ui.tokens.Theme.Dark)
}
// cursor, in the loop [runs; visual change not proven]
let _ = sh.set_cursor(if w.hovered() == probe_vp_id() { .Pointer } else { .Default })
```

`ui.PointerCursor`: `Default, Pointer, Text, ResizeEW, ResizeNS`. No crosshair.

## 9. File dialogs [compiled; native panel NOT run]

```blood
pub fn probe_dialogs() -> u8 needs { ui.desktop.Host, std.sys.Stdio } {
    try {
        let opened = ui.desktop.open_files(ui.desktop.OpenFileOptions { title: .Some("Open project"), allowed_extensions: ["bloodcad", "bwproj"] })?
        if opened is .Some(paths) { std.sys.Stdio.eprintln("open ${paths[0]}") }
        let saved = ui.desktop.save_file(ui.desktop.SaveFileOptions { title: .Some("Export"), default_name: .Some("part.stl"), allowed_extensions: ["stl", "3mf"] })?
        if saved is .Some(path) { std.sys.Stdio.eprintln("save $path") }
        0u8
    } catch {
        ui.desktop.Error.Unsupported => 6u8
        ui.desktop.Error.InvalidUrl { .. } => 6u8
        ui.desktop.Error.InvalidInput { .. } => 6u8
        ui.desktop.Error.Failed { .. } => 6u8
    }
}
```

- Options also: `prompt`, `directory`, `can_choose_files`, `can_choose_directories`, `allows_multiple`.
- `.None` = user cancelled. The call blocks on the panel.
- `on` has no `needs`. Set a flag or message in `on`, then call the dialog from the loop [design advice, not run].
- Layers: `ui.desktop.Host.Live` in `main`; `ui.desktop.Host.Memory` in tests [ran]:

```blood
provide { ui.desktop.Host.Memory } {
    ui.desktop.MemoryDesktopCtrl.push_open_reply(.Some(["/tmp/a.bloodcad"]))
    ui.desktop.MemoryDesktopCtrl.push_save_reply(.Some("/tmp/b.stl"))
    let opened = ui.desktop.Host.open_files(ui.desktop.OpenFileOptions { .. })?
}
```

## 10. Frames, timers, idle CPU [ran]

```blood
pub fn probe_wait_ms(w: ui.Scene<ProbeMsg>, now_ns: u64, idle_ms: u64) -> u64 {
    if w.wants_frame_now() { return 0 }
    if w.next_deadline_ns() is .Some(due) {
        if due <= now_ns { return 0 }
        let ms = (due - now_ns) / 1_000_000 + 1
        return if ms < idle_ms { ms } else { idle_ms }
    }
    idle_ms
}
```

| `idle_ms` over 5 s idle | loop turns | CPU (user+sys) |
|---|---|---|
| 0 | 834,141 | 5.06 s (one full core) |
| 100 | 53 | 0.17 s |
| 1000 | 10 | 0.13 s |

- Never pass 0 when idle.
- While a `cmds.after` is pending, the loop wakes at about display rate (127 turns in 2 s).
  The CPU table applies only with no timer pending.
- A 2 s `cmds.after` cleared at 1993-1997 ms, even with `idle_ms` 5000 and no deadline code.
- Progressive rendering: after a pass, re-upload, `w.invalidate()`, and use `wait = 0`
  until done. Or `cmds.send(Msg.Continue)` from `on` [not run].
- `present(mut w, kind, true)` for continuous frames; it paces at vsync (about 16.7 ms).

## 11. Cost of the image path [ran: release build, real window, 60 frames]

| Path | Size | upload | step | present (includes vsync wait) | loop |
|---|---|---|---|---|---|
| `replace_image` | 1280x800 | 0.88 ms | 0.06 | 15.47 | 16.69 |
| `replace_image` | 2560x1600 | 3.07 ms | 0.05 | 13.61 | 16.94 |
| `upload_external` | 1280x800 | 1.59 ms | 0.06 | 14.77 | 16.66 |
| `upload_external` | 2560x1600 | 3.50 ms | 0.04 | 13.23 | 16.96 |

One run per row. Both hold 60 fps. The bench sends RGBA bytes labelled `Bgra8`: timing only. **Use `replace_image`**: it was not slower, and it is simpler.
The window draws the image at 1280x800 pt. Your own render time comes on top.

External slot, if wanted [ran]:

```blood
let slot = ui.ExternalSlot { raw: 1u32 }
if !sh.has_cap(ui.CAP_EXTERNAL_TEX) { .. }
let img = ui.ImageId.external(slot)
sh.upload_external(slot, a.view_of(), w_px, h_px, ui.PixelOrder.Bgra8)   // -> bool
```

## 12. Fonts and text

- `ui.OutlineText { advance }` is a **fake fixed-width measurer** for headless tests [source].
  A real app steps with `w.step_host_with(app, mut sh, draw)`. That uses native CoreText.
  The `text` argument of `poll_inputs_with` is ignored by the window [source].
  `src/spike/spike.blood` uses `step_with(.. OutlineText ..)`: do not copy that.
- Native widths [ran, `--fonts`]: 13 pt `iiiiiiiiii` = 31.3, `WWWWWWWWWW` = 125.0; bold 36.5 / 130.4; 26 pt 56.7 / 243.3.
- Measure: `sh.measure_text(t, 13.0, ui.FACE_REGULAR, "")`; in `draw`: `v.measure_text(t, ui.Font.sized(13.0, ui.FACE_REGULAR))` [source].

```blood
v.style(ui.Style { font: ui.Font.sized(17.0, ui.FACE_BOLD), color: .Some(ui.Color.from_rgb(0xFFBF33, 1.0)) })
```

- Faces: `FACE_REGULAR, FACE_MEDIUM, FACE_SEMIBOLD, FACE_BOLD, FACE_MONO, FACE_LIGHT`.
- Custom face: `sh.font(face, family_or_path, weight)` with `face >= ui.FACE_USER` [source].
- **`color` and `font` on a container do not reach its child text** [ran: status row].
  Set them in the style of each `v.text` call. With no style, text uses the theme default.

## 13. Surprises and traps

| Surprise | Workaround |
|---|---|
| `set_logical_size` queues no Resize | post `EV_RESIZE` too (section 2) |
| No right/middle mouse on macOS | modifiers + left drag, wheel |
| No modifiers on Move/Up | latch at Down |
| Shift+letter is uppercase | bind `'R'` + shift |
| Container `color` / `font` does not style child text | set the style on each text node |
| Field blur is silent | `on_input` `.Blur` |
| `on_input` returning non-Pass for keys kills hotkeys | `_ => .Pass` |
| `ui.Color.rgb` does not exist | `ui.Color.from_rgb(0xRRGGBB, a)` |
| Closure that moves its argument | `{ move x => .. }` |
| `w.clock_ns()` does not exist | `w.now_ns` |
| `provide` of std services + ui layers in `main` refused | `needs` for std, `provide` for ui (section 0) |
| A test with `provide { std.sys.Stdio }` is refused | print with `dbg(..)` |
| Char literal `'z'.to_i32()` refused (no type) | pass through a `u32` parameter |

No runtime crash or trap occurred.

## Headless test recipe [ran]

```blood
provide { ui.WindowHost } {
    let sh = ui.Window.headless(.Dark)
    let w = ui.Scene.open<ProbeMsg>(512, 1200.0, 800.0)
    let app = probe_app(ui.ImageId.none())
    w.invalidate()
    let _ = w.step_with(app, mut sh, ui.OutlineText {}, probe_draw)
    let ev = ui.engine.HostEvent { kind: ui.engine.EV_DOWN, mods: 0u32, a: 16 * 500, b: 16 * 300, t_ns: 1_000_000 }
    assert sh.route_event_with(ev, mut w, mut app, probe_draw, probe_on)
    let _ = w.step_with(app, mut sh, ui.OutlineText {}, probe_draw)   // step after every event
}
```

Wire format: `EV_MOVE/DOWN/UP/SCROLL` `a,b` = 1/16 pt. `EV_KEY` `a` = `ui.engine.HOST_KEY_*` or
lowercase char. `EV_TEXT` `b` = char. `mods`: 1 cmd, 2 shift, 4 opt, 8 ctrl.
