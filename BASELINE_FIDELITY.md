# Baseline fidelity: Algorithm 2 (d = 1) of arXiv 2411.14336v1

Sections Reported, Ours and Tolerance were written on 2026-12-02 before `scripts/run_baseline.py` was first run. Verdict was added after.

## Reported

The paper reports no experiments for the 1D result and releases no code or outputs, so there is nothing to replay. The baseline checks the proved statements that have a number or an ordering attached:

1. Section 3.1 structural facts: the root and vertex 2 are always uncovered, every ancestor of an uncovered vertex is uncovered, and the uncovered subgraph U_n is a path (Lemma 3.1).
2. Lemma 3.1 closed form: E X_{K+1} = 1 + ((log 4)^K - 1)/(log 4 - 1), where X_i is the arrival time of the i-th uncovered vertex. Values: K = 1: 2.000, K = 2: 3.386, K = 3: 5.307, K = 4: 7.970.
3. Lemma 3.3: Algorithm 2 returns at most 3k vertices, and the miss probability falls as k grows (it is bounded by two terms that both shrink in k). No constant C is given, so there is no target miss rate at a given k.

## Ours

- Fresh NumPy reimplementation in `src/nntree.py`; trees built from the model in Section 1 on the unit circle, n = 2000 vertices per tree (the bounds are uniform in n).
- Development slice only: 2000 trees, seeds 0 to 1999 (`numpy.random.default_rng(seed)`).
- Edge arcs I_e are the shorter torus arc between the endpoints; a vertex is covered when it lies strictly inside some I_e.
- When the 3k cap binds, long edges are processed longest first; inside one edge's neighbourhood vertices are added nearest first. The paper does not fix either order.
- k from 1 to 8; ell = 1/(5k) as in the paper.
- Finite n censors X_{K+1} when a tree has K or fewer uncovered vertices; censored trees are counted and dropped from that K's mean.

## Tolerance

- Fact 1: holds on 2000 of 2000 trees; one exception fails the baseline.
- Fact 2: for each K in 1 to 4, the sample mean of X_{K+1} lies within 3 standard errors of the closed form. X_{K+1} is heavy tailed, so a miss beyond 3 standard errors but within 5 percent relative error is reported as a near miss, not a pass.
- Fact 3: |H| at most 3k on 2000 of 2000 trees for every k; the miss rate at k = 8 is lower than at k = 2; and no step from k to k + 1 raises the miss rate by more than 2 standard errors of the paired difference.

## Verdict

Within tolerance on all three checks (actual local execution, 2026-12-02, `results/baseline/baseline.json`, log `results/logs/baseline-run1.log`, 13.9 s for 2000 trees).

- Fact 1: 0 structure failures in 2000 trees. Uncovered vertices per tree: mean 22.4, range 14 to 35.
- Fact 2 (no tree censored for any K): K = 1: mean 2.000, deterministic (vertex 2 is always uncovered). K = 2: 3.399 against 3.386 (z = 0.61). K = 3: 5.254 against 5.308 (z = -1.38). K = 4: 7.983 against 7.972 (z = 0.14). The pre-run text above printed the K = 3 closed form as 5.307; the code computes 5.3081, a rounding slip in the text only.
- Fact 3: no size violations for k = 1 to 8 (largest set equals 3k for every k). Misses out of 2000: k = 1: 474, k = 2: 48, k = 3: 1, k = 4: 1, k = 5 to 8: 0. The miss rate never rises from k to k + 1, and k = 8 (0/2000) is below k = 2 (48/2000).
- Read on the open constant: with eps = 0.025 the paper's rule k log k >= C log(2/eps) is met at k = 2 here when C is at most 2 log 2 / log 80 = 0.32 (natural logs). This is one slice and one n, not an estimate of C.
