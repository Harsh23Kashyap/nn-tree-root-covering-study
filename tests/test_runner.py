import json
import os
import sys

import numpy as np

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
import nntree  # noqa: E402
import run_extension  # noqa: E402


def test_preflight_refuses_without_seal(tmp_path):
    assert run_extension.preflight(str(tmp_path), str(tmp_path / "out")) == ["no seal at results/freeze.json"]


def test_preflight_refuses_changed_file_and_existing_output(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "a.txt").write_text("one")
    from prt import integrity
    integrity.seal(str(tmp_path), ["a.txt"])
    out = tmp_path / "results" / "extension"
    assert run_extension.preflight(str(tmp_path), str(out)) == []
    (tmp_path / "a.txt").write_text("two")
    out.mkdir()
    problems = run_extension.preflight(str(tmp_path), str(out))
    assert "changed: a.txt" in problems
    assert any("refusing to overwrite" in p for p in problems)


def test_mcnemar_exact():
    assert run_extension.mcnemar_exact(0, 0) == 1.0
    assert abs(run_extension.mcnemar_exact(0, 5) - 0.0625) < 1e-12
    assert run_extension.mcnemar_exact(3, 3) == 1.0


def test_summary_on_small_slice():
    rows = [run_extension.tree_row(s) for s in range(5)]
    res = run_extension.summarise(rows)
    assert res["2"]["n"] == 5
    json.dumps(res)


def test_metric_rule_size():
    x, parent = nntree.build_tree(200, np.random.default_rng(3))
    for m in (1, 2, 5, 9):
        g = nntree.metric_longest_edges(x, parent, m)
        assert len(g) == m and len(set(g)) == m
