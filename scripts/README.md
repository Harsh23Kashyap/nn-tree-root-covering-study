# scripts

- run_baseline.py: development slice baseline (seeds 0 to 1999), writes results/baseline/ once.
- dev_power_check.py, dev_power_check2.py: development slice discordance checks used to choose the design before the seal.
- run_extension.py: the sealed evaluation in PROTOCOL.md, writes results/extension/ once.
- rerun_clean.py: clean rerun with the sealed functions unchanged, writes results/rerun/ once.

Each runner checks results/freeze.json first. Run with the locked interpreter, for example `environment/.venv/bin/python -B scripts/run_extension.py`.
