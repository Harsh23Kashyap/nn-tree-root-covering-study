"""Accept a case record exported by the site only if it ties back to the built data, the claims and the validated cohort row.

Usage (from the package folder): python3 website/tools/check_export.py <export.json>
"""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def fail(msg):
    print("REJECT", msg)
    sys.exit(1)


def main():
    if len(sys.argv) != 2:
        fail("usage: check_export.py <export.json>")
    try:
        rec = json.load(open(sys.argv[1]))
    except (OSError, ValueError) as err:
        fail(f"unreadable export: {err}")
    data_path = os.path.join(PKG, "website", "dist", "data.json")
    data = json.load(open(data_path))
    for key in ("schema", "package_version", "data_sha256", "claim_ids", "case"):
        if key not in rec:
            fail(f"missing field {key}")
    if rec["schema"] != 1 or rec["package_version"] != data["package_version"]:
        fail("schema or package version does not match the site data")
    if rec["data_sha256"] != data["data_sha256"]:
        fail("data_sha256 does not match website/dist/data.json")
    known = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if not rec["claim_ids"] or not set(rec["claim_ids"]) <= known:
        fail("claim ids missing or not in claims.json")
    trees = os.path.join(PKG, "results", "extension", "trees.jsonl")
    if hashlib.sha256(open(trees, "rb").read()).hexdigest() != data["source_sha256"]["results/extension/trees.jsonl"]:
        fail("validated cohort file changed since the site was built")
    case = rec["case"]
    with open(trees) as f:
        row = next((json.loads(line) for line in f if line.strip() and json.loads(line)["seed"] == case.get("seed")), None)
    if row is None:
        fail(f"seed {case.get('seed')} is not in the cohort")
    for k in ("1", "2", "3"):
        got = case.get("by_k", {}).get(k)
        if not got:
            fail(f"no entry for k = {k}")
        want = {"set_size": row[f"size_{k}"], "alg2_has_root": row[f"alg2_miss_{k}"] == 0, "metric_has_root": row[f"metric_miss_{k}"] == 0}
        if got != want:
            fail(f"k = {k} entry differs from the cohort row")
    if case.get("n_uncovered") != row["n_uncovered"]:
        fail("uncovered count differs from the cohort row")
    print(f"ACCEPT seed {row['seed']}: export matches the validated cohort row and data sha256 {data['data_sha256'][:12]}")


if __name__ == "__main__":
    main()
