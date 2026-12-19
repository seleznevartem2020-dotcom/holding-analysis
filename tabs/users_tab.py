# -*- coding: utf-8 -*-
"""Вкладка «Пользователи»."""
import tkinter as tk
from tkinter import messagebox

from config import DANGER, DANGER_HOV, FONT_SMALL, SUCCESS, SUCCESS_HOV
from services import repository
from services.repository import ValidationError
from services.storage import save_data
from ui.theme import T
from ui.widgets import make_button, styled_combo, styled_entry, styled_tree


class UsersTab:
    """Вкладка «Пользователи»."""

    def page_users(self):
        body = self._page_header("Пользователи", "Управление доступом")
        top = tk.Frame(body, bg=T["BG"]); top.pack(fill="x", pady=(0, 15))
        tree = styled_tree(body, ("id", "u", "r", "p"),
                           ("ID", "Логин", "Роль", "Пароль"),
                           (60, 220, 180, 180), height=15)  # пароль показывается маской

        def refresh():
            tree.delete(*tree.get_children())
            for u in self.data["users"].values():
                tree.insert("", "end",
                            values=(u["id"], u["username"], u["role"], "••••••••"))

        def add():
            win = self._dialog("Новый пользователь")
            tk.Label(win, text="Логин", font=FONT_SMALL, bg=T["BG"], fg=T["FG_MUTED"]
                     ).pack(anchor="w", padx=30, pady=(15, 3))
            u = styled_entry(win, 30); u.pack(padx=30, ipady=6)
            tk.Label(win, text="Пароль", font=FONT_SMALL, bg=T["BG"], fg=T["FG_MUTED"]
                     ).pack(anchor="w", padx=30, pady=(10, 3))
            p = styled_entry(win, 30); p.pack(padx=30, ipady=6)
            tk.Label(win, text="Роль", font=FONT_SMALL, bg=T["BG"], fg=T["FG_MUTED"]
                     ).pack(anchor="w", padx=30, pady=(10, 3))
            r = styled_combo(win, ["analyst", "manager", "employee", "admin"], 28)
            r.current(0); r.pack(padx=30)

            def save():
                try:
                    repository.add_user(self.data, u.get(), p.get(), r.get())
                except ValidationError as ex:
                    messagebox.showerror("Ошибка", "\n".join(ex.messages)); return
                save_data(self.data); refresh(); win.destroy()

            make_button(win, "Сохранить", save, color=SUCCESS,
                        hover=SUCCESS_HOV, icon="✓").pack(pady=15)

        def delete():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Внимание", "Выберите пользователя"); return
            uid = tree.set(sel[0], "id")
            if self.current_user and str(self.current_user["id"]) == str(uid):
                messagebox.showerror("Ошибка", "Нельзя удалить собственную учётную запись"); return
            if messagebox.askyesno("Подтверждение", "Удалить пользователя?"):
                repository.delete_user(self.data, uid)
                save_data(self.data); refresh()

        make_button(top, "Добавить", add, color=SUCCESS,
                    hover=SUCCESS_HOV, icon="＋").pack(side="left")
        make_button(top, "Удалить", delete, color=DANGER,
                    hover=DANGER_HOV, icon="🗑").pack(side="left", padx=8)
        tree.pack(fill="both", expand=True)
        refresh()
