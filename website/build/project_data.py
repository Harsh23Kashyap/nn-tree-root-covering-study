"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
ROW_FIELDS = ["seed", "n_uncovered", "size_1", "alg2_miss_1", "metric_miss_1", "size_2", "alg2_miss_2", "metric_miss_2",
              "metric_uncovered_share_2", "size_3", "alg2_miss_3", "metric_miss_3"]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load_rows():
    with open(os.path.join(PKG, "results", "extension", "trees.jsonl")) as f:
        return [json.loads(line) for line in f if line.strip()]


def build():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    rerun = json.load(open(os.path.join(PKG, "results", "rerun.json")))
    assert rerun["matched"] is True, "rerun did not match"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    validation = json.load(open(os.path.join(PKG, "results", "extension-validation.json")))
    counts = validation["recomputed"]["miss_counts"]
    n = validation["recomputed"]["n"]
    chart = [{"k": int(k), "alg2": counts[k]["alg2"], "metric": counts[k]["metric"]} for k in sorted(counts)]
    c5 = next(c for c in claims if c["id"] == "C5")["display_values"]
    for point in chart:
        assert str(point["alg2"]) in c5 and str(point["metric"]) in c5, f"chart value at k={point['k']} not in claim C5"
    rows = load_rows()
    assert len(rows) == n
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "label", "display_values")} for c in claims],
        "cohort_n": n,
        "chart": chart,
        "row_fields": ROW_FIELDS,
        "rows": [[r[f] for f in ROW_FIELDS] for r in rows],
        "source_sha256": {"results/extension/trees.jsonl": sha256(os.path.join(PKG, "results", "extension", "trees.jsonl"))},
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return data


def main():
    data = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print("wrote", os.path.relpath(OUT, PKG), len(data["rows"]), "rows")


if __name__ == "__main__":
    main()
