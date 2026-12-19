# -*- coding: utf-8 -*-
"""Текущая тема оформления (общий словарь T изменяется на месте)."""
from config import THEMES

T = dict(THEMES["Тёмная"])


def apply_theme(name):
    T.clear()
    T.update(THEMES.get(name, THEMES["Тёмная"]))


def lerp_color(c1, c2, t):
    c1 = c1.lstrip("#"); c2 = c2.lstrip("#")
    r1, g1, b1 = int(c1[0:2], 16), int(c1[2:4], 16), int(c1[4:6], 16)
    r2, g2, b2 = int(c2[0:2], 16), int(c2[2:4], 16), int(c2[4:6], 16)
    return "#{:02x}{:02x}{:02x}".format(
        int(r1 + (r2 - r1) * t),
        int(g1 + (g2 - g1) * t),
        int(b1 + (b2 - b1) * t))
