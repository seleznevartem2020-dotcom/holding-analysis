# -*- coding: utf-8 -*-
"""Вкладка «Настройки системы»."""
import tkinter as tk
from tkinter import messagebox

from config import FONT_BODY, SUCCESS, SUCCESS_HOV
from services import repository
from services.repository import ValidationError
from services.storage import save_data
from ui.theme import T, apply_theme
from ui.widgets import make_button, setup_ttk_styles, styled_combo, styled_entry


class SettingsTab:
    """Вкладка «Настройки системы»."""

    def page_settings(self):
        body = self._page_header("Настройки системы", "Параметры по умолчанию")
        c = self._card(body); c.pack(fill="x")
        s = self.data["settings"]

        fields = [
            ("Минимальное число показателей", "min_indicators", s["min_indicators"]),
            ("Максимум предприятий",          "max_enterprises", s["max_enterprises"]),
            ("Автосохранение (мин)",           "autosave", s["autosave"]),
        ]
        entries = {}
        for i, (label, key, val) in enumerate(fields):
            tk.Label(c, text=label, font=FONT_BODY, bg=T["BG_CARD"], fg=T["FG"]
                     ).grid(row=i, column=0, sticky="w", padx=20, pady=12)
            e = styled_entry(c, 12); e.insert(0, val)
            e.grid(row=i, column=1, padx=20, pady=12, ipady=5)
            entries[key] = e

        tk.Label(c, text="Тема оформления", font=FONT_BODY, bg=T["BG_CARD"], fg=T["FG"]
                 ).grid(row=3, column=0, sticky="w", padx=20, pady=12)
        th = styled_combo(c, ["Тёмная", "Светлая"], 12); th.set(s["theme"])
        th.grid(row=3, column=1, padx=20, pady=12)

        def save():
            try:
                repository.update_settings(self.data, entries["min_indicators"].get(),
                                           entries["max_enterprises"].get(), entries["autosave"].get(), th.get())
            except ValidationError as ex:
                messagebox.showerror("Ошибка", "\n".join(ex.messages)); return
            save_data(self.data)
            apply_theme(s["theme"])
            setup_ttk_styles()
            messagebox.showinfo("Успех", "Настройки сохранены")
            if self.current_user: self.open_main(self.current_user)

        make_button(c, "Сохранить настройки", save, color=SUCCESS,
                    hover=SUCCESS_HOV, icon="💾"
                    ).grid(row=4, column=0, columnspan=2, pady=20)
