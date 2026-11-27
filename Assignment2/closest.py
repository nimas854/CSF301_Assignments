"""Closest-pair implementations for Assignment 2."""

from __future__ import annotations

from math import sqrt
from typing import Sequence

Point = tuple[float, float]
IndexedPoint = tuple[float, float, int]
Candidate = tuple[float, int, int]


def _validate(points: Sequence[Point]) -> list[IndexedPoint]:
    if len(points) < 2:
        raise ValueError("closest-pair functions require at least two points")
    return [(x, y, index) for index, (x, y) in enumerate(points)]


def _squared_distance(a: IndexedPoint, b: IndexedPoint) -> float:
    dx = a[0] - b[0]
    dy = a[1] - b[1]
    return dx * dx + dy * dy


def _candidate(a: IndexedPoint, b: IndexedPoint) -> Candidate:
    return (_squared_distance(a, b), min(a[2], b[2]), max(a[2], b[2]))


def _as_result(candidate: Candidate) -> tuple[float, int, int]:
    return (sqrt(candidate[0]), candidate[1], candidate[2])


def closest_pair_brute(points: Sequence[Point]) -> tuple[float, int, int]:
    """Return the closest distance and its original point indices in O(n^2)."""
    indexed = _validate(points)
    best: Candidate | None = None

    for i in range(len(indexed) - 1):
        for j in range(i + 1, len(indexed)):
            candidate = _candidate(indexed[i], indexed[j])
            if best is None or candidate < best:
                best = candidate

    assert best is not None
    return _as_result(best)


def _merge_by_y(
    left: list[IndexedPoint], right: list[IndexedPoint]
) -> list[IndexedPoint]:
    merged: list[IndexedPoint] = []
    i = j = 0
    while i < len(left) and j < len(right):
        if (left[i][1], left[i][0], left[i][2]) <= (
            right[j][1], right[j][0], right[j][2]
        ):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def _closest_recursive(
    by_x: list[IndexedPoint], by_y: list[IndexedPoint]
) -> tuple[Candidate, list[IndexedPoint]]:
    count = len(by_x)
    if count <= 3:
        best: Candidate | None = None
        for i in range(count):
            for j in range(i + 1, count):
                candidate = _candidate(by_x[i], by_x[j])
                if best is None or candidate < best:
                    best = candidate
        assert best is not None
        return best, by_y

    middle = count // 2
    left_x = by_x[:middle]
    right_x = by_x[middle:]
    split_x = right_x[0][0]
    left_ids = {point[2] for point in left_x}
    left_y: list[IndexedPoint] = []
    right_y: list[IndexedPoint] = []
    for point in by_y:
        (left_y if point[2] in left_ids else right_y).append(point)

    left_best, left_y = _closest_recursive(left_x, left_y)
    right_best, right_y = _closest_recursive(right_x, right_y)
    best = min(left_best, right_best)
    by_y = _merge_by_y(left_y, right_y)

    strip = [
        point for point in by_y
        if (point[0] - split_x) ** 2 <= best[0]
    ]
    for i, point in enumerate(strip):
        j = i + 1
        while j < len(strip) and (strip[j][1] - point[1]) ** 2 <= best[0]:
            candidate = _candidate(point, strip[j])
            if candidate < best:
                best = candidate
            j += 1

    return best, by_y


def closest_pair(points: Sequence[Point]) -> tuple[float, int, int]:
    """Return (distance, i, j) for the closest pair, in O(n log n) time.

    Ties are resolved by the lexicographically smallest index pair. The input
    must contain at least two two-dimensional points; it is not modified.
    """
    indexed = _validate(points)
    by_x = sorted(indexed, key=lambda point: (point[0], point[1], point[2]))

    duplicate_best: Candidate | None = None
    start = 0
    while start < len(by_x):
        end = start + 1
        while (
            end < len(by_x)
            and by_x[end][0] == by_x[start][0]
            and by_x[end][1] == by_x[start][1]
        ):
            end += 1
        if end - start > 1:
            indices = sorted(point[2] for point in by_x[start:end])
            candidate = (0.0, indices[0], indices[1])
            if duplicate_best is None or candidate < duplicate_best:
                duplicate_best = candidate
        start = end

    if duplicate_best is not None:
        return _as_result(duplicate_best)

    by_y = sorted(indexed, key=lambda point: (point[1], point[0], point[2]))
    best, _ = _closest_recursive(by_x, by_y)
    return _as_result(best)
