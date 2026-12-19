# -*- coding: utf-8 -*-
"""Вкладка «Резервное копирование»."""
import os
import tkinter as tk
from tkinter import messagebox

import config
from config import ACCENT, DANGER, DANGER_HOV, FONT_BODY, SUCCESS, SUCCESS_HOV, WARNING, WARNING_HOV
from services import backup as backup_service
from services.storage import load_data
from ui.theme import T
from ui.widgets import make_button


class BackupTab:
    """Вкладка «Резервное копирование»."""

    def page_backup(self):
        body = self._page_header("Резервное копирование",
                                 "Сохранение и восстановление базы данных")
        info = tk.Text(body, height=14, bg=T["BG_CARD"], fg=T["FG"],
                       font=("Consolas", 10), relief="flat",
                       insertbackground=T["FG"], padx=15, pady=15)
        info.pack(fill="both", expand=True, pady=(0, 15))

        def backup():
            path = backup_service.create_backup(config.DATA_FILE, config.BACKUP_DIR)
            info.insert("end", f"✅ Резервная копия создана:\n{os.path.abspath(path)}\n\n")

        def restore():
            files = backup_service.list_backups(config.BACKUP_DIR)
            if not files:
                messagebox.showinfo("Инфо", "Нет резервных копий"); return
            win = self._dialog("Восстановление данных", "450x400")
            tk.Label(win, text="Выберите файл:", font=FONT_BODY,
                     bg=T["BG"], fg=T["FG"]).pack(pady=10)
            lb = tk.Listbox(win, bg=T["BG_CARD"], fg=T["FG"], font=FONT_BODY,
                            relief="flat", selectbackground=ACCENT)
            lb.pack(fill="both", expand=True, padx=30, pady=10)
            for f in files: lb.insert("end", f)

            def do():
                sel = lb.curselection()
                if not sel: return
                if not messagebox.askyesno("Подтверждение", "Восстановить данные?"): return
                try:
                    backup_service.restore_backup(os.path.join(config.BACKUP_DIR, files[sel[0]]), config.DATA_FILE)
                except ValueError as ex:
                    messagebox.showerror("Ошибка", str(ex)); return
                self.data = load_data(); win.destroy()
                messagebox.showinfo("Успех", "Данные восстановлены")

            make_button(win, "Восстановить", do, color=DANGER,
                        hover=DANGER_HOV, icon="↩").pack(pady=15)

        btn = tk.Frame(body, bg=T["BG"]); btn.pack(fill="x")
        make_button(btn, "Создать копию", backup, color=SUCCESS,
                    hover=SUCCESS_HOV, icon="💾").pack(side="left")
        make_button(btn, "Восстановить", restore, color=WARNING,
                    hover=WARNING_HOV, icon="↩").pack(side="left", padx=8)
        info.insert("end", f"📁 Папка резервных копий: {os.path.abspath(config.BACKUP_DIR)}\n")
