"""Clean rerun of the sealed extension into results/rerun/ (stage 11).

Reuses the sealed per-tree and summary functions of scripts/run_extension.py unchanged, in the same
locked environment, with bytecode writing off (python -B, PYTHONDONTWRITEBYTECODE=1). It writes a new
directory and never touches results/extension/.
"""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import run_extension as rx  # noqa: E402

OUT = os.path.join(PKG, "results", "rerun")


def main():
    problems = rx.integrity.check_seal(PKG)
    if problems:
        sys.exit("seal check failed: " + "; ".join(problems))
    os.makedirs(OUT)  # fails if it already exists
    started = time.time()
    rows = []
    with open(os.path.join(OUT, "trees.jsonl"), "x") as f:
        for seed in range(rx.SEED_START, rx.SEED_START + rx.N_TREES):
            row = rx.tree_row(seed)
            rows.append(row)
            f.write(json.dumps(row) + "\n")
    res = rx.summarise(rows)
    res["seconds"] = round(time.time() - started, 1)
    with open(os.path.join(OUT, "summary.json"), "x") as f:
        json.dump(res, f, indent=1)
    print(json.dumps({"rows": len(rows), "seconds": res["seconds"]}))


if __name__ == "__main__":
    main()
