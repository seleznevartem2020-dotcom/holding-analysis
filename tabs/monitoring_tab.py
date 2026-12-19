# -*- coding: utf-8 -*-
"""Вкладка «Мониторинг системы»."""
import os
import tkinter as tk
from datetime import datetime

import config
from config import ACCENT, PURPLE, SUCCESS, WARNING
from services.exporter import HAS_XLSX
from ui.theme import T
from ui.widgets import animate_fade_in


class MonitoringTab:
    """Вкладка «Мониторинг системы»."""

    def page_monitoring(self):
        body = self._page_header("Мониторинг системы", "Состояние базы данных")
        cards = tk.Frame(body, bg=T["BG"]); cards.pack(fill="x", pady=(0, 15))
        self._stat_card(cards, "🏢", "Предприятий", len(self.data["enterprises"]), ACCENT, 0)
        self._stat_card(cards, "📈", "Показателей", len(self.data["indicators"]), SUCCESS, 80)
        self._stat_card(cards, "📅", "Периодов",   len(self.data["periods"]),   WARNING, 160)
        self._stat_card(cards, "📊", "Значений",   len(self.data["values"]),    PURPLE,  240)

        c = self._card(body); c.pack(fill="both", expand=True)
        out = tk.Text(c, bg=T["BG_CARD"], fg=T["FG"],
                      font=("Consolas", 11), relief="flat", padx=20, pady=20)
        out.pack(fill="both", expand=True)
        size = os.path.getsize(config.DATA_FILE) if os.path.exists(config.DATA_FILE) else 0
        out.insert("end", "🔍 СИСТЕМНАЯ ИНФОРМАЦИЯ\n\n")
        out.insert("end", f"  💱 Курсов валют     : {len(self.data['exchange_rates'])}\n")
        out.insert("end", f"  👥 Пользователей    : {len(self.data['users'])}\n\n")
        out.insert("end", f"  📁 Файл данных      : {os.path.abspath(config.DATA_FILE)}\n")
        out.insert("end", f"  📦 Размер файла     : {size:,} байт\n")
        out.insert("end", f"  🕒 Время работы     : {datetime.now():%Y-%m-%d %H:%M:%S}\n")
        out.insert("end", f"  📊 Экспорт Excel    : {'доступен' if HAS_XLSX else 'нет (только CSV)'}\n")
        animate_fade_in(c, delay=320)
