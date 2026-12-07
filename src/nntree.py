"""1-NN trees on the unit circle and the d = 1 root-finding rules of arXiv 2411.14336v1 (Algorithm 2).

Vertices are labelled 0..n-1 in arrival order; vertex 0 is the root. Labels are used only to build the
tree and to score the output; both rules read positions and edges, never labels.
"""
import bisect

import numpy as np


def torus_dist(a, b):
    d = abs(a - b)
    return min(d, 1.0 - d)


def build_tree(n, rng):
    """Return (positions, parent) for one 1-NN tree of n vertices; parent[0] = -1."""
    x = rng.random(n)
    parent = np.full(n, -1, dtype=np.int64)
    keys = [x[0]]
    ids = [0]
    for i in range(1, n):
        xi = x[i]
        j = bisect.bisect_left(keys, xi)
        m = len(keys)
        left, right = ids[(j - 1) % m], ids[j % m]
        parent[i] = left if torus_dist(xi, x[left]) <= torus_dist(xi, x[right]) else right
        keys.insert(j, xi)
        ids.insert(j, i)
    return x, parent


def uncovered_mask(x, parent):
    """A vertex is covered when it lies strictly inside the shorter arc spanned by some edge."""
    n = len(x)
    order = np.argsort(x, kind="stable")
    rank = np.empty(n, dtype=np.int64)
    rank[order] = np.arange(n)
    diff = np.zeros(n + 1, dtype=np.int64)
    for v in range(1, n):
        p = parent[v]
        a, b = rank[v], rank[p]
        if a > b:
            a, b = b, a
        if x[order[b]] - x[order[a]] <= 0.5:
            diff[a + 1] += 1
            diff[b] -= 1
        else:
            diff[b + 1] += 1
            diff[n] -= 1
            diff[0] += 1
            diff[a] -= 1
    cover_by_rank = np.cumsum(diff[:n])
    return cover_by_rank[rank] == 0


def uncovered_path(x, parent, mask):
    """Order the uncovered vertices along the path U_n (Lemma 3.1). Raises if U_n is not a path."""
    nodes = np.flatnonzero(mask)
    nbrs = {int(v): [] for v in nodes}
    for v in nodes:
        p = int(parent[v])
        if p >= 0:
            if p not in nbrs:
                raise ValueError("uncovered vertex with covered parent")
            nbrs[int(v)].append(p)
            nbrs[p].append(int(v))
    if any(len(a) > 2 for a in nbrs.values()):
        raise ValueError("uncovered subgraph is not a path")
    ends = [v for v, a in nbrs.items() if len(a) <= 1]
    start = min(ends, key=lambda v: x[v])
    path, prev, cur = [start], -1, start
    while True:
        nxt = [w for w in nbrs[cur] if w != prev]
        if not nxt:
            break
        prev, cur = cur, nxt[0]
        path.append(cur)
    if len(path) != len(nodes):
        raise ValueError("uncovered subgraph is not connected")
    return path


def _edge_lengths(x, path):
    return [torus_dist(x[path[i]], x[path[i + 1]]) for i in range(len(path) - 1)]


def _window(path_len, i, k, cap, chosen):
    """Add path indices at distance 0..k from edge (i, i+1), nearest first, left before right on ties."""
    for d in range(k + 1):
        for idx in (i - d, i + 1 + d):
            if len(chosen) >= cap:
                return
            if 0 <= idx < path_len and idx not in chosen:
                chosen[idx] = None


def algorithm2(x, parent, k, mask=None):
    """Algorithm 2: neighbourhoods of radius k around uncovered edges longer than 1/(5k), at most 3k vertices.

    When the 3k cap binds, long edges are processed longest first (the paper leaves the order open).
    """
    if mask is None:
        mask = uncovered_mask(x, parent)
    path = uncovered_path(x, parent, mask)
    ell = 1.0 / (5 * k)
    lengths = _edge_lengths(x, path)
    long_edges = sorted((i for i, L in enumerate(lengths) if L > ell), key=lambda i: -lengths[i])
    chosen = {}
    for i in long_edges:
        _window(len(path), i, k, 3 * k, chosen)
        if len(chosen) >= 3 * k:
            break
    return [path[i] for i in chosen]


def longest_edge_window(x, parent, m, mask=None):
    """Extension rule: the m uncovered vertices nearest (along U_n) to the single longest uncovered edge."""
    if mask is None:
        mask = uncovered_mask(x, parent)
    path = uncovered_path(x, parent, mask)
    if m <= 0:
        return []
    lengths = _edge_lengths(x, path)
    if not lengths:
        return path[:m]
    i = max(range(len(lengths)), key=lambda j: lengths[j])
    chosen = {}
    _window(len(path), i, len(path), m, chosen)
    return [path[j] for j in chosen]


def expected_arrival(K):
    """Lemma 3.1: E X_{K+1} = 1 + ((log 4)^K - 1) / (log 4 - 1), with the root at arrival time 1."""
    a = np.log(4.0)
    return 1.0 + (a ** K - 1.0) / (a - 1.0)


def metric_longest_edges(x, parent, m):
    """Ablation control: endpoints of the longest edges of the whole tree, longest first, until m vertices.

    This is the Lemma 2.1 idea (long edges sit near the root) without the covering step.
    """
    n = len(x)
    lengths = np.array([torus_dist(x[v], x[parent[v]]) for v in range(1, n)])
    chosen = {}
    for j in np.argsort(-lengths, kind="stable"):
        v = j + 1
        for u in (v, int(parent[v])):
            if len(chosen) < m and u not in chosen:
                chosen[u] = None
        if len(chosen) >= m:
            break
    return list(chosen)
