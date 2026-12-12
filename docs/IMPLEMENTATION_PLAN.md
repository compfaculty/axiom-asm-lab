# Ordered implementation plan

Each task requires the global definition of done in ACCEPTANCE.md plus its checks below. Dependencies are gates. On an unsupported host do portable independent work, but keep native prerequisites blocked; do not advance milestones on assumed results.

## T001 — Establish the host and baseline

Milestone: M001. Dependencies: none.

Implementation: Inspect source and host; capture Python/Clang versions; run portable tests and native doctor/verify/bench. Record unsupported checks explicitly.

Acceptance: On macOS arm64 all three built-ins verify and produce a report with every configured size; portable tests pass; command evidence exists.

Evidence: `evidence/T001.md`. Test flow: `docs/TEST_FLOW.md`.

## T002 — Make bootstrap artifacts traceable

Milestone: M001. Dependencies: T001.

Implementation: Capture complete build argv, compiler identity, source/harness/binary hashes and verification state. Prevent candidate ID collisions with built-in output paths; use unique run directories.

Acceptance: A source or harness edit invalidates previous verification; runs never overwrite each other; malformed names and missing files fail clearly.

Evidence: `evidence/T002.md`. Test flow: `docs/TEST_FLOW.md`.

## T003 — Define contract-driven test generation

Milestone: M002. Dependencies: T002.

Implementation: Extract kernel metadata and independent wrapping oracle; add seeded distributions and boundary lengths; preserve zero/null semantics.

Acceptance: All built-ins match the oracle; intentionally wrong sums fail; seed reproduces a failure; test code covers overflow and unroll boundaries.

Evidence: `evidence/T003.md`. Test flow: `docs/TEST_FLOW.md`.

## T004 — Add native memory and ABI checks

Milestone: M002. Dependencies: T003.

Implementation: Implement guarded mappings and read-only inputs; ABI sentinel wrapper; run fixtures in child processes and classify signals/timeouts.

Acceptance: Overread, underread, input-write, callee-saved corruption, trap and infinite-loop fixtures are rejected for intended reasons; correct fixtures pass.

Evidence: `evidence/T004.md`. Test flow: `docs/TEST_FLOW.md`.

## T005 — Enforce verification before timing

Milestone: M002. Dependencies: T004.

Implementation: Implement lifecycle states and artifact hashes; prevent measurement after failed/stale checks; retain diagnostics.

Acceptance: Fault matrix passes; changed source cannot reuse a PASS; controller survives child faults and continues; M002 evidence is complete.

Evidence: `evidence/T005.md`. Test flow: `docs/TEST_FLOW.md`.

## T006 — Implement reproducible native sampling

Milestone: M003. Dependencies: T005.

Implementation: Calibrate iterations; randomize paired order with seed; persist raw samples and host notes; add memory caps and cache-mode labels.

Acceptance: Calibration reaches declared duration or reports cap; replay reproduces order; samples contain exact iterations and elapsed time; memory caps enforced.

Evidence: `evidence/T006.md`. Test flow: `docs/TEST_FLOW.md`.

## T007 — Implement comparison and report

Milestone: M003. Dependencies: T006.

Implementation: Add seeded paired bootstrap, per-size ratios, aggregate objective, regression ceiling and inconclusive result. Capture disassembly.

Acceptance: Synthetic known wins/ties/regressions classify correctly; missing data cannot promote; report links raw samples; fresh sessions required for a speed claim.

Evidence: `evidence/T007.md`. Test flow: `docs/TEST_FLOW.md`.

## T008 — Implement offline proposal pipeline

Milestone: M004. Dependencies: T007.

Implementation: Validate proposal schema, limits, source review constraints and provenance; add mock proposer and immutable importer.

Acceptance: One valid proposal completes build/verify/measure; malformed IDs, oversized source, includes, unknown kernels and invalid parents are rejected.

Evidence: `evidence/T008.md`. Test flow: `docs/TEST_FLOW.md`.

## T009 — Add bounded search and resume

Milestone: M004. Dependencies: T008.

Implementation: Enforce proposal/time/stagnation budgets; persist each transition atomically; resume by hashes; add optional provider interface only.

Acceptance: Mock search stops on each configured bound; interruption leaves recoverable state; no stale candidate promotes; offline mode needs no API key.

Evidence: `evidence/T009.md`. Test flow: `docs/TEST_FLOW.md`.

## Review follow-up: T009R and T009H (historical)

Prerequisites for T010; both are **done**. Evidence: `evidence/T009R.md`, `evidence/T009H.md`. Do not reopen as active work.

## T010 — Expand kernels and machine experiments

Milestone: M005. Dependencies: T009H.

Implementation: Add byte search and stable filter/map with contracts; run cache/dependency experiments; compare baseline and candidates per kernel.

Acceptance: At least three kernel families pass independent oracles and failure tests; reports distinguish observation from inferred explanation; no mandatory speedup.

Evidence: `evidence/T010.md`. Test flow: `docs/TEST_FLOW.md`.

## T011 — Implement semantic IR and interpreter

Milestone: M006. Dependencies: T010.

Implementation: Define typed operations, effects, wrapping semantics and ownership assumptions; implement interpreter and invalid-program diagnostics.

Acceptance: Generated small programs match independent oracles; ill-typed and unsupported-effect programs are rejected; semantics documented with examples.

Evidence: `evidence/T011.md`. Test flow: `docs/TEST_FLOW.md`.

## T012 — Implement minimal source and native lowering

Milestone: M006. Dependencies: T011.

Implementation: Add parser/type checker and lowering for sum/map/search to tested templates; retain interpreter as oracle.

Acceptance: Source examples compile and run natively; generated cases match interpreter; bounds/ownership violations rejected or checked; supported subset is explicit.

Evidence: `evidence/T012.md`. Test flow: `docs/TEST_FLOW.md`.

## Review follow-up: T013–T015

Required after M006 before M007. See [NEXT_CURSOR_PLAN.md](NEXT_CURSOR_PLAN.md).

### T013 — Search resume authenticity

Milestone: M006 (review). Dependencies: T012.

Implementation: Reject missing binaries, corrupted raw samples, and accepted/best entries without complete evidence paths. Recompute ranking and confirmation decisions from validated reports before reuse.

Acceptance: Failure-injection tests cover missing binary, corrupt samples.jsonl, and accepted-without-evidence; resume refuses stale trusted scores; unchanged valid resume still works.

Evidence: `evidence/T013.md`.

### T014 — Map/filter output boundaries

Milestone: M006 (review). Dependencies: T013.

Implementation: Guard output buffers; add deliberate underwrite and overwrite fixtures; wire into kernel-eval / fault paths so negatives never time.

Acceptance: Underwrite and overwrite fixtures fail for intended reasons; correct map_filter still verifies.

Evidence: `evidence/T014.md`.

### T015 — Native language runner timeout

Milestone: M006 (review). Dependencies: T014.

Implementation: Timeout and process-group cleanup in `language/native.py`; deliberately hanging template test; clean tempdirs after kill.

Acceptance: Hanging child is killed and reported as failure within the timeout; normal lang-check paths still pass.

Evidence: `evidence/T015.md`.

## T016 — String literals and UTF-8 semantics

Milestone: M007. Dependencies: T015.

Implementation: String type and literals with documented UTF-8 and escape semantics (`\n`, `\t`, `\\`, `\"`, `\u{…}`); empty string; clear diagnostics for invalid escapes/programs.

Acceptance: Empty, Unicode, and escape cases have tests; invalid programs diagnose without emitting an executable.

Evidence: `evidence/T016.md`.

## T017 — Typed print, I/O effect, entry/exit

Milestone: M007. Dependencies: T016.

Implementation: Typed print with explicit supported `io` effect (keep `unsafe_io` / `write` rejected); program entry point and exit-status semantics (success → 0).

Acceptance: Interpreter and typechecker accept print programs; unsupported effects still rejected; exit status documented and tested.

Evidence: `evidence/T017.md`.

## T018 — Standalone AArch64 executable

Milestone: M007. Dependencies: T017.

Implementation: AArch64 assembly generation and linking for macOS arm64; `lab.py lang-build` and `lang-run`; `language/examples/hello.ax`.

Acceptance: Compiled hello prints exactly `Hello, world!\n` and exits 0; binary runs without Python or the repository present; sum/find/map examples remain passing.

Evidence: `evidence/T018.md`.

## T019 — Prepare the M007 GitHub update

Milestone: M007 maintenance. Dependencies: T018.

Implementation: Refresh the public quickstart and development checks, add portable and Apple Silicon CI, protect standalone output publication from failed or concurrent builds, and report standalone output errors.

Acceptance: The current quickstart works from a clean source tree. Existing outputs survive failed builds and collisions. Empty and long UTF-8 output match the interpreter on macOS arm64. Record local gates and the state of hosted CI.

Evidence: `evidence/T019.md`.

## Deferred work (M008+)

Stage 4 ownership, regions, scoped tasks, and cancellation are **M008** and remain deferred (`docs/ADR_STAGE4_DEFER.md`). Online adapters, Rust baselines, GPU support, networking runtime, and a custom assembler require separate tasks after their prerequisites. Do not claim these delivered by the hello executable or the three-template subset.
