"""Kivy interface for animal memory."""

from kivy.clock import Clock
from kivy.core.text import Label as CoreLabel
from kivy.graphics import Color, Ellipse, Mesh, Rectangle
from kivy.graphics.tesselator import TYPE_POLYGONS, WINDING_ODD, Tesselator
from kivy.uix.widget import Widget
from kivy.utils import get_color_from_hex

from .animals import ANIMAL_PICTURES
from .celebration import FRAMES, INTERVAL, particles
from .logic import MemoryRun, card_rect


class MemoryWidget(Widget):
    def __init__(self, pairs=4, **kwargs):
        super().__init__(**kwargs)
        self.pairs = pairs
        self.hide_event = None
        self.celebration_event = None
        self.celebration_frame = None
        self.bind(pos=self.redraw, size=self.redraw)
        self.restart()

    def cancel_hide(self):
        if self.hide_event is not None:
            self.hide_event.cancel()
            self.hide_event = None

    def restart(self, *_):
        self.cancel_hide()
        self.cancel_celebration()
        self.run = MemoryRun(self.pairs)
        self.redraw()

    def cancel_celebration(self):
        if self.celebration_event is not None:
            self.celebration_event.cancel()
            self.celebration_event = None
        self.celebration_frame = None

    def celebrate(self):
        self.celebration_frame = 0
        self.animate_celebration(0)

    def animate_celebration(self, _dt):
        self.celebration_event = None
        if self.celebration_frame >= FRAMES:
            self.celebration_frame = None
            self.redraw()
            return
        self.redraw()
        self.celebration_frame += 1
        self.celebration_event = Clock.schedule_once(self.animate_celebration, INTERVAL)

    def transform(self):
        scale = min(max(self.width, 1) / 800, max(self.height, 1) / 460)
        return scale, (self.x + (self.width - 800 * scale) / 2,
                       self.y + (self.height - 460 * scale) / 2)

    def rect(self, x1, y1, x2, y2, color, oval=False):
        scale, (ox, oy) = self.transform()
        Color(*get_color_from_hex(color))
        drawable = Ellipse if oval else Rectangle
        drawable(pos=(ox + x1 * scale, oy + (460 - y2) * scale),
                 size=((x2 - x1) * scale, (y2 - y1) * scale))

    def picture(self, animal, x, y, size):
        scale, (ox, oy) = self.transform()
        for kind, coords, color in ANIMAL_PICTURES[animal]:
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
        label = CoreLabel(text=value, font_size=max(1, size * scale), bold=True)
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
            message = "Great job!" if self.run.won else "Find the matching animals!"
            self.text(message, 400, 28, 22, "#344b42")
            for i, animal in enumerate(self.run.cards):
                x, y, width, height = card_rect(i, self.pairs)
                visible = i in self.run.matched or i in self.run.revealed
                self.rect(x, y, x + width, y + height, "#7bacc5")
                self.rect(x + 3, y + 3, x + width - 3, y + height - 3,
                          "#fffefa" if visible else "#a5cdea")
                if visible:
                    size = min(1.2, (height - 24) / 100)
                    self.picture(animal, x + (width - 100 * size) / 2,
                                 y + (height - 100 * size) / 2, size)
                else:
                    self.text("?", x + width / 2, y + height / 2, height * 0.46, "#ffffff")
            if self.celebration_frame is not None:
                for x, y, radius, color in particles(self.celebration_frame):
                    self.rect(x - radius, y - radius, x + radius, y + radius,
                              color, oval=True)

    def on_touch_down(self, touch):
        if not self.collide_point(*touch.pos):
            return super().on_touch_down(touch)
        scale, (ox, oy) = self.transform()
        x, y = (touch.x - ox) / scale, 460 - (touch.y - oy) / scale
        for i in range(len(self.run.cards)):
            left, top, width, height = card_rect(i, self.pairs)
            if left <= x <= left + width and top <= y <= top + height:
                result = self.run.select(i)
                self.redraw()
                if result == "mismatch":
                    self.hide_event = Clock.schedule_once(self.hide_mismatch, 1.2)
                elif result == "won":
                    self.celebrate()
                break
        return True

    def hide_mismatch(self, _dt):
        self.hide_event = None
        self.run.hide_mismatch()
        self.redraw()
