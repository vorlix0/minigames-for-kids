import random
import unittest
from collections import Counter

from games.memory.animals import ANIMAL_PICTURES
from games.memory.logic import ANIMALS, PAIR_COUNTS, MemoryRun, card_rect


class MemoryTests(unittest.TestCase):
    def setUp(self):
        self.run = MemoryRun(rng=random.Random(42))

    def test_round_has_four_pairs_and_can_be_completed(self):
        counts = Counter(self.run.cards)
        self.assertEqual(len(counts), 4)
        self.assertTrue(all(count == 2 for count in counts.values()))
        for animal in counts:
            pair = [i for i, card in enumerate(self.run.cards) if card == animal]
            self.assertEqual(self.run.select(pair[0]), "first")
            result = self.run.select(pair[1])
            self.assertEqual(result, "won" if self.run.won else "matched")
            self.assertEqual(self.run.select(pair[0]), "ignored")
        self.assertTrue(self.run.won)

    def test_supported_sizes_have_distinct_pairs_and_fit_the_board(self):
        self.assertEqual(set(ANIMALS), set(ANIMAL_PICTURES))
        for pairs in PAIR_COUNTS:
            with self.subTest(pairs=pairs):
                run = MemoryRun(pairs, random.Random(1))
                counts = Counter(run.cards)
                self.assertEqual(len(counts), pairs)
                self.assertTrue(all(count == 2 for count in counts.values()))
                boxes = [card_rect(i, pairs) for i in range(len(run.cards))]
                for i, (x, y, width, height) in enumerate(boxes):
                    self.assertTrue(0 <= x < x + width <= 800)
                    self.assertTrue(0 <= y < y + height <= 460)
                    for other_x, other_y, other_w, other_h in boxes[i + 1:]:
                        self.assertTrue(x + width < other_x or other_x + other_w < x
                                        or y + height < other_y or other_y + other_h < y)
        with self.assertRaises(ValueError):
            MemoryRun(5)

    def test_mismatch_stays_visible_until_hidden_and_blocks_other_cards(self):
        first = 0
        second = next(i for i, card in enumerate(self.run.cards)
                      if card != self.run.cards[first])
        third = next(i for i in range(len(self.run.cards)) if i not in (first, second))
        self.assertEqual(self.run.select(first), "first")
        self.assertEqual(self.run.select(first), "ignored")
        self.assertEqual(self.run.select(second), "mismatch")
        self.assertEqual(self.run.select(third), "ignored")
        self.assertEqual(self.run.revealed, [first, second])
        self.run.hide_mismatch()
        self.assertEqual(self.run.revealed, [])
        self.assertEqual(self.run.select(third), "first")
        with self.assertRaises(IndexError):
            self.run.select(-1)


if __name__ == "__main__":
    unittest.main()
