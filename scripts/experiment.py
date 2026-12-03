"""Experiments for the report.  Run: python scripts/experiment.py
Writes results/summary.txt, results/campus_plans.png and results/scaling.png
"""
import math
import os
import sys
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
from cabling import kruskal, prim, parse_network, random_network  # noqa: E402
from cabling.render import save_png  # noqa: E402

OUT = os.path.join(ROOT, "results")
os.makedirs(OUT, exist_ok=True)


def best_time(fn, net, reps=3):
    best = float("inf")
    for _ in range(reps):
        t0 = time.perf_counter()
        fn(net)
        best = min(best, time.perf_counter() - t0)
    return best * 1000


def run(label, configs):
    lines = [label,
             "      V        E |  Kruskal ms   Prim ms | Kruskal examined (% of E) | MST cost | saved vs all cables"]
    pts = []
    for v, extra in configs:
        net = random_network(v, extra, seed=v)
        e = len(net.cables)
        tk, tp = best_time(kruskal, net), best_time(prim, net)
        k, p = kruskal(net), prim(net)
        assert k.total == p.total
        lines.append("%7d %8d | %11.2f %9.2f | %12d (%5.1f%%)       | %8d | %5.1f%%" % (
            v, e, tk, tp, k.examined, 100 * k.examined / e, k.total, 100 * (1 - k.total / net.total_cost())))
        pts.append((v, e, tk, tp))
    return lines, pts


def main():
    with open(os.path.join(ROOT, "examples", "campus.txt"), encoding="utf-8") as f:
        campus = parse_network(f.read())
    save_png(campus, [kruskal(campus), prim(campus, "A")], os.path.join(OUT, "campus_plans.png"))

    sparse_cfg = [(v, 2 * v) for v in (100, 200, 400, 800, 1600, 3200)]
    dense_cfg = [(v, v * (v - 1) // 8) for v in (50, 100, 200, 300, 400, 600)]
    l1, sparse = run("Sparse networks (E about 3V)", sparse_cfg)
    l2, dense = run("Dense networks (E about V^2/8)", dense_cfg)
    lines = l1 + [""] + l2
    with open(os.path.join(OUT, "summary.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))

    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    for ax, pts, title in ((axes[0], sparse, "Sparse (E about 3V)"), (axes[1], dense, "Dense (E about V²/8)")):
        es = [p[1] for p in pts]
        ax.plot(es, [p[2] for p in pts], "o-", label="Kruskal", color="#2a9d8f")
        ax.plot(es, [p[3] for p in pts], "s-", label="Prim (heap)", color="#e76f51")
        ax.set_xlabel("number of possible cables E")
        ax.set_ylabel("time (ms)")
        ax.set_title(title)
        ax.grid(alpha=0.3)
        ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "scaling.png"), dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
