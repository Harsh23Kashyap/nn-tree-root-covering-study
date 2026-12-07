"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    problems = []
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in ("text", "label", "display_values")):
            problems.append(f"claim {c['id']} differs from claims.json")
    counts = json.load(open(os.path.join(PKG, "results", "extension-validation.json")))["recomputed"]["miss_counts"]
    for p in data["chart"]:
        src = counts[str(p["k"])]
        if (p["alg2"], p["metric"]) != (src["alg2"], src["metric"]):
            problems.append(f"chart k={p['k']} differs from the validation record")
    with open(os.path.join(PKG, "results", "extension", "trees.jsonl")) as f:
        rows = [json.loads(line) for line in f if line.strip()]
    if len(rows) != len(data["rows"]) or data["cohort_n"] != len(rows):
        problems.append("row count differs")
    for src, got in zip(rows, data["rows"]):
        if [src[k] for k in data["row_fields"]] != got:
            problems.append(f"row for seed {src['seed']} differs")
            break
    digest = hashlib.sha256(open(os.path.join(PKG, "results", "extension", "trees.jsonl"), "rb").read()).hexdigest()
    if data["source_sha256"]["results/extension/trees.jsonl"] != digest:
        problems.append("trees.jsonl hash differs")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the content")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
