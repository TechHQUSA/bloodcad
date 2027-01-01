// Native press-proof probe -- staged into src/render/ by tools/check/a11y-live-probe.sh ENGINE=native.
// Inert unless BLOODCAD_NATIVE_PRESS=1. Enumerates every button element of the live window's AppKit
// a11y tree and presses each in turn with accessibilityPerformPress -- the same ObjC entry an external
// AXUIElementPerformAction(kAXPressAction) reaches through the AppKit bridge -- logging markers the
// harness matches against the app's own a11y log (BLOODCAD_LOG_A11Y). Runs over ssh without TCC:
// an app querying and pressing its OWN elements needs no assistive-access grant.
#import <AppKit/AppKit.h>
#import <ApplicationServices/ApplicationServices.h>
#import <objc/message.h>
#include <stdlib.h>
#include <math.h>

static NSMutableArray *g_btns = nil;
static NSMutableArray *g_frames = nil; // NSValue(NSRect) parallel to g_btns: identity under tree churn
static int g_settle_ms = 2000;
static int g_attempts = 0;

static BOOL an_frame(id el, NSRect *out) {
    @try {
        if ([el respondsToSelector:@selector(accessibilityFrame)]) { *out = [el accessibilityFrame]; return YES; }
    } @catch (__unused NSException *e) {}
    return NO;
}

static NSString *an_label(id el) {
    @try {
        if ([el respondsToSelector:@selector(accessibilityLabel)]) {
            NSString *l = [el accessibilityLabel];
            if (l.length > 0) return l;
        }
        // The AX bridge exposes the node name as title even when the label is empty;
        // prefer whatever a real assistive client would read.
        if ([el respondsToSelector:@selector(accessibilityTitle)]) {
            NSString *t = [el accessibilityTitle];
            if (t.length > 0) return t;
        }
    } @catch (__unused NSException *e) {}
    return @"";
}

static void an_collect(id el, int depth) {
    if (!el || depth > 8 || (int)g_btns.count > 400) return;
    @autoreleasepool {
        NSString *role = nil;
        @try {
            if ([el respondsToSelector:@selector(accessibilityRole)]) role = [el accessibilityRole];
        } @catch (__unused NSException *e) {}
        if (role && [role containsString:@"Button"]) {
            BOOL pressable = NO;
            @try { pressable = [el respondsToSelector:@selector(accessibilityPerformPress)]; }
            @catch (__unused NSException *e) {}
            long n = -1;
            @try {
                if ([el respondsToSelector:@selector(accessibilityChildren)])
                    n = (long)[[el accessibilityChildren] count];
            } @catch (__unused NSException *e) {}
            NSString *frame = @"?";
            @try {
                if ([el respondsToSelector:@selector(accessibilityFrame)])
                    frame = NSStringFromRect([el accessibilityFrame]);
            } @catch (__unused NSException *e) {}
            NSLog(@"A11Y-NATIVE BTN idx=%d depth=%d role=%@ label='%@' kids=%ld pressable=%d frame='%@'",
                  (int)g_btns.count, depth, role, an_label(el), n, pressable, frame);
            [g_btns addObject:el];
            NSRect r = NSZeroRect;
            [g_frames addObject:[NSValue valueWithRect:an_frame(el, &r) ? r : NSZeroRect]];
        }
        NSArray *kids = nil;
        @try {
            if ([el respondsToSelector:@selector(accessibilityChildren)]) kids = [el accessibilityChildren];
        } @catch (__unused NSException *e) {}
        for (id k in kids) an_collect(k, depth + 1);
    }
}

static NSString *an_ax_string(AXUIElementRef el, CFStringRef attr) {
    CFTypeRef v = NULL;
    if (AXUIElementCopyAttributeValue(el, attr, &v) == kAXErrorSuccess && v) {
        NSString *s = (__bridge NSString *)v;
        CFRelease(v);
        return s;
    }
    return nil;
}

static void an_bridge_dump(AXUIElementRef el, int depth, int *left) {
    if (!el || depth > 10 || *left <= 0) return;
    NSString *role = an_ax_string(el, kAXRoleAttribute);
    if (role && [role containsString:@"Button"]) {
        (*left)--;
        NSString *title = an_ax_string(el, kAXTitleAttribute);
        NSString *desc = an_ax_string(el, kAXDescriptionAttribute);
        CGPoint pos = {NAN, NAN}; CGFloat w = NAN, h = NAN;
        CFTypeRef pv = NULL, sv = NULL;
        if (AXUIElementCopyAttributeValue(el, kAXPositionAttribute, &pv) == kAXErrorSuccess && pv) {
            AXValueGetValue((AXValueRef)pv, kAXValueCGPointType, &pos); CFRelease(pv);
        }
        if (AXUIElementCopyAttributeValue(el, kAXSizeAttribute, &sv) == kAXErrorSuccess && sv) {
            AXValueGetValue((AXValueRef)sv, kAXValueCGSizeType, &(CGSize){w, h}); CFRelease(sv);
        }
        NSLog(@"A11Y-NATIVE BRIDGEBTN role=%@ title='%@' desc='%@' pos=(%.0f,%.0f) size=(%.0f,%.0f)",
              role, title ?: @"", desc ?: @"", pos.x, pos.y, w, h);
    }
    CFTypeRef kidsRef = NULL;
    if (AXUIElementCopyAttributeValue(el, kAXChildrenAttribute, &kidsRef) == kAXErrorSuccess && kidsRef) {
        CFArrayRef arr = kidsRef;
        CFIndex n = CFArrayGetCount(arr);
        for (CFIndex i = 0; i < n && i < 300; i++) {
            AXUIElementRef k = (AXUIElementRef)CFArrayGetValueAtIndex(arr, i);
            an_bridge_dump(k, depth + 1, left);
        }
        CFRelease(kidsRef);
    }
}

static long an_bridge_buttons(AXUIElementRef el, int depth) {
    if (!el || depth > 10) return 0;
    long count = 0;
    CFTypeRef roleRef = NULL;
    if (AXUIElementCopyAttributeValue(el, kAXRoleAttribute, &roleRef) == kAXErrorSuccess && roleRef) {
        if ([(__bridge NSString *)roleRef containsString:@"Button"]) count++;
        CFRelease(roleRef);
    }
    CFTypeRef kidsRef = NULL;
    if (AXUIElementCopyAttributeValue(el, kAXChildrenAttribute, &kidsRef) == kAXErrorSuccess && kidsRef) {
        CFArrayRef arr = kidsRef;
        CFIndex n = CFArrayGetCount(arr);
        for (CFIndex i = 0; i < n && i < 300; i++) {
            AXUIElementRef k = (AXUIElementRef)CFArrayGetValueAtIndex(arr, i);
            count += an_bridge_buttons(k, depth + 1);
        }
        CFRelease(kidsRef);
    }
    return count;
}

static void an_collect_into(id el, int depth, NSMutableArray *out) {
    if (!el || depth > 8 || (int)out.count > 400) return;
    @autoreleasepool {
        NSString *role = nil;
        @try {
            if ([el respondsToSelector:@selector(accessibilityRole)]) role = [el accessibilityRole];
        } @catch (__unused NSException *e) {}
        if (role && [role containsString:@"Button"]) { [out addObject:el]; }
        NSArray *kids = nil;
        @try {
            if ([el respondsToSelector:@selector(accessibilityChildren)]) kids = [el accessibilityChildren];
        } @catch (__unused NSException *e) {}
        for (id k in kids) an_collect_into(k, depth + 1, out);
    }
}

// Fresh enumeration of every button element, in tree order -- what a real assistive client
// re-reads before every action. Pressing a handle captured minutes earlier would test staleness
// of OUR capture, not of the app; F23 is about the press reaching the command table.
static NSMutableArray *an_recollect(void) {
    NSMutableArray *fresh = [NSMutableArray array];
    for (NSWindow *w in [NSApp windows]) {
        if (!w.isVisible) continue;
        for (NSView *v in w.contentView.subviews) {
            if ([v isKindOfClass:NSClassFromString(@"UiMetalView")]) {
                for (id t in [v accessibilityChildren]) an_collect_into(t, 0, fresh);
            }
        }
    }
    return fresh;
}

// A press can leave state open that hides the next button: a native file dialog (Import/Export ->
// NSOpenPanel/NSSavePanel runModal) blocks the app loop until cancelled -- presses landing then are
// emitted into the shell inbox and never drained, so no log line ever answers them; an in-app flyout
// (the export menu) occludes the chrome, and the a11y tree stops emitting what the backdrop covers.
// The external engine sends an Escape keystroke after every press for exactly this; this one does
// both in-process, before each press: abort any visible native dialog window (the same cancel a user
// pressing Cancel performs -- runModal returns Abort and the command sees no selection), then inject
// the Escape keydown the way the event pump would, so Quiet popovers close as they close for a person.
// Escape for the in-app flyouts goes through the package's own post API: kind 7 is the EV_KEY
// keydown the pump pushes for a real key, a=27 is named_key_code(53) (Escape), b=53 the hardware
// code, mods 0. UiMetalView.shellHandle is the host slot. Direct inbox injection -- no CG event,
// no AppKit routing, no assistive-access grant involved.
extern uint64_t blood_ui_post_event(uint64_t host, uint64_t kind, uint64_t mods, int64_t a, int64_t b);

static void an_send_escape(void) {
    @try {
        for (NSWindow *w in [NSApp windows]) {
            if (!w.isVisible) continue;
            NSString *cls = NSStringFromClass([w class]);
            if ([cls isEqualToString:@"NSOpenPanel"] || [cls isEqualToString:@"NSSavePanel"]) continue;
            for (NSView *v in w.contentView.subviews) {
                if (![v isKindOfClass:NSClassFromString(@"UiMetalView")]) continue;
                uint64_t h = ((uint64_t (*)(id, SEL))objc_msgSend)(v, @selector(shellHandle));
                if (h == 0uLL) continue;
                NSLog(@"A11Y-NATIVE ESCAPE injected ok=%llu",
                      (unsigned long long)blood_ui_post_event(h, 7u, 0u, 27, 53));
                return;
            }
        }
        NSLog(@"A11Y-NATIVE ESCAPE no-host");
    } @catch (__unused NSException *e) { NSLog(@"A11Y-NATIVE ESCAPE threw"); }
}

static void an_dismiss_modal(void) {
    @try {
        for (NSWindow *w in [NSApp windows]) {
            if (!w.isVisible) continue;
            NSString *cls = NSStringFromClass([w class]);
            if ([cls isEqualToString:@"NSOpenPanel"] || [cls isEqualToString:@"NSSavePanel"]) {
                NSLog(@"A11Y-NATIVE DISMISS class=%@ title='%@'", cls, [w.title length] > 0 ? w.title : @"");
                [NSApp abortModal];
            }
        }
    } @catch (__unused NSException *e) { NSLog(@"A11Y-NATIVE DISMISS threw"); }
    an_send_escape();
}

static void an_collect_press(NSInteger i);

static void an_press_at(NSInteger i) {
    if (i >= (NSInteger)g_btns.count) {
        // Cross-check: the same tree as an external client sees through the real AppKit AX bridge,
        // dumped with the titles/positions VoiceOver would read, so every button can be named.
        long bridge = -1;
        AXUIElementRef app = AXUIElementCreateApplication(getpid());
        CFTypeRef winsRef = NULL;
        if (app && AXUIElementCopyAttributeValue(app, kAXWindowsAttribute, &winsRef) == kAXErrorSuccess && winsRef) {
            CFArrayRef wins = winsRef;
            bridge = 0;
            for (CFIndex w = 0; w < CFArrayGetCount(wins); w++) {
                AXUIElementRef wx = (AXUIElementRef)CFArrayGetValueAtIndex(wins, w);
                bridge += an_bridge_buttons(wx, 0);
            }
            int left = 100;
            for (CFIndex w = 0; w < CFArrayGetCount(wins) && left > 0; w++) {
                AXUIElementRef wx = (AXUIElementRef)CFArrayGetValueAtIndex(wins, w);
                an_bridge_dump(wx, 0, &left);
            }
            CFRelease(winsRef);
        }
        if (app) CFRelease(app);
        NSLog(@"A11Y-NATIVE END total=%lu bridge_buttons=%ld", (unsigned long)g_btns.count, bridge);
        return;
    }
    // Phase 1: cancel whatever the previous press opened (native dialog / in-app flyout). The app's
    // loop only acts on that between blocks, so phase 2 waits a beat before re-reading the tree --
    // collecting in the same block would see the pre-Escape tree and call a living button GONE.
    an_dismiss_modal();
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW, (int64_t)(600 * NSEC_PER_MSEC)),
                   dispatch_get_main_queue(), ^{ an_collect_press(i); });
}

static void an_collect_press(NSInteger i) {
    NSMutableArray *fresh = an_recollect();
    NSRect want = [g_frames[(NSUInteger)i] rectValue];
    id el = nil;
    for (id f in fresh) {
        NSRect r = NSZeroRect;
        if (!an_frame(f, &r)) continue;
        if (fabs(r.origin.x - want.origin.x) < 1.0 && fabs(r.origin.y - want.origin.y) < 1.0
            && fabs(r.size.width - want.size.width) < 1.0 && fabs(r.size.height - want.size.height) < 1.0) { el = f; break; }
    }
    // Under legitimate churn a widget's rect moves a few points (a tab chip grows when its count digit
    // widens, and its neighbours shift with it). Identity is re-resolved on the same row by nearest
    // centre, never silently: every fallback press says MOVED so the transcript keeps the record.
    if (!el) {
        id best = nil;
        double best_d = 30.0;
        CGFloat want_cy = NSMaxY(want) - want.size.height / 2.0;
        CGFloat want_cx = NSMinX(want) + want.size.width / 2.0;
        for (id f in fresh) {
            NSRect r = NSZeroRect;
            if (!an_frame(f, &r)) continue;
            if (fabs(NSMinY(r) + r.size.height / 2.0 - want_cy) > 3.0) continue;
            double d = fabs(NSMinX(r) + r.size.width / 2.0 - want_cx);
            if (d <= best_d) { best_d = d; best = f; }
        }
        if (best) {
            NSLog(@"A11Y-NATIVE MOVED idx=%ld from='%@' to='%@' drift=%.1f",
                  (long)i, NSStringFromRect(want), NSStringFromRect([best accessibilityFrame]), best_d);
            el = best;
        }
    }
    if (!el) {
        // The recorded rect is gone: the widget moved or left the tree. Loud, never a wrong-button pass.
        NSLog(@"A11Y-NATIVE GONE idx=%ld fresh=%lu", (long)i, (unsigned long)fresh.count);
        for (id f in fresh) {
            NSRect r = NSZeroRect;
            if (!an_frame(f, &r)) continue;
            if (fabs(r.origin.y - want.origin.y) <= 40.0)
                NSLog(@"A11Y-NATIVE NEAR idx=%ld label='%@' frame='%@'", (long)i, an_label(f), NSStringFromRect(r));
        }
    } else {
        NSLog(@"A11Y-NATIVE PRESS idx=%ld fresh=%lu label='%@'", (long)i, (unsigned long)fresh.count, an_label(el));
        BOOL rc = ((BOOL (*)(id, SEL))objc_msgSend)(el, @selector(accessibilityPerformPress));
        NSLog(@"A11Y-NATIVE RC idx=%ld rc=%d", (long)i, rc);
    }
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW, (int64_t)g_settle_ms * NSEC_PER_MSEC),
                   dispatch_get_main_queue(), ^{ an_press_at(i + 1); });
}

static void an_begin(void) {
    for (NSWindow *w in [NSApp windows]) {
        if (!w.isVisible) continue;
        for (NSView *v in w.contentView.subviews) {
            if ([v isKindOfClass:NSClassFromString(@"UiMetalView")]) {
                NSArray *tops = [v accessibilityChildren];
                if (tops.count > 0) {
                    NSLog(@"A11Y-NATIVE window='%@' acKids=%lu", w.title, (unsigned long)tops.count);
                    for (id t in tops) an_collect(t, 0);
                    NSLog(@"A11Y-NATIVE enumerated=%lu", (unsigned long)g_btns.count);
                    an_press_at(0);
                    return;
                }
            }
        }
    }
    g_attempts++;
    if (g_attempts > 30) { // ~60 s of retries: the tree never populated -- fail loud, not silent.
        NSLog(@"A11Y-NATIVE END total=0 bridge_buttons=-1 reason=no-tree");
        return;
    }
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW, (int64_t)(2.0 * NSEC_PER_SEC)),
                   dispatch_get_main_queue(), ^{ an_begin(); });
}

__attribute__((constructor)) static void bgx_a11y_native_press_boot(void) {
    if (!getenv("BLOODCAD_NATIVE_PRESS")) return;
    g_btns = [NSMutableArray array];
    g_frames = [NSMutableArray array];
    const char *settle = getenv("BLOODCAD_NATIVE_PRESS_SETTLE_MS");
    if (settle && atoi(settle) > 0) g_settle_ms = atoi(settle);
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW, (int64_t)(4.0 * NSEC_PER_SEC)),
                   dispatch_get_main_queue(), ^{ an_begin(); });
}