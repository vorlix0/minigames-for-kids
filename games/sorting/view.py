"""Tkinter interface for the sorting game."""

import tkinter as tk

from .logic import BINS, ITEMS, SortingRun


class SortingGame(tk.Frame):
    def __init__(self, parent, on_back):
        super().__init__(parent)
        controls = tk.Frame(self)
        controls.pack(fill="x")
        tk.Button(controls, text="← Menu", command=on_back).pack(side="left")
        tk.Button(controls, text="Play again", command=self.restart).pack(side="right")
        self.canvas = tk.Canvas(self, width=800, height=460, bg="#e8f7ed",
                                highlightthickness=0)
        self.canvas.pack()
        self.canvas.bind("<ButtonPress-1>", self.press)
        self.canvas.bind("<B1-Motion>", self.drag)
        self.canvas.bind("<ButtonRelease-1>", self.release)
        self.restart()

    def restart(self):
        self.run = SortingRun()
        self.message = "Drag the rubbish to a bin, or tap a bin!"
        self.dragging = False
        self.item_pos = (400, 160)
        self.redraw()

    def redraw(self):
        c = self.canvas
        c.delete("all")
        c.create_text(400, 30, text=self.message, font=("Arial", 15, "bold"),
                      fill="#344b42")
        c.create_text(400, 58, text=f"{self.run.index} / 10",
                      font=("Arial", 12), fill="#344b42")
        if self.run.current:
            x, y = self.item_pos
            c.create_oval(x - 80, y - 80, x + 80, y + 80, fill="#ffffff",
                          outline="#c8e5d1", width=3)
            self.draw_picture(self.run.current, x - 70, y - 70, 1.4)
        else:
            c.create_text(400, 150, text="Great job! You sorted everything!",
                          font=("Arial", 20, "bold"), fill="#39884c")
        for i, (name, label, color) in enumerate(BINS):
            x = 20 + i * 156
            c.create_rectangle(x + 10, 285, x + 136, 400, fill=color, outline="")
            c.create_rectangle(x + 4, 275, x + 142, 290, fill=color, outline="")
            c.create_oval(x + 40, 292, x + 106, 358, fill="white", outline="")
            self.draw_picture(next(item for item in ITEMS if item[1] == name),
                              x + 45, 297, 0.56)
            c.create_text(x + 73, 380, text=label, font=("Arial", 13, "bold"),
                          fill="#252525" if name == "plastic" else "white",
                          justify="center")

    def draw_picture(self, item, x, y, scale):
        for kind, coords, color in item[2]:
            points = [value * scale + (x if i % 2 == 0 else y)
                      for i, value in enumerate(coords)]
            method = "rectangle" if kind == "rect" else kind
            getattr(self.canvas, "create_" + method)(*points, fill=color, outline="")

    def press(self, event):
        if self.run.current and (event.x - 400) ** 2 + (event.y - 160) ** 2 <= 80 ** 2:
            self.dragging = True
        else:
            self.choose_at(event.x, event.y)

    def drag(self, event):
        if self.dragging:
            self.item_pos = (event.x, event.y)
            self.redraw()

    def release(self, event):
        if self.dragging:
            self.dragging = False
            self.item_pos = (400, 160)
            self.choose_at(event.x, event.y)
            self.redraw()

    def choose_at(self, x, y):
        if not self.run.current or not 275 <= y <= 400:
            return
        for i, (name, _, _) in enumerate(BINS):
            if 24 + i * 156 <= x <= 162 + i * 156:
                if self.run.sort(name):
                    self.message = "Well done!" if self.run.current else "Hooray!"
                else:
                    self.message = "Try another bin!"
                self.redraw()
                return
