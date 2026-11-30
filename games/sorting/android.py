"""Kivy interface for the sorting game."""

from kivy.core.text import Label as CoreLabel
from kivy.graphics import Color, Ellipse, Mesh, Rectangle
from kivy.graphics.tesselator import TYPE_POLYGONS, WINDING_ODD, Tesselator
from kivy.uix.widget import Widget
from kivy.utils import get_color_from_hex

from .logic import BINS, ITEMS, SortingRun


class SortingWidget(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bind(pos=self.redraw, size=self.redraw)
        self.touch_in_progress = None
        self.restart()

    def restart(self, *_):
        self.run = SortingRun()
        self.message = "Drag the rubbish to a bin, or tap a bin!"
        self.item_pos = (400, 160)
        self.touch_in_progress = None
        self.redraw()

    def transform(self):
        scale = min(max(self.width, 1) / 800, max(self.height, 1) / 460)
        return scale, (self.x + (self.width - 800 * scale) / 2,
                       self.y + (self.height - 460 * scale) / 2)

    def world(self, x, y):
        scale, (ox, oy) = self.transform()
        return (x - ox) / scale, 460 - (y - oy) / scale

    def rect(self, x1, y1, x2, y2, color, oval=False):
        scale, (ox, oy) = self.transform()
        Color(*get_color_from_hex(color))
        shape = Ellipse if oval else Rectangle
        shape(pos=(ox + x1 * scale, oy + (460 - y2) * scale),
              size=((x2 - x1) * scale, (y2 - y1) * scale))

    def picture(self, item, x, y, size):
        scale, (ox, oy) = self.transform()
        for kind, coords, color in item[2]:
            points = [value * size + (x if i % 2 == 0 else y)
                      for i, value in enumerate(coords)]
            if kind != "polygon":
                self.rect(*points, color, oval=kind == "oval")
                continue
            flat = []
            for px, py in zip(points[::2], points[1::2]):
                flat.extend((ox + px * scale, oy + (460 - py) * scale))
            tess = Tesselator()
            tess.add_contour(flat)
            if tess.tesselate(WINDING_ODD, TYPE_POLYGONS):
                Color(*get_color_from_hex(color))
                for vertices, indices in tess.meshes:
                    Mesh(vertices=vertices, indices=indices, mode="triangle_fan")

    def text(self, value, x, y, size, color):
        scale, (ox, oy) = self.transform()
        label = CoreLabel(text=value, font_size=max(1, size * scale), bold=True,
                          halign="center")
        label.refresh()
        texture = label.texture
        Color(*get_color_from_hex(color))
        Rectangle(texture=texture,
                  pos=(ox + x * scale - texture.width / 2,
                       oy + (460 - y) * scale - texture.height / 2),
                  size=texture.size)

    def redraw(self, *_):
        if not hasattr(self, "run"):
            return
        self.canvas.clear()
        with self.canvas:
            self.rect(0, 0, 800, 460, "#e8f7ed")
            self.text(self.message, 400, 30, 20, "#344b42")
            self.text(f"{self.run.index} / 10", 400, 58, 16, "#344b42")
            if self.run.current:
                x, y = self.item_pos
                self.rect(x - 80, y - 80, x + 80, y + 80, "#ffffff", oval=True)
                self.picture(self.run.current, x - 70, y - 70, 1.4)
            else:
                self.text("Great job! You sorted everything!", 400, 150, 25, "#39884c")
            for i, (name, label, color) in enumerate(BINS):
                x = 20 + i * 156
                self.rect(x + 10, 285, x + 136, 400, color)
                self.rect(x + 4, 275, x + 142, 290, color)
                self.rect(x + 40, 292, x + 106, 358, "#ffffff", oval=True)
                self.picture(next(item for item in ITEMS if item[1] == name),
                             x + 45, 297, 0.56)
                self.text(label, x + 73, 380, 18,
                          "#252525" if name == "plastic" else "#ffffff")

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

    def on_touch_down(self, touch):
        if not self.collide_point(*touch.pos) or self.touch_in_progress is not None:
            return super().on_touch_down(touch)
        x, y = self.world(*touch.pos)
        if self.run.current and (x - 400) ** 2 + (y - 160) ** 2 <= 80 ** 2:
            self.touch_in_progress = touch
            touch.grab(self)
        else:
            self.choose_at(x, y)
        return True

    def on_touch_move(self, touch):
        if touch is self.touch_in_progress:
            self.item_pos = self.world(*touch.pos)
            self.redraw()
            return True
        return super().on_touch_move(touch)

    def on_touch_up(self, touch):
        if touch is self.touch_in_progress:
            touch.ungrab(self)
            self.touch_in_progress = None
            self.item_pos = (400, 160)
            self.choose_at(*self.world(*touch.pos))
            self.redraw()
            return True
        return super().on_touch_up(touch)
