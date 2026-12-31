#include <metal_stdlib>
using namespace metal;

struct Draw { float v[48]; };
struct Item { float v[16]; };
struct Frame { float w, h; uint smooth; uint pad; };

static float3 rgb(float c) { uint u = uint(c); return float3(float((u >> 16) & 255u), float((u >> 8) & 255u), float(u & 255u)); }
static float3 place(constant float *v, float3 p) {
    return float3(v[0] * p.x + v[1] * p.y + v[2] * p.z + v[3], v[4] * p.x + v[5] * p.y + v[6] * p.z + v[7], v[8] * p.x + v[9] * p.y + v[10] * p.z + v[11]);
}

// ---- bodies ----

struct BodyOut {
    float4 pos [[position]];
    float3 color [[center_no_perspective]];
    float alpha [[flat]];
};

// The same light as rs_shade in raster.blood, in view space: x right, y up, z into the scene.
static float3 shade(constant float *v, float3 n, uint state) {
    const float3 key_d = normalize(float3(-0.50, 0.62, -0.60));
    const float3 fill_d = normalize(float3(0.75, -0.05, -0.65));
    const float3 half_d = normalize(key_d - float3(0.0, 0.0, 1.0));
    float nz = max(0.0, -n.z);
    float key = max(0.0, dot(n, key_d) * 0.8 + 0.2);
    float fill = max(0.0, dot(n, fill_d));
    float up = 0.5 + 0.5 * dot(n, float3(v[29], v[30], v[31]));
    float e = 1.0 - nz;
    float rim = e * e * e * max(0.0, 0.3 + 0.7 * (n.x * 0.55 + n.y * 0.83));
    float warm = 0.14 * nz + 0.60 * key;
    float cool = 0.30 * up + 0.20 * fill + 0.38 * rim;
    float ground = 0.12 - 0.12 * up;
    float3 c = rgb(v[28]) * (warm * float3(1.0, 0.98, 0.94) + cool * float3(0.86, 0.94, 1.0) + ground * float3(1.0, 0.92, 0.82));
    float s = max(0.0, dot(n, half_d));
    float s2 = s * s, s4 = s2 * s2, s8 = s4 * s4, s16 = s8 * s8;
    c += s16 * s16 * s8 * v[32];
    c = min(c, 255.0);
    if (state != 0u) c += (rgb(state == 1u ? v[33] : v[34]) - c) * (state == 1u ? 0.25 : 0.55);
    return c;
}

vertex BodyOut body_vs(uint vid [[vertex_id]], constant Draw &d [[buffer(0)]], const device packed_float3 *pos [[buffer(1)]],
                       const device packed_float3 *nrm [[buffer(2)]], const device uint *face [[buffer(3)]], const device uchar *states [[buffer(4)]]) {
    constant float *v = d.v;
    float3 l = place(v, float3(pos[vid]));
    float3 n = float3(nrm[vid]);
    n = normalize(float3(v[12] * n.x + v[13] * n.y + v[14] * n.z, v[15] * n.x + v[16] * n.y + v[17] * n.z, v[18] * n.x + v[19] * n.y + v[20] * n.z));
    uint state = 0u;
    if (v[37] != 0.0) {
        uint f = face[vid / 3u];
        if (f < uint(v[37])) state = states[f];
    }
    if (state == 0u) state = uint(v[35]);
    BodyOut o;
    float sx = v[21] * 2.0 / v[22], sy = v[21] * 2.0 / v[23];
    o.pos = v[24] != 0.0 ? float4(l.x * sx, l.y * sy, v[25], l.z) : float4(l.x * sx, l.y * sy, v[26] - v[27] * l.z, 1.0);
    o.color = shade(v, n, state) / 255.0;
    o.alpha = v[36] / 255.0;
    return o;
}

fragment float4 body_fs(BodyOut in [[stage_in]]) { return float4(in.color, in.alpha); }

// ---- strokes ----

// The rule of `rs_stroke`: `run` pixels around the middle of the line, at this pixel of its long axis. The rasterizer of the chip
// rounds corners to 1/256 pixel, so it only finds the pixels that can be on the line. `line`: m0, major, n0, minor.
static bool on_stroke(float2 px, float4 line, float run, bool steep) {
    float k = steep ? px.y : px.x, n = floor(steep ? px.x : px.y);
    float t = line.y == 0.0 ? 0.0 : clamp((k - line.x) / line.y, 0.0, 1.0);
    float first = floor(line.z + line.w * t - run * 0.5 + 0.5);
    return n >= first && n < first + run;
}


struct MarkOut {
    float4 pos [[position]];
    float part [[center_no_perspective]];
    float4 p [[flat]];
    float3 base [[flat]];
    float alpha [[flat]];
    uint kind [[flat]];
    float2 rule [[flat]];
};

// Corner k (0..5) of a stroke: two triangles. (lo, ca) and (hi, cb) are its ends along the long axis and the middle across it.
static float4 stroke_corner(uint k, float lo, float hi, float ca, float cb, float da, float db, float wide, bool steep, constant Frame &f) {
    float u = (k == 1u || k == 2u || k == 4u) ? 1.0 : 0.0;
    float t = (k == 2u || k == 4u || k == 5u) ? 0.5 : -0.5;
    float major = u == 0.0 ? lo : hi;
    float minor = (u == 0.0 ? ca : cb) + t * (f.smooth ? wide : wide + 2.0);
    float2 px = steep ? float2(minor, major) : float2(major, minor);
    return float4(px.x * 2.0 / f.w - 1.0, 1.0 - px.y * 2.0 / f.h, u == 0.0 ? da : db, 1.0);
}

// Liang-Barsky, as rs_slab.
static bool slab(float p, float q, thread float &t0, thread float &t1) {
    if (p == 0.0) return q >= 0.0;
    float r = q / p;
    if (p < 0.0) t0 = max(t0, r); else t1 = min(t1, r);
    return t0 <= t1;
}

struct EdgeOut { float4 pos [[position]]; float3 color [[flat]]; float4 line [[flat]]; float2 rule [[flat]]; };

vertex EdgeOut edge_vs(uint vid [[vertex_id]], constant Draw &d [[buffer(0)]], const device packed_float3 *ends [[buffer(1)]], constant Frame &f [[buffer(2)]]) {
    constant float *v = d.v;
    EdgeOut o;
    o.color = rgb(v[28]) / 255.0;
    o.pos = float4(-2.0, -2.0, 0.0, 1.0);
    o.line = float4(0.0);
    o.rule = float2(0.0);
    float3 a = place(v, float3(ends[vid / 6u * 2u])), b = place(v, float3(ends[vid / 6u * 2u + 1u]));
    float near = v[25];
    if (a.z < near && b.z < near) return o;
    if (a.z < near) a = float3(b.xy + (a.xy - b.xy) * ((b.z - near) / (b.z - a.z)), near);
    if (b.z < near) b = float3(a.xy + (b.xy - a.xy) * ((a.z - near) / (a.z - b.z)), near);
    bool persp = v[24] != 0.0;
    float ka = persp ? v[21] / a.z : v[21], kb = persp ? v[21] / b.z : v[21];
    float2 p = float2(v[22] * 0.5 + a.x * ka, v[23] * 0.5 - a.y * ka), q = float2(v[22] * 0.5 + b.x * kb, v[23] * 0.5 - b.y * kb);
    float da = persp ? v[30] / a.z : v[31] - v[32] * a.z, db = persp ? v[30] / b.z : v[31] - v[32] * b.z;
    float wd = v[29], pad = wd + 2.0, t0 = 0.0, t1 = 1.0;
    float2 dir = q - p;
    if (!slab(-dir.x, p.x + pad, t0, t1) || !slab(dir.x, v[22] + pad - p.x, t0, t1) || !slab(-dir.y, p.y + pad, t0, t1) || !slab(dir.y, v[23] + pad - p.y, t0, t1)) return o;
    float2 p0 = p + dir * t0, p1 = p + dir * t1;
    float d0 = da + (db - da) * t0, d1 = da + (db - da) * t1;
    bool steep = abs(p1.y - p0.y) > abs(p1.x - p0.x);
    float m0 = steep ? p0.y : p0.x, m1 = steep ? p1.y : p1.x, n0 = steep ? p0.x : p0.y, n1 = steep ? p1.x : p1.y;
    float major = m1 - m0, minor = n1 - n0;
    float slope = major == 0.0 ? 0.0 : minor / major;
    float wide = wd * sqrt(1.0 + slope * slope);
    if (f.smooth == 0u) wide = max(1.0, floor(wide + 0.5));
    float lo = floor(min(m0, m1)), hi = floor(max(m0, m1)) + 1.0;
    o.line = float4(m0, major, n0, minor);
    o.rule = float2(f.smooth ? 0.0 : wide, steep ? 1.0 : 0.0);
    float ua = major == 0.0 ? 0.0 : (lo + 0.5 - m0) / major, ub = major == 0.0 ? 0.0 : (hi - 0.5 - m0) / major;
    float ta = clamp(ua, 0.0, 1.0), tb = clamp(ub, 0.0, 1.0);
    float ca = n0 + minor * ua, cb = n0 + minor * ub, ea = d0 + (d1 - d0) * ta, eb = d0 + (d1 - d0) * tb;
    float g = hi - lo > 1.0 ? 0.5 / (hi - lo - 1.0) : 0.0;
    o.pos = stroke_corner(vid % 6u, lo, hi, ca - (cb - ca) * g, cb + (cb - ca) * g, ea - (eb - ea) * g, eb + (eb - ea) * g, wide, steep, f);
    return o;
}

fragment float4 edge_fs(EdgeOut in [[stage_in]]) {
    if (!on_stroke(in.pos.xy, in.line, in.rule.x, in.rule.y != 0.0)) discard_fragment();
    return float4(in.color, 1.0);
}

// With 4 samples the pixel rule does not count, so this one has no way to drop a pixel.
fragment float4 edge_plain_fs(EdgeOut in [[stage_in]]) { return float4(in.color, 1.0); }

// ---- marks ----

enum { TRI = 0, ADD = 1, STROKE = 2, RING = 3, RECT = 4, SKY = 5, VIGN = 7 };

vertex MarkOut mark_vs(uint vid [[vertex_id]], const device Item *items [[buffer(0)]], constant Frame &f [[buffer(2)]]) {
    const device float *v = items[vid / 6u].v;
    uint k = vid % 6u;
    MarkOut o;
    o.kind = uint(v[0]);
    o.base = rgb(v[1]);
    o.alpha = v[2];
    o.part = 1.0;
    o.rule = float2(0.0);
    o.p = float4(v[4], v[5], v[6], v[7]);
    if (o.kind == STROKE) {
        o.pos = stroke_corner(k, v[4], v[5], v[6], v[7], v[8], v[9], f.smooth ? max(1.0, v[11]) : v[3], v[10] != 0.0, f);
        o.p = float4(v[12], v[13], v[14], v[15]);
        o.rule = float2(f.smooth ? 0.0 : v[3], v[10]);
    } else if (o.kind == TRI || o.kind == ADD) {
        uint c = min(k, 2u) * 3u;
        o.pos = float4(v[4 + c] * 2.0 / f.w - 1.0, 1.0 - v[5 + c] * 2.0 / f.h, v[6 + c], 1.0);
        o.part = v[13u + min(k, 2u)];
    } else {
        float4 box = float4(0.0, 0.0, f.w, f.h);
        o.rule = float2(f.w, f.h);
        if (o.kind == RECT) box = o.p;
        if (o.kind == RING) box = float4(floor(v[4] - v[7] - 1.0), floor(v[5] - v[7] - 1.0), ceil(v[4] + v[7] + 1.0), ceil(v[5] + v[7] + 1.0));
        float x = (k == 1u || k == 2u || k == 4u) ? box.z : box.x, y = (k == 2u || k == 4u || k == 5u) ? box.w : box.y;
        o.pos = float4(x * 2.0 / f.w - 1.0, 1.0 - y * 2.0 / f.h, 1.0, 1.0);
    }
    return o;
}

constant float grain[16] = { 8, 136, 40, 168, 200, 72, 232, 104, 56, 184, 24, 152, 248, 120, 216, 88 };
constant float bayer[16] = { 0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5 };

// The colour times its part, and what stays of the picture below it: (1, 1 - alpha) blending for all kinds.
fragment float4 mark_fs(MarkOut in [[stage_in]], constant Frame &f [[buffer(2)]]) {
    float2 c = floor(in.pos.xy) + 0.5;
    uint at = (uint(c.x) & 3u) + (uint(c.y) & 3u) * 4u;
    if (in.kind == ADD) {
        return float4(floor(in.base * in.part + 0.5 + (bayer[at] + 0.5) / 16.0 - 0.5) / 255.0, 0.0);
    }
    if (in.kind == RING) {
        float d = length(c - in.p.xy);
        float cover = min(clamp(in.p.w + 0.5 - d, 0.0, 1.0), clamp(d - in.p.z + 0.5, 0.0, 1.0));
        float a = floor(in.alpha * cover + 0.5) / 255.0;
        return float4(in.base / 255.0 * a, a);
    }
    if (in.kind == SKY) {
        float3 low = rgb(in.p.x);
        float t = in.rule.y > 1.0 ? (c.y - 0.5) / (in.rule.y - 1.0) : 0.0;
        return float4(floor(in.base + (low - in.base) * t + 0.5) / 255.0, 1.0);
    }
    if (in.kind == VIGN) {
        float2 d = c / in.rule * 2.0 - 1.0;
        float t = floor(d.x * d.x * 512.0) + floor(d.y * d.y * 512.0);
        if (t <= floor(0.28 * 1024.0)) return float4(0.0);
        float s = clamp((t / 1024.0 - 0.28) / 0.72, 0.0, 1.0);
        s = s * s * (3.0 - 2.0 * s);
        float keep = floor(256.0 - 256.0 * in.p.x * s + 0.5);
        return float4(float3(max(0.0, grain[at] / 256.0 - 0.5) / 255.0), 1.0 - keep / 256.0);
    }
    if (in.kind == STROKE && in.rule.x != 0.0 && !on_stroke(in.pos.xy, in.p, in.rule.x, in.rule.y != 0.0)) return float4(0.0);
    float a = in.alpha / 255.0;
    return float4(in.base / 255.0 * a, a);
}