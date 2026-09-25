# Next Cursor implementation plan

## Current checkpoint
M001–M007 are complete (through T018 standalone hello). Historical evidence under `evidence/` is retained. Do **not** reopen completed tasks, and do **not** begin Stage 4 ownership/concurrency (**M008**) or general-purpose language expansion without a dedicated plan.

## Completed recently
- T013–T015 review follow-up (resume authenticity, map/filter output bounds, native runner timeout).
- T016–T018 first standalone Axiom executable (`hello.ax`, `lang-build` / `lang-run`).

## Deferred (do not start)
- **M008 / Stage 4:** ownership, regions, scoped tasks, cancellation (`docs/ADR_STAGE4_DEFER.md`).
- Online AI adapters, GPU, custom assembler, broad syntax beyond the documented subset.

## Optional residual work
- Expand find/map search catalogs under M005 rules (no language safety claims).
- Keep packet bookkeeping green: `python3 scripts/check_project.py`.

## Cursor working instructions
Read AGENTS.md and this plan. Preserve user changes and historical evidence. Native execution is required where specified; no fabricated results.
