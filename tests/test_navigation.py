import tkinter as tk
import unittest
from types import SimpleNamespace

from main import App
from games.maze.view import MazeGame
from games.sorting.logic import BINS
from games.sorting.view import SortingGame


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


if __name__ == "__main__":
    unittest.main()
