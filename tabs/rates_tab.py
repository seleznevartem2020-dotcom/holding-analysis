# -*- coding: utf-8 -*-
"""Вкладка «Курсы валют»."""
import tkinter as tk
from datetime import datetime
from tkinter import messagebox

from config import FONT_SMALL, SUCCESS, SUCCESS_HOV
from services import repository
from services.repository import ValidationError
from services.storage import save_data
from ui.theme import T
from ui.widgets import make_button, styled_combo, styled_entry, styled_tree


class RatesTab:
    """Вкладка «Курсы валют»."""

    def page_rates(self):
        body = self._page_header("Курсы валют",
                                 "Управление курсами для пересчёта показателей")
        top = tk.Frame(body, bg=T["BG"]); top.pack(fill="x", pady=(0, 15))
        tree = styled_tree(body, ("id", "fr", "to", "date", "rate"),
                           ("ID", "Из", "В", "Дата", "Курс"),
                           (60, 120, 120, 180, 150), height=15)

        def refresh():
            tree.delete(*tree.get_children())
            for r in self.data["exchange_rates"]:
                cf = self.data["currencies"][str(r["currency_from"])]["code"]
                ct = self.data["currencies"][str(r["currency_to"])]["code"]
                tree.insert("", "end", values=(r["id"], cf, ct, r["date"], r["rate"]))

        make_button(top, "Добавить курс", lambda: self._add_rate(refresh),
                    color=SUCCESS, hover=SUCCESS_HOV, icon="＋").pack(side="left")
        make_button(top, "Обновить", refresh, color="#475569",
                    hover="#64748b", icon="⟳").pack(side="left", padx=8)
        tree.pack(fill="both", expand=True)
        refresh()

    def _add_rate(self, refresh):
        win = self._dialog("Новый курс валют")
        currs = [f"{c['id']}: {c['code']}" for c in self.data["currencies"].values()]

        tk.Label(win, text="Из валюты", font=FONT_SMALL, bg=T["BG"], fg=T["FG_MUTED"]
                 ).pack(anchor="w", padx=30, pady=(15, 3))
        fr = styled_combo(win, currs, 30); fr.current(1); fr.pack(padx=30)
        tk.Label(win, text="В валюту", font=FONT_SMALL, bg=T["BG"], fg=T["FG_MUTED"]
                 ).pack(anchor="w", padx=30, pady=(10, 3))
        to = styled_combo(win, currs, 30); to.current(0); to.pack(padx=30)
        tk.Label(win, text="Дата", font=FONT_SMALL, bg=T["BG"], fg=T["FG_MUTED"]
                 ).pack(anchor="w", padx=30, pady=(10, 3))
        dt = styled_entry(win, 32); dt.insert(0, datetime.now().strftime("%Y-%m-%d"))
        dt.pack(padx=30, ipady=6)
        tk.Label(win, text="Курс", font=FONT_SMALL, bg=T["BG"], fg=T["FG_MUTED"]
                 ).pack(anchor="w", padx=30, pady=(10, 3))
        rt = styled_entry(win, 32); rt.pack(padx=30, ipady=6)

        def save():
            code = lambda cb: cb.get().split(": ")[1]
            try:
                repository.add_rate(self.data, code(fr), code(to), dt.get(), rt.get())
            except ValidationError as ex:
                messagebox.showerror("Ошибка", "\n".join(ex.messages)); return
            save_data(self.data); refresh(); win.destroy()

        make_button(win, "Сохранить", save, color=SUCCESS,
                    hover=SUCCESS_HOV, icon="✓").pack(pady=15)
