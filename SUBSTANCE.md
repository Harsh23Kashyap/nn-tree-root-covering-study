# Substance

## What an expert learns

At a budget of 6 vertices on 3000 random 1-NN circle trees with n = 2000, removing the covering step from Algorithm 2 raises the root miss rate from 0.024 to 0.064 (paired difference 0.040, 95 percent interval 0.030 to 0.050), but the uncovered-share mechanism we predicted does not explain why.

## Strongest objection

The gap could come from our two order choices, which the paper leaves open, rather than from covering itself. We fixed the long-edge order and the tie rule and tested no alternatives. The metric rule is also a long-edge baseline that we built from Lemma 2.1, not a rule the paper runs at a fixed budget. With one n, d = 1 and a failed mechanism check, this run shows that covering matters in this setup. It does not show why, or that the effect holds in general.

## Auditor verdict

Accept. All 13 of 13 claims trace to their evidence files and match the site text; the primary (k = 2, 73 against 193 of 3000, difference 0.040, interval 0.030 to 0.050) comes from a sealed run that a separate validator recomputed and a clean rerun matched on 3000 of 3000 rows. The finding is narrow (one n, d = 1, two fixed order choices) and the failed mechanism check is reported, so it is stated at its true size. Auditor, 2026-12-02.
