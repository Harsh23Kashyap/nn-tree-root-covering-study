"""Sealed evaluation run (PROTOCOL.md). Checks the seal, refuses to overwrite, keeps a gzip receipt.

Usage: python scripts/run_extension.py            (outer: checks seal, writes receipt, calls inner)
       python scripts/run_extension.py --inner    (does the work; called by the outer process only)
"""
import json
import math
import os
import sys
import time

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.environ.get("PRT_TOOLKIT", os.path.join(PKG, "..", "..", "toolkit")))
import nntree  # noqa: E402
from prt import integrity  # noqa: E402

N_VERT = 2000
SEED_START = 1_000_000
N_TREES = 3000
KS = (1, 2, 3)
PRIMARY_K = 2
OUT = os.path.join(PKG, "results", "extension")


def preflight(pkg=PKG, out=OUT):
    seal_path = os.path.join(pkg, "results", "freeze.json")
    if not os.path.exists(seal_path):
        return ["no seal at results/freeze.json"]
    problems = integrity.check_seal(pkg)
    if os.path.exists(out):
        problems.append(f"refusing to overwrite {out}")
    return problems


def summarise(rows):
    res = {}
    for k in KS:
        a = np.array([r[f"alg2_miss_{k}"] for r in rows])
        m = np.array([r[f"metric_miss_{k}"] for r in rows])
        d = m - a
        n = len(d)
        se = d.std(ddof=1) / math.sqrt(n) if n > 1 else float("nan")
        b, c = int(((a == 1) & (m == 0)).sum()), int(((m == 1) & (a == 0)).sum())
        res[str(k)] = {"n": n, "alg2_miss_rate": float(a.mean()), "metric_miss_rate": float(m.mean()),
                       "diff_metric_minus_alg2": float(d.mean()), "se": float(se),
                       "ci95": [float(d.mean() - 1.96 * se), float(d.mean() + 1.96 * se)],
                       "alg2_only_miss": b, "metric_only_miss": c,
                       "mcnemar_exact_p": mcnemar_exact(b, c)}
    share = [r[f"metric_uncovered_share_{PRIMARY_K}"] for r in rows]
    miss = [r[f"metric_miss_{PRIMARY_K}"] for r in rows]
    hit_s = [s for s, x in zip(share, miss) if x == 0]
    miss_s = [s for s, x in zip(share, miss) if x == 1]
    res["mechanism"] = {"metric_uncovered_share_when_hit": float(np.mean(hit_s)) if hit_s else None,
                        "metric_uncovered_share_when_miss": float(np.mean(miss_s)) if miss_s else None,
                        "n_hit": len(hit_s), "n_miss": len(miss_s)}
    return res


def mcnemar_exact(b, c):
    n = b + c
    if n == 0:
        return 1.0
    lo = min(b, c)
    tail = sum(math.comb(n, i) for i in range(lo + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def tree_row(seed):
    x, parent = nntree.build_tree(N_VERT, np.random.default_rng(seed))
    mask = nntree.uncovered_mask(x, parent)
    row = {"seed": seed, "n_uncovered": int(mask.sum())}
    for k in KS:
        h = nntree.algorithm2(x, parent, k, mask)
        g = nntree.metric_longest_edges(x, parent, len(h))
        row[f"size_{k}"] = len(h)
        row[f"alg2_miss_{k}"] = int(0 not in h)
        row[f"metric_miss_{k}"] = int(0 not in g)
        row[f"metric_uncovered_share_{k}"] = float(mask[g].mean()) if g else 0.0
    return row


def inner():
    os.makedirs(OUT)
    started = time.time()
    rows = []
    with integrity.open_new(os.path.join(OUT, "trees.jsonl")) as f:
        for i, seed in enumerate(range(SEED_START, SEED_START + N_TREES)):
            row = tree_row(seed)
            rows.append(row)
            f.write(json.dumps(row) + "\n")
            if i % 500 == 0:
                integrity.append_progress(os.path.join(OUT, "progress.jsonl"),
                                          {"done": i, "elapsed_s": round(time.time() - started, 1)})
    res = summarise(rows)
    res["seconds"] = round(time.time() - started, 1)
    with integrity.open_new(os.path.join(OUT, "summary.json")) as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res))


def outer():
    problems = preflight()
    if problems:
        sys.exit("preflight failed: " + "; ".join(problems))
    receipt_dir = os.path.join(PKG, "results", "receipts")
    os.makedirs(receipt_dir, exist_ok=True)
    rec = integrity.run_with_receipt([sys.executable, os.path.abspath(__file__), "--inner"],
                                     os.path.join(receipt_dir, "extension-run.json.gz"), cwd=PKG, timeout=3600,
                                     inputs=[os.path.join(PKG, "src", "nntree.py"), os.path.abspath(__file__)])
    print(rec["stdout"][-2000:])
    sys.exit(rec["returncode"] or 0)


if __name__ == "__main__":
    inner() if "--inner" in sys.argv else outer()
