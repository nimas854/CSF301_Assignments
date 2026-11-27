"""Part B tests. Run with: python -m unittest -v test_closest."""

import random
import unittest

from closest import closest_pair, closest_pair_brute


class ClosestPairTests(unittest.TestCase):
    def test_exactly_two_points(self):
        self.assertEqual(closest_pair([(2, 3), (3, 4)]), (2**0.5, 0, 1))

    def test_duplicate_points_return_zero_and_smallest_index_pair(self):
        points = [(8, 8), (1, 1), (8, 8), (1, 1), (8, 8)]
        expected = (0.0, 0, 2)
        self.assertEqual(closest_pair(points), expected)
        self.assertEqual(closest_pair_brute(points), expected)

    def test_all_points_on_one_vertical_line(self):
        points = [(5, 20), (5, 1), (5, 7), (5, 5), (5, 30)]
        self.assertEqual(closest_pair(points), (2.0, 2, 3))

    def test_closest_pair_crosses_dividing_line(self):
        points = [(0, 0), (2, 10), (5, 0), (9, 10)]
        self.assertEqual(closest_pair(points), (5.0, 0, 2))

    def test_assignment_example(self):
        points = [(2, 3), (12, 30), (40, 50), (5, 1), (12, 10), (3, 4)]
        self.assertEqual(closest_pair(points), (2**0.5, 0, 5))

    def test_ties_use_lexicographically_smallest_index_pair(self):
        points = [(0, 0), (2, 0), (10, 0), (12, 0)]
        expected = (2.0, 0, 1)
        self.assertEqual(closest_pair(points), expected)
        self.assertEqual(closest_pair_brute(points), expected)

    def test_both_functions_reject_fewer_than_two_points(self):
        for function in (closest_pair, closest_pair_brute):
            with self.subTest(function=function.__name__):
                with self.assertRaises(ValueError):
                    function([(0, 0)])

    def test_random_inputs_match_brute_force(self):
        rng = random.Random(2026)
        for _ in range(600):
            count = rng.randint(2, 50)
            points = [
                (rng.randint(-100, 100), rng.randint(-100, 100))
                for _ in range(count)
            ]
            with self.subTest(case=_):
                self.assertEqual(closest_pair(points), closest_pair_brute(points))


if __name__ == "__main__":
    unittest.main()
