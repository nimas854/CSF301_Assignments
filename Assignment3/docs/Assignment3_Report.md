# Assignment 3: Fixing a Slow Quicksort

**Student:** 02240358

**Unit:** 5 - Sorting  

**Date:** 9 November 2026  

## AI-tool declaration

I used an AI assistant using Copilot SDK in VS Code to help organise this report and
interpret the timing data. I checked the implementation against the supplied tests,
the `sorted()` oracle, and the recorded benchmark results.

## 1. Aim and implementation

The task was to sort integer lists in place without using `sorted()` or
`list.sort()` inside the sorting functions. The implementation contains:

- `quicksort_basic(a)`: Lomuto partitioning with the last element as pivot.
- `quicksort_improved(a, cutoff=16)`: a random pivot, insertion sort for
  subarrays of at most `cutoff` elements, and smaller-side recursion with a
  loop for the larger side.

The improved implementation also uses a three-way partition. It separates
values into less than, equal to, and greater than the pivot. Equal values are
therefore completed in one partitioning pass instead of being repeatedly
partitioned. This is important for the bank data, which contains many repeated
transaction amounts.

Both functions mutate the input list and return `None`.

## 2. Correctness testing

`test_sorts.py` tests the required edge cases: empty and one-element lists,
already sorted and reverse-sorted lists, negative numbers, all-equal values, and
duplicate-heavy lists. It also checks that each sort works in place and returns
`None`.

The brute-force tests use 600 random lists with values from -1000 to 1000 and
another 600 lists with only seven possible values. Every result is compared
with `sorted()` as an oracle. The tests also verify that the basic algorithm
raises `RecursionError` on sufficiently large pathological inputs, while the
improved algorithm handles 100,000 sorted values and 50,000 reverse-sorted and
duplicate-heavy values.

All required correctness tests passed.

## 3. Scaling experiment

The benchmark used `n = 1,000, 2,000, ..., 64,000` and three input types:
random values, already sorted values, and values chosen from 0 to 9. Times are
seconds; `crash` means that the basic version raised `RecursionError`.

### Random input

| n | Basic | Improved | `sorted()` |
|---:|---:|---:|---:|
| 1,000 | 0.001231 | 0.001788 | 0.000052 |
| 2,000 | 0.003746 | 0.004313 | 0.000186 |
| 4,000 | 0.005911 | 0.009116 | 0.000460 |
| 8,000 | 0.013028 | 0.019641 | 0.001073 |
| 16,000 | 0.028430 | 0.043041 | 0.002412 |
| 32,000 | 0.062207 | 0.093891 | 0.005255 |
| 64,000 | 0.134940 | 0.206267 | 0.011794 |

### Sorted input

| n | Basic | Improved | `sorted()` |
|---:|---:|---:|---:|
| 1,000 | crash | 0.002007 | 0.000005 |
| 2,000 | crash | 0.004320 | 0.000009 |
| 4,000 | crash | 0.008404 | 0.000018 |
| 8,000 | crash | 0.020538 | 0.000073 |
| 16,000 | crash | 0.044208 | 0.000073 |
| 32,000 | crash | 0.099145 | 0.000145 |
| 64,000 | crash | 0.203764 | 0.000288 |

### Duplicate-heavy input (values 0 to 9)

| n | Basic | Improved | `sorted()` |
|---:|---:|---:|---:|
| 1,000 | 0.003223 | 0.000558 | 0.000060 |
| 2,000 | 0.012031 | 0.000881 | 0.000103 |
| 4,000 | 0.043994 | 0.001679 | 0.000267 |
| 8,000 | 0.166258 | 0.003879 | 0.000627 |
| 16,000 | crash | 0.008885 | 0.001242 |
| 32,000 | crash | 0.016808 | 0.002562 |
| 64,000 | crash | 0.028482 | 0.005181 |

At `n = 64,000`, the improved version was approximately 17.5 times slower
than `sorted()` on random input, 707.5 times slower on sorted input, and
5.5 times slower on duplicate-heavy input. These ratios compare different
implementations in the same Python environment and are not intended as
language-independent speed measurements.

![Random-input scaling](graph_random.png)

![Sorted-input scaling](graph_sorted.png)

![Duplicate-heavy scaling](graph_duplicates.png)

## 4. Why the basic version fails

With the last element as pivot, an already sorted list chooses the largest
element every time. The partition leaves one subproblem of size `n - 1` and
one empty subproblem. The recurrence is therefore

\[
T(n) = T(n-1) + \Theta(n).
\]

Expanding it gives

\[
T(n) = \Theta(n) + \Theta(n-1) + \cdots + \Theta(1)
     = \Theta(n^2).
\]

The recursion depth is also `n`, rather than `O(log n)`, so Python eventually
raises `RecursionError`. Many duplicates cause the same problem in the
two-way Lomuto partition because values equal to the pivot are consistently
sent to one side. The average-case `O(n log n)` analysis assumes sufficiently
balanced partitions, which these real inputs violate.

## 5. Cutoff experiment

For 100,000 random values, the measured times were:

| Cutoff | Time (seconds) |
|---:|---:|
| 1 | 0.433801 |
| 4 | 0.374384 |
| 8 | **0.330541** |
| 16 | 0.337134 |
| 32 | 0.333179 |
| 64 | 0.392131 |

The best measured cutoff was **8**. It reduces recursive-call and partition
overhead while keeping insertion-sort subproblems small enough that their
quadratic worst case is not expensive. A cutoff of 64 makes insertion sort
too large, which explains the increase in time.

![Cutoff experiment](graph_cutoff.png)

## 6. Comparison with Python's `sorted()`

Python's `sorted()` was faster in every recorded experiment. At 64,000
elements, the improved version took 0.206267 seconds on random input, while
`sorted()` took 0.011794 seconds. On sorted input the difference was even
larger because Timsort detects existing order and performs very little work.

The difference is due to both algorithm and language implementation. The
improved quicksort has expected `O(n log n)` behaviour, but it still performs
Python-level loops, comparisons, swaps, random-number generation, and
function calls. `sorted()` uses highly optimised C code and Timsort, which
takes advantage of runs already present in the input.

![Improved quicksort relative to `sorted()`](graph_vs_sorted.png)

## 7. Critical reflection (under 400 words)

**Why did the basic quicksort fail on sorted data?** The last item in a
sorted list is always the maximum, so every partition produces subproblem
sizes `n - 1` and zero. This breaks the balanced-partition assumption behind
the average-case `O(n log n)` analysis. The resulting `T(n) = T(n-1) +
Theta(n)` recurrence is quadratic, and the recursion depth reaches Python's
recursion limit. Duplicate-heavy data produces a similar imbalance with the
two-way partition because equal values are repeatedly sent to the same side.

**Why does insertion sort help if it is `Theta(n^2)`?** The asymptotic bound
describes large inputs, but the constant costs matter for small subarrays.
Insertion sort has a short loop, good locality, and no recursive calls or
random pivot selection. The quicksort therefore stops partitioning tiny
parts and sorts them with this low-overhead method. My measurements show the
best cutoff was **8**, taking 0.330541 seconds, compared with 0.433801 at
cutoff 1. Larger cutoffs eventually made insertion sort do too much work.

**Why is `sorted()` still faster?** Python's `sorted()` combines a strong
algorithm with a highly optimised C implementation. It also recognises
ordered runs, so sorted input is especially cheap. My quicksort performs
the algorithm at Python level, where comparisons, swaps, calls, and random
number generation are more expensive. The results show both effects: even
on random data the improved version was about 17.5 times slower at 64,000
items, while on sorted data the advantage of Timsort was about 707.5 times.
