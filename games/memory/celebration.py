"""Quiet, short firework animation shared by both interfaces."""

import math


FRAMES = 30
INTERVAL = 0.08
COLORS = ("#ee94a6", "#f0bf50", "#83bbdf", "#9d83c9", "#75bd91")


def particles(frame):
    for burst, (cx, cy) in enumerate(((110, 125), (400, 205), (690, 125))):
        progress = (frame - burst * 4) / 22
        if not 0 <= progress <= 1:
            continue
        distance = 12 + 80 * progress
        radius = 4 + 3 * (1 - progress)
        for i in range(10):
            angle = i * math.tau / 10 + burst * 0.2
            yield (cx + math.cos(angle) * distance,
                   cy + math.sin(angle) * distance + 28 * progress**2,
                   radius, COLORS[(i + burst) % len(COLORS)])
