import random
import unittest
from itertools import combinations, product

from descending_bands import Band, descending_bands


def exhaustive(rows, sizes):
    for indices in combinations(range(len(rows)), len(sizes)):
        choices = [combinations(sorted(set(rows[i])), size)
                   for i, size in zip(indices, sizes)]
        for seq in product(*choices):
            if all(b[-1] < a[0] for a, b in zip(seq, seq[1:])):
                return True
    return False


class TestBands(unittest.TestCase):
    def compare(self, rows, sizes):
        answer = descending_bands(map(iter, rows), iter(sizes))
        self.assertEqual(answer is not None, exhaustive(rows, sizes), (rows, sizes))
        if answer is None:
            return
        self.assertEqual(len(answer), len(sizes))
        for i, band in enumerate(answer):
            self.assertEqual(len(band.values), sizes[i])
            self.assertEqual(band.values, tuple(sorted(set(band.values))))
            self.assertTrue(set(band.values).issubset(rows[band.row]))
        for a, b in zip(answer, answer[1:]):
            self.assertLess(a.row, b.row)
            self.assertGreater(min(a.values), max(b.values))

    def test_skip_early_bad_band(self):
        self.assertEqual(descending_bands([[0, 1], [10, 8], [7, 6]], [2, 2]),
                         (Band(1, (8, 10)), Band(2, (6, 7))))

    def test_strict_and_unique(self):
        self.assertIsNone(descending_bands([[2, 2]], [2]))
        self.assertIsNone(descending_bands([[4], [4]], [1, 1]))
        self.assertIsNone(descending_bands([[1, 2, 3, 4]], [2, 2]))

    def test_signed_unbounded(self):
        self.compare([[], [10**90, -1, -2], [-10**110, 0], [-9]], [2, 1])
        self.compare([[], [], []], [1])
        self.compare([], [])

    def test_streaming(self):
        def rows():
            yield [3, 8]
            yield [0]
            self.fail("consumed beyond certificate")
        self.assertEqual(descending_bands(rows(), (2, 1)),
                         (Band(0, (3, 8)), Band(1, (0,))))
        self.assertEqual(descending_bands(rows(), ()), ())

    def test_type_checks(self):
        for size in [None, 1.0, True, "1"]:
            with self.assertRaises(TypeError):
                descending_bands([], [size])
        for size in [-1, 0]:
            with self.assertRaises(ValueError):
                descending_bands([], [size])
        with self.assertRaises(TypeError):
            descending_bands([[False]], [1])

    def test_all_small_layouts(self):
        options = [tuple(x for x in range(3) if mask & (1 << x)) for mask in range(8)]
        for rows in product(options, repeat=3):
            for sizes in [(1,), (1, 1), (1, 2), (2, 1), (1, 1, 1)]:
                self.compare(rows, sizes)

    def test_random_differential(self):
        rng = random.Random(917)
        for _ in range(2500):
            rows = [[rng.randint(-6, 7) for _ in range(rng.randrange(6))]
                    for _ in range(rng.randrange(7))]
            sizes = [rng.randint(1, 4) for _ in range(rng.randrange(5))]
            self.compare(rows, sizes)


if __name__ == "__main__":
    unittest.main()
