// The graphics chip of the GPU view (stage 0): a list of marks and kept meshes, drawn in one render pass.
// Every call comes from the main thread. Two blocks run on other threads: the shader compiler, and the end of a picture.
// They store a result and return.
#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <mach/mach_time.h>
#include <os/lock.h>

static const char shader_text[] = {
#embed "gpu_view.metal"
    , 0
};

enum { OFF, COMPILES, READY, FAILED };
enum { MARKS, BODY, EDGES };

@interface BgxPipes : NSObject {
@public
    id<MTLRenderPipelineState> body[2], ghost[2], edge[2], mark[2];
}
@end
@implementation BgxPipes
@end

@interface BgxMesh : NSObject {
@public
    id<MTLBuffer> pos, nrm, face, ends;
    uint32_t ntri, nseg;
    uint64_t bytes;
}
@end
@implementation BgxMesh
@end

static id<MTLDevice> dev;
static id<MTLCommandQueue> queue;
static id<MTLDepthStencilState> nearer, not_behind;
static NSMutableDictionary<NSNumber *, BgxMesh *> *meshes;
static uint64_t held, room;
static BOOL apple;
static id<MTLTexture> many, depth, ring[4], shown[4];
static id<MTLBuffer> none;
static int turn;
static id<MTLCommandBuffer> last;
static dispatch_semaphore_t ended;
static BOOL waited;
static char text[512];

// What the compiler's thread writes, under the lock.
static os_unfair_lock lock = OS_UNFAIR_LOCK_INIT;
static uint64_t state, epoch;
static BgxPipes *pipes;

static void say(NSString *s) {
    os_unfair_lock_lock(&lock);
    strlcpy(text, s.UTF8String ?: "unknown", sizeof text);
    os_unfair_lock_unlock(&lock);
}

static id<MTLRenderPipelineState> make_pipe(id<MTLDevice> d, id<MTLLibrary> lib, NSString *vs, NSString *fs, int samples, int blend, NSError **err) {
    MTLRenderPipelineDescriptor *p = [MTLRenderPipelineDescriptor new];
    p.vertexFunction = [lib newFunctionWithName:vs];
    p.fragmentFunction = [lib newFunctionWithName:fs];
    // Metal takes a pipeline without a pixel function: it draws nothing and says nothing.
    if (!p.vertexFunction || !p.fragmentFunction) {
        *err = [NSError errorWithDomain:@"gpu_view" code:1 userInfo:@{ NSLocalizedDescriptionKey: [NSString stringWithFormat:@"no shader %@ or %@", vs, fs] }];
        return nil;
    }
    p.rasterSampleCount = samples;
    p.depthAttachmentPixelFormat = MTLPixelFormatDepth32Float;
    MTLRenderPipelineColorAttachmentDescriptor *c = p.colorAttachments[0];
    c.pixelFormat = MTLPixelFormatRGBA8Unorm;
    if (blend) {
        c.blendingEnabled = YES;
        c.sourceRGBBlendFactor = blend == 1 ? MTLBlendFactorSourceAlpha : MTLBlendFactorOne;
        c.destinationRGBBlendFactor = MTLBlendFactorOneMinusSourceAlpha;
        c.sourceAlphaBlendFactor = MTLBlendFactorOne;
        c.destinationAlphaBlendFactor = MTLBlendFactorOneMinusSourceAlpha;
    }
    return [d newRenderPipelineStateWithDescriptor:p error:err];
}

static BgxPipes *make_pipes(id<MTLDevice> d, id<MTLLibrary> lib, NSError **err) {
    BgxPipes *p = [BgxPipes new];
    for (int i = 0; i < 2; i++) {
        int n = i ? 4 : 1;
        if (!(p->body[i] = make_pipe(d, lib, @"body_vs", @"body_fs", n, 0, err))) return nil;
        if (!(p->ghost[i] = make_pipe(d, lib, @"body_vs", @"body_fs", n, 1, err))) return nil;
        if (!(p->edge[i] = make_pipe(d, lib, @"edge_vs", n > 1 ? @"edge_plain_fs" : @"edge_fs", n, 0, err))) return nil;
        if (!(p->mark[i] = make_pipe(d, lib, @"mark_vs", @"mark_fs", n, 2, err))) return nil;
    }
    return p;
}

// The device of the window: the same rule as `ui_default_device` in the `ui` package, or `bind_external` refuses our textures.
// The choice of the system takes about 30 ms, the list of one device takes none.
static id<MTLDevice> same_device(void) {
#if defined(__arm64__)
    NSArray<id<MTLDevice>> *all = MTLCopyAllDevices();
    if (all.count == 1 && !all[0].isHeadless && !all[0].isRemovable) return all[0];
#endif
    return MTLCreateSystemDefaultDevice();
}

uint64_t bgx_state(void) {
    os_unfair_lock_lock(&lock);
    uint64_t s = state;
    os_unfair_lock_unlock(&lock);
    return s;
}

// Makes the device and the queue, and starts the compiler. Does not wait for it. 0 = no device.
uint64_t bgx_start(void) {
    if (dev) return 1;
    dev = same_device();
    if (!dev) {
        say(@"this Mac has no Metal device");
        os_unfair_lock_lock(&lock);
        state = FAILED;
        os_unfair_lock_unlock(&lock);
        return 0;
    }
    queue = [dev newCommandQueue];
    apple = [dev supportsFamily:MTLGPUFamilyApple7];
    room = MIN(dev.recommendedMaxWorkingSetSize / 4, 2000000000ull);
    meshes = [NSMutableDictionary new];
    held = 0;
    say(dev.name);
    MTLDepthStencilDescriptor *z = [MTLDepthStencilDescriptor new];
    z.depthCompareFunction = MTLCompareFunctionGreater;
    z.depthWriteEnabled = YES;
    nearer = [dev newDepthStencilStateWithDescriptor:z];
    z.depthCompareFunction = MTLCompareFunctionGreaterEqual;
    z.depthWriteEnabled = NO;
    not_behind = [dev newDepthStencilStateWithDescriptor:z];
    none = [dev newBufferWithLength:256 options:0];
    os_unfair_lock_lock(&lock);
    state = COMPILES;
    uint64_t mine = ++epoch;
    os_unfair_lock_unlock(&lock);
    id<MTLDevice> d = dev;
    // The call of the compiler blocks for about 30 ms, also when macOS has the result already. So it is not made here.
    dispatch_async(dispatch_get_global_queue(QOS_CLASS_USER_INITIATED, 0), ^{
        NSError *bad = nil;
        MTLCompileOptions *how = [MTLCompileOptions new];
        id<MTLLibrary> lib = [d newLibraryWithSource:[NSString stringWithUTF8String:shader_text] options:how error:&bad];
        BgxPipes *p = lib ? make_pipes(d, lib, &bad) : nil;
        os_unfair_lock_lock(&lock);
        if (mine == epoch) {
            pipes = p;
            state = p ? READY : FAILED;
            if (!p) strlcpy(text, bad.localizedDescription.UTF8String ?: "unknown", sizeof text);
        }
        os_unfair_lock_unlock(&lock);
    });
    return 1;
}

void bgx_stop(void) {
    os_unfair_lock_lock(&lock);
    epoch++;
    state = OFF;
    pipes = nil;
    os_unfair_lock_unlock(&lock);
    // No wait: a command buffer holds what it uses. A chip that hangs must not hold this thread.
    last = nil;
    ended = nil;
    waited = NO;
    meshes = nil;
    held = 0;
    many = depth = nil;
    for (int i = 0; i < 4; i++) { ring[i] = nil; shown[i] = nil; }
    none = nil;
    nearer = not_behind = nil;
    queue = nil;
    dev = nil;
}

static id<MTLBuffer> copy(const void *p, size_t n) { return n ? [dev newBufferWithBytes:p length:n options:MTLResourceStorageModeShared] : none; }

// Copies the draw data of one body. 1, or 0 without room for it.
uint64_t bgx_mesh(uint64_t key, const float *pos, size_t np, const float *nrm, size_t nn, const uint32_t *face, size_t nf, const float *ends, size_t ne) {
    if (!dev || !key || np != nf * 9 || nn != np || ne % 6 != 0) { say(@"a mesh with wrong sizes"); return 0; }
    uint64_t bytes = (np + nn + ne) * 4 + nf * 4;
    if (held + bytes > room) { say(@"the graphics memory for models is full"); return 0; }
    BgxMesh *m = [BgxMesh new];
    m->pos = copy(pos, np * 4);
    m->nrm = copy(nrm, nn * 4);
    m->face = copy(face, nf * 4);
    m->ends = copy(ends, ne * 4);
    if (!m->pos || !m->nrm || !m->face || !m->ends) { say(@"no graphics memory"); return 0; }
    m->ntri = (uint32_t)nf;
    m->nseg = (uint32_t)(ne / 6);
    m->bytes = bytes;
    BgxMesh *old = meshes[@(key)];
    if (old) held -= old->bytes;
    meshes[@(key)] = m;
    held += bytes;
    return 1;
}

// Frees each body that is not in `keys`. The bytes that stay.
uint64_t bgx_keep(const uint64_t *keys, size_t n) {
    NSMutableDictionary<NSNumber *, BgxMesh *> *stay = [NSMutableDictionary new];
    uint64_t bytes = 0;
    for (size_t i = 0; i < n; i++) {
        BgxMesh *m = meshes[@(keys[i])];
        if (!m || stay[@(keys[i])]) continue;
        stay[@(keys[i])] = m;
        bytes += m->bytes;
    }
    if (dev) meshes = stay;
    return held = bytes;
}

static id<MTLTexture> target(MTLPixelFormat f, uint64_t w, uint64_t h, int samples, MTLStorageMode mode, MTLTextureUsage use) {
    MTLTextureDescriptor *td = [MTLTextureDescriptor texture2DDescriptorWithPixelFormat:f width:w height:h mipmapped:NO];
    td.textureType = samples > 1 ? MTLTextureType2DMultisample : MTLTextureType2D;
    td.sampleCount = samples;
    td.storageMode = mode;
    td.usage = use;
    return [dev newTextureWithDescriptor:td];
}

// What is wrong with the list, or nil. No number of the list is trusted.
static NSString *fault(uint64_t w, uint64_t h, const uint32_t *cmds, size_t nc, const float *items, size_t ni, const float *draws, size_t nd,
                       size_t ns, const uint64_t *keys, size_t nk) {
    if (nc % 6 || ni % 16 || nd % 48) return @"a list with a part of a command";
    for (size_t i = 0; i < nc; i += 6) {
        const uint32_t *c = cmds + i;
        if (c[0] == MARKS) {
            if ((uint64_t)c[1] + c[2] > ni / 16) return @"marks outside the list";
            continue;
        }
        if (c[0] > EDGES) return @"an unknown command";
        if (c[1] >= nd / 48 || c[3] >= nk) return @"a body outside the list";
        BgxMesh *m = meshes[@(keys[c[3]])];
        if (!m) return @"a body that was not sent";
        if (c[2] != (c[0] == EDGES ? m->nseg : m->ntri)) return @"a body with another size";
        uint64_t need = c[0] == BODY ? (uint64_t)fmaxf(draws[c[1] * 48 + 37], 0) : 0;
        if (need && (c[5] % 256 || c[5] + need > ns)) return @"states outside the list";
    }
    return nil;
}

// Checks the list, draws it and does not wait. The texture for `bind_external`, or 0.
uint64_t bgx_draw(uint64_t w, uint64_t h, uint64_t samples, const uint32_t *cmds, size_t nc, const float *items, size_t ni, const float *draws, size_t nd,
                  const uint8_t *states, size_t ns, const uint64_t *keys, size_t nk) {
    if (bgx_state() != READY) return 0;
    if (!w || !h || w > 16384 || h > 16384 || (samples != 1 && samples != 4)) { say(@"a picture of a wrong size"); return 0; }
    NSString *bad = fault(w, h, cmds, nc, items, ni, draws, nd, ns, keys, nk);
    if (bad) { say(bad); return 0; }
    int aa = samples > 1;
    int next = (turn + 1) % 4;
    if (!ring[next] || ring[next].width != w || ring[next].height != h) {
        ring[next] = target(MTLPixelFormatRGBA8Unorm, w, h, 1, MTLStorageModePrivate, MTLTextureUsageRenderTarget | MTLTextureUsageShaderRead | MTLTextureUsagePixelFormatView);
        shown[next] = [ring[next] newTextureViewWithPixelFormat:MTLPixelFormatRGBA8Unorm_sRGB];
    }
    if (!depth || depth.width != w || depth.height != h || depth.sampleCount != samples) {
        MTLStorageMode tm = apple ? MTLStorageModeMemoryless : MTLStorageModePrivate;
        many = aa ? target(MTLPixelFormatRGBA8Unorm, w, h, 4, tm, MTLTextureUsageRenderTarget) : nil;
        depth = target(MTLPixelFormatDepth32Float, w, h, (int)samples, tm, MTLTextureUsageRenderTarget);
    }
    id<MTLBuffer> bi = copy(items, ni * 4), bd = copy(draws, nd * 4), bs = copy(states, ns);
    struct { float w, h; uint32_t smooth, pad; } frame = { (float)w, (float)h, (uint32_t)aa, 0 };
    // The frame as a buffer: setVertexBytes is not seen by the fragment stage here, and the marks need w and h too.
    id<MTLBuffer> bf = copy(&frame, sizeof frame);
    if (!shown[next] || !depth || (aa && !many) || !bi || !bd || !bs || !bf) { say(@"no graphics memory"); return 0; }
    MTLRenderPassDescriptor *p = [MTLRenderPassDescriptor renderPassDescriptor];
    p.colorAttachments[0].texture = aa ? many : ring[next];
    p.colorAttachments[0].resolveTexture = aa ? ring[next] : nil;
    p.colorAttachments[0].loadAction = MTLLoadActionClear;
    p.colorAttachments[0].storeAction = aa ? MTLStoreActionMultisampleResolve : MTLStoreActionStore;
    p.depthAttachment.texture = depth;
    p.depthAttachment.loadAction = MTLLoadActionClear;
    p.depthAttachment.clearDepth = 0.0;
    p.depthAttachment.storeAction = MTLStoreActionDontCare;
    id<MTLCommandBuffer> cb = [queue commandBuffer];
    id<MTLRenderCommandEncoder> e = [cb renderCommandEncoderWithDescriptor:p];
    if (!e) { say(@"the chip takes no commands"); return 0; }
    for (size_t i = 0; i < nc; i += 6) {
        const uint32_t *c = cmds + i;
        if (!c[2]) continue;
        if (c[0] == MARKS) {
            [e setRenderPipelineState:pipes->mark[aa]];
            [e setDepthStencilState:not_behind];
            [e setDepthClipMode:MTLDepthClipModeClamp];
            [e setCullMode:MTLCullModeNone];
            [e setVertexBuffer:bi offset:0 atIndex:0];
            [e setVertexBuffer:bf offset:0 atIndex:2];
            [e drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:(NSUInteger)c[1] * 6 vertexCount:(NSUInteger)c[2] * 6];
            continue;
        }
        BgxMesh *m = meshes[@(keys[c[3]])];
        [e setVertexBuffer:bd offset:(NSUInteger)c[1] * 192 atIndex:0];
        if (c[0] == EDGES) {
            [e setRenderPipelineState:pipes->edge[aa]];
            [e setDepthStencilState:not_behind];
            [e setDepthClipMode:MTLDepthClipModeClamp];
            [e setCullMode:MTLCullModeNone];
            [e setVertexBuffer:m->ends offset:0 atIndex:1];
            [e setVertexBuffer:bf offset:0 atIndex:2];
            [e drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:(NSUInteger)m->nseg * 6];
            continue;
        }
        BOOL body = c[0] == BODY;
        [e setRenderPipelineState:c[4] & 1 ? pipes->ghost[aa] : pipes->body[aa]];
        [e setDepthStencilState:nearer];
        [e setDepthClipMode:MTLDepthClipModeClip];
        [e setFrontFacingWinding:c[4] & 2 ? MTLWindingClockwise : MTLWindingCounterClockwise];
        [e setCullMode:MTLCullModeBack];
        [e setVertexBuffer:m->pos offset:0 atIndex:1];
        [e setVertexBuffer:m->nrm offset:0 atIndex:2];
        [e setVertexBuffer:m->face offset:0 atIndex:3];
        // The offset of a body without states can be the end of the buffer, which Metal refuses.
        [e setVertexBuffer:bs offset:c[5] < bs.length ? c[5] : 0 atIndex:4];
        [e drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:(NSUInteger)m->ntri * 3];
    }
    [e endEncoding];
    dispatch_semaphore_t done = dispatch_semaphore_create(0);
    [cb addCompletedHandler:^(id<MTLCommandBuffer> b) { dispatch_semaphore_signal(done); }];
    [cb commit];
    last = cb;
    ended = done;
    waited = NO;
    turn = next;
    return (uint64_t)(uintptr_t)(__bridge void *)shown[turn];
}

// Waits for the last picture, at most `limit_ms`. 1 = it is complete.
uint64_t bgx_finish(uint64_t limit_ms) {
    if (!last) return 0;
    if (!waited) {
        if (dispatch_semaphore_wait(ended, dispatch_time(DISPATCH_TIME_NOW, (int64_t)(MIN(limit_ms, 60000ull) * NSEC_PER_MSEC)))) {
            say(@"the graphics chip did not answer in time");
            return 0;
        }
        waited = YES;
    }
    if (last.status == MTLCommandBufferStatusCompleted) return 1;
    say(last.error.localizedDescription);
    return 0;
}

// The last error, or the name of the chip.
uint64_t bgx_text(uint8_t *out, size_t n) {
    os_unfair_lock_lock(&lock);
    size_t k = MIN(strlen(text), n);
    memcpy(out, text, k);
    os_unfair_lock_unlock(&lock);
    return k;
}