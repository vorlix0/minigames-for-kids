"""Rules and board layout for animal memory."""

import random


ANIMALS = ("cat", "dog", "rabbit", "frog", "pig", "fox")
PAIR_COUNTS = (3, 4, 6)


def card_rect(index, pairs):
    columns = 3 if pairs == 3 else 4
    rows = (pairs * 2) // columns
    height = 175 if rows == 2 else 120
    step_y = 195 if rows == 2 else 130
    left = (800 - (columns * 150 + (columns - 1) * 20)) / 2
    return left + index % columns * 170, 55 + index // columns * step_y, 150, height


class MemoryRun:
    def __init__(self, pairs=4, rng=None):
        if pairs not in PAIR_COUNTS:
            raise ValueError("Unsupported number of pairs")
        rng = rng or random
        self.cards = rng.sample(ANIMALS, pairs) * 2
        rng.shuffle(self.cards)
        self.revealed = []
        self.matched = set()

    @property
    def won(self):
        return len(self.matched) == len(self.cards)

    def select(self, index):
        if not 0 <= index < len(self.cards):
            raise IndexError("Card index out of range")
        if len(self.revealed) == 2 or index in self.matched or index in self.revealed:
            return "ignored"
        self.revealed.append(index)
        if len(self.revealed) == 1:
            return "first"
        first, second = self.revealed
        if self.cards[first] == self.cards[second]:
            self.matched.update(self.revealed)
            self.revealed.clear()
            return "won" if self.won else "matched"
        return "mismatch"

    def hide_mismatch(self):
        if len(self.revealed) == 2:
            self.revealed.clear()
