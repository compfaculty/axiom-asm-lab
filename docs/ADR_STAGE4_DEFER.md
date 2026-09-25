# ADR: Defer Stage 4 safety and concurrency (M008)

- Status: Accepted (updated 2026-09-26)
- Date: 2026-09-25
- Context: LANGUAGE_ROADMAP Stage 4 (ownership/regions, bounds as language features, scoped tasks, cancellation). Originally labeled M007; renumbered so M007 can mean the first standalone executable.

## Decision
Do **not** implement Stage 4 safety and concurrency until a dedicated M008 plan exists.

M006 prerequisites for leaving the three-template sketch are satisfied:
1. Three kernels through the shared evaluate pipeline (T010 done).
2. Language IR + `.ax` lowering revalidated against verified kernel identities (T011/T012 done).

**M007 is not Stage 4.** M007 is the first standalone Axiom executable (strings, typed print with an explicit I/O effect, entry/exit, macOS arm64 link). That scoped I/O surface does not authorize ownership transfer, tasks, or cancellation.

Stage 4 / M008 still requires a dedicated design for ownership transfer, error order, foreign-call boundaries, and a cancellation/cleanup runtime contract. Shipping syntax for tasks without that contract would over-claim safety.

## Consequences
- Current authorized language work after review follow-up (T013–T015): M007 standalone hello (T016–T018).
- Ownership, regions, scoped tasks, cancellation, and general-purpose expansion remain deferred (M008+).
- Search and evaluate may continue expanding kernel catalogs under M005 rules without implying language memory safety.
