# Feasibility

Checked 2026-12-02 on this laptop (Apple silicon, macOS, darwin 25.6.0).

## Tools

- uv 0.11.31 (Homebrew), CPython 3.13.14 chosen by uv for the project environment.
- numpy 2.3.5 and pytest 8.4.2, pinned in environment/pyproject.toml and locked in environment/uv.lock (sha256 4a3cb16b7f5de1c8a8bd06d698c7e426c2159d48a81e80ebb5ae221bd16707aa). pyproject.toml sha256 cc691700fe081af81539affa763bb1bdd6b1a6c59c885efc400ac45d86d73c8c.
- No third-party code: src/nntree.py is a fresh implementation from the paper's text.

## Install commands actually used

    cd environment && uv lock && uv sync

## Pinned inputs

- Paper PDF arXiv 2411.14336v1, sha256 673ad5ae2320d66809e79bb4f6c4f6d23c4ed2eb174562ef91da92a47f6fdbbd (shared cache, see SOURCES.md).
- No datasets: trees are generated from numpy.random.default_rng(seed) with seeds recorded in each result file.

## Preflight results (actual local execution)

- environment/.venv/bin/python -m pytest -q tests: 51 passed. The tests compare the tree builder and the covering mask against brute force on 20 trees of 60 vertices, and check the Section 3.1 facts on 20 trees of 500 vertices.
- Baseline, 2000 trees of 2000 vertices with Algorithm 2 for k = 1 to 8: 13.9 s.
- Development power checks, 2000 trees each: completed (logs in results/logs/); wall time was not recorded.
- Sealed run estimate: 3000 trees, 2 rules for each of k = 1 to 3; under 2 minutes by scaling the baseline timing. Estimate, not a measurement.
- Disk: the environment is the only sizeable item (numpy wheel); results are under 5 MB.
