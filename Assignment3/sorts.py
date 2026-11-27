"""sorts.py - Assignment 3: Fixing a Slow Quicksort.

Two in-place sorts for lists of integers:

* quicksort_basic    : textbook quicksort, Lomuto partition, last element as pivot.
* quicksort_improved : random pivot + insertion sort for small parts +
                       recurse on the smaller part / loop on the larger part
                       (recursion depth is O(log n)).

sorted() and list.sort() are NOT used anywhere in this file.
"""

import random


# ---------------------------------------------------------------------------
# Part A (1): basic quicksort
# ---------------------------------------------------------------------------
def _lomuto_partition(a, lo, hi):
    """Partition a[lo..hi] around the pivot a[hi]; return the pivot's final index.

    After the call:  a[lo..p-1] < a[p] <= a[p+1..hi]
    """
    pivot = a[hi]
    i = lo                       # next slot for an element smaller than pivot
    for j in range(lo, hi):
        if a[j] < pivot:
            a[i], a[j] = a[j], a[i]
            i += 1
    a[i], a[hi] = a[hi], a[i]    # put the pivot between the two parts
    return i


def _quicksort_basic(a, lo, hi):
    if lo >= hi:
        return
    p = _lomuto_partition(a, lo, hi)
    _quicksort_basic(a, lo, p - 1)
    _quicksort_basic(a, p + 1, hi)


def quicksort_basic(a):
    """Sort list `a` in place (ascending). Last element is the pivot.

    Worst case Theta(n^2) time and Theta(n) recursion depth, e.g. on sorted
    input or on input with many equal values.  May raise RecursionError.
    """
    _quicksort_basic(a, 0, len(a) - 1)


# ---------------------------------------------------------------------------
# Part A (2): improved quicksort
# ---------------------------------------------------------------------------
def _insertion_sort(a, lo, hi):
    """Insertion sort on the slice a[lo..hi] (inclusive)."""
    for i in range(lo + 1, hi + 1):
        key = a[i]
        j = i - 1
        while j >= lo and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key


def _random_lomuto(a, lo, hi):
    """Random pivot + Lomuto partition. Returns (left_hi, right_lo):
    the parts still to sort are a[lo..left_hi] and a[right_lo..hi]."""
    r = random.randint(lo, hi)
    a[r], a[hi] = a[hi], a[r]            # move random pivot to the end
    p = _lomuto_partition(a, lo, hi)
    return p - 1, p + 1


def _random_three_way(a, lo, hi):
    """Random pivot + three-way (Dutch national flag) partition.

    After the call:  a[lo..lt-1] < pivot,  a[lt..gt] == pivot,  a[gt+1..hi] > pivot.
    Elements equal to the pivot are finished and never touched again, so
    many duplicates no longer cause quadratic time.
    Returns (left_hi, right_lo) = (lt - 1, gt + 1).
    """
    pivot = a[random.randint(lo, hi)]
    lt, i, gt = lo, lo, hi
    while i <= gt:
        x = a[i]
        if x < pivot:
            a[lt], a[i] = a[i], a[lt]
            lt += 1
            i += 1
        elif x > pivot:
            a[i], a[gt] = a[gt], a[i]
            gt -= 1
        else:
            i += 1
    return lt - 1, gt + 1


def _quicksort_improved(a, lo, hi, cutoff, partition):
    # Loop on the larger part, recurse on the smaller part.
    # Each recursive call has at most half the elements -> depth <= log2(n).
    while hi - lo + 1 > cutoff and hi > lo:
        left_hi, right_lo = partition(a, lo, hi)
        if left_hi - lo < hi - right_lo:          # left part is smaller
            _quicksort_improved(a, lo, left_hi, cutoff, partition)
            lo = right_lo                          # loop on the right part
        else:                                      # right part is smaller
            _quicksort_improved(a, right_lo, hi, cutoff, partition)
            hi = left_hi                           # loop on the left part
    _insertion_sort(a, lo, hi)                     # small part: size <= cutoff


def quicksort_improved(a, cutoff=16, three_way=True):
    """Sort list `a` in place (ascending).

    * random pivot,
    * insertion sort for parts of size <= cutoff,
    * recurse on the smaller part, loop on the larger part (depth O(log n)).

    three_way=True  : three-way partition (handles many duplicates in O(n log n)).
    three_way=False : plain Lomuto partition with a random pivot (exactly the
                      brief; still Theta(n^2) on many duplicates - useful as an
                      experiment in the report).
    """
    partition = _random_three_way if three_way else _random_lomuto
    _quicksort_improved(a, 0, len(a) - 1, cutoff, partition)
