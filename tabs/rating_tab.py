# -*- coding: utf-8 -*-
"""Вкладка «Рейтинг предприятий»."""
from tkinter import messagebox

from config import ACCENT, ACCENT_HOV
from services import analytics
from ui.widgets import make_button, styled_tree


class RatingTab:
    """Вкладка «Рейтинг предприятий»."""

    def page_rating(self):
        body = self._page_header("Рейтинг предприятий",
                                 "Взвешенная оценка по важности показателей")
        tree = styled_tree(body, ("pos", "name", "score"),
                           ("#", "Предприятие", "Взвешенная сумма"),
                           (60, 400, 200), height=18)

        def build():
            tree.delete(*tree.get_children())
            rating, warns = analytics.rating(self.data)
            if warns:
                messagebox.showwarning("Курсы валют", "\n".join(warns[:5]))
            for i, (name, sc) in enumerate(rating, 1):
                m = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else str(i)
                tree.insert("", "end", values=(m, name, f"{sc:,.2f}"))

        make_button(body, "Пересчитать", build, color=ACCENT,
                    hover=ACCENT_HOV, icon="🏆").pack(anchor="w", pady=(0, 15))
        tree.pack(fill="both", expand=True)
        build()
