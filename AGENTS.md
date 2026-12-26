# Working on Bendwright

Bendwright is a maker CAD program written in Blood (v0.0.23). Read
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
export PATH="$HOME/.blood/bin:$PATH"
blood test            # the inner loop: checks and runs tests
blood test -k words   # only tests whose name contains "words"
blood check           # at the end
```

## House rules

1. **One namespace.** Every file starts with `namespace bw`. Blood has no imports and a child
   namespace cannot see its parent, so one namespace keeps names short.
2. **Unique names.** A package can declare a top-level name once, even if it is `priv`. Start
   every top-level name in your module with your module prefix (given in your brief), for
   example `stl_encode`, `priv fn stl_read_u32`. Methods on your own types (`Camera.orbit`) are fine.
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
