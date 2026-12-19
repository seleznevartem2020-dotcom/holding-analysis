# -*- coding: utf-8 -*-
"""Вкладка «Показатели»."""
import tkinter as tk
from tkinter import messagebox

from config import FONT_SMALL, SUCCESS, SUCCESS_HOV
from services import repository
from services.repository import ValidationError
from services.storage import save_data
from ui.theme import T
from ui.widgets import make_button, styled_combo, styled_entry, styled_tree


class IndicatorsTab:
    """Вкладка «Показатели»."""

    def page_indicators(self):
        body = self._page_header("Показатели", "Справочник финансовых показателей")
        top = tk.Frame(body, bg=T["BG"]); top.pack(fill="x", pady=(0, 15))
        tree = styled_tree(body, ("id", "name", "unit", "imp"),
                           ("ID", "Название", "Ед. изм.", "Важность"),
                           (60, 300, 120, 120), height=15)

        def refresh():
            tree.delete(*tree.get_children())
            for i in self.data["indicators"].values():
                tree.insert("", "end",
                            values=(i["id"], i["name"], i["unit"], i["importance"]))

        make_button(top, "Добавить", lambda: self._add_indicator(refresh),
                    color=SUCCESS, hover=SUCCESS_HOV, icon="＋").pack(side="left")
        make_button(top, "Обновить", refresh, color="#475569",
                    hover="#64748b", icon="⟳").pack(side="left", padx=8)
        tree.pack(fill="both", expand=True)
        refresh()

    def _add_indicator(self, refresh):
        win = self._dialog("Добавление показателя")
        tk.Label(win, text="Название", font=FONT_SMALL, bg=T["BG"], fg=T["FG_MUTED"]
                 ).pack(anchor="w", padx=30, pady=(10, 3))
        name = styled_entry(win, 35); name.pack(padx=30, ipady=6)
        tk.Label(win, text="Единица измерения", font=FONT_SMALL, bg=T["BG"], fg=T["FG_MUTED"]
                 ).pack(anchor="w", padx=30, pady=(10, 3))
        unit = styled_combo(win, ["RUB", "USD", "EUR"], 33); unit.current(0); unit.pack(padx=30)
        tk.Label(win, text="Важность (число)", font=FONT_SMALL, bg=T["BG"], fg=T["FG_MUTED"]
                 ).pack(anchor="w", padx=30, pady=(10, 3))
        imp = styled_entry(win, 35); imp.pack(padx=30, ipady=6)

        def save():
            try:
                repository.add_indicator(self.data, name.get(), unit.get(), imp.get())
            except ValidationError as ex:
                messagebox.showerror("Ошибка", "\n".join(ex.messages)); return
            save_data(self.data); refresh(); win.destroy()

        make_button(win, "Сохранить", save, color=SUCCESS,
                    hover=SUCCESS_HOV, icon="✓").pack(pady=15)
