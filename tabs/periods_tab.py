# -*- coding: utf-8 -*-
"""Вкладка «Отчётные периоды»."""
import tkinter as tk
from tkinter import messagebox

from config import SUCCESS, SUCCESS_HOV
from services import repository
from services.repository import ValidationError
from services.storage import save_data
from ui.theme import T
from ui.widgets import make_button, styled_tree


class PeriodsTab:
    """Вкладка «Отчётные периоды»."""

    def page_periods(self):
        body = self._page_header("Отчётные периоды", "Периоды для сравнения показателей")
        top = tk.Frame(body, bg=T["BG"]); top.pack(fill="x", pady=(0, 15))
        tree = styled_tree(body, ("id", "name", "start", "end"),
                           ("ID", "Название", "Начало", "Окончание"),
                           (60, 200, 180, 180), height=15)

        def refresh():
            tree.delete(*tree.get_children())
            for p in self.data["periods"].values():
                tree.insert("", "end", values=(p["id"], p["name"],
                                                p["start_date"], p["end_date"]))

        make_button(top, "Добавить", lambda: self._add_period(refresh),
                    color=SUCCESS, hover=SUCCESS_HOV, icon="＋").pack(side="left")
        make_button(top, "Обновить", refresh, color="#475569",
                    hover="#64748b", icon="⟳").pack(side="left", padx=8)
        tree.pack(fill="both", expand=True)
        refresh()

    def _add_period(self, refresh):
        win = self._dialog("Новый отчётный период")
        entries = self._form_fields(win, [
            ("Название (например, Q1 2025)", ""),
            ("Дата начала (ГГГГ-ММ-ДД)", ""),
            ("Дата окончания (ГГГГ-ММ-ДД)", "")])

        def save():
            k_name, k_start, k_end = ("Название (например, Q1 2025)", "Дата начала (ГГГГ-ММ-ДД)",
                                      "Дата окончания (ГГГГ-ММ-ДД)")
            try:
                repository.add_period(self.data, entries[k_name].get(), entries[k_start].get(), entries[k_end].get())
            except ValidationError as ex:
                messagebox.showerror("Ошибка", "\n".join(ex.messages)); return
            save_data(self.data); refresh(); win.destroy()

        make_button(win, "Сохранить", save, color=SUCCESS,
                    hover=SUCCESS_HOV, icon="✓").pack(pady=15)
