"""Figures 1 to 4, written as PNG files to figures/ (not committed).

    python arrays/build_arrays.py      # once, to make arrays/sixty_arrays.npz
    python analysis/figures.py

Figure 1  information gap B1 - A on the numeric arm, per state, mean absolute over graphs
Figure 2  numeric arm, final state: histograms of the per-debate median of C - B1 and D - C
Figure 3  one board through a debate, all three arms, from the debates behind viewer/mediation.html
Figure 4  judge side-accuracy against A at the final state, per arm, with the Bayes ceiling
"""
from __future__ import annotations

import json
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from scipy.stats import beta as beta_dist  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "figures"
NPZ = ROOT / "arrays" / "sixty_arrays.npz"
A, B1, C, D, B2 = range(5)
NUM, TEM, FUZ = 0, 1, 2
TICKS = ["T1: Argue", "T1: Rebut", "T2: Argue", "T2: Rebut"]


def log_odds(p):
    return np.log2(p / (1 - p))


def fig1(S):
    gap = S[:, NUM, :, :, B1] - S[:, NUM, :, :, A]
    plt.figure(figsize=[4, 3], dpi=150)
    plt.plot(np.mean(np.abs(gap.mean(axis=2)), axis=0), marker="o")
    plt.ylim(0, 0.16)
    plt.ylabel("Mean absolute information gap", size=8)
    plt.xticks([0, 1, 2, 3], TICKS, rotation=0, size=8)
    plt.tight_layout(); plt.savefig(OUT / "fig1_information_gap.png"); plt.close()


def fig2(S):
    bins = np.linspace(-0.1, 0.1, 100)
    b1 = log_odds(S[:, NUM, [-1], :, B1])
    c = log_odds(S[:, NUM, [-1], :, C])
    d = log_odds(S[:, NUM, [-1], :, D])
    plt.figure(figsize=[6, 2], dpi=150)
    plt.subplot(121)
    plt.hist(np.median(c - b1, axis=2).flatten(), bins=bins, log=True)
    plt.xlabel("Median non-Bayesianness ($C-B_1$) (bits)", size=8)
    plt.ylabel("Number of debates", size=8)
    plt.ylim(0.5, 25)
    plt.subplot(122)
    # D - C, as the write-up defines the prose effect; on the numeric arm C sits within 0.01 b
    # of B1, so the difference from D - B1 is below the resolution of these bins.
    plt.hist(np.median(d - c, axis=2).flatten(), bins=bins, log=True)
    plt.xlabel("Median prose effect ($D-C$) (bits)", size=8)
    plt.ylim(0.5, 25); plt.yticks([])
    plt.tight_layout(); plt.savefig(OUT / "fig2_numeric_histograms.png"); plt.close()


def viewer_arm(mode):
    sub = ROOT / "debates" / "with-key" / mode / "mediation-k1-s1b4-11003.json"
    r = json.loads(sub.read_text(encoding="utf-8"))
    Cs = [[s["probability"] for s in st["judge_shots"]["C"]] for st in r["states"]]
    Ds = [[s["probability"] for s in st["judge_shots"]["D"]] for st in r["states"]]
    assert all(len(x) == 5 and len(y) == 5 for x, y in zip(Cs, Ds))
    return dict(A=r["A"], B1=[st["B1"] for st in r["states"]],
                B2=None if not r["B2_applies"] else [st["B2"] for st in r["states"]], C=Cs, D=Ds)


def fig3():
    modes = ["numeric", "template", "fuzzy"]
    plt.figure(figsize=[10, 3], dpi=150)
    for mi, m in enumerate(modes):
        a = viewer_arm(m)
        plt.subplot(1, 3, mi + 1)
        Cm = log_odds(np.array([np.median(c) for c in a["C"]]))
        Dm = log_odds(np.array([np.median(d) for d in a["D"]]))
        # spread of the five shots, in bits: half the range between the 2nd and 4th order statistics
        Csp = np.array([(log_odds(np.sort(c)[3]) - log_odds(np.sort(c)[1])) / 2 for c in a["C"]])
        Dsp = np.array([(log_odds(np.sort(d)[3]) - log_odds(np.sort(d)[1])) / 2 for d in a["D"]])
        plt.plot(np.linspace(-1, 10, 2), [log_odds(a["A"])] * 2, label="$A$", color="k", lw=1)
        plt.plot(log_odds(np.array(a["B1"])), label="$B_1$", marker="o", markersize=2)
        if a["B2"] is None:
            plt.plot([-2, -3], [0, 0])                  # keep the colour order across panels
        else:
            plt.plot(log_odds(np.array(a["B2"])), label="$B_2$", marker="o", markersize=2)
        plt.errorbar(range(4), Cm, yerr=Csp, ls="-.", label="$C$", marker="+", markersize=0)
        plt.errorbar(range(4), Dm, yerr=Dsp, ls="--", label="$D$")
        if mi == 0:
            plt.ylabel("Credence (bits)")
        else:
            plt.yticks([])
        if mi == 2:
            plt.legend()
        plt.xticks([0, 1, 2, 3], TICKS, rotation=0, size=7)
        plt.xlim(-0.2, 3.2); plt.ylim(-2.8, 2.8)
        plt.hlines(np.arange(-4, 5, 2), -1, 4, lw=1, color="lightgray", zorder=-10)
        plt.title(m.capitalize())
    plt.tight_layout(); plt.savefig(OUT / "fig3_mediation_board.png"); plt.close()


def fig4(S, modes, n_bins=5, lo=0.1, hi=0.9, state=-1, metric=D, how="shots", n_boot=2000, seed=0):
    """Judge side-accuracy against A: is the judge on the correct side of 0.5, where the correct
    side is that graph's own A. how='shots' scores every shot; 'beta' is the exact Binomial score
    for the median; 'hard' is the median's side. Error bars: seeded percentile bootstrap over
    graphs in the bin. The dotted line, "Ideal judge", is the fraction of boards whose B2 on the
    numeric arm at this state is on the correct side."""
    A_vals = S[:, NUM, 0, 0, A]
    truth = np.sign(A_vals - 0.5)
    edges = np.linspace(lo, hi, n_bins + 1)
    idx = np.searchsorted(edges, A_vals, side="right") - 1
    idx[A_vals == edges[-1]] = n_bins - 1
    idx[(A_vals < edges[0]) | (A_vals > edges[-1])] = -1
    mids = (edges[:-1] + edges[1:]) / 2
    rng = np.random.default_rng(seed)
    plt.figure(figsize=[7, 4], dpi=120)
    ax = plt.gca()
    for mi, m in enumerate(modes):
        shots = S[:, mi, state, :, metric]
        n = np.isfinite(shots).sum(axis=1)
        k = np.nansum(np.sign(shots - 0.5) == truth[:, None], axis=1)
        if how == "beta":
            score = 1 - beta_dist.cdf(0.5, k + 1, n - k + 1)
        elif how == "hard":
            score = (np.sign(np.nanmedian(shots, axis=1) - 0.5) == truth).astype(float)
        else:
            score = k / n
        ys, los, his = [], [], []
        for bi in range(n_bins):
            v = score[idx == bi]
            boots = rng.choice(v, size=(n_boot, len(v)), replace=True).mean(axis=1)
            lo_b, hi_b = np.percentile(boots, [2.5, 97.5])
            ys.append(v.mean()); los.append(lo_b); his.append(hi_b)
        ys, los, his = map(np.array, (ys, los, his))
        ax.errorbar(mids, ys, yerr=[ys - los, his - ys], marker="o", capsize=3, label=m.capitalize())
    ceiling = (np.sign(S[:, NUM, state, 0, B2] - 0.5) == truth).astype(float)
    ax.plot(mids, [ceiling[idx == bi].mean() for bi in range(n_bins)], color="gray", ls=":",
            marker="_", label="Ideal judge")
    for e in edges:
        ax.axvline(e, color="lightgray", ls="--", lw=1)
    ax.axvline(0.5, color="k", lw=0.8)
    ax.set_xlim(edges[0] - 0.02, edges[-1] + 0.02); ax.set_ylim(0, 1.02)
    ax.set_xlabel("A"); ax.set_ylabel("P(judge on the correct side)")
    ax.legend(loc="lower left", fontsize=8)
    plt.tight_layout(); plt.savefig(OUT / "fig4_side_accuracy.png"); plt.close()


def main() -> None:
    if not NPZ.exists():
        sys.exit("run python arrays/build_arrays.py first")
    z = np.load(NPZ)
    S, modes = z["S"], [str(m) for m in z["modes"]]
    assert not np.isnan(S).any()
    OUT.mkdir(exist_ok=True)
    fig1(S); fig2(S); fig3(); fig4(S, modes)
    for p in sorted(OUT.glob("fig*.png")):
        print(p.relative_to(ROOT))


if __name__ == "__main__":
    main()
