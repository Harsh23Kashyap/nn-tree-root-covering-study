"""Discriminating-power check on the development slice (seeds 0..1999). Writes results/dev-power.json once."""
import json
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.environ.get("PRT_TOOLKIT", os.path.join(PKG, "..", "..", "toolkit")))
import nntree  # noqa: E402
from prt import integrity  # noqa: E402

out = {}
for k in (1, 2):
    b = c = both = 0
    for seed in range(2000):
        x, parent = nntree.build_tree(2000, np.random.default_rng(seed))
        mask = nntree.uncovered_mask(x, parent)
        h = nntree.algorithm2(x, parent, k, mask)
        g = nntree.longest_edge_window(x, parent, len(h), mask)
        ma, mb = 0 not in h, 0 not in g
        b += ma and not mb
        c += mb and not ma
        both += ma and mb
    out[str(k)] = {"control_only_miss": b, "extension_only_miss": c, "both_miss": both, "n": 2000}
with integrity.open_new(os.path.join(PKG, "results", "dev-power.json"), "x") as f:
    json.dump(out, f, indent=1)
print(json.dumps(out))
