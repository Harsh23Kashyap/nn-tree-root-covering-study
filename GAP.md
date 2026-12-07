# Gap: embedded root finding in 1D random nearest neighbour trees

Paper: Brandenberger, Marcussen, Mossel, Sudan, "Finding the root in random nearest neighbor trees", arXiv 2411.14336v1 (CC BY 4.0).

## Demonstrated

- For the 1-NN tree on the unit circle, Algorithm 2 returns at most 3k vertices and contains the root with probability at least 1 - eps once k log k >= C log(2/eps), for eps small enough (Lemma 3.3). A matching lower bound shows any confidence set needs size of order log(1/eps)/log log(1/eps) (Section 3.3, Theorem 1.1).
- The proof rests on the uncovered vertices: they form a path that contains the root (Lemma 3.1), and the root sits within graph distance k of one of the first k uncovered edges, at least one of which is longer than 1/(5k).
- All of this is proof. The paper reports no experiment for the 1D result, and the constant C is not given.

## Reproducible here

- Everything in Section 3 can be simulated on a laptop: one tree of 2000 vertices plus Algorithm 2 for k = 1 to 8 takes about 7 ms here (2000 trees in 13.9 s, actual local execution).
- The baseline reproduced the structural facts on 2000 of 2000 trees and the Lemma 3.1 arrival means for K = 1 to 4 within 1.4 standard errors (BASELINE_FIDELITY.md).

## Weakness

- The bound says nothing about how much of the guarantee comes from the covering step itself. Lemma 2.1 already gives a metric rule (endpoints of long edges) that ignores covering; the paper compares the two only through asymptotic set sizes (2/eps against about log(1/eps)/log log(1/eps)), not at a fixed small budget.
- C is unspecified, so the practical k for a given eps is unknown.

## Prior work

- The paper's own Section 2 (Algorithm 1, Lemma 2.1) is the metric rule used as the control here.
- Root finding in uniform and preferential attachment trees without geometry starts with Bubeck, Devroye and Lugosi, "Finding Adam in random growing trees" (Random Structures and Algorithms 50(2), 2017), cited in the paper's Sections 1 and 1.2. The paper states that its 1D bound is exponentially smaller than the known lower bounds for those models (main.tex line 102 of the arXiv source).
- No later work was searched (quick depth).

## Outcomes

- Useful: at a matched budget of at most 6 vertices (k = 2), Algorithm 2 misses the root less often than the metric rule, with a 95 percent interval on the paired difference that excludes 0. That measures the value of the covering step at a small budget.
- Tie: the interval lies inside plus or minus 0.01.
- Failure: the metric rule misses less often, or the run cannot resolve the difference (interval wider than the precision floor, or fewer than 30 discordant trees).
