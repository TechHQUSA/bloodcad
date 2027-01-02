# F23 trace: where a live AXPress is dropped

Date: 1 Jan 2027. Investigation only, no behaviour changes. Line references are in the
locked `ui` package (`package.lock`: `anomalyco/blood` @ `f3fc22cb0`, tag v0.0.23);
numbers drift when the pin moves, names do not. BloodCad-side files are on this branch.

## The full chain, native entry to command dispatch

1. An assistive client (VoiceOver, System Events) performs AXPress. AppKit delivers it on
   the main thread to the element object the client holds: `-[UiA11yElement
   accessibilityPerformPress]`, `pkg/ui/mac/a11y_mac.m:269`. Two gates here, both return
   `NO` silently: the node's `DISABLED` flag, and `st.store == nil` — set by
   `invalidateElement` (`a11y_mac.m:487`) when the node leaves the tree.
2. `-[UiA11yStore emitAction:nodeId:]`, `a11y_mac.m:347`: needs `actionCb != NULL` and
   `nodeId != 0`. `actionCb` is the C function pointer registered at shell start; it is
   nulled by `ui_mac_a11y_detach` (`shell_mac.m:2221`).
3. `on_a11y_action`, `pkg/ui/mac/shell_mac.m:980` (the line F23 named): packs
   `UI_EV_A11Y_ACTION` (kind 17, id split into two u32s), `inbox_push`
   (`shell_mac.m:645` -> ring insert at `shell_mac.m:403`), then `post_wakeup_event`
   (`shell_mac.m:696`). Note this path bypasses `dispatch_live_modal_event`, so a press
   during modal live-poll goes to the shell inbox, not the modal callback.
4. The loop drains the inbox (`blood_ui_poll*`, `shell_mac.m:3391`) into
   `RouteDriver.begin_step`; `EV_A11Y_ACTION` is in `ev_needs_routes`
   (`pkg/ui/window/core.blood:1139`), so pending route work steps before dispatch.
5. Decode: `HostEvent.input`, `pkg/ui/window/core.blood:510` — PRESS maps to
   `ui.Input.Activate { id }`. This is correct and symmetric with the trace voice, which
   enters at step 5; the "numbers agree" observation only proves steps 4-6.
6. Dispatch: `input_begin`, `pkg/ui/step.blood:4226` — `w.control(id)` (`Scene.control`,
   `pkg/ui/routing/routes.blood:656`) resolves against the **visible** route table:
   `find_control` (`pkg/ui/authority/picking.blood:87`) needs a Control-lane row whose
   owner key equals the id AND `rect_ok(row)` (finite, positive rect); then
   `admit`/`check_right` requires the target's window and an enabled right. Any miss
   returns `.None` and `input_begin` ends the press silently — no log, no error.

The a11y tree side of the same frame: `Access.sync/build/diff` (`pkg/ui/a11y.blood:1225/
866/1137`) emits only visible, non-occluded, positive-area nodes; ids removed go out in
`removed[]`; `flush_a11y` runs immediately before `present_frame` (`window/shell.blood:
1087/1102/1293`) -> `blood_ui_a11y_update` (`shell_mac.m:4461`) ->
`ui_mac_a11y_update` (`a11y_mac.m:551`), which invalidates removed elements and reuses
surviving objects for re-added ids.

## Ranked drop points

1. **Stale element handle (native; live-window only).** AppKit keeps released
   `NSAccessibilityElement` objects alive across id reuse — the code says so at
   `a11y_mac.m:187`. A client that cached a handle holds an object whose store is `nil`
   after any redraw that removed and later re-added the id: press returns `NO` at step 1
   and nothing is ever logged. Intermittent by construction — it fires only when the
   client acts on a handle taken between tree changes (panel/palette open-close occludes
   everything under the backdrop, scroll moves rows out of the emitted tree, rail
   reflow changes indices). The Dec 31 "no app buttons at all in System Events" reading
   is the same family: either the client enumerated before any tree flush or through a
   view that exposed no children (`UiMetalView.accessibilityChildren`, `shell_mac.m:1604`,
   returns `@[]` while its shell borrow fails). CAP_A11Y is always set on mac
   (`UI_CAP_MAC_ALL = 0x7FFF`, `pkg/ui/mac/ui_abi.h:11`), so capability gating is not it.
2. **Route-table miss, silent `.Done` (blood layer).** Even with a fresh handle, step 6
   can find nothing: unnamed nodes take counter ids (`View.next_auto_id`,
   `pkg/ui/view.blood:526`) that renumber on rebuild; index-based ids shift when a
   sibling is inserted; an off-screen or degenerate row fails `rect_ok`. Presses arriving
   after a modal closes can also be stale presses queued at step 3 landing against new
   routes. All misses are silent by design — this is why F23 says "lost before the event
   list" cannot be read off traces: trace voices inject `Input.Activate` at step 5/6 and
   skip steps 1-4 entirely.
3. **Inbox saturation drop (native; live-window only).** `UI_EV_A11Y_ACTION` is *not* in
   `ui_inbox_is_never_drop` (`pkg/ui/ui_inbox.h:31`), so when the 256-slot ring is full,
   `inbox_push_core_locked` returns false at `shell_mac.m:456` **without even trying to
   evict** — eviction is triggered only for never-drop kinds, and rank 2 applies to a11y
   events only as victims of someone else's eviction. A press during a backlog burst
   (long geometry step, resize/move flood) vanishes with no trace anywhere.
4. **Detach/adopt windows (native; rare).** `detach_appkit` nulls `actionCb`
   (`shell_mac.m:2221`); window adopt replaces the store wholesale (`shell_mac.m:5052+`),
   destroying every element. Presses landing inside that window get `NO` at step 2.

Cleared, not drop points: decode mapping (step 5), hit-test/focus gating (perform-action
by name never consults focus), headless guards (live windows have a view), the wake latch
(coalesces wakes, never drops inboxed events).

## Why "not always"

Each point is deterministic per moment-in-state: the press lands iff (a) the client's
handle is current, (b) the id still resolves in the visible route table, and (c) the
inbox has room. Any redraw between the frame the client read and the dispatch that
invalidates (a), renumbers (b), or coincides with load (c) loses it. The two-node button
shape (press landed on the text child with no message) was a separate, fixed cause —
`d51803f` on this branch made Front, Print check and Commands one node each; the above is
what remains for presses that arrive.

## Per-button element design (matches Quiet stage 1, not a new shape)

Stage 1 of `docs/superpowers/specs/2026-12-27-quiet-layout-design.md` (Accessibility +
Stage 1 sections) already fixed the button shape; this records its lifecycle rules:

- **One node per button**: `btn_at` (`src/app/btn.blood`) — one `button_box("hit")` node
  carrying the spoken name plus describe/open/why; symbol, word and letter draw as
  decorative children that are never nodes. Extend to every row in stage 2/3 as planned.
- **Id lifecycle**: named key path `parent.child(key).index(ix).child("hit")`
  (`src/app/shell.blood:926` pattern) — stable across redraws while rail order is fixed.
  Never give buttons unnamed auto ids.
- **Element lifecycle on redraw**: a visible button keeps its `UiA11yElement` — the
  in-place update path of `ui_mac_a11y_update`, with `LayoutChanged` posted on
  structure/bounds change (`a11y_mac.m:779`). Destroy only when the button leaves the
  emitted tree (hidden, occluded by modal backdrop, scrolled out, panel closed): removed
  id -> `invalidateElement`. No destroy/recreate churn while visible; that churn is what
  manufactures stale handles for drop point 1.
- **Inbox**: add `UI_EV_A11Y_ACTION` to `ui_inbox_is_never_drop` (ui package — owner
  decision, not this project's) so drops become structurally impossible; until then no
  in-BloodCad fix exists for point 3.

## What trace/unit tests can and cannot say

- Reproducible headless: point 2 (inject `Input.Activate` with a stale/renumbered id —
  `voice:` already does, which is exactly why traces pass and prove nothing, spec lines
  ~1127-1131); the invalidate -> `NO` half of point 1 (mac shell test driving
  `ui_mac_a11y_update` with a removed id); point 3 in C with a filled inbox.
- Live-window only: whether AppKit hands the client the stale or fresh object (rest of
  point 1), wake/ordering under real load, and the end-to-end press landing on the real
  window. Proof is `tools/check/a11y-live-probe.sh` with `BLOODCAD_LOG_A11Y=1`;
  `src/app/btn_log.blood` logs arrival ("press on button ... id"), resolution ("ran cmd"
  / "ran no command") and absence. A missing log line localises the drop to points 1, 3
  or 4; a "press" line without a "ran" line localises it to point 2. osascript needs its
  assistive-access grant re-allowed first (lost after 30 Dec per handoff README §5).

## Resolution — 2027-01-01 (live proof run)

The reproduced `NO-EVIDENCE`/`GONE` set was NOT one of the ranked drop points above: no press ever
reached a stale node. The native harness left state open between presses — Import's `[panel
runModal]` blocked the app loop (later presses sat undrained in the inbox), and the export menu's
occlusion collapsed the emitted tree — while tab-chip rects churned 1-4pt under legitimate document
change. Both are harness-side; fixed in `tools/check/a11y_native_press.m` + `a11y-live-probe.sh`
(DISMISS/MOVED/ESCAPE-injection, see `f23-live-evidence.md`). The chain itself
(AXPress -> store -> inbox -> route -> command) proved sound on every button once each press was
answered before the next one landed.