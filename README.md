# Does the covering step matter at a small budget? A study of root finding in random nearest neighbor trees

An independent study of "Finding the root in random nearest neighbor trees" (Brandenberger, Marcussen, Mossel, Sudan, arXiv 2411.14336v1, CC BY 4.0); not affiliated with or endorsed by its authors.

Built by Harsh Kashyap.

## What this is
A fresh Python and NumPy reimplementation of the paper's Algorithm 2 for d = 1 (the 1-NN tree on the unit circle), a sealed comparison against a control, a separate validator, a clean rerun, and a static site that shows the result and lets you inspect any of the 3000 cohort trees.

## The question
Algorithm 2 returns a set of at most 3k vertices that should contain the root. Does its covering step lower the miss rate, compared with the paper's Lemma 2.1 metric rule given the same tree and the same set size?

## Finding (clean rerun)
With n = 2000 and k = 2 (at most 6 vertices), Algorithm 2 missed the root on 73 of 3000 cohort trees (0.024). The metric rule, the control, missed on 193 of 3000 (0.064). The paired difference is 0.040 with a 95 percent interval of 0.030 to 0.050. Of 222 discordant trees, Algorithm 2 alone missed on 51 and the metric rule alone on 171 (exact McNemar p = 2.4e-16). At k = 1 the difference is 0.040 (0.027 to 0.053) and at k = 3 it is 0.026 (0.020 to 0.033).

The mechanism we predicted did not hold: the uncovered share of the metric rule's picks was 0.850 on its 193 misses against 0.823 on its 2807 hits, so the run shows the gap but not its cause.

## What was reproduced, extended and built
- Reproduced (actual local execution): on 2000 development trees (seeds 0 to 1999), Algorithm 2 missed on 474, 48, 1, 1 and 0 trees of 2000 at k = 1 to 5, and its sets never exceeded 3k. The paper gives no constant C and no 1D experiment, so the target is the proved bound, not a published number.
- Extended and measured (locally frozen, then clean rerun): the sealed metric rule comparison on 3000 cohort trees (seeds 1,000,000 to 1,002,999), described in PROTOCOL.md.
- Validated (separately implemented local validation): validate/validate_extension.py passed 26 of 26 checks and rejected 6 of 6 planted corruptions.
- Built (locally QA checked): website/, a static page with the finding, the paper summary and a case inspector over the 3000 cohort rows. QA passed 40 of 40 checks.

## How to run
Needs uv 0.11 or later, Python 3.13 and Node with npm. The runners import the toolkit from `../../toolkit` or from the path in `PRT_TOOLKIT`.

    cd environment && uv sync --frozen && cd ..
    environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests      # 51 passed
    python3 -B validate/validate_extension.py                                     # "passed": true
    cd website && npm ci && npm run build && npm run check                        # projection check PASS
    npm run preview                                                               # serves dist/ on 127.0.0.1
    python3 -B tools/check_export.py ../qa/exports/case-1000020.json              # ACCEPT seed 1000020

scripts/run_extension.py and scripts/rerun_clean.py each write their output folder once and refuse to start if it exists or if the seal in results/freeze.json does not match.

## Evidence labels
Every claim in claims.json carries one label: actual local execution, locally frozen, separately implemented local validation, clean rerun or unrun. The site is locally QA checked and awaiting deployment.

## Limits
- One n (2000), d = 1, k = 1 to 3. Nothing here speaks to other n, d of 2 or more, the asymptotic bounds or the constant C.
- The paper leaves two orders open. We fixed them (longest edge first, nearest vertex first, left before right on ties) and tested no alternatives, so the gap may depend on them.
- The development slice showed the direction of the comparison before the seal. The cohort was fixed and disjoint from it.
- Unrun: the Lemma 3.2 check, a novelty search, and runs at other n, tie orders or d.

## Licenses and credits
Our code is MIT (LICENSE). The paper is CC BY 4.0 and is summarised in our own words. Data are synthetic trees generated from the listed seeds. See DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
