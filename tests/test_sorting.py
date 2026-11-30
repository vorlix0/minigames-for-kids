import random
import unittest
from collections import Counter

from games.sorting.logic import BINS, ITEMS, SortingRun


class SortingTests(unittest.TestCase):
    def test_round_has_two_items_per_bin_and_can_be_completed(self):
        run = SortingRun(random.Random(42))
        self.assertEqual(Counter(item[1] for item in run.items),
                         {name: 2 for name, _, _ in BINS})
        self.assertCountEqual(run.items, ITEMS)
        while run.current:
            self.assertTrue(run.sort(run.current[1]))
        self.assertEqual(run.index, 10)
        self.assertFalse(run.sort("paper"))
        self.assertEqual(run.index, 10)

    def test_wrong_bin_does_not_advance(self):
        run = SortingRun(random.Random(3))
        current = run.current
        wrong = next(name for name, _, _ in BINS if name != current[1])
        self.assertFalse(run.sort(wrong))
        self.assertIs(run.current, current)
        self.assertEqual(run.index, 0)

    def test_disposable_diaper_belongs_in_mixed_waste(self):
        diaper = next(item for item in ITEMS if item[0] == "Disposable diaper")
        self.assertEqual(diaper[1], "mixed")
        self.assertFalse(any(item[0] == "Used tissue" for item in ITEMS))


if __name__ == "__main__":
    unittest.main()
