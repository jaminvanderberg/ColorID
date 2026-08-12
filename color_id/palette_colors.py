"""Generate maximally spaced export colors for Substance ID maps."""

from __future__ import annotations

import colorsys
import math


def _rgb_distance(a, b) -> float:
    return math.sqrt(
        (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2
    )


def _candidate_colors(count: int = 64):
    colors = [
        (1.0, 0.0, 0.0),
        (0.0, 1.0, 0.0),
        (0.0, 0.0, 1.0),
        (1.0, 1.0, 0.0),
        (1.0, 0.0, 1.0),
        (0.0, 1.0, 1.0),
        (1.0, 0.5, 0.0),
        (0.5, 0.0, 1.0),
    ]
    for i in range(count):
        hue = (i * 0.618033988749895) % 1.0
        for sat, val in ((1.0, 1.0), (1.0, 0.75), (0.85, 1.0), (1.0, 0.55)):
            r, g, b = colorsys.hsv_to_rgb(hue, sat, val)
            colors.append((r, g, b))
    return colors


def next_export_color(existing) -> tuple[float, float, float, float]:
    """Pick an RGB color farthest from existing export colors (RGBA tuples)."""
    existing_rgb = [(c[0], c[1], c[2]) for c in existing]
    if not existing_rgb:
        return (1.0, 0.0, 0.0, 1.0)

    best = None
    best_score = -1.0
    for candidate in _candidate_colors():
        score = min(_rgb_distance(candidate, e) for e in existing_rgb)
        if score > best_score:
            best_score = score
            best = candidate

    if best is None:
        best = (1.0, 1.0, 1.0)
    return (best[0], best[1], best[2], 1.0)


def default_display_color(index: int) -> tuple[float, float, float, float]:
    hue = (index * 0.618033988749895) % 1.0
    r, g, b = colorsys.hsv_to_rgb(hue, 0.55, 0.9)
    return (r, g, b, 1.0)
