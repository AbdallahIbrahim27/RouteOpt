"""Turn results.csv into summary tables, hypothesis decisions and plots.

Every number and plotted value is computed here from the raw file; nothing is typed in by hand.
"""
import argparse
import csv
import json
import random
import statistics as st
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
ALGS = ["brute-force", "held-karp", "mst-double-tree", "nearest-neighbor"]
NAME = {"brute-force": "Brute force", "held-karp": "Held–Karp", "mst-double-tree": "MST double-tree",
        "nearest-neighbor": "Nearest neighbor"}
COLOR = dict(zip(ALGS, ["#257de0", "#f47230", "#00b894", "#6a4ce2"]))
MARK = dict(zip(ALGS, ["o", "s", "^", "D"]))
METRIC = ["uniform", "clustered", "grid"]
INK, MUTED = "#191919", "#666666"


def quartiles(v):
    q = np.percentile(v, [25, 50, 75])
    return float(q[1]), float(q[0]), float(q[2])


def bootstrap(groups, stat, reps=4000):
    """95% percentile interval; whole instances are resampled within each group."""
    rng = random.Random(612)
    vals = [stat([rng.choices(g, k=len(g)) for g in groups]) for _ in range(reps)]
    return [float(x) for x in np.percentile(vals, [2.5, 97.5])]


def load(path):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    for r in rows:
        r["n"] = int(r["n"])
        r["M"] = int(r["M"]) if r["M"] else None
        for k in ("cost", "runtime_ms", "peak_rss_kb", "peak_rss_before_kb", "aux_bytes", "mst_weight"):
            r[k] = float(r[k]) if r[k] else None
    return rows


def per_instance(rows):
    """One record per (instance, algorithm, block): repeats are reduced to their median."""
    groups = defaultdict(list)
    for r in rows:
        if r["status"] == "ok":
            groups[r["block"], r["instance"], r["algorithm"]].append(r)
    out = []
    for (block, inst, alg), g in groups.items():
        if len({r["tour"] for r in g}) != 1:
            raise SystemExit(f"{inst} {alg}: repeated runs returned different tours")
        out.append({"block": block, "instance": inst, "algorithm": alg, "family": g[0]["family"], "n": g[0]["n"],
                    "M": g[0]["M"], "cost": g[0]["cost"], "mst": g[0]["mst_weight"], "aux": g[0]["aux_bytes"],
                    "metric": g[0]["is_metric"] == "True", "repeats": len(g),
                    "ms": st.median(r["runtime_ms"] for r in g), "rss": st.median(r["peak_rss_kb"] for r in g),
                    "rss_before": st.median(r["peak_rss_before_kb"] for r in g)})
    opt = {r["instance"]: r["cost"] for r in out if r["algorithm"] == "held-karp"}
    lower = {r["instance"]: r["mst"] for r in out if r["algorithm"] == "mst-double-tree"}
    for r in out:
        o, lb = opt.get(r["instance"]), lower.get(r["instance"])
        r["opt"], r["lb"] = o, lb
        r["ratio"] = r["cost"] / o if o else None
        r["gap"] = 100 * (r["cost"] - o) / o if o else None
        r["lb_ratio"] = r["cost"] / lb if lb else None
    return out


def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows([[f"{x:.6g}" if isinstance(x, float) else x for x in r] for r in rows])


def table(header, rows):
    s = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    return "\n".join(s + ["| " + " | ".join(map(str, r)) + " |" for r in rows]) + "\n"


def f3(x):
    return f"{x:.3g}" if abs(x) < 100 else f"{x:,.0f}"


def checks(rows, recs):
    """Validation facts. Raises if a theorem or oracle check fails."""
    ok = [r for r in rows if r["status"] == "ok"]
    bf = {r["instance"]: r["cost"] for r in recs if r["algorithm"] == "brute-force"}
    # Two blocks share some instances, so everything is counted once per instance.
    unique = {(r["instance"], r["algorithm"]): r for r in recs}.values()
    pairs = [(bf[r["instance"]], r["cost"]) for r in unique if r["algorithm"] == "held-karp" and r["instance"] in bf]
    worst = max(abs(a - b) / a for a, b in pairs)
    bound = [r for r in unique if r["algorithm"] == "mst-double-tree" and r["metric"]]
    with_opt = [r for r in bound if r["opt"]]
    c = {"runs": len(rows), "runs_ok": len(ok), "all_tours_valid": all(r["tour_valid"] == "True" for r in ok),
         "oracle_instances": len(pairs), "oracle_max_relative_difference": worst,
         "metric_instances_with_optimum": len(with_opt),
         "max_ratio_metric_mst": max(r["ratio"] for r in with_opt),
         "max_cost_over_mst_weight_metric": max(r["cost"] / r["mst"] for r in bound),
         "mst_lower_bound_violations": sum(r["mst"] > r["opt"] * (1 + 1e-9) for r in with_opt)}
    assert c["all_tours_valid"] and worst < 1e-9, "oracle or tour check failed"
    assert c["max_cost_over_mst_weight_metric"] <= 2 + 1e-9 and not c["mst_lower_bound_violations"], "theorem check failed"
    return c


def hypotheses(recs):
    h = {}
    # H1: 20 instance values per solver at n = 10 and n = 11
    res = {}
    for n in (10, 11):
        by = {a: {r["instance"]: r["ms"] for r in recs if r["block"] == "scaling" and r["n"] == n and r["algorithm"] == a}
              for a in ALGS[:2]}
        pairs = [(by["brute-force"][i], by["held-karp"][i]) for i in by["held-karp"]]
        med = [st.median(p[k] for p in pairs) for k in (0, 1)]
        res[n] = {"brute_force_ms": med[0], "held_karp_ms": med[1], "speedup": med[0] / med[1], "instances": len(pairs),
                  "speedup_ci95": bootstrap([pairs], lambda g: st.median(p[0] for p in g[0]) / st.median(p[1] for p in g[0])),
                  "held_karp_faster_on": sum(b > k for b, k in pairs)}
    h["H1"] = {"supported": all(v["held_karp_ms"] < v["brute_force_ms"] for v in res.values()), "by_n": res}

    q = [r for r in recs if r["block"] == "quality"]
    ratio = [[r["ratio"] for r in q if r["algorithm"] == "mst-double-tree" and r["family"] == f] for f in METRIC]
    med = {f: st.median(v) for f, v in zip(METRIC, ratio)}
    h["H2"] = {"supported": max(med.values()) <= 1.5, "median_ratio": med, "instances_per_family": len(ratio[0]),
               "ci95": {f: bootstrap([v], lambda g: st.median(g[0])) for f, v in zip(METRIC, ratio)},
               "max_ratio": {f: max(v) for f, v in zip(METRIC, ratio)}}

    gap = [[r["gap"] for r in q if r["algorithm"] == "nearest-neighbor" and r["family"] == f] for f in METRIC]
    med = {f: st.median(v) for f, v in zip(METRIC, gap)}

    def spread(g):
        m = [st.median(v) for v in g]
        return max(m) - min(m)
    h["H3"] = {"supported": spread(gap) >= 5, "median_gap_percent": med, "largest_difference_points": spread(gap),
               "ci95_largest_difference": bootstrap(gap, spread),
               "ci95": {f: bootstrap([v], lambda g: st.median(g[0])) for f, v in zip(METRIC, gap)}}

    adv = [r for r in recs if r["family"] == "adversarial" and r["algorithm"] == "mst-double-tree"]
    med = {n: {m: st.median(r["ratio"] for r in adv if r["n"] == n and r["M"] == m)
               for m in sorted({r["M"] for r in adv})} for n in sorted({r["n"] for r in adv})}
    fine = all(all(v > 2 for m, v in d.items() if m >= 5) and
               all(a < b for a, b in zip(list(d.values()), list(d.values())[1:])) for d in med.values())
    h["H4"] = {"supported": fine, "median_ratio_by_n_and_M": med}
    return h


# ---------------------------------------------------------------- plots
def style():
    plt.rcParams.update({"font.size": 9.5, "axes.edgecolor": "#bbbbbb", "axes.labelcolor": INK, "text.color": INK,
                         "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": .7, "axes.axisbelow": True,
                         "axes.titlesize": 10.5, "axes.titlelocation": "left", "legend.frameon": False,
                         "figure.dpi": 100, "savefig.dpi": 200, "lines.linewidth": 1.8})


def save(fig, out, name):
    fig.savefig(out / f"{name}.png", bbox_inches="tight")
    plt.close(fig)


def line(ax, recs, alg, key, x="n", scale=1.0, **kw):
    xs = sorted({r[x] for r in recs if r["algorithm"] == alg and r[key] is not None})
    if not xs:
        return
    q = [quartiles([r[key] * scale for r in recs if r["algorithm"] == alg and r[x] == v and r[key] is not None]) for v in xs]
    m, lo, hi = map(np.array, zip(*q))
    ax.errorbar(xs, m, yerr=[m - lo, hi - m], color=COLOR[alg], marker=MARK[alg], ms=5, capsize=2.5,
                elinewidth=1, label=NAME[alg], **kw)


def log_n(ax, ticks):
    ax.set_xscale("log")
    ax.set_xticks(ticks, [str(t) for t in ticks])
    ax.minorticks_off()
    ax.set_xlabel("Number of cities n (log scale)")


def strips(ax, groups, colors, labels):
    """All instance values as dots, with median and interquartile range on top."""
    rng = random.Random(1)
    for i, (v, c) in enumerate(zip(groups, colors)):
        ax.scatter([i + rng.uniform(-.17, .17) for _ in v], v, s=11, color=c, alpha=.4, linewidths=0)
        m, lo, hi = quartiles(v)
        ax.errorbar(i, m, yerr=[[m - lo], [hi - m]], fmt="_", color=INK, ms=20, mew=2, capsize=4, elinewidth=1.4)
        ax.annotate(f"{m:.3g}", (i, m), (15, 0), textcoords="offset points", va="center", fontsize=9)
    ax.set_xticks(range(len(labels)), labels)
    ax.set_xlim(-.5, len(labels) - .35)
    ax.grid(axis="x", visible=False)


def plots(recs, out):
    style()
    out.mkdir(parents=True, exist_ok=True)
    scal = [r for r in recs if r["block"] == "scaling"]
    ticks = [5, 10, 20, 50, 100, 200, 500]
    note = "median, bars = interquartile range over instances"

    fig, ax = plt.subplots(figsize=(6.6, 3.7))
    for a in ALGS:
        line(ax, scal, a, "ms")
    ax.set_yscale("log"); log_n(ax, ticks); ax.set_ylabel("Runtime per call (ms, log scale)")
    ax.set_title(f"Runtime against n, all four families\n({note})"); ax.legend()
    save(fig, out, "runtime_vs_n")

    fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.5))
    for a in ALGS:
        line(axes[0], scal, a, "rss", scale=1 / 1024)
        line(axes[1], scal, a, "aux", scale=1 / 1024)
    ns = np.array(ticks)
    axes[1].plot(ns, 8 * ns**2 / 1024, color=MUTED, ls="--", lw=1.3, label="Distance matrix")
    for ax, t, y in zip(axes, ["Measured peak memory of the process", "Calculated solver arrays"],
                        ["Peak working set (MiB)", "Main arrays (KiB, log scale)"]):
        log_n(ax, ticks); ax.set_title(t); ax.set_ylabel(y)
    axes[1].set_yscale("log"); axes[0].set_ylim(0, axes[0].get_ylim()[1] * 1.08); axes[1].legend(fontsize=8)
    fig.tight_layout()
    save(fig, out, "memory_vs_n")

    met = [r for r in scal if r["metric"]]
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.5))
    for a in ALGS[2:]:
        line(axes[0], [r for r in met if r["opt"]], a, "ratio")
        line(axes[1], [r for r in met if not r["opt"]], a, "lb_ratio")
    axes[0].axhline(1, color=MUTED, ls="--", lw=1)
    axes[0].set_xlabel("Number of cities n"); axes[0].set_ylabel("Cost / optimum")
    axes[0].set_title("Optimum known (Held–Karp)"); axes[0].legend(loc="upper left")
    log_n(axes[1], [t for t in ticks if t >= 20]); axes[1].set_ylabel("Cost / MST lower bound")
    axes[1].set_title("Optimum unknown: ratio to a lower bound"); axes[1].legend(loc="best")
    fig.suptitle(f"Solution quality on metric instances ({note})", x=.01, ha="left", fontsize=10.5)
    fig.tight_layout()
    save(fig, out, "quality_vs_n")

    q = [r for r in recs if r["block"] == "quality"]
    pick = lambda alg, key: [[r[key] for r in q if r["algorithm"] == alg and r["family"] == f] for f in METRIC]  # noqa: E731
    sizes = ", ".join(str(n) for n in sorted({r["n"] for r in q}))
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.6), sharey=True)
    for ax, a in zip(axes, ALGS[2:]):
        g = pick(a, "ratio")
        strips(ax, g, [COLOR[a]] * 3, [f"{f}\n(N={len(v)})" for f, v in zip(METRIC, g)])
        ax.set_title(NAME[a]); ax.axhline(1, color=MUTED, ls="--", lw=1)
    axes[0].axhline(1.5, color=INK, ls=":", lw=1.2)
    axes[0].annotate("H2 limit 1.5", (2.6, 1.5), (0, 3), textcoords="offset points", fontsize=8, ha="right")
    axes[0].set_ylabel("Approximation ratio (cost / optimum)")
    fig.suptitle(f"Ratio by input family, n = {sizes} (dots = instances, black = median and IQR)", x=.01, ha="left", fontsize=10.5)
    fig.tight_layout()
    save(fig, out, "ratio_by_family")

    fig, axes = plt.subplots(1, 3, figsize=(8.8, 3.1), sharey=True)
    for ax, f in zip(axes, METRIC):
        for a in ALGS[2:]:
            line(ax, [r for r in q if r["family"] == f], a, "gap")
        ax.set_title(f); ax.set_xlabel("Number of cities n"); ax.set_xticks(sorted({r["n"] for r in q}))
    axes[0].set_ylabel("Optimality gap (%)"); axes[0].legend(fontsize=8)
    fig.suptitle(f"Gap by family and size ({note})", x=.01, ha="left", fontsize=10.5)
    fig.tight_layout()
    save(fig, out, "gap_by_family_and_n")

    adv = [r for r in recs if r["family"] == "adversarial"]
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.6))
    small = [r for r in scal if r["algorithm"] == "mst-double-tree" and r["opt"] and r["n"] >= 9]
    groups = [[r["ratio"] for r in small if r["metric"]], [r["ratio"] for r in small if not r["metric"]]]
    strips(axes[0], groups, [COLOR["mst-double-tree"]] * 2,
           [f"metric families\n(N={len(groups[0])})", f"random non-metric\n(N={len(groups[1])})"])
    axes[0].set_title("Random inputs, n ≥ 9"); axes[0].set_ylabel("MST double-tree cost / optimum")
    ns = sorted({r["n"] for r in adv})
    n = ns[len(ns) // 2]
    for a in ALGS[2:]:
        line(axes[1], [r for r in adv if r["n"] == n], a, "ratio", x="M")
    axes[1].set_xscale("log"); axes[1].set_yscale("log")
    ms = sorted({r["M"] for r in adv})
    axes[1].set_xticks(ms, [str(m) for m in ms]); axes[1].set_yticks([1, 2, 5, 10, 20, 50], ["1", "2", "5", "10", "20", "50"])
    axes[1].minorticks_off()
    axes[1].set_xlabel("Expensive edge weight M (log scale)"); axes[1].set_ylabel("Cost / optimum (log scale)")
    axes[1].set_title(f"Adversarial star, n = {n}")
    for ax in axes:
        ax.axhline(2, color=INK, ls=":", lw=1.2)
    axes[1].annotate("metric bound 2", (ms[-1], 2), (0, 3), textcoords="offset points", fontsize=8, ha="right")
    axes[1].legend(fontsize=8, loc="upper left")
    fig.tight_layout()
    save(fig, out, "metric_vs_nonmetric")


# ---------------------------------------------------------------- text output
def evidence(rows, recs, chk, h, env, profile):
    scal = [r for r in recs if r["block"] == "scaling"]
    L = ["# Experimental evidence (generated file, do not edit)\n",
         f"Profile `{profile}`, {chk['runs']} runs, started {env['started']}, {env['elapsed_seconds']} s.\n",
         "Produced by `benchmarks/analyze_results.py` from the raw CSV. "
         "Values are medians of instance values [first quartile, third quartile].\n", "## Run status\n"]
    cnt = defaultdict(int)
    for r in rows:
        cnt[r["algorithm"], r["n"] if r["status"] != "ok" else "all other", r["status"], r["error"]] += 1
    L.append(table(["Algorithm", "n", "Status", "Reason", "Runs"],
                   [[NAME[a], n, s, e or "–", c] for (a, n, s, e), c in sorted(cnt.items(), key=str)]))
    L += ["## Validation\n", table(["Check", "Value"], [[k, v] for k, v in chk.items()])]

    L.append("## Runtime (µs per call)\n")
    ns = sorted({r["n"] for r in scal})
    csv_rows, body = [], []
    for n in ns:
        line_ = [n]
        for a in ALGS:
            v = [1000 * r["ms"] for r in scal if r["algorithm"] == a and r["n"] == n]
            line_.append("{} [{}, {}]".format(*map(f3, quartiles(v))) if v else "–")
        body.append(line_)
    L.append(table(["n"] + [NAME[a] for a in ALGS], body))
    for f in sorted({r["family"] for r in recs}):
        for a in ALGS:
            for n in sorted({r["n"] for r in recs}):
                g = [r for r in recs if r["block"] in ("scaling", "adversarial") and (r["family"], r["algorithm"], r["n"]) == (f, a, n)]
                if g:
                    csv_rows.append([f, a, n, len(g), g[0]["repeats"], *quartiles([r["ms"] for r in g]),
                                     *quartiles([r["rss"] for r in g]), st.median(r["rss_before"] for r in g), g[0]["aux"], 8 * n * n])
    runtime = (["family", "algorithm", "n", "instances", "repeats", "runtime_ms_median", "runtime_ms_q1", "runtime_ms_q3",
                "peak_rss_kb_median", "peak_rss_kb_q1", "peak_rss_kb_q3", "peak_rss_before_kb_median", "aux_bytes",
                "matrix_bytes"], csv_rows)

    L.append("## Growth compared with theory\n")
    med = lambda a, n: st.median([r["ms"] for r in scal if r["algorithm"] == a and r["n"] == n])  # noqa: E731
    size = {a: sorted({r["n"] for r in scal if r["algorithm"] == a}) for a in ALGS}
    fact = lambda n: float(np.prod(np.arange(1, n + 1, dtype=float)))  # noqa: E731
    law = {"brute-force": ("n!", fact), "held-karp": ("n² 2ⁿ", lambda n: n * n * 2.0**n),
           "mst-double-tree": ("n²", lambda n: n * n), "nearest-neighbor": ("n²", lambda n: n * n)}
    g = [[NAME[a], f"{n1} → {n2}", f"{med(a, n2) / med(a, n1):.3g}×", f"{law[a][1](n2) / law[a][1](n1):.3g}× ({law[a][0]})"]
         for a in ALGS for n1, n2 in zip(size[a], size[a][1:]) if n1 >= 9]
    L.append(table(["Algorithm", "Step in n", "Measured growth", "Growth of the bound"], g))

    L.append("## Memory\n")
    body = []
    for a in ALGS:
        for n in size[a]:
            if n in (size[a][0], 10, 14, 16, size[a][-1]):
                s = [r for r in scal if r["algorithm"] == a and r["n"] == n]
                body.append([NAME[a], n, f"{st.median(r['rss'] for r in s) / 1024:.2f}",
                             f"{st.median(r['rss_before'] for r in s) / 1024:.2f}", f"{s[0]['aux'] / 1024:,.2f}", f"{8 * n * n / 1024:,.2f}"])
    L.append(table(["Algorithm", "n", "Peak process (MiB)", "Peak before solver (MiB)", "Solver arrays, calculated (KiB)", "Matrix (KiB)"], body))

    L.append("## Quality with known optimum (quality block)\n")
    q = [r for r in recs if r["block"] == "quality"]
    body, qcsv = [], []
    for f in METRIC:
        for a in ALGS[2:]:
            v = [r for r in q if r["family"] == f and r["algorithm"] == a]
            ra, ga = quartiles([r["ratio"] for r in v]), quartiles([r["gap"] for r in v])
            body.append([f, NAME[a], len(v), "{:.3f} [{:.3f}, {:.3f}]".format(*ra), "{:.1f} [{:.1f}, {:.1f}]".format(*ga),
                         f"{max(r['ratio'] for r in v):.3f}", f"{sum(r['gap'] < 1e-6 for r in v)}"])
    L.append(table(["Family", "Algorithm", "N", "Ratio", "Gap (%)", "Worst ratio", "Optimal tours found"], body))
    both = defaultdict(dict)
    for r in q:
        both[r["family"], r["instance"]][r["algorithm"]] = r["cost"]
    body = []
    for f in METRIC:
        d = [v["mst-double-tree"] - v["nearest-neighbor"] for (ff, _), v in both.items() if ff == f]
        body.append([f, sum(x > 1e-9 for x in d), sum(x < -1e-9 for x in d), sum(abs(x) <= 1e-9 for x in d)])
    L.append("Which method was cheaper on the same instance (descriptive, not a registered hypothesis):\n")
    L.append(table(["Family", "Nearest neighbor", "MST double-tree", "Equal"], body))

    L.append("## Exploratory description (post hoc, no hypothesis tested)\n")
    body = []
    for f in METRIC:
        v = [r for r in q if r["family"] == f]
        slack = quartiles([r["opt"] / r["lb"] for r in v if r["algorithm"] == "mst-double-tree"])
        gaps = [f"{st.median(r['gap'] for r in v if r['algorithm'] == 'nearest-neighbor' and r['n'] == n):.1f}"
                for n in sorted({r["n"] for r in v})]
        body.append([f, "{:.2f} [{:.2f}, {:.2f}]".format(*slack), *gaps])
    L.append(table(["Family", "OPT / MST weight"] + [f"NN median gap (%), n = {n}" for n in sorted({r["n"] for r in q})], body))
    runs = defaultdict(list)
    for r in rows:
        if r["status"] == "ok" and r["block"] == "scaling":
            runs[r["algorithm"], r["instance"]].append(r["runtime_ms"])
    noise = {a: st.median((max(v) - min(v)) / st.median(v) for (b, _), v in runs.items() if b == a) for a in ALGS}
    noise_text = "Timing noise, (max - min) / median of the repeats, median over instances: " + \
        ", ".join(f"{NAME[a]} {100 * x:.0f}%" for a, x in noise.items()) + ".\n"

    L[L.index("## Runtime (µs per call)\n"):L.index("## Runtime (µs per call)\n")] = [noise_text]
    L.append("## Quality with unknown optimum: ratio to the MST lower bound\n")
    L.append("MST ≤ OPT, so these values overstate the true ratio. They are not optimality gaps.\n")
    body = [[n, f, *["{:.3f} [{:.3f}, {:.3f}]".format(*quartiles([r["lb_ratio"] for r in scal if (r["n"], r["family"], r["algorithm"]) == (n, f, a)]))
                     for a in ALGS[2:]]] for n in ns for f in METRIC if n > max(size["held-karp"])]
    L.append(table(["n", "Family", "MST double-tree", "Nearest neighbor"], body))

    L.append("## Non-metric inputs\n")
    body = []
    for n in sorted({r["n"] for r in scal if r["family"] == "nonmetric" and r["opt"]}):
        cells = [quartiles([r["ratio"] for r in scal if (r["n"], r["family"], r["algorithm"]) == (n, "nonmetric", a)]) for a in ALGS[2:]]
        body.append([n, *["{:.2f} [{:.2f}, {:.2f}]".format(*c) for c in cells]])
    v = [r["ratio"] for r in scal if r["family"] == "nonmetric" and r["algorithm"] == "mst-double-tree" and r["opt"]]
    L.append(f"Random non-metric matrices: the double-tree ratio exceeded 2 on {sum(x > 2 for x in v)} of {len(v)} "
             f"instances (maximum {max(v):.2f}). Ratio to the optimum:\n")
    L.append(table(["n", "MST double-tree", "Nearest neighbor"], body))
    adv = [r for r in recs if r["family"] == "adversarial"]
    ms = sorted({r["M"] for r in adv})
    body = [[n, NAME[a], *[f"{st.median(r['ratio'] for r in adv if (r['n'], r['algorithm'], r['M']) == (n, a, m)):.2f}" for m in ms]]
            for n in sorted({r["n"] for r in adv}) for a in ALGS[2:]]
    L.append("Adversarial star, median ratio to the optimum:\n")
    L.append(table(["n", "Algorithm"] + [f"M = {m}" for m in ms], body))

    L.append("## Registered hypotheses\n")
    ci = lambda c, d: f"[{c[0]:.{d}f}, {c[1]:.{d}f}]"  # noqa: E731
    v = lambda k: "supported" if h[k]["supported"] else "**refuted**"  # noqa: E731
    b = h["H1"]["by_n"]
    body = [["H1", v("H1"), "; ".join(f"n={n}: brute force {f3(x['brute_force_ms'])} ms, Held–Karp {f3(x['held_karp_ms'])} ms, "
                                      f"speed-up {x['speedup']:.1f}× {ci(x['speedup_ci95'], 1)}" for n, x in b.items())],
            ["H2", v("H2"), "median ratio " + "; ".join(f"{f} {m:.3f} {ci(h['H2']['ci95'][f], 3)}" for f, m in h["H2"]["median_ratio"].items())],
            ["H3", v("H3"), "median gap " + "; ".join(f"{f} {m:.1f}% {ci(h['H3']['ci95'][f], 1)}" for f, m in h["H3"]["median_gap_percent"].items())
             + f"; largest difference {h['H3']['largest_difference_points']:.1f} points {ci(h['H3']['ci95_largest_difference'], 1)}"],
            ["H4", v("H4"), "median ratio at the largest M: " + "; ".join(f"n={n}: {list(d.values())[-1]:.1f}" for n, d in h["H4"]["median_ratio_by_n_and_M"].items())]]
    L.append(table(["Hypothesis", "Decision", "Evidence [95% bootstrap interval]"], body))
    for r in recs:
        if r["algorithm"] in ALGS[2:]:
            qcsv.append([r["block"], r["family"], r["n"], r["M"] or "", r["instance"], r["algorithm"], r["cost"],
                         r["opt"] or "", r["ratio"] or "", "" if r["gap"] is None else r["gap"], r["lb"], r["lb_ratio"]])
    quality = (["block", "family", "n", "M", "instance", "algorithm", "cost", "optimum", "ratio", "gap_percent",
                "mst_lower_bound", "ratio_to_lower_bound"], sorted(qcsv, key=str))
    return "\n".join(L), runtime, quality


def analyse(profile):
    full = profile == "full"
    raw = ROOT / ("data/raw" if full else "data/smoke")
    out = ROOT / "data/processed" if full else raw
    rows = load(raw / "results.csv")
    env = json.loads((raw / "environment.json").read_text())
    recs = per_instance(rows)
    chk, h = checks(rows, recs), hypotheses(recs)
    text, runtime, quality = evidence(rows, recs, chk, h, env, profile)
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / "runtime_memory_summary.csv", *runtime)
    write_csv(out / "quality_by_instance.csv", *quality)
    (out / "hypotheses.json").write_text(json.dumps({"validation": chk, **h}, indent=1) + "\n", newline="\n")
    (ROOT / "docs/experimental_results.md" if full else raw / "experimental_results.md").write_text(text, encoding="utf-8", newline="\n")
    plots(recs, ROOT / "plots" if full else raw / "plots")
    print(json.dumps(chk, indent=1))
    print({k: v["supported"] for k, v in h.items()})


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--profile", default="smoke", choices=["smoke", "full"])
    analyse(p.parse_args().profile)
