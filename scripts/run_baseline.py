"""Baseline on the development slice (seeds 0..1999). Writes results/baseline/ once; refuses to overwrite."""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.environ.get("PRT_TOOLKIT", os.path.join(PKG, "..", "..", "toolkit")))
import nntree  # noqa: E402
from prt import integrity  # noqa: E402

N_VERT = 2000
SEEDS = range(0, 2000)
KS = range(1, 9)
KMAX_ARRIVAL = 4


def main():
    out_dir = os.path.join(PKG, "results", "baseline")
    if os.path.exists(out_dir):
        sys.exit(f"refusing to overwrite {out_dir}")
    os.makedirs(out_dir)
    progress = os.path.join(out_dir, "progress.jsonl")
    started = time.time()
    struct_fail = 0
    arrivals = {K: [] for K in range(1, KMAX_ARRIVAL + 1)}
    censored = {K: 0 for K in arrivals}
    miss = {k: [] for k in KS}
    size_violations = {k: 0 for k in KS}
    max_size = {k: 0 for k in KS}
    n_uncovered = []
    for seed in SEEDS:
        x, parent = nntree.build_tree(N_VERT, np.random.default_rng(seed))
        mask = nntree.uncovered_mask(x, parent)
        try:
            nntree.uncovered_path(x, parent, mask)
            ok = mask[0] and mask[1] and all(mask[parent[v]] for v in np.flatnonzero(mask) if parent[v] >= 0)
        except ValueError:
            ok = False
        struct_fail += not ok
        times = np.flatnonzero(mask) + 1
        n_uncovered.append(len(times))
        for K in arrivals:
            if len(times) > K:
                arrivals[K].append(int(times[K]))
            else:
                censored[K] += 1
        for k in KS:
            h = nntree.algorithm2(x, parent, k, mask)
            miss[k].append(0 if 0 in h else 1)
            size_violations[k] += len(h) > 3 * k
            max_size[k] = max(max_size[k], len(h))
        if seed % 250 == 0:
            integrity.append_progress(progress, {"seed": seed, "elapsed_s": round(time.time() - started, 1)})
    res = {"n_vertices": N_VERT, "n_trees": len(SEEDS), "seeds": [SEEDS.start, SEEDS.stop - 1],
           "structure_failures": int(struct_fail),
           "uncovered_count": {"mean": float(np.mean(n_uncovered)), "min": int(np.min(n_uncovered)),
                               "max": int(np.max(n_uncovered))},
           "arrival": {}, "algorithm2": {}}
    for K, vals in arrivals.items():
        v = np.array(vals, dtype=float)
        se = v.std(ddof=1) / math.sqrt(len(v))
        target = nntree.expected_arrival(K)
        res["arrival"][str(K)] = {"n": len(v), "censored": censored[K], "mean": float(v.mean()), "se": float(se),
                                  "closed_form": float(target), "z": float((v.mean() - target) / se)}
    for k in KS:
        m = np.array(miss[k])
        res["algorithm2"][str(k)] = {"misses": int(m.sum()), "miss_rate": float(m.mean()),
                                     "max_size": max_size[k], "size_violations": size_violations[k]}
        if k + 1 in miss:
            d = np.array(miss[k + 1]) - m
            res["algorithm2"][str(k)]["step_to_next"] = {"mean_diff": float(d.mean()),
                                                         "se": float(d.std(ddof=1) / math.sqrt(len(d)))}
    res["seconds"] = round(time.time() - started, 1)
    with integrity.open_new(os.path.join(out_dir, "baseline.json")) as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
