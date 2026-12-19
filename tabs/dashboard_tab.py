# -*- coding: utf-8 -*-
"""Вкладка «Обзор»."""
import tkinter as tk

from config import ACCENT, FONT_BODY, FONT_H2, PURPLE, SUCCESS, WARNING
from services import analytics
from ui.theme import T
from ui.widgets import animate_fade_in, styled_tree


class DashboardTab:
    """Вкладка «Обзор»."""

    def page_dashboard(self):
        body = self._page_header("Обзор",
                                 f"Добро пожаловать, {self.current_user['username']}!")
        stats = tk.Frame(body, bg=T["BG"]); stats.pack(fill="x", pady=(0, 20))
        self._stat_card(stats, "🏢", "Предприятий", len(self.data["enterprises"]), ACCENT,   0)
        self._stat_card(stats, "📈", "Показателей", len(self.data["indicators"]), SUCCESS, 90)
        self._stat_card(stats, "📅", "Периодов",   len(self.data["periods"]),   WARNING, 180)
        self._stat_card(stats, "📊", "Значений",   len(self.data["values"]),    PURPLE,  270)

        c = self._card(body); c.pack(fill="both", expand=True)
        tk.Label(c, text="🕒 Последние внесённые значения", font=FONT_H2,
                 bg=T["BG_CARD"], fg=T["FG"]).pack(anchor="w", padx=15, pady=12)

        if not self.data["values"]:
            tk.Label(c, text="Пока нет данных", font=FONT_BODY,
                     bg=T["BG_CARD"], fg=T["FG_MUTED"]).pack(pady=30)
            return

        tree = styled_tree(c, ("ent", "ind", "period", "val"),
                           ("Предприятие", "Показатель", "Период", "Значение"),
                           (240, 240, 140, 120), height=10)
        tree.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        for row in analytics.latest_values(self.data):
            tree.insert("", "end", values=row)
        animate_fade_in(c, delay=350)
