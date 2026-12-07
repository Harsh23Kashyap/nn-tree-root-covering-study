# validate

- validate_extension.py: separate validator for results/extension/ (does not import src/ or scripts/). `python3 -B validate/validate_extension.py` prints the checks; `--write` writes results/extension-validation.json, which already exists.
- compare_rerun.py: compares results/rerun/ with results/extension/ and writes results/rerun.json once, so it exits with an error now that the record exists.
