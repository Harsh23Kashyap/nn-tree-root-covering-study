# Findings: does the covering step matter at a small budget?

Paper: Brandenberger, Marcussen, Mossel, Sudan, "Finding the root in random nearest neighbor trees", arXiv 2411.14336v1 (CC BY 4.0). Our test covers Algorithm 2 for d = 1, the 1-NN tree on the unit circle, with n = 2000 vertices. We compare it with the paper's Lemma 2.1 metric rule at the same set size on each tree.

## Primary result (clean rerun)

At k = 2 (at most 6 vertices per tree), Algorithm 2 missed the root on 73 of 3000 cohort trees (0.024). The metric rule, given the same tree and the same set size, missed it on 193 of 3000 (0.064). The paired difference, metric rule minus Algorithm 2, is 0.040, with a 95 percent interval of 0.030 to 0.050. Of the 222 discordant trees, Algorithm 2 alone missed on 51 and the metric rule alone missed on 171. The exact McNemar p is 2.4e-16. The sealed target was an interval above 0, at least 30 discordant trees and a half-width of at most 0.01. All three hold, since the half-width is 0.0096.

Evidence: the sealed run (results/extension/summary.json) and a separate validator that does not import the runner code (results/extension-validation.json, 26 of 26 checks pass, 6 of 6 planted corruptions rejected). The clean rerun in the same locked environment reproduced all 3000 of 3000 per-tree rows exactly (results/rerun.json).

## Control and secondary comparisons

The control is the metric rule at matched per-tree size. It keeps the same tree, geometry and budget and drops only the covering step.

- k = 1: Algorithm 2 missed on 709 of 3000 (0.236) and the metric rule on 829 of 3000 (0.276). The difference is 0.040, with a 95 percent interval of 0.027 to 0.053.
- k = 3: Algorithm 2 missed on 7 of 3000 (0.0023) and the metric rule on 86 of 3000 (0.029). The difference is 0.026, with a 95 percent interval of 0.020 to 0.033.

At k = 3, 7 misses in 3000 trees are too few to resolve eps = 0.001. We report the rate and do not extrapolate it.

## What failed

- The mechanism prediction was not supported. We predicted that when the metric rule misses, a lower share of its picked vertices would be uncovered. The share was instead higher on its 193 misses (0.850) than on its 2807 hits (0.823). The difference in miss rate is real, but this run does not explain it.
- A first discordance design (a longest-edge window) found 0 discordant trees of 2000 on the development slice. We replaced it with the metric-rule comparison before the seal. Every look is listed in results/exposure-ledger.md.
- One validator check was wrong before its record was written. It required a set size of at least 1, but at k = 1, 88 of 3000 trees have an empty Algorithm 2 set (no uncovered edge longer than 1/5). Both rules count these as misses. We changed the check to sizes 0 to 3k and added an explicit empty-set check.

## Baseline (actual local execution)

On the development slice (seeds 0 to 1999, n = 2000), Algorithm 2 missed on 474, 48, 1, 1 and 0 trees of 2000 at k = 1 to 5, and its sets never exceeded 3k. The structure checks held on 2000 of 2000 trees. The Lemma 3.1 arrival means for K = 1 to 4 fell within 1.4 standard errors of the closed form.

## Limits

- Only one n (2000), d = 1 and k = 1 to 3 were run. These results say nothing about other n, about d of 2 or more, about the asymptotic bounds or about the true constant C.
- The paper leaves two orders open: which long edge is processed first, and which vertices are kept when ties occur. We fixed them (longest edge first, nearest vertex first, left before right on ties). Other orders may give other rates.
- The paper states no constant C and reports no experiment for the 1D result. These miss rates are therefore an empirical view of the bound, not a check of a published number, and they do not contradict the paper.
- The development slice had already shown the direction of the primary comparison before the seal. The cohort (seeds 1,000,000 to 1,002,999) was fixed and disjoint from that slice.
- Novelty was not searched, because this was a quick-depth study.

## Unrun

- The Lemma 3.2 check (law of L_{K+1}) needs a time-resolved simulator, which was not written.
- No novelty search was done.
- No runs were made at other n, other tie orders or d of 2 or more.
