# -*- coding: utf-8 -*-
"""Вкладка «Предприятия»."""
import tkinter as tk
from tkinter import messagebox

from config import SUCCESS, SUCCESS_HOV
from services import repository
from services.repository import ValidationError
from services.storage import save_data
from ui.theme import T
from ui.widgets import make_button, styled_tree


class EnterprisesTab:
    """Вкладка «Предприятия»."""

    def page_enterprises(self):
        body = self._page_header("Предприятия", "Справочник предприятий холдинга")
        top = tk.Frame(body, bg=T["BG"]); top.pack(fill="x", pady=(0, 15))
        tree = styled_tree(body,
                           ("id", "name", "req", "phone", "contact"),
                           ("ID", "Название", "Реквизиты", "Телефон", "Контактное лицо"),
                           (60, 240, 240, 150, 200), height=15)

        def refresh():
            tree.delete(*tree.get_children())
            for e in self.data["enterprises"].values():
                tree.insert("", "end", values=(e["id"], e["name"], e["requisites"],
                                                e["phone"], e["contact_person"]))

        make_button(top, "Добавить", lambda: self._add_enterprise(refresh),
                    color=SUCCESS, hover=SUCCESS_HOV, icon="＋").pack(side="left")
        make_button(top, "Обновить", refresh, color="#475569",
                    hover="#64748b", icon="⟳").pack(side="left", padx=8)
        tree.pack(fill="both", expand=True)
        refresh()

    def _add_enterprise(self, refresh):
        win = self._dialog("Добавление предприятия")
        entries = self._form_fields(win, [
            ("Название", ""), ("Реквизиты", ""),
            ("Телефон", ""), ("Контактное лицо", "")])

        def save():
            try:
                repository.add_enterprise(self.data, entries["Название"].get(), entries["Реквизиты"].get(),
                                          entries["Телефон"].get(), entries["Контактное лицо"].get())
            except ValidationError as ex:
                messagebox.showerror("Ошибка", "\n".join(ex.messages)); return
            save_data(self.data); refresh(); win.destroy()

        make_button(win, "Сохранить", save, color=SUCCESS,
                    hover=SUCCESS_HOV, icon="✓").pack(pady=15)
