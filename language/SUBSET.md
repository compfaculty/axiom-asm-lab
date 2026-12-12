# Supported language subset (T012 / M006 + M007 standalone)

This is the **explicit** surface covered by the parser and native lowering.
Anything outside this set is rejected (`ParseError`, `IrError`, `CoverageError`,
or `StandaloneError`).

## Surface syntax
```text
fn name() -> ret_ty          # optional wrapper
let x = op(args...)
...
return x
```
- Comments: `# ...` to end of line (outside string literals)
- Integers: decimal or `0x` hex
- Strings: `"..."` UTF-8 source; escapes `\n` `\t` `\\` `\"` `\u{HEX}` (see below)
- Bindings are immutable; no mutation, no indexing syntax, no loops
- No parameters on `fn` yet (inputs are literal arrays/consts in the body)

## String literals (M007)
- Source encoding: UTF-8.
- Contents are Unicode scalar values; the native image stores UTF-8 bytes.
- Escapes: `\n`, `\t`, `\\`, `\"`, `\u{HEX}` with 1–6 hex digits for a scalar
  (surrogates and code points > U+10FFFF are rejected).
- Empty strings are allowed (`""`).

## Allowed ops (must typecheck)
| Op | Result | Notes |
|---|---|---|
| `const_u64` / `const_u8` | scalar | `const_u8` in `0..255` |
| `const_str` | `str` | string literal |
| `array_u64` / `array_u8` | array | literals only |
| `reduce_sum_u64_wrap` | `u64` | wrapping sum |
| `find_u8` | `index` | search |
| `map_filter_even_shr1_u64` | `arr_u64` | stable even→`x>>1` |
| `print_str` | `unit` | explicit `io` effect; writes UTF-8 to stdout |

## Effects
The supported effects are `pure`, `read`, `alloc`, and `io` on `print_str`.
The type checker rejects `write` and `unsafe_io`, including operations such as `store_global_u64`.

## Program entry / exit (standalone)
- Entry is `_main` (C ABI) for linked executables.
- Standalone programs return exit status **0** after writing the full message, or **1** if the write fails.
- `print_str` writes to file descriptor 1 via libc `_write`.

## Rejected
- Unknown ops / ill-typed args
- Effects `write` / `unsafe_io`
- Ownership `moved`
- Program shapes that are not a kernel template or a standalone print program

## Native lowering templates (kernels)
| Shape | Template | Verified kernel descriptor | Symbol |
|---|---|---|---|
| `array_u64` → `reduce_sum_u64_wrap` | `templates/sum_u64.s` (or `asm/scalar.s` catalog) | `sum_u64` | `sum_array` |
| `array_u8` → (`const_u8`) → `find_u8` | `templates/find_u8.s` / `asm/find_u8.s` | `find_u8` | `find_u8` |
| `array_u64` → `map_filter_even_shr1_u64` | `templates/map_filter_u64.s` / `asm/map_filter_u64.s` | `map_filter_u64` | `map_filter_u64` |

Lowering resolves symbols via `kernels.descriptors`. Native kernel runs default to
**child-process isolation** with a timeout; return sizes for find/map_filter are bounds-checked.

## Standalone executable (M007)
| Shape | Tooling |
|---|---|
| `const_str` → `print_str` → `unit` | `lab.py lang-build` / `lang-run`; `language/examples/hello.ax` |
| `print_str("...")` → `unit` | same |

Produces a Mach-O arm64 executable that does not require Python or the repository.

## Stage 4+ / M008 (not in this subset)
Ownership/regions as language features, scoped tasks, and cancellation remain deferred (`docs/ADR_STAGE4_DEFER.md`).
