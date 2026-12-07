import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import nntree  # noqa: E402


def brute_tree(x):
    parent = [-1]
    for i in range(1, len(x)):
        d = [nntree.torus_dist(x[i], x[j]) for j in range(i)]
        parent.append(int(np.argmin(d)))
    return parent


def brute_uncovered(x, parent):
    n = len(x)
    out = []
    for v in range(n):
        covered = False
        for u in range(1, n):
            a, b = x[u], x[parent[u]]
            lo, hi = min(a, b), max(a, b)
            if hi - lo <= 0.5:
                inside = lo < x[v] < hi
            else:
                inside = x[v] > hi or x[v] < lo
            covered |= inside
        out.append(not covered)
    return np.array(out)


@pytest.mark.parametrize("seed", range(20))
def test_tree_and_cover_match_brute_force(seed):
    rng = np.random.default_rng(seed)
    x, parent = nntree.build_tree(60, rng)
    assert list(parent) == brute_tree(x)
    assert (nntree.uncovered_mask(x, parent) == brute_uncovered(x, list(parent))).all()


@pytest.mark.parametrize("seed", range(20))
def test_structure_lemma_3_1(seed):
    rng = np.random.default_rng(100 + seed)
    x, parent = nntree.build_tree(500, rng)
    mask = nntree.uncovered_mask(x, parent)
    assert mask[0]
    assert mask[1]
    for v in np.flatnonzero(mask):
        if parent[v] >= 0:
            assert mask[parent[v]]
    path = nntree.uncovered_path(x, parent, mask)
    assert len(path) == mask.sum()


@pytest.mark.parametrize("k", [1, 2, 3, 5, 8])
def test_set_size_cap(k):
    rng = np.random.default_rng(7)
    for _ in range(10):
        x, parent = nntree.build_tree(300, rng)
        h = nntree.algorithm2(x, parent, k)
        assert len(h) <= 3 * k
        assert len(set(h)) == len(h)
        g = nntree.longest_edge_window(x, parent, len(h))
        assert len(g) == min(len(h), int(nntree.uncovered_mask(x, parent).sum()))


def test_expected_arrival_values():
    assert nntree.expected_arrival(0) == pytest.approx(1.0)
    assert nntree.expected_arrival(1) == pytest.approx(2.0)
    assert nntree.expected_arrival(2) == pytest.approx(1 + np.log(4) + 1)
