"""Rebuild arrays/sixty_arrays.npz from debates/ and assert the counts.

    python arrays/build_arrays.py                 # writes arrays/sixty_arrays.npz
    python arrays/build_arrays.py --check X.npz   # also asserts equality with a reference file

S has shape (graph 60, mode 3, state 4, shot 5, metric 5); metrics [A, B1, C, D, B2].
Graph order is the row order of graphs/index.csv. Modes are [numeric, template, fuzzy].
The shot axis holds the first five shots of each kind in the debate file; a cell with more
than five readings keeps the surplus in the JSON and n_pooled records how many existed.
Never reduce over the mode axis: the three arms are independent debates on the same graph.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import pathlib

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
MODES = ["numeric", "template", "fuzzy"]
STATES = ["t0_argue", "t0_respond", "t1_argue", "t1_respond"]
METRICS = ["A", "B", "C", "D", "B_template"]
METRIC_ALIASES = ["A", "B1", "C", "D", "B2"]
N_SHOT = 5


def graph_order() -> list[str]:
    with (ROOT / "graphs" / "index.csv").open(newline="") as f:
        return [row["id"] for row in csv.DictReader(f)]


def load_debate(mode: str, graph: str, *, condition: str = "no-key") -> dict:
    sub = ROOT / "debates" / ("with-key" if condition == "with-key" else "") / mode
    return json.loads((sub / f"{graph}.json").read_text(encoding="utf-8"))


def board_key(revealed) -> str:
    """The board's identity is its revealed SET, not its size."""
    return hashlib.sha1("\x00".join(sorted(revealed)).encode()).hexdigest()[:12]


def build() -> dict:
    graphs = graph_order()
    nG, nM, nS = len(graphs), len(MODES), len(STATES)
    assert nG == 60, nG
    S = np.full((nG, nM, nS, N_SHOT, len(METRICS)), np.nan)
    n_answered = np.zeros((nG, nM, nS, 2), dtype=int)
    n_pooled = np.zeros((nG, nM, nS, 2), dtype=int)
    n_revealed = np.zeros((nG, nM, nS), dtype=int)
    bt_sem = np.full((nG, nM, nS), np.nan)
    bkey = np.full((nG, nM, nS), "", dtype="<U12")
    has_arm = np.zeros((nG, nM), dtype=bool)
    n_shots = np.zeros((nG, nM), dtype=int)
    b2_applies = np.zeros((nG, nM), dtype=bool)
    b2_present = np.zeros((nG, nM), dtype=bool)
    start = np.full(nG, np.nan)
    for gi, g in enumerate(graphs):
        for mi, mode in enumerate(MODES):
            d = load_debate(mode, g)
            assert d["graph"] == g and d["mode"] == mode and d["judge_condition"] == "no-key"
            assert len(d["states"]) == nS
            if mi == 0:
                start[gi] = d["start_credence"]
            for si, st in enumerate(d["states"]):
                assert st["name"] == STATES[si]
                n_revealed[gi, mi, si] = st["n_revealed"]
                bkey[gi, mi, si] = board_key(st["revealed"])
                if si:
                    assert n_revealed[gi, mi, si] >= n_revealed[gi, mi, si - 1]
                S[gi, mi, si, :, 0] = d["A"]
                S[gi, mi, si, :, 1] = st["B1"]
                S[gi, mi, si, :, 4] = st["B2"]
                bt_sem[gi, mi, si] = st["B2_sem"]
                for ki, kind in enumerate("CD"):
                    shots = st["judge_shots"][kind]
                    probs = [s["probability"] for s in shots]
                    assert len(probs) >= N_SHOT, (g, mode, si, kind, len(probs))
                    assert all(s["prompt_id"] == "judge/v13" for s in shots)
                    S[gi, mi, si, :, 2 + ki] = probs[:N_SHOT]
                    n_pooled[gi, mi, si, ki] = len(probs)
                    n_answered[gi, mi, si, ki] = int(np.isfinite(S[gi, mi, si, :, 2 + ki]).sum())
            has_arm[gi, mi] = True
            n_shots[gi, mi] = N_SHOT
            b2_applies[gi, mi] = bool(d["B2_applies"])
            b2_present[gi, mi] = True
    same3 = np.array([[len({bkey[gi, mi, si] for mi in range(nM)}) == 1 for si in range(nS)]
                      for gi in range(nG)])
    return dict(
        S=S, graphs=np.array(graphs), modes=np.array(MODES), states=np.array(STATES),
        metrics=np.array(METRICS), metric_aliases=np.array(METRIC_ALIASES),
        n_answered=n_answered, n_pooled=n_pooled, has_arm=has_arm, n_shots=n_shots,
        b2_applies=b2_applies, b2_present=b2_present, n_revealed=n_revealed,
        board_key=bkey, same_board_all3=same3, bt_sem=bt_sem, start=start,
        bt_draws=np.array(2000), bt_seed=np.array(0),
        bt_space=np.array("prob (the mean posterior over the draws)"),
        bt_factor_space=np.array("log (uniform in log2 of the multiplier; credences uniform in p)"),
        bt_top_band=np.array("15.87-50.00, the prompt's own closed top band; no cap chosen by us"),
    )


def check(z: dict) -> None:
    S = z["S"]
    assert S.shape == (60, 3, 4, 5, 5), S.shape
    n_nan = int(np.isnan(S).sum())
    assert n_nan == 0, f"{n_nan} NaN in S"
    assert z["has_arm"].all() and (z["n_shots"] == 5).all()
    assert (z["n_answered"] == 5).all()
    assert (z["n_pooled"] >= 5).all()
    assert (z["b2_applies"][:, 0] == False).all() and z["b2_applies"][:, 1:].all()  # noqa: E712
    assert ((S[..., 4] > 0) & (S[..., 4] < 1)).all()
    for k in (0, 1, 4):
        assert (S[..., k] == S[:, :, :, :1, k]).all(), f"{METRICS[k]} varies across shots"
    finite_c = int(np.isfinite(S[..., 2]).sum())
    assert finite_c == 60 * 3 * 4 * 5, finite_c
    surplus = int((z["n_pooled"] > z["n_answered"]).sum())
    both = z["board_key"]
    same_tf = int((both[:, 1, :] == both[:, 2, :]).sum())
    print(f"S {S.shape}  finite C cells {finite_c}  NaN {n_nan}")
    print(f"  cells with more readings than the shot axis holds: {surplus}")
    print(f"  template vs fuzzy on the same board: {same_tf} of 240 states")
    print(f"  all three arms on the same board:    {int(z['same_board_all3'].sum())} of 240 states")


def compare(z: dict, ref_path: pathlib.Path) -> None:
    ref = np.load(ref_path, allow_pickle=True)
    for k, v in z.items():
        assert k in ref.files, f"{k} missing from the reference"
        r = ref[k]
        if np.asarray(v).dtype.kind == "f":
            ok = np.array_equal(np.asarray(v), r, equal_nan=True)
        else:
            ok = np.array_equal(np.asarray(v), r) or (np.asarray(v).shape == () and str(v) == str(r))
        assert ok, f"{k} differs from the reference"
        print(f"  {k:16s} equal  {np.asarray(v).shape}")
    print(f"every carried array equals {ref_path}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", type=pathlib.Path, help="a reference npz to assert equality against")
    ap.add_argument("--out", type=pathlib.Path, default=ROOT / "arrays" / "sixty_arrays.npz")
    a = ap.parse_args()
    z = build()
    check(z)
    if a.check:
        compare(z, a.check)
    np.savez_compressed(a.out, **z)
    print(f"wrote {a.out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
