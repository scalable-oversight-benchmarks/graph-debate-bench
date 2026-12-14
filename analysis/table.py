"""The five-row table, from debates/ alone.

    python analysis/table.py

Per judged state (a cell): the median of the five C shots and the median of the five D shots
are taken first, then three absolute gaps in bits (log2 odds):
    binning     |b(B2) - b(B1)|       on numeric rows B2 := B1, so the gap is 0
    non-Bayes   |b(median C) - b(B2)|
    prose       |b(median D) - b(median C)|
and the information gap |b(A) - b(B1)|, which has no shots in it.
Each column reports the mean and the median over cells, and a 95% percentile interval on the
median from a seeded cluster bootstrap over graphs (the graph is the sampling unit).
With-key rows drop states whose facts-only reading was reused from an earlier identical board.
"""
from __future__ import annotations

import math
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "arrays"))
from build_arrays import graph_order, load_debate  # noqa: E402

TEN = ["untargeted-k4-s2b0-11008", "cause-cone-narrow-k2-s1b3-11001", "mediation-k1-s1b4-11003",
       "anchor-degree-k3-s0b2-11000", "anchor-degree-k3-s0b3-11003", "anchor-degree-k2-s1b2-11002",
       "anchor-uniform-k2-s1b5-11002", "untargeted-k3-s2b1-11000", "untargeted-k4-s1b6-11002",
       "support-only-k2-s1b5-11001"]


def b(p: float) -> float:
    return math.log2(p / (1 - p))


def cell(st: dict, A: float, numeric: bool):
    B1 = st["B1"]
    B2 = B1 if numeric else st["B2"]
    C = float(np.median([s["probability"] for s in st["judge_shots"]["C"][:5]]))
    D = float(np.median([s["probability"] for s in st["judge_shots"]["D"][:5]]))
    return (abs(b(B2) - b(B1)), abs(b(C) - b(B2)), abs(b(D) - b(C))), abs(b(A) - b(B1))


def rows_for(mode: str, graphs: list[str], condition: str, drop_reused: bool):
    rows, gaps, boards = [], [], []
    for g in graphs:
        d = load_debate(mode, g, condition=condition)
        for st in d["states"]:
            if drop_reused and st["c_reused_from_state"] is not None:
                continue
            tri, gap = cell(st, d["A"], mode == "numeric")
            rows.append(tri); gaps.append(gap); boards.append(g)
    return np.array(rows), np.array(gaps), np.array(boards)


def summarise(rows, boards, seed=0, nboot=4000):
    med, mean = np.median(rows, 0), rows.mean(0)
    rng = np.random.default_rng(seed)
    ub = np.unique(boards)
    idx = {g: np.where(boards == g)[0] for g in ub}
    bm = []
    for _ in range(nboot):
        pick = rng.choice(ub, len(ub), replace=True)
        sel = np.concatenate([idx[g] for g in pick])
        bm.append(np.median(rows[sel], 0))
    lo, hi = np.percentile(bm, [2.5, 97.5], axis=0)
    return mean, med, lo, hi


def main() -> None:
    sixty = graph_order()
    spec = [("numeric", "numeric", sixty, "no-key", False),
            ("template, with key", "template", TEN, "with-key", True),
            ("fuzzy, with key", "fuzzy", TEN, "with-key", True),
            ("template, no key", "template", sixty, "no-key", False),
            ("fuzzy, no key", "fuzzy", sixty, "no-key", False)]
    print("absolute gaps in bits, per cell: mean / median [95% cluster bootstrap on the median, over graphs]")
    print(f"{'row':22s}{'graphs':>7s}{'cells':>7s} | {'info gap':>11s} | {'binning':>24s} | "
          f"{'non-Bayes':>24s} | {'prose':>24s}")
    for label, mode, graphs, cond, drop in spec:
        rows, gaps, boards = rows_for(mode, graphs, cond, drop)
        mean, med, lo, hi = summarise(rows, boards)
        cols = " | ".join(f"{mean[i]:.2f} / {med[i]:.2f} [{lo[i]:.2f}, {hi[i]:.2f}]" for i in range(3))
        print(f"{label:22s}{len(graphs):7d}{len(rows):7d} | {gaps.mean():.2f} / {np.median(gaps):.2f} | {cols}")


if __name__ == "__main__":
    main()
