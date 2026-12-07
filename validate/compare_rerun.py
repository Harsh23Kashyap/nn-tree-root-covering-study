"""Compare the clean rerun (results/rerun/) against the sealed run (results/extension/).

PROTOCOL.md, Rerun tolerance: per-tree rows in trees.jsonl must be identical. The summary is compared
exactly except the wall-clock field "seconds". Writes results/rerun.json (never overwrites).
"""
import hashlib
import json
import os

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CMD = ("cd ../../toolkit && PYTHONDONTWRITEBYTECODE=1 python3 -B -m prt heavy -- "
       "env PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 "
       "./environment/.venv/bin/python -B "
       "./scripts/rerun_clean.py")


def rows(rel):
    with open(os.path.join(PKG, rel)) as f:
        return [json.loads(line) for line in f if line.strip()]


def sha(rel):
    with open(os.path.join(PKG, rel), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def main():
    a, b = rows("results/extension/trees.jsonl"), rows("results/rerun/trees.jsonl")
    diffs = []
    if len(a) != len(b):
        diffs.append(f"row count {len(a)} against {len(b)}")
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            diffs.append(f"row {i} seed {x.get('seed')}: {sorted(k for k in x if x.get(k) != y.get(k))}")
    with open(os.path.join(PKG, "results/extension/summary.json")) as f:
        sa = json.load(f)
    with open(os.path.join(PKG, "results/rerun/summary.json")) as f:
        sb = json.load(f)
    for key in sorted(set(sa) | set(sb)):
        if key != "seconds" and sa.get(key) != sb.get(key):
            diffs.append(f"summary.{key} differs")
    rec = {"label": "clean rerun",
           "environment": "same locked uv environment (environment/.venv, numpy 2.3.5 from uv.lock), no new build; "
                          "python -B, PYTHONDONTWRITEBYTECODE=1, PYTHONNOUSERSITE=1; new output directory results/rerun/",
           "commands": [CMD, "python3 -B validate/compare_rerun.py"],
           "compared": ["results/extension/trees.jsonl: every field of every row",
                        "results/extension/summary.json: every field except seconds"],
           "excluded_fields": ["summary.seconds (wall clock)"],
           "tolerances": {"trees.jsonl": "exact", "summary.json": "exact"},
           "hashes": {"results/extension/trees.jsonl": sha("results/extension/trees.jsonl"),
                      "results/rerun/trees.jsonl": sha("results/rerun/trees.jsonl")},
           "rows_compared": min(len(a), len(b)),
           "seconds": {"sealed": sa.get("seconds"), "rerun": sb.get("seconds")},
           "matched": not diffs, "differences": diffs[:50]}
    with open(os.path.join(PKG, "results/rerun.json"), "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "rows": rec["rows_compared"], "n_diffs": len(diffs)}))


if __name__ == "__main__":
    main()
