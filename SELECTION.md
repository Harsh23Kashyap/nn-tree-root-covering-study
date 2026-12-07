# Paper selection: Madhu Sudan, Harvard


## Candidate 1: Finding the root in random nearest neighbor trees

- Venue and year: arXiv 2411.14336v1 (21 Nov 2024); journal version in Random Structures and Algorithms, 2026 (DOI 10.1002/rsa.70057, per OpenAlex and the papers page).
- Authors and affiliations (from the paper's title block): Anna Brandenberger (MIT Mathematics), Cassandra Marcussen (Harvard SEAS), Elchanan Mossel (MIT Mathematics), Madhu Sudan (Harvard SEAS). Sudan is last of 4 (alphabetical order); Marcussen is his current student per the students page.
- Open access: https://arxiv.org/abs/2411.14336v1, license CC BY 4.0 (arXiv listing).
- Code: none released. The paper links no repository and the source bundle holds only TeX and 7 PNG figures. The experiment would be a fresh NumPy or pure-Python reimplementation of Algorithm 2 from the text.
- Data: none needed. Instances are synthetic 1-NN trees on the unit torus, generated from the model in Section 1.
- Feasibility gate:
  - Authorship: pass (Harvard SEAS affiliation printed on the paper).
  - Access: pass (arXiv source and PDF, CC BY 4.0).
  - Artifact: pass as reimplementation; no third-party code to license.
  - Data: pass (synthetic).
  - Compute fit: pass. A probe on this laptop built one 1-NN tree of n = 2000 by sorted insertion in about 9 ms (200 trees timed, actual local execution, 2026-12-02). Estimating 20,000 trees per run plus the algorithm at under 5 minutes per run, so under 15 minutes per run with a clean rerun is a conservative estimate, not a measurement.
  - Scale: pass. The bounds are uniform in n, so the claim can be tested at n in the low thousands. The 1D confidence set size is Theta(log(1/eps)/log log(1/eps)), so eps from 0.1 down to 0.001 is reachable with 10^4 to 10^5 trials.
- Substance scores (judgment, not measured): scientific value 22/30, centrality 18/25 (Sudan is a co-author and the uncovered-vertex idea is central to the paper, but random geometric trees sit beside his core coding theory line), headroom 15/20 (the constant C in k log k = C log(2/eps) is left unspecified, so the empirical miss rate as a function of k is open), scale invariance 13/15, application and fit 7/10. Total 75/100.
- Testable claim: Lemma 3.3 says Algorithm 2 returns at most 3k vertices and contains the root with probability at least 1 - eps once k log k is at least C log(2/eps), and the miss probability is bounded by (5 ell/2)^k plus the tail of L_k, with ell = 1/(5k).

## Candidate 2: Ideals, Macaulay Bases, and PCPs

- Venue and year: arXiv 2511.03703v3 (first posted 5 Nov 2025), no venue listed on the papers page.
- Authors: Prashanth Amireddy, Amik Raj Behera, Srikanth Srinivasan, Madhu Sudan, Sophus Valentin Willumsgaard (arXiv listing; affiliations not checked because the gate failed first).
- Open access: https://arxiv.org/abs/2511.03703v3, license CC BY 4.0 (arXiv listing).
- Code and data: none; it is a PCP construction.
- Feasibility gate: fail on compute fit and scale. The abstract describes a PCP of proximity of size 2^(n^eps) with O_eps(1) queries; a laptop experiment at a scale where the claimed effect shows was not found from the abstract. Not scored further, per the speed-first rule.

## Chosen paper

Chosen paper: Candidate 1, "Finding the root in random nearest neighbor trees" (arXiv 2411.14336v1). It is the first candidate that passes the gate, the primary experiment needs only Python and NumPy on synthetic trees, and it tests a decoding-style bound (a confidence set that must contain a hidden root with probability 1 - eps) on synthetic instances, which matches the theory guidance.

## Risks noted at selection
- Constants are not given (C in Lemma 3.3 and c1, c2 in Theorem 1.1), so the reproduction measures the empirical miss rate as a function of k rather than checking a stated number.
- Lemma 3.3 states the guarantee for "sufficiently small" eps; the tested eps range may sit outside that regime.
- The paper reports no experiments for the 1D result, so there is no published number to match; the target is the proved bound.
