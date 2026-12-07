# Claims

Every sentence and number intended for the site or the email. Machine-readable copy: claims.json.

- C1 (clean rerun): At k = 2, Algorithm 2 missed the root on 73 of 3000 trees (0.024). The metric rule at the same set size missed on 193 of 3000 (0.064).
  Evidence: results/extension/summary.json#/2/alg2_miss_rate, results/extension/summary.json#/2/metric_miss_rate, results/extension-validation.json#/recomputed/miss_counts/2
- C2 (clean rerun): The paired difference, metric rule minus Algorithm 2, is 0.040 with a 95 percent interval of 0.030 to 0.050.
  Evidence: results/extension/summary.json#/2/diff_metric_minus_alg2, results/extension/summary.json#/2/ci95
- C3 (clean rerun): Of 222 discordant trees, Algorithm 2 alone missed on 51 and the metric rule alone on 171. Exact McNemar p = 2.4e-16.
  Evidence: results/extension/summary.json#/2/alg2_only_miss, results/extension/summary.json#/2/metric_only_miss, results/extension/summary.json#/2/mcnemar_exact_p
- C4 (clean rerun): At k = 1 the difference is 0.040 (95 percent interval 0.027 to 0.053). At k = 3 it is 0.026 (0.020 to 0.033).
  Evidence: results/extension/summary.json#/1/ci95, results/extension/summary.json#/3/ci95
- C5 (clean rerun): Algorithm 2 missed on 709, 73 and 7 of 3000 trees at k = 1, 2 and 3. The metric rule on 829, 193 and 86.
  Evidence: results/extension-validation.json#/recomputed/miss_counts
- C6 (clean rerun): At k = 3, 7 misses in 3000 trees are too few to resolve eps = 0.001.
  Evidence: results/extension/summary.json#/3/alg2_miss_rate
- C7 (clean rerun): The mechanism prediction failed: the uncovered share of the metric rule's picks was 0.850 on its 193 misses against 0.823 on its 2807 hits.
  Evidence: results/extension/summary.json#/mechanism
- C8 (separately implemented local validation): A separate validator passed 26 of 26 checks and rejected 6 of 6 planted corruptions.
  Evidence: results/extension-validation.json#/checks, results/extension-validation.json#/corruption_tests
- C9 (clean rerun): A clean rerun reproduced all 3000 of 3000 per-tree rows exactly.
  Evidence: results/rerun.json#/rows_compared, results/rerun.json#/matched
- C10 (separately implemented local validation): At k = 1, 88 of 3000 trees had an empty Algorithm 2 set. Both rules count these as misses.
  Evidence: results/extension-validation.json#/checks/5
- C11 (actual local execution): On the development slice (2000 trees), Algorithm 2 missed on 474, 48, 1, 1 and 0 trees at k = 1 to 5, and its sets never exceeded 3k.
  Evidence: results/baseline/baseline.json#/algorithm2
- C12 (locally frozen): The test covers n = 2000, d = 1 and k = 1 to 3 on the unit circle only, under our two order choices for Algorithm 2.
  Evidence: PROTOCOL.md, results/freeze.json
- C13 (unrun): The Lemma 3.2 check and a novelty search are unrun.
  Evidence: PROTOCOL.md
