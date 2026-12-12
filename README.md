# Axiom Assembly Lab

Axiom is an assembly-first research workbench for Apple Silicon. It builds AArch64 kernels, checks them against independent oracles and native memory and ABI probes, and measures verified candidates against Clang `-O3` baselines. The current kernel portfolio covers wrapping `uint64_t` sum, byte search, and stable `uint64_t` filter/map.

The experimental Axiom language lowers those three kernel shapes to assembly templates. Its standalone compiler also builds print-only programs as macOS arm64 executables. The [language subset](language/SUBSET.md) defines the supported syntax and effects. Ownership, regions, and scoped concurrency remain [deferred](docs/ADR_STAGE4_DEFER.md).

## Quickstart

The portable checks require Python 3.10 or newer and use only the standard library.

```sh
python3 scripts/check_project.py
python3 -m unittest discover -s tests -v
```

Native commands require Apple Silicon macOS and Clang from Xcode or the Command Line Tools (`xcode-select --install`).

```sh
python3 lab.py doctor
python3 lab.py verify
python3 lab.py fault-matrix
python3 lab.py kernel-eval
python3 lab.py lang-check
python3 lab.py lang-run --source language/examples/hello.ax
```

To keep a standalone executable, build it at a new path with `python3 lab.py lang-build --source language/examples/hello.ax --output build/hello`. Run `./build/hello` to print `Hello, world!`. The executable runs without Python or the repository.

## Offline optimization search

```sh
python3 lab.py search --dir build/searches/smoke --smoke --provider catalog --max-proposals 2 --samples 3
```

The catalog uses checked-in sum variants and requires no API key. The smoke run writes `search_state.json` and per-candidate evidence under the selected directory. Use a fresh directory for a new search or `--resume` with matching inputs to continue the same search. Smoke runs cannot promote a winner. See the [benchmark protocol](docs/BENCHMARK_PROTOCOL.md) for timing, confirmation, and promotion requirements.

Native candidates run with the invoking user's privileges in a child process. Run only reviewed assembly. The [test flow](docs/TEST_FLOW.md) describes the isolation and verification coverage.

## Project status

[Start here](START_HERE.md) for the development workflow. The [project specification](docs/PROJECT_SPEC.md), [task ledger](project/status.json), and [evidence index](evidence/README.md) track the research goals and completed work through M007.
