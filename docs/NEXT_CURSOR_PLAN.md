# Next Cursor implementation plan

## Current checkpoint
M001–M006 are complete (T001–T012, including T009R/T009H). Historical evidence under `evidence/` is retained. Do **not** reopen T009R→T012 as active work, and do **not** begin Stage 4 ownership/concurrency (M008) or general-purpose language expansion.

Authorized sequence:

1. **T013–T015** — review follow-up (resume authenticity, map/filter output bounds, native runner timeout).
2. **Native validation** on macOS arm64 for those fixes.
3. **M007** — First standalone Axiom executable (T016–T018).

## T013 — Search resume authenticity
Reject missing binaries, corrupted raw samples, and accepted/best entries without complete evidence. Recompute ranking and confirmation decisions from validated reports before reuse. Add failure-injection tests.

## T014 — Map/filter output boundaries
Guard output buffers; add deliberate underwrite/overwrite fixtures; ensure negatives block timing.

## T015 — Native language runner timeout
Enforce a timeout and process-group cleanup in `language/native.py`; test a deliberately hanging template.

## Native validation (after T013–T015 portable greens)

```sh
python3 scripts/check_project.py
python3 -m unittest discover -s tests -v
python3 lab.py doctor
python3 lab.py verify
python3 lab.py fault-matrix
python3 lab.py kernel-eval
python3 lab.py lang-check
```

Record exact exit codes. Do not mark native gates passed without running them on the target Mac.

## M007 — First standalone Axiom executable
- **T016:** string literals (UTF-8 + escapes), empty/Unicode tests, clear diagnostics.
- **T017:** typed `print` with explicit `io` effect; program entry and exit-status semantics.
- **T018:** AArch64 generation + link; `lang-build` / `lang-run`; `language/examples/hello.ax`.

Acceptance: compiled hello prints exactly `Hello, world!\n` and exits 0; runs without Python or the repository; invalid programs produce diagnostics and no executable; sum/find/map examples remain passing.

## Deferred (do not start)
- **M008 / Stage 4:** ownership, regions, scoped tasks, cancellation (`docs/ADR_STAGE4_DEFER.md`).
- Online AI adapters, GPU, custom assembler, broad syntax beyond hello.

## Cursor working instructions
Read AGENTS.md and this plan. Work T013 → T014 → T015 → native evidence → T016 → T017 → T018. Preserve user changes and historical evidence. Small reviewable commits. Native execution is required where specified; no fabricated results.
