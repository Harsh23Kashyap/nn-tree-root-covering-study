# Ideas

## Candidates

1. Ablation of the covering step at a fixed small budget: Algorithm 2 against the Lemma 2.1 metric rule (endpoints of the longest edges of the whole tree), with the metric rule given exactly the set size Algorithm 2 returned on the same tree. Chosen.
2. Replace Algorithm 2's per-edge windows with one window around the single longest uncovered edge, same set size. Dropped before the seal: on the development slice the two rules missed on exactly the same trees (0 discordant of 2000 at k = 1 and at k = 2, `results/dev-power.json`), so no cohort size could separate them.
3. Empirical constant: for eps from 0.1 to 0.001, find the smallest k whose miss rate falls under eps and read off the implied C. Kept as a secondary measure; at quick depth the miss rates at k >= 3 are near 0 per 2000 trees, so resolving eps = 0.001 needs far more trees than this budget allows.
4. Check Lemma 3.2 (the law of the uncovered interval length L_{K+1}) by tracking coverage over time. Not done: it needs a second, time-resolved simulator.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is this paper's own Section 2 (Algorithm 1 and Lemma 2.1), which gives the metric rule and its 2/eps set-size bound; the paper does not report a matched-budget comparison between the two rules. That absence is the only basis here; no claim of novelty is made.

## Chosen hypothesis

Mechanism: a long edge in the whole tree is near the root only if it is an early edge; late long edges can appear far from the root wherever a gap is left open. The covering step removes every vertex off the root's ancestral path, so Algorithm 2 spends its budget only on vertices that can be ancestors of everything uncovered.

Prediction at k = 2 (budget at most 6, matched per tree): the metric rule's miss rate minus Algorithm 2's miss rate is above 0, and when the metric rule misses, a smaller share of the vertices it picked are uncovered than when it hits.

Outcomes that can be told apart: difference above 0 with the interval excluding 0 (supports), interval inside plus or minus 0.01 (tie), difference below 0 (contradicts). The mechanism check can hold or fail independently of the primary endpoint.
