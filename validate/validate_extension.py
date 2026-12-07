"""Independent validator for the sealed extension run (stage 10).

Reads only raw outputs (results/extension/trees.jsonl, summary.json, the receipt) and the rules in
PROTOCOL.md. It imports nothing from src/ or scripts/. A miss is a returned set without vertex 0; the
primary endpoint is the paired miss-rate difference at k = 2, metric rule minus Algorithm 2.

Usage: python3 validate/validate_extension.py [--write]
"""
import copy
import gzip
import hashlib
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREES = "results/extension/trees.jsonl"
SUMMARY = "results/extension/summary.json"
RECEIPT = "results/receipts/extension-run.json.gz"
OUT = "results/extension-validation.json"
SEED_START, N_TREES, KS, PRIMARY = 1_000_000, 3000, (1, 2, 3), 2
DEV_SEEDS = range(0, 2000)
TOL = 1e-12


def sha(rel):
    with open(os.path.join(PKG, rel), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load_rows():
    with open(os.path.join(PKG, TREES)) as f:
        return [json.loads(line) for line in f if line.strip()]


def mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)


def recompute(rows):
    out = {}
    n = len(rows)
    for k in KS:
        a = [r[f"alg2_miss_{k}"] for r in rows]
        m = [r[f"metric_miss_{k}"] for r in rows]
        d = [mi - ai for ai, mi in zip(a, m)]
        mean = sum(d) / n
        sd = math.sqrt(sum((x - mean) ** 2 for x in d) / (n - 1))
        se = sd / math.sqrt(n)
        b = sum(1 for ai, mi in zip(a, m) if ai == 1 and mi == 0)
        c = sum(1 for ai, mi in zip(a, m) if mi == 1 and ai == 0)
        out[str(k)] = {"n": n, "alg2_miss_rate": sum(a) / n, "metric_miss_rate": sum(m) / n,
                       "diff_metric_minus_alg2": mean, "se": se, "ci95": [mean - 1.96 * se, mean + 1.96 * se],
                       "alg2_only_miss": b, "metric_only_miss": c, "mcnemar_exact_p": mcnemar(b, c)}
    hit = [r[f"metric_uncovered_share_{PRIMARY}"] for r in rows if r[f"metric_miss_{PRIMARY}"] == 0]
    miss = [r[f"metric_uncovered_share_{PRIMARY}"] for r in rows if r[f"metric_miss_{PRIMARY}"] == 1]
    out["mechanism"] = {"metric_uncovered_share_when_hit": sum(hit) / len(hit) if hit else None,
                        "metric_uncovered_share_when_miss": sum(miss) / len(miss) if miss else None,
                        "n_hit": len(hit), "n_miss": len(miss)}
    return out


def close(x, y):
    if isinstance(x, list):
        return len(x) == len(y) and all(close(a, b) for a, b in zip(x, y))
    if isinstance(x, (int, float)) and isinstance(y, (int, float)):
        return abs(x - y) <= TOL * max(1.0, abs(x), abs(y))
    return x == y


def check(rows, summary):
    """Return a list of {name, ok, detail}. Every check must hold for the record to pass."""
    c = []
    seeds = [r.get("seed") for r in rows]
    c.append({"name": "row count is 3000", "ok": len(rows) == N_TREES, "detail": f"{len(rows)} rows"})
    c.append({"name": "seeds are exactly 1,000,000 to 1,002,999 in order", "ok": seeds == list(range(SEED_START, SEED_START + N_TREES)),
              "detail": f"first {seeds[:1]}, last {seeds[-1:]}"})
    c.append({"name": "no seed from the development slice 0 to 1999", "ok": not (set(seeds) & set(DEV_SEEDS)), "detail": ""})
    bad_bin = [r["seed"] for r in rows for k in KS for f in ("alg2_miss", "metric_miss") if r[f"{f}_{k}"] not in (0, 1)]
    c.append({"name": "miss flags are 0 or 1", "ok": not bad_bin, "detail": f"{len(bad_bin)} bad"})
    bad_size = [r["seed"] for r in rows for k in KS if not (0 <= r[f"size_{k}"] <= 3 * k)]
    c.append({"name": "Algorithm 2 set size between 0 and 3k", "ok": not bad_size, "detail": f"{len(bad_size)} bad"})
    # an empty set (no uncovered edge longer than 1/(5k)) cannot contain the root, so both rules miss
    empty = [r for r in rows for k in KS if r[f"size_{k}"] == 0
             and not (r[f"alg2_miss_{k}"] == 1 and r[f"metric_miss_{k}"] == 1 and r[f"metric_uncovered_share_{k}"] == 0.0)]
    n_empty = {k: sum(1 for r in rows if r[f"size_{k}"] == 0) for k in KS}
    c.append({"name": "empty sets count as misses for both rules", "ok": not empty, "detail": f"empty sets by k: {n_empty}"})
    bad_share = [r["seed"] for r in rows for k in KS if not (0.0 <= r[f"metric_uncovered_share_{k}"] <= 1.0)]
    c.append({"name": "uncovered share in [0, 1]", "ok": not bad_share, "detail": f"{len(bad_share)} bad"})
    # share is (uncovered picked) / size, so share * size must be an integer
    bad_frac = [r["seed"] for r in rows for k in KS
                if abs(r[f"metric_uncovered_share_{k}"] * r[f"size_{k}"] - round(r[f"metric_uncovered_share_{k}"] * r[f"size_{k}"])) > 1e-9]
    c.append({"name": "share times set size is a whole count", "ok": not bad_frac, "detail": f"{len(bad_frac)} bad"})
    bad_unc = [r["seed"] for r in rows if not (0 <= r["n_uncovered"] <= 2000)]
    c.append({"name": "n_uncovered within 0 to n = 2000", "ok": not bad_unc, "detail": f"{len(bad_unc)} bad"})
    rec = recompute(rows)
    for key in [str(k) for k in KS] + ["mechanism"]:
        diffs = [f for f in rec[key] if not close(rec[key][f], summary.get(key, {}).get(f))]
        c.append({"name": f"summary block {key} matches recomputation", "ok": not diffs, "detail": f"differ: {diffs}"})
    for k in KS:
        s = rec[str(k)]
        ident = close(s["diff_metric_minus_alg2"], (s["metric_only_miss"] - s["alg2_only_miss"]) / s["n"])
        c.append({"name": f"identity k={k}: difference equals (metric only - Algorithm 2 only) / n", "ok": ident, "detail": ""})
        ident2 = close(s["diff_metric_minus_alg2"], s["metric_miss_rate"] - s["alg2_miss_rate"])
        c.append({"name": f"identity k={k}: difference equals the difference of the two rates", "ok": ident2, "detail": ""})
    mech = rec["mechanism"]
    c.append({"name": "identity: mechanism hit + miss counts equal 3000", "ok": mech["n_hit"] + mech["n_miss"] == len(rows), "detail": ""})
    c.append({"name": "identity: mechanism miss count equals k=2 metric misses",
              "ok": mech["n_miss"] == round(rec["2"]["metric_miss_rate"] * len(rows)), "detail": ""})
    p = rec[str(PRIMARY)]
    c.append({"name": "discordant floor: at least 30 discordant trees at k=2",
              "ok": p["alg2_only_miss"] + p["metric_only_miss"] >= 30, "detail": f"{p['alg2_only_miss'] + p['metric_only_miss']}"})
    return c, rec


def receipt_checks():
    c = []
    with gzip.open(os.path.join(PKG, RECEIPT)) as f:
        r = json.load(f)
    c.append({"name": "receipt exit code 0", "ok": r.get("returncode") == 0, "detail": f"{r.get('returncode')}"})
    with open(os.path.join(PKG, "results", "freeze.json")) as f:
        seal = json.load(f)["files"]
    inputs = str(r.get("input_sha256", ""))
    for rel in ("src/nntree.py", "scripts/run_extension.py"):
        c.append({"name": f"receipt input hash of {rel} equals the seal and the file now",
                  "ok": seal[rel] in inputs and sha(rel) == seal[rel], "detail": seal[rel][:12]})
    # the receipt stdout holds the printed summary; it must equal summary.json
    try:
        printed = json.loads(r.get("stdout", "").strip().splitlines()[-1])
    except (ValueError, IndexError):
        printed = None
    with open(os.path.join(PKG, SUMMARY)) as f:
        summ = json.load(f)
    c.append({"name": "receipt stdout summary equals summary.json", "ok": printed == summ, "detail": ""})
    return c


def corruption_tests(rows, summary):
    tests = []

    def rejected(name, mutated):
        checks, _ = check(mutated, summary)
        tests.append({"name": name, "rejected": not all(x["ok"] for x in checks)})

    r = copy.deepcopy(rows)
    r[10], r[11] = r[11], r[10]
    rejected("reorder: swap rows 10 and 11", r)
    r = copy.deepcopy(rows)
    i = next(j for j, x in enumerate(r) if x["metric_miss_2"] == 1)
    r[i]["metric_uncovered_share_2"] = round(1.0 - r[i]["metric_uncovered_share_2"], 12) if r[i]["metric_uncovered_share_2"] != 0.5 else 0.0
    rejected("score change: alter one k=2 uncovered share", r)
    r = copy.deepcopy(rows)
    r[5] = dict(r[5], seed=1500)
    rejected("membership change: replace one cohort seed with a development seed", r)
    rejected("membership change: drop the last tree", copy.deepcopy(rows[:-1]))
    r = copy.deepcopy(rows)
    j = next(j for j, x in enumerate(r) if x["alg2_miss_2"] == 0 and x["metric_miss_2"] == 0)
    r[j]["alg2_miss_2"] = 1
    rejected("label flip: one Algorithm 2 hit at k=2 set to a miss", r)
    r = copy.deepcopy(rows)
    j = next(j for j, x in enumerate(r) if x["metric_miss_2"] == 1)
    r[j]["metric_miss_2"] = 0
    rejected("label flip: one metric-rule miss at k=2 set to a hit", r)
    return tests


def main():
    rows = load_rows()
    with open(os.path.join(PKG, SUMMARY)) as f:
        summary = json.load(f)
    checks, rec = check(rows, summary)
    checks += receipt_checks()
    tests = corruption_tests(rows, summary)
    p = rec[str(PRIMARY)]
    record = {"validator": "validate/validate_extension.py",
              "inputs": {TREES: sha(TREES), SUMMARY: sha(SUMMARY), RECEIPT: sha(RECEIPT)},
              "passed": all(x["ok"] for x in checks) and all(t["rejected"] for t in tests),
              "checks": checks, "corruption_tests": tests,
              "recomputed": {"primary_endpoint": p["diff_metric_minus_alg2"], "primary_ci95": p["ci95"],
                             "primary_discordant": [p["alg2_only_miss"], p["metric_only_miss"]],
                             "primary_mcnemar_p": p["mcnemar_exact_p"],
                             "miss_counts": {k: {"alg2": round(rec[k]["alg2_miss_rate"] * len(rows)),
                                                 "metric": round(rec[k]["metric_miss_rate"] * len(rows))} for k in ("1", "2", "3")},
                             "mechanism": rec["mechanism"], "n": len(rows)}}
    if "--write" in sys.argv:
        path = os.path.join(PKG, OUT)
        with open(path, "x") as f:  # a validation record is never overwritten
            json.dump(record, f, indent=1)
    print(json.dumps({"passed": record["passed"], "failed_checks": [x["name"] for x in checks if not x["ok"]],
                      "corruptions_rejected": f"{sum(t['rejected'] for t in tests)} of {len(tests)}",
                      "recomputed": record["recomputed"]}, indent=1))


if __name__ == "__main__":
    main()
