#!/bin/zsh
# Run in a terminal where `gh auth status` succeeds.
set -euo pipefail
cd "$(dirname "$0")/.."
gh pr create \
  --repo compfaculty/axiom-asm-lab \
  --base baseline/pre-opt-loop \
  --head feature/sum-u64-optimization-loop \
  --title "Complete sum_u64 optimization loop (evaluate, rank, confirm, resume)" \
  --body "$(cat <<'EOF'
## Summary
- Shared `evaluate.py` protocol/smoke pipeline for `bench`, `evaluate-proposal`, and search (paired vs `clang_o3`).
- Search ranks candidates, runs independent confirmation when first-session `promote_eligible`, tracks `best_observed` vs `accepted`, budgets **active evaluation seconds**, and reconciles incomplete/orphan attempts on resume.
- Offline catalog: scalar, unrolled2/4/8, NEON; mock provider retained; `--smoke` cannot promote.
- Native catalog-full on Apple Silicon: five candidates ranked; none accepted; best observed `catalog_unrolled8` (~0.92× vs Clang). No speed claim.

## Test plan
- [x] `python3 scripts/check_project.py`
- [x] `python3 -m unittest discover -s tests -v` (111 OK)
- [x] `python3 lab.py verify` / `fault-matrix`
- [x] `python3 lab.py search --smoke --provider catalog --max-proposals 2 --samples 3`
- [x] `python3 lab.py search --provider catalog --max-proposals 5 --samples 30`

## Limitations / remaining work
- No catalog candidate beat Clang; `accepted: null` is an explicit successful outcome.
- Confirmation path covered by synthetic tests (native catalog losses did not trigger it).
- T010+ kernel portfolio, online adapters remain.
- Note: these commits are also on `master`; this PR uses `baseline/pre-opt-loop` so the full diff is reviewable.

EOF
)"
