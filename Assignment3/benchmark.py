"""benchmark.py - Part C timing experiments.

Run:  python benchmark.py
Produces (in the current folder):
    results_scaling.csv, results_cutoff.csv, results_lomuto_dups.csv
    graph_random.png, graph_sorted.png, graph_duplicates.png,
    graph_cutoff.png, graph_vs_sorted.png
and prints markdown tables you can paste into the report.

Run it on YOUR machine and quote YOUR numbers (timings differ between computers).
Close other programs while it runs.
"""

import csv
import random
import sys
import time

from sorts import quicksort_basic, quicksort_improved

SIZES = [1_000 * 2 ** k for k in range(7)]          # 1,000 ... 64,000
REPEATS = 3                                          # take the best of 3
CUTOFFS = [1, 4, 8, 16, 32, 64]
CUTOFF_N = 100_000
CUTOFF_REPEATS = 5

random.seed(2026)


# ---------------------------------------------------------------- inputs
def make_input(kind, n):
    if kind == "random":
        return [random.randint(0, 10 ** 6) for _ in range(n)]
    if kind == "sorted":
        return list(range(n))
    if kind == "duplicates":
        return [random.randint(0, 9) for _ in range(n)]
    raise ValueError(kind)


KINDS = ["random", "sorted", "duplicates"]


# ---------------------------------------------------------------- timing
def time_sort(sort_fn, data, repeats):
    """Best time (seconds) over `repeats` runs on fresh copies.
    Returns None if the sort crashes with RecursionError."""
    best = None
    for _ in range(repeats):
        a = list(data)
        start = time.perf_counter()
        try:
            sort_fn(a)
        except RecursionError:
            return None
        elapsed = time.perf_counter() - start
        if best is None or elapsed < best:
            best = elapsed
    # safety: every timed result must be correct
    assert a == sorted(data), "sort produced a wrong answer!"
    return best


def python_sorted(a):
    a.sort()          # allowed here: only used as the comparison baseline


def fmt(t):
    return "CRASH" if t is None else f"{t:.4f}"


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |",
           "|" + "|".join(["---"] * len(header)) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def save_csv(name, header, rows):
    with open(name, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


# ---------------------------------------------------------------- C1: scaling
def experiment_scaling():
    algos = {
        "basic": quicksort_basic,
        "improved": lambda a: quicksort_improved(a, cutoff=16),
        "sorted()": python_sorted,
    }
    results = {}      # (kind, algo) -> list of times aligned with SIZES
    rows = []
    for kind in KINDS:
        for algo, fn in algos.items():
            results[(kind, algo)] = []
        for n in SIZES:
            data = make_input(kind, n)
            for algo, fn in algos.items():
                t = time_sort(fn, data, REPEATS)
                results[(kind, algo)].append(t)
                rows.append([kind, n, algo, "" if t is None else t,
                             "crash" if t is None else "ok"])
            print(f"  scaling: {kind:10s} n={n:6d} done", file=sys.stderr)

    save_csv("results_scaling.csv", ["input", "n", "algorithm", "seconds", "status"], rows)

    for kind in KINDS:
        print(f"\n### Input: {kind} (seconds, best of {REPEATS})\n")
        table = [[n] + [fmt(results[(kind, a)][i]) for a in algos]
                 for i, n in enumerate(SIZES)]
        print(md_table(["n"] + list(algos), table))
    return results


# ------------------------------------------- extra: basic with raised recursion limit
def experiment_basic_unlocked():
    """Show the quadratic running time of quicksort_basic on sorted input by
    raising the recursion limit (only for small n so the stack is safe)."""
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(20_000)
    sizes = [500, 1_000, 2_000, 4_000, 8_000]
    rows = []
    for n in sizes:
        t = time_sort(quicksort_basic, make_input("sorted", n), 1)
        rows.append([n, fmt(t)])
    sys.setrecursionlimit(old)
    print("\n### quicksort_basic on SORTED input with recursion limit raised to 20,000\n")
    print("Time should roughly x4 each time n doubles (Theta(n^2)).\n")
    print(md_table(["n", "seconds"], rows))
    return sizes, rows


# ------------------------------------------- extra: Lomuto vs 3-way on duplicates
def experiment_lomuto_dups():
    sizes = [1_000, 2_000, 4_000, 8_000, 16_000]
    rows = []
    for n in sizes:
        data = make_input("duplicates", n)
        t_lom = time_sort(lambda a: quicksort_improved(a, 16, three_way=False), data, 1)
        t_3 = time_sort(lambda a: quicksort_improved(a, 16, three_way=True), data, REPEATS)
        rows.append([n, fmt(t_lom), fmt(t_3)])
    save_csv("results_lomuto_dups.csv", ["n", "improved_lomuto", "improved_3way"], rows)
    print("\n### Improved quicksort on duplicates (values 0-9): Lomuto vs three-way\n")
    print(md_table(["n", "random pivot + Lomuto", "random pivot + 3-way"], rows))


# ---------------------------------------------------------------- C3: cutoff
def experiment_cutoff():
    data = make_input("random", CUTOFF_N)
    rows, times = [], []
    for c in CUTOFFS:
        t = time_sort(lambda a, c=c: quicksort_improved(a, cutoff=c), data, CUTOFF_REPEATS)
        times.append(t)
        rows.append([c, fmt(t)])
    t_py = time_sort(python_sorted, data, CUTOFF_REPEATS)
    save_csv("results_cutoff.csv", ["cutoff", "seconds"], [[c, t] for c, t in zip(CUTOFFS, times)])
    best = CUTOFFS[times.index(min(times))]
    print(f"\n### Cutoff experiment: n = {CUTOFF_N:,} random values (best of {CUTOFF_REPEATS})\n")
    print(md_table(["cutoff", "seconds"], rows))
    print(f"\nBest cutoff on this run: {best}.  sorted() on same data: {t_py:.4f} s "
          f"(best improved is {min(times) / t_py:.0f}x slower).")
    return times, best, t_py


# ---------------------------------------------------------------- graphs
def make_graphs(results, cutoff_times):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("\n(matplotlib not installed: skipping graphs. pip install matplotlib)")
        return

    style = {"basic": "o-", "improved": "s-", "sorted()": "^-"}
    for kind in KINDS:
        fig, ax = plt.subplots(figsize=(6, 4))
        for algo, mark in style.items():
            ts = results[(kind, algo)]
            xs = [n for n, t in zip(SIZES, ts) if t is not None]
            ys = [t for t in ts if t is not None]
            ax.plot(xs, ys, mark, label=algo)
            if len(xs) < len(SIZES):      # mark the first crash
                crash_n = SIZES[len(xs)]
                ax.axvline(crash_n, color="red", ls="--", lw=0.8)
                ax.annotate(f"{algo} crashes\nat n={crash_n:,}", (crash_n, max(ys) if ys else 0),
                            fontsize=7, color="red", ha="left", va="top")
        ax.set_xscale("log", base=2)
        ax.set_yscale("log")
        ax.set_xlabel("n (number of items)")
        ax.set_ylabel("time (seconds, log scale)")
        ax.set_title(f"Input type: {kind}")
        ax.legend()
        ax.grid(True, which="both", alpha=0.3)
        fig.tight_layout()
        fig.savefig(f"graph_{kind}.png", dpi=150)
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(CUTOFFS, cutoff_times, "o-")
    ax.set_xscale("log", base=2)
    ax.set_xlabel("cutoff")
    ax.set_ylabel("time (seconds)")
    ax.set_title(f"Cutoff experiment, n = {CUTOFF_N:,} random values")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig("graph_cutoff.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 4))
    for kind, mark in zip(KINDS, ["o-", "s-", "^-"]):
        ratio = [i / s for i, s in zip(results[(kind, "improved")], results[(kind, "sorted()")])]
        ax.plot(SIZES, ratio, mark, label=kind)
    ax.set_xscale("log", base=2)
    ax.set_xlabel("n")
    ax.set_ylabel("improved time / sorted() time")
    ax.set_title("How many times slower than sorted()?")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig("graph_vs_sorted.png", dpi=150)
    plt.close(fig)
    print("\nGraphs saved: graph_random.png, graph_sorted.png, graph_duplicates.png, "
          "graph_cutoff.png, graph_vs_sorted.png")


if __name__ == "__main__":
    print(f"Python {sys.version.split()[0]}, recursion limit {sys.getrecursionlimit()}")
    res = experiment_scaling()
    experiment_basic_unlocked()
    experiment_lomuto_dups()
    c_times, best_cutoff, _ = experiment_cutoff()
    make_graphs(res, c_times)
