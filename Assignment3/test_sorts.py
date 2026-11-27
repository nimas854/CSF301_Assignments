"""test_sorts.py - Part B tests.  Run with:  python -m unittest -v test_sorts
(also works with pytest).

sorted() is used here ONLY to check answers (brute-force oracle).
"""

import random
import unittest

from sorts import quicksort_basic, quicksort_improved

# Every variant that must pass all the tests.
SORTS = {
    "basic": quicksort_basic,
    "improved (default)": quicksort_improved,
    "improved cutoff=1": lambda a: quicksort_improved(a, cutoff=1),
    "improved cutoff=4": lambda a: quicksort_improved(a, cutoff=4),
    "improved cutoff=64": lambda a: quicksort_improved(a, cutoff=64),
    "improved lomuto": lambda a: quicksort_improved(a, three_way=False),
}


class SortsTestBase:
    """Mixin: checks one sort function on the required cases."""
    name = None

    def check(self, data):
        expected = sorted(data)          # oracle only
        a = list(data)
        result = SORTS[self.name](a)
        self.assertIsNone(result, "sort must work in place and return None")
        self.assertEqual(a, expected)

    # ---- required special cases -------------------------------------
    def test_empty(self):
        self.check([])

    def test_one_element(self):
        self.check([7])

    def test_two_elements(self):
        self.check([2, 1])
        self.check([1, 2])

    def test_all_equal(self):
        self.check([5] * 200)

    def test_already_sorted(self):
        self.check(list(range(200)))

    def test_reverse_sorted(self):
        self.check(list(range(200, 0, -1)))

    def test_negative_numbers(self):
        self.check([-3, -1, -7, 0, 4, -2, -2, 9, -100])
        self.check([-5, -4, -3, -2, -1])

    def test_many_duplicates(self):
        rng = random.Random(1)
        self.check([rng.randint(0, 9) for _ in range(300)])

    # ---- brute force: >= 500 random lists ---------------------------
    def test_random_lists(self):
        rng = random.Random(12345)
        for _ in range(600):
            n = rng.randint(0, 150)
            data = [rng.randint(-1000, 1000) for _ in range(n)]
            self.check(data)

    def test_random_lists_few_distinct_values(self):
        rng = random.Random(54321)
        for _ in range(600):
            n = rng.randint(0, 150)
            data = [rng.randint(-3, 3) for _ in range(n)]
            self.check(data)


# One TestCase class per sort variant, generated automatically.
for _name in SORTS:
    _cls = "Test_" + "".join(c if c.isalnum() else "_" for c in _name)
    globals()[_cls] = type(_cls, (SortsTestBase, unittest.TestCase), {"name": _name})
del _name, _cls


class TestRecursionDepth(unittest.TestCase):
    """The reason for the improvements: depth must not grow with n."""

    def test_basic_crashes_on_large_sorted_input(self):
        with self.assertRaises(RecursionError):
            quicksort_basic(list(range(5000)))

    def test_basic_crashes_on_many_duplicates(self):
        rng = random.Random(2)
        with self.assertRaises(RecursionError):
            quicksort_basic([rng.randint(0, 9) for _ in range(20000)])

    def test_improved_handles_large_sorted_input(self):
        a = list(range(100_000))
        quicksort_improved(a)
        self.assertEqual(a, list(range(100_000)))

    def test_improved_handles_reverse_and_duplicates(self):
        a = list(range(50_000, 0, -1))
        quicksort_improved(a)
        self.assertEqual(a, sorted(a))
        rng = random.Random(3)
        b = [rng.randint(0, 9) for _ in range(50_000)]
        expected = sorted(b)
        quicksort_improved(b)
        self.assertEqual(b, expected)


if __name__ == "__main__":
    unittest.main()
