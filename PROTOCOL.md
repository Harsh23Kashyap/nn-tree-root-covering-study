# Protocol: does the covering step matter at a small budget?

Paper: arXiv 2411.14336v1, Algorithm 2 (d = 1) against the Lemma 2.1 metric rule.

## Status at registration

UNRUN; locally frozen on 2026-12-02 by `prt seal` (results/freeze.json). The evaluation cohort has not been generated. The development slice (seeds 0 to 1999) was used for the baseline and two discordance checks; every look is in results/exposure-ledger.md, and the direction of the primary comparison was already seen there.

## Question

At a matched per-tree budget of at most 6 vertices, how much more often does the root fall outside the set when the covering step of Algorithm 2 is removed?

## Hypothesis

The metric rule misses the root more often than Algorithm 2 at k = 2, because long edges outside the uncovered path draw its budget away from the root's ancestral path (IDEAS.md, Chosen hypothesis).

## Data

Synthetic 1-NN trees on the unit circle from the model in Section 1 of the paper, n = 2000 vertices, positions from numpy.random.default_rng(seed) (numpy 2.3.5, environment/uv.lock). No external data.

## Evaluation cohort

3000 trees, seeds 1,000,000 to 1,002,999, fixed now and disjoint from the development slice (seeds 0 to 1999). Size from the precision floor in the Analysis plan. No tree is excluded.

## Methods

- Algorithm 2 (`src/nntree.py: algorithm2`): mark uncovered vertices (strictly inside no edge's shorter arc); take uncovered edges longer than 1/(5k), longest first; add uncovered vertices within graph distance k of each, nearest first and left before right on ties, until 3k vertices. Both orders are our choices; the paper leaves them open.
- Metric rule (`metric_longest_edges`): endpoints of the longest edges of the whole tree, longest first, stopping at m vertices, where m is the size Algorithm 2 returned on the same tree.
- k = 1, 2, 3 are run; k = 2 is primary.

## Control

The metric rule at matched per-tree size. It is the paper's own long-edge idea (Lemma 2.1) with the same tree, the same geometry and the same set size, missing only the covering step.

## Primary endpoint

Paired difference in miss rate at k = 2, metric rule minus Algorithm 2, over the 3000 cohort trees. A miss is a returned set without vertex 0 (the root). Numerical target: difference above 0 with the 95 percent interval excluding 0.

## Analysis plan

- Independent unit: one tree. No clustering; each tree has its own seed.
- Method: mean of the per-tree paired difference with a normal 95 percent interval (difference plus or minus 1.96 standard errors), and an exact two-sided McNemar test on the discordant trees.
- Sample size: the development slice gave 152 discordant trees of 2000 at k = 2 (35 Algorithm 2 only, 117 metric only). The per-tree standard deviation of the difference is then about sqrt(0.076 - 0.041^2) = 0.273. A 95 percent half-width of at most 0.01 needs N >= (1.96 x 0.273 / 0.01)^2 = 2863, rounded up to 3000. Minimum detectable effect at N = 3000, two-sided alpha 0.05, power 0.8: 2.80 x 0.273 / sqrt(3000) = 0.014.
- Discordant-pair floor: at least 30 discordant trees at k = 2; fewer makes the run inconclusive.
- Tie: the whole 95 percent interval inside plus or minus 0.01.
- Seeds: fixed above; the run is deterministic given numpy 2.3.5.
- Inconclusive: interval crosses 0 but is not inside plus or minus 0.01, or the discordant floor fails.

## Secondary measures

- Mechanism check: at k = 2, mean share of the metric rule's picked vertices that are uncovered, on trees where it misses against trees where it hits. Prediction: lower when it misses. Reported as two means with counts; no test.
- The same paired difference at k = 1 and k = 3.
- Algorithm 2 miss rate at k = 1, 2, 3, read against eps = 0.1, 0.01 and 0.001 as an empirical view of the open constant C. Rates at k = 3 near 0 per 3000 trees cannot resolve eps = 0.001; that is stated, not extrapolated.

## Costs

Under 2 minutes of one CPU core (estimate from the baseline timing), no network, under 5 MB of output.

## Rerun tolerance

The run is deterministic. A clean rerun must give identical per-tree rows in results/extension/trees.jsonl; any difference is a failure to investigate before any claim.

## Failure handling

- The runner refuses to start if the seal does not match or results/extension/ exists.
- A crash or nonzero exit is kept with its receipt (results/receipts/extension-run.json.gz) and logs; the fix goes in AMENDMENT-1.md and a new run directory, and the failed directory is kept.
- If the result is inconclusive, it is reported as inconclusive; the cohort is not enlarged after looking.

## Validation scope

Covers n = 2000 and k = 1 to 3 on the circle under our two order choices for Algorithm 2. It says nothing about other n, about d >= 2, about the asymptotic bounds, or about the true constant C.

## Unrun

- The sealed evaluation itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- Lemma 3.2 (law of L_{K+1}) check: needs a time-resolved simulator, not written.
- Novelty search: not searched (quick depth).
