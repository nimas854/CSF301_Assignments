"""Part C timing experiments.

Run: python benchmark.py
Writes CSV data and PNG graphs to this directory. The brute-force benchmark is
run in a child process with a 60-second timeout for each required input size.
"""

from __future__ import annotations

import csv
import json
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from closest import closest_pair, closest_pair_brute

SIZES = [1_000 * 2**power for power in range(7)]
CROSSOVER_MAX = 256
BRUTE_TIMEOUT_SECONDS = 60
REPEATS = 3
CROSSOVER_REPEATS = 9
SEED = 2026


def make_points(count: int, seed: int) -> list[tuple[int, int]]:
    rng = random.Random(seed)
    return [
        (rng.randint(0, 1_000_000), rng.randint(0, 1_000_000))
        for _ in range(count)
    ]


def median_time(function, points, repeats: int = REPEATS) -> tuple[float, object]:
    timings = []
    result = None
    for _ in range(repeats):
        start = time.perf_counter()
        result = function(points)
        timings.append(time.perf_counter() - start)
    return statistics.median(timings), result


def run_brute_worker(count: int, seed: int) -> tuple[float, tuple[float, int, int]]:
    worker = r'''
import json
import sys
import time
from benchmark import make_points
from closest import closest_pair_brute

n, seed = int(sys.argv[2]), int(sys.argv[3])
points = make_points(n, seed)
start = time.perf_counter()
result = closest_pair_brute(points)
elapsed = time.perf_counter() - start
print(json.dumps({"seconds": elapsed, "result": result}))
'''
    completed = subprocess.run(
        [sys.executable, "-c", worker, str(Path(__file__).resolve()), str(count), str(seed)],
        check=True,
        capture_output=True,
        text=True,
        timeout=BRUTE_TIMEOUT_SECONDS,
        cwd=Path(__file__).parent,
    )
    payload = json.loads(completed.stdout)
    result = payload["result"]
    return payload["seconds"], (result[0], result[1], result[2])


def measure_crossover() -> tuple[list[list[float]], int | None]:
    rows = []
    crossover = None
    for count in range(2, CROSSOVER_MAX + 1):
        points = make_points(count, SEED + count)
        divide_time, divide_result = median_time(
            closest_pair, points, CROSSOVER_REPEATS
        )
        brute_time, brute_result = median_time(
            closest_pair_brute, points, CROSSOVER_REPEATS
        )
        if divide_result != brute_result:
            raise AssertionError(f"algorithms disagree at n={count}")
        rows.append([count, divide_time, brute_time])
        if crossover is None and divide_time < brute_time:
            crossover = count
    with open("results_crossover.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["n", "divide_and_conquer_seconds", "brute_seconds"])
        writer.writerows(rows)
    return rows, crossover


def measure_scaling() -> list[list[object]]:
    rows: list[list[object]] = []
    brute_stopped = False
    for count in SIZES:
        seed = SEED + count
        points = make_points(count, seed)
        divide_time, divide_result = median_time(closest_pair, points)
        brute_time = None
        status = "not run (earlier timeout)" if brute_stopped else "ok"

        if not brute_stopped:
            try:
                brute_time, brute_result = run_brute_worker(count, seed)
                if count <= 2_000 and divide_result != brute_result:
                    raise AssertionError(f"algorithms disagree at n={count}")
            except subprocess.TimeoutExpired:
                status = "timeout (>60 s)"
                brute_stopped = True

        rows.append([count, divide_time, brute_time, status])
        brute_display = "not run" if brute_time is None else f"{brute_time:.6f}s"
        print(
            f"n={count:>6}: divide-and-conquer={divide_time:.6f}s, "
            f"brute={brute_display} ({status})"
        )

    with open("results_scaling.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(
            ["n", "divide_and_conquer_seconds", "brute_seconds", "brute_status"]
        )
        writer.writerows(rows)
    return rows


def make_graphs(
    scaling_rows: list[list[object]],
    crossover_rows: list[list[float]],
    crossover: int | None,
) -> None:
    screenshots = Path("screenshots")
    screenshots.mkdir(exist_ok=True)
    sizes = [row[0] for row in scaling_rows]
    divide_times = [row[1] for row in scaling_rows]
    brute_sizes = [row[0] for row in scaling_rows if row[2] is not None]
    brute_times = [row[2] for row in scaling_rows if row[2] is not None]

    fig, axis = plt.subplots(figsize=(7, 4.5))
    axis.loglog(sizes, divide_times, "o-", label="Divide and conquer")
    if brute_times:
        axis.loglog(brute_sizes, brute_times, "s-", label="Brute force")
    axis.set_xlabel("Number of points (n)")
    axis.set_ylabel("Time (seconds, log scale)")
    axis.set_title("Closest-pair algorithm scaling")
    axis.grid(True, which="both", alpha=0.3)
    axis.legend()
    fig.tight_layout()
    fig.savefig(screenshots / "closest_pair_scaling.png", dpi=160)
    plt.close(fig)

    fig, axis = plt.subplots(figsize=(7, 4.5))
    axis.plot([row[0] for row in crossover_rows],
              [row[1] for row in crossover_rows], label="Divide and conquer")
    axis.plot([row[0] for row in crossover_rows],
              [row[2] for row in crossover_rows], label="Brute force")
    if crossover is not None:
        axis.axvline(crossover, color="black", linestyle="--",
                     label=f"First measured crossover: n={crossover}")
    axis.set_xlabel("Number of points (n)")
    axis.set_ylabel("Median time (seconds)")
    axis.set_title(f"Crossover experiment (n = 2 to {CROSSOVER_MAX})")
    axis.grid(True, alpha=0.3)
    axis.legend()
    fig.tight_layout()
    fig.savefig(screenshots / "closest_pair_crossover.png", dpi=160)
    plt.close(fig)

    example = [(2, 3), (12, 30), (40, 50), (5, 1), (12, 10), (3, 4)]
    distance, first, second = closest_pair(example)
    fig, axis = plt.subplots(figsize=(6, 4.5))
    xs = [point[0] for point in example]
    ys = [point[1] for point in example]
    axis.scatter(xs, ys, color="steelblue", zorder=2)
    offsets = [(-12, -14), (5, 7), (5, 7), (8, -14), (5, 7), (8, 8)]
    for index, (x, y) in enumerate(example):
        axis.annotate(str(index), (x, y), xytext=offsets[index],
                      textcoords="offset points", fontsize=8)
    axis.plot(
        [example[first][0], example[second][0]],
        [example[first][1], example[second][1]],
        color="crimson", linewidth=2, label=f"closest pair: {first}, {second}",
    )
    axis.set_xlabel("x")
    axis.set_ylabel("y")
    axis.set_title(f"Closest pair: {first}, {second}; distance = {distance:.3f}")
    axis.grid(True, alpha=0.3)
    axis.margins(0.12)
    axis.legend()
    fig.tight_layout()
    fig.savefig(screenshots / "closest_pair_example.png", dpi=160)
    plt.close(fig)

def main() -> None:
    crossover_rows, crossover = measure_crossover()
    print(f"Smallest measured crossover: {crossover}")
    scaling_rows = measure_scaling()
    make_graphs(scaling_rows, crossover_rows, crossover)
    print("Saved CSV results and screenshots/ graphs.")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == "--brute-worker":
            raise SystemExit("Internal worker must be run through run_brute_worker().")
        raise SystemExit(f"Unknown argument: {sys.argv[1]}")
    main()
