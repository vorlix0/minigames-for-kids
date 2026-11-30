"""Tkinter interface for animal memory."""

import tkinter as tk

from .animals import ANIMAL_PICTURES
from .celebration import FRAMES, INTERVAL, particles
from .logic import MemoryRun, card_rect


class MemoryGame(tk.Frame):
    def __init__(self, parent, on_back, pairs=4):
        super().__init__(parent)
        self.hide_job = None
        self.celebration_job = None
        self.celebration_frame = None
        self.pairs = pairs
        controls = tk.Frame(self)
        controls.pack(fill="x")
        tk.Button(controls, text="← Options", command=on_back).pack(side="left")
        tk.Button(controls, text="Play again", command=self.restart).pack(side="right")
        self.canvas = tk.Canvas(self, width=800, height=460, bg="#e8f7ed",
                                highlightthickness=0)
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.press)
        self.restart()

    def cancel_hide(self):
        if self.hide_job is not None:
            self.after_cancel(self.hide_job)
            self.hide_job = None

    def destroy(self):
        self.cancel_hide()
        self.cancel_celebration()
        super().destroy()

    def restart(self):
        self.cancel_hide()
        self.cancel_celebration()
        self.run = MemoryRun(self.pairs)
        self.redraw()

    def cancel_celebration(self):
        if self.celebration_job is not None:
            self.after_cancel(self.celebration_job)
            self.celebration_job = None
        self.celebration_frame = None

    def celebrate(self):
        self.celebration_frame = 0
        self.animate_celebration()

    def animate_celebration(self):
        self.celebration_job = None
        if self.celebration_frame >= FRAMES:
            self.celebration_frame = None
            self.redraw()
            return
        self.redraw()
        self.celebration_frame += 1
        self.celebration_job = self.after(int(INTERVAL * 1000), self.animate_celebration)

    def redraw(self):
        c = self.canvas
        c.delete("all")
        message = "Great job!" if self.run.won else "Find the matching animals!"
        c.create_text(400, 28, text=message, font=("Arial", 16, "bold"), fill="#344b42")
        for i, animal in enumerate(self.run.cards):
            x, y, width, height = card_rect(i, self.pairs)
            visible = i in self.run.matched or i in self.run.revealed
            c.create_rectangle(x, y, x + width, y + height,
                               fill="#fffefa" if visible else "#a5cdea",
                               outline="#7bacc5", width=3)
            if visible:
                scale = min(1.2, (height - 24) / 100)
                ox, oy = x + (width - 100 * scale) / 2, y + (height - 100 * scale) / 2
                for kind, coords, color in ANIMAL_PICTURES[animal]:
                    points = [value * scale + (ox if j % 2 == 0 else oy)
                              for j, value in enumerate(coords)]
                    method = "rectangle" if kind == "rect" else kind
                    getattr(c, "create_" + method)(*points, fill=color, outline="")
            else:
                c.create_text(x + width / 2, y + height / 2, text="?",
                              font=("Arial", int(height * 0.34), "bold"),
                              fill="#ffffff")
        if self.celebration_frame is not None:
            for x, y, radius, color in particles(self.celebration_frame):
                c.create_oval(x - radius, y - radius, x + radius, y + radius,
                              fill=color, outline="")

    def press(self, event):
        for i in range(len(self.run.cards)):
            x, y, width, height = card_rect(i, self.pairs)
            if x <= event.x <= x + width and y <= event.y <= y + height:
                result = self.run.select(i)
                self.redraw()
                if result == "mismatch":
                    self.hide_job = self.after(1200, self.hide_mismatch)
                elif result == "won":
                    self.celebrate()
                break

    def hide_mismatch(self):
        self.hide_job = None
        self.run.hide_mismatch()
        self.redraw()
