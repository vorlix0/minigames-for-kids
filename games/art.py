"""Shared vector drawing primitives, using a 100 by 100 coordinate space."""


def curve(start, *segments):
    points = list(start)
    x, y = start
    for segment in segments:
        if len(segment) == 2:
            x, y = segment
            points.extend((x, y))
        else:
            x1, y1, x2, y2, x3, y3 = segment
            for step in range(1, 13):
                t = step / 12
                u = 1 - t
                points.extend((
                    u**3 * x + 3 * u**2 * t * x1 + 3 * u * t**2 * x2 + t**3 * x3,
                    u**3 * y + 3 * u**2 * t * y1 + 3 * u * t**2 * y2 + t**3 * y3,
                ))
            x, y = x3, y3
    return tuple(points)


def rounded(x1, y1, x2, y2, r, color):
    return ("polygon", curve(
        (x1 + r, y1), (x2 - r, y1), (x2, y1, x2, y1, x2, y1 + r),
        (x2, y2 - r), (x2, y2, x2, y2, x2 - r, y2),
        (x1 + r, y2), (x1, y2, x1, y2, x1, y2 - r),
        (x1, y1 + r), (x1, y1, x1, y1, x1 + r, y1),
    ), color)


def face(x=50, y=57, size=1):
    def oval(dx1, dy1, dx2, dy2, color):
        return ("oval", (x + dx1 * size, y + dy1 * size,
                         x + dx2 * size, y + dy2 * size), color)

    return (
        oval(-23, 2, -15, 7, "#f5a9ae"),
        oval(15, 2, 23, 7, "#f5a9ae"),
        oval(-13, -5, -7, 3, "#534651"),
        oval(7, -5, 13, 3, "#534651"),
        ("polygon", curve(
            (x - 5 * size, y + 5 * size),
            (x - 3 * size, y + 10 * size, x + 3 * size, y + 10 * size,
             x + 5 * size, y + 5 * size),
            (x + 3 * size, y + 13 * size, x - 3 * size, y + 13 * size,
             x - 5 * size, y + 5 * size),
        ), "#534651"),
    )


def shape(color, start, *segments):
    return ("polygon", curve(start, *segments), color)
