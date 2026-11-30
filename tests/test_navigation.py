import tkinter as tk
import unittest
from types import SimpleNamespace

from main import App
from games.maze.view import MazeGame
from games.sorting.logic import BINS
from games.sorting.view import SortingGame
from games.memory.view import MemoryGame
from games.memory.celebration import FRAMES
from games.memory.logic import card_rect


class NavigationTests(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(f"Tk display unavailable: {error}")
        self.root.withdraw()
        self.addCleanup(self.root.destroy)
        self.app = App(self.root)

    def button(self, text):
        def find(widget):
            for child in widget.winfo_children():
                if isinstance(child, tk.Button) and child.cget("text") == text:
                    return child
                result = find(child)
                if result is not None:
                    return result
            return None

        result = find(self.app.current_screen)
        self.assertIsNotNone(result, text)
        return result

    def test_menu_options_game_and_back(self):
        self.button("Maze").invoke()
        self.assertIsNotNone(self.button("Start"))
        self.app.maze_theme.set("Unicorn")
        self.app.maze_color.set("Red")
        self.button("Start").invoke()
        game = self.app.current_screen
        self.assertIsInstance(game, MazeGame)
        self.assertEqual(game.theme_name.get(), "Unicorn")
        self.assertEqual(game.color.get(), "Red")
        game.start_move((1, 0))
        self.button("← Options").invoke()
        self.assertIsNone(game.move_job)
        self.assertEqual(self.app.maze_theme.get(), "Unicorn")
        self.assertEqual(self.app.maze_color.get(), "Red")
        self.button("Back").invoke()
        self.assertIsNotNone(self.button("Maze"))

    def test_sorting_navigation_and_interactions(self):
        self.button("Sorting").invoke()
        game = self.app.current_screen
        self.assertIsInstance(game, SortingGame)
        texts = [game.canvas.itemcget(item, "text")
                 for item in game.canvas.find_all()
                 if game.canvas.type(item) == "text"]
        self.assertNotIn(game.run.current[0], texts)

        correct = next(i for i, bin_info in enumerate(BINS)
                       if bin_info[0] == game.run.current[1])
        wrong = (correct + 1) % len(BINS)
        game.choose_at(93 + wrong * 156, 330)
        self.assertEqual(game.run.index, 0)
        self.assertEqual(game.message, "Try another bin!")
        game.press(SimpleNamespace(x=400, y=150))
        game.drag(SimpleNamespace(x=93 + correct * 156, y=330))
        game.release(SimpleNamespace(x=93 + correct * 156, y=330))
        self.assertEqual(game.run.index, 1)
        while game.run.current:
            game.redraw()
            correct = next(i for i, bin_info in enumerate(BINS)
                           if bin_info[0] == game.run.current[1])
            game.press(SimpleNamespace(x=93 + correct * 156, y=330))
        self.assertEqual(game.run.index, 10)
        self.button("Play again").invoke()
        self.assertEqual(game.run.index, 0)
        self.button("← Menu").invoke()
        self.assertIsNotNone(self.button("Sorting"))

    def test_memory_mismatch_restart_and_back(self):
        self.button("Memory").invoke()
        self.button("Start").invoke()
        game = self.app.current_screen
        self.assertIsInstance(game, MemoryGame)
        first = 0
        second = next(i for i, card in enumerate(game.run.cards)
                      if card != game.run.cards[first])

        def tap(i):
            game.press(SimpleNamespace(x=75 + i % 4 * 170, y=65 + i // 4 * 195))

        tap(first)
        tap(second)
        self.assertIsNotNone(game.hide_job)
        self.assertEqual(len(game.run.revealed), 2)
        self.button("Play again").invoke()
        self.assertIsNone(game.hide_job)
        self.assertEqual(game.run.revealed, [])
        first = 0
        second = next(i for i, card in enumerate(game.run.cards)
                      if card != game.run.cards[first])
        tap(first)
        tap(second)
        self.button("← Options").invoke()
        self.assertIsNone(game.hide_job)
        self.button("Back").invoke()
        self.assertIsNotNone(self.button("Memory"))

    def test_memory_celebrates_win_and_cancels_on_restart_and_exit(self):
        self.button("Memory").invoke()
        self.button("Start").invoke()
        game = self.app.current_screen

        def win():
            for animal in set(game.run.cards):
                for i, card in enumerate(game.run.cards):
                    if card == animal:
                        game.press(SimpleNamespace(x=75 + i % 4 * 170,
                                                   y=65 + i // 4 * 195))

        win()
        self.assertTrue(game.run.won)
        self.assertIsNotNone(game.celebration_job)
        self.button("Play again").invoke()
        self.assertIsNone(game.celebration_job)
        self.assertIsNone(game.celebration_frame)
        win()
        game.after_cancel(game.celebration_job)
        game.celebration_frame = FRAMES
        game.animate_celebration()
        self.assertIsNone(game.celebration_job)
        self.assertIsNone(game.celebration_frame)
        self.assertTrue(game.run.won)
        self.button("Play again").invoke()
        win()
        self.button("← Options").invoke()
        self.assertIsNone(game.celebration_job)

    def test_memory_card_selection_is_kept_on_restart_and_back(self):
        self.button("Memory").invoke()
        for cards in (6, 8, 12):
            self.app.memory_cards.set(cards)
            self.button("Start").invoke()
            game = self.app.current_screen
            self.assertEqual(len(game.run.cards), cards)
            self.button("Play again").invoke()
            self.assertEqual(len(game.run.cards), cards)
            for i in range(len(game.run.cards)):
                x, y, width, height = card_rect(i, game.pairs)
                game.press(SimpleNamespace(x=x + width / 2, y=y + height / 2))
                self.assertIn(i, game.run.matched | set(game.run.revealed))
                if len(game.run.revealed) == 2:
                    game.after_cancel(game.hide_job)
                    game.hide_job = None
                    game.hide_mismatch()
            self.button("← Options").invoke()
            self.assertEqual(self.app.memory_cards.get(), cards)


if __name__ == "__main__":
    unittest.main()
