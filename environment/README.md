# Environment

Needs uv (0.11 or later) and network access for the first sync.

    cd environment
    uv sync --frozen
    cd ..
    environment/.venv/bin/python -m pytest -q tests

The runners import `prt.integrity` from the toolkit. They look for it at `../../toolkit` relative to the package root, or at the path in the `PRT_TOOLKIT` environment variable.

Scripts:

- scripts/run_baseline.py: development slice baseline (seeds 0 to 1999); writes results/baseline/ once.
- scripts/dev_power_check.py, scripts/dev_power_check2.py: development slice discordance checks used to choose the design.
- scripts/run_extension.py: the sealed evaluation (PROTOCOL.md). It refuses to start unless results/freeze.json matches and results/extension/ does not exist.
