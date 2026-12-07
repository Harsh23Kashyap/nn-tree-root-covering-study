# Exposure ledger

Every look at outcome data before the seal. Development slice: seeds 0 to 1999, n = 2000 vertices per tree. The sealed evaluation cohort (seeds 1,000,000 to 1,002,999) has not been generated or looked at.

| Date | What was run | Seeds | Outcomes seen | Effect on the design |
|---|---|---|---|---|
| 2026-12-02 | scripts/run_baseline.py | 0 to 1999 | Algorithm 2 miss counts for k = 1 to 8, Lemma 3.1 arrival means | Chose k = 2 as the primary budget (miss rate 48/2000, far from 0 and 1) |
| 2026-12-02 | scripts/dev_power_check.py (Algorithm 2 against a longest-edge window of matched size) | 0 to 1999 | 0 discordant trees at k = 1 and at k = 2 | Dropped that comparison: it cannot separate the two rules |
| 2026-12-02 | scripts/dev_power_check2.py (Algorithm 2 against the metric longest-edge rule of matched size) | 0 to 1999 | k = 1: 70 Algorithm 2 only misses, 148 metric only; k = 2: 35 and 117; k = 3: 0 and 67 | Adopted this comparison; cohort size set from the k = 2 discordance rate. The direction of the result is therefore already seen on the development slice. |
