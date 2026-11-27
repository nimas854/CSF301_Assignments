# Assignment 2: Closest Camera Traps

**Student:** 02240358  
**Units:** 2-4 - asymptotic analysis, recurrences, divide and conquer  
**Date:** 26 November 2026

## AI-tool declaration

I used an AI assistant using Copilot SDK in VS Code to help organise the
implementation and this report. I verified the implementation by comparing it
with the brute-force function on 600 random inputs and by running the required
edge-case tests.

## Part A: Implementation

`closest_pair_brute(points)` checks every pair and takes Θ(n²) time.
`closest_pair(points)` sorts the points by x-coordinate, recursively solves the
two halves, and scans the y-ordered strip around the dividing line. Each
recursive call returns its points in y-order, so merging and scanning a level
takes linear time. Duplicate coordinates are detected before recursion and
return a distance of zero. Both functions return `(distance, i, j)` with
original indices `i < j`; ties use the lexicographically smallest index pair.
The input is not modified.

For the assignment example, the result is
`(1.4142135623730951, 0, 5)`. The marked pair is shown below.

![Closest-pair sample output](../screenshots/closest_pair_example.png)

## Part B: Testing

The test suite checks the two-point case, duplicate points, a vertical line, a
closest pair across the dividing line, the assignment example, deterministic
tie-breaking, and invalid input with fewer than two points. It also compares
both functions on 600 seeded random inputs containing 2 to 50 points. All
eight tests passed.

![Unittest output](../screenshots/test_run.png)

## Part C: Analysis and timing

For the divide-and-conquer implementation,

`T(n) = T(floor(n/2)) + T(ceil(n/2)) + Θ(n)`.

For powers of two this is `T(n) = 2T(n/2) + Θ(n)`. By the Master Method,
`a = 2`, `b = 2`, and `f(n) = n = Θ(n^(log_b a))`, so Case 2 gives
`T(n) = Θ(n log n)`.

The benchmark ran on Python 3.12.10 with seeded random integer coordinates.
Divide-and-conquer times are the median of three runs. Brute-force timing was
measured in a separate process and stopped if one size took more than 60
seconds. Times are seconds.

| n | Divide and conquer | Brute force |
|---:|---:|---:|
| 1,000 | 0.011548 | 0.411901 |
| 2,000 | 0.028979 | 1.545866 |
| 4,000 | 0.049759 | 6.123001 |
| 8,000 | 0.113174 | 24.521996 |
| 16,000 | 0.298758 | >60 s (stopped) |
| 32,000 | 0.559120 | not run after timeout |
| 64,000 | 1.303757 | not run after timeout |

Brute force was not attempted at later sizes after the 16,000-point run passed
the 60-second limit. The log-log plot shows the measured scaling; the missing
brute-force points are intentionally not extrapolated.

![Log-log timing graph](../screenshots/closest_pair_scaling.png)

The crossover sweep measured every integer size from 2 through 256, using the
median of nine runs per algorithm. The first measured size at which divide
and conquer was faster was **n = 13** (0.000056 s versus 0.000058 s). At
n = 12 the medians were equal; at n = 14 they were 0.000063 s versus
0.000066 s. These very small timings are sensitive to measurement noise, so
this is the first measured crossover on this machine, not a universal
threshold. The sweep is recorded in `results_crossover.csv`.

## Part D: Critical reflection (under 400 words)

**Did the measured growth match the recurrence?** Broadly, yes. The
divide-and-conquer measurements grew by roughly a factor of two to three when
the input doubled, consistent with `n log n`; timing variation and fixed
Python overhead explain deviations. Brute force grew by about four times for
each doubling from 1,000 to 8,000 points, matching Θ(n²). It exceeded the
60-second limit at 16,000 points.

**Why was brute force faster for small n?** The recursive version must sort,
split, create intermediate lists, and check a strip. Those fixed costs matter
more than the small number of pair comparisons when n is tiny. In this run,
brute force remained faster through n = 11, the medians tied at n = 12, and
divide and conquer first became faster at n = 13.

**Which edge case was hardest to get right?** The pair crossing the dividing
line was the most important to verify: it can be missed if the algorithm only
keeps the best pair from each half. The dedicated test places the closest two
points on opposite sides and checks that the strip finds them. The duplicate
test also verifies the zero-distance result and index tie-breaking.
