# -*- coding: utf-8 -*-
"""Вкладка «Отчёты и экспорт»."""
import tkinter as tk
from datetime import datetime
from tkinter import messagebox

from config import ACCENT, ACCENT_HOV, FONT_SMALL, SUCCESS, SUCCESS_HOV
from services import analytics
from services.exporter import HAS_XLSX
from ui.dialogs import export_table
from ui.theme import T
from ui.widgets import make_button, styled_combo, styled_tree


class ReportsTab:
    """Вкладка «Отчёты и экспорт»."""

    def page_reports(self):
        body = self._page_header("Отчёты",
                                 "Сводная аналитика · экспорт в Excel")
        top = self._card(body); top.pack(fill="x", pady=(0, 15))
        row = tk.Frame(top, bg=T["BG_CARD"]); row.pack(padx=15, pady=12)
        tk.Label(row, text="Тип отчёта:", font=FONT_SMALL,
                 bg=T["BG_CARD"], fg=T["FG_MUTED"]).pack(side="left")
        r_var = tk.StringVar(value="По предприятиям")
        cb = styled_combo(row, ["По предприятиям", "По показателям"], 28)
        cb.configure(textvariable=r_var); cb.pack(side="left", padx=10)

        tree = styled_tree(body, ("c1", "c2", "c3"),
                           ("Показатель / Предприятие", "Значение 1", "Значение 2"),
                           (400, 200, 200), height=15)

        current = {"headers": ("Показатель / Предприятие", "Значение 1", "Значение 2"),
                   "rows": []}

        def build():
            tree.delete(*tree.get_children())
            current["rows"] = []
            if r_var.get() == "По предприятиям":
                h = ("Предприятие", "Кол-во показателей", "Сумма значений")
                tree.heading("c1", text=h[0])
                tree.heading("c2", text=h[1])
                tree.heading("c3", text=h[2])
                rows, warns = analytics.report_by_enterprise(self.data)
                if warns:
                    messagebox.showwarning("Курсы валют", "\n".join(warns[:5]))
                h = ("Предприятие", "Кол-во показателей", "Сумма значений, RUB")
                tree.heading("c3", text=h[2])
                for row_data in rows:
                    tree.insert("", "end", values=row_data)
                    current["rows"].append(row_data)
            else:
                h = ("Показатель", "Ед. изм.", "Среднее значение")
                tree.heading("c1", text=h[0])
                tree.heading("c2", text=h[1])
                tree.heading("c3", text=h[2])
                for row_data in analytics.report_by_indicator(self.data):
                    tree.insert("", "end", values=row_data)
                    current["rows"].append(row_data)
            current["headers"] = h

        def export():
            if not current["rows"]:
                messagebox.showwarning("Внимание", "Сначала сформируйте отчёт"); return
            name = f"Отчёт_{datetime.now():%Y%m%d_%H%M%S}"
            path = export_table(current["headers"], current["rows"], name)
            if path:
                kind = "Excel" if path.endswith(".xlsx") else "CSV"
                messagebox.showinfo("Успех",
                    f"Файл сохранён ({kind}):\n{path}")

        btn = tk.Frame(body, bg=T["BG"]); btn.pack(fill="x", pady=10)
        make_button(btn, "Сформировать", build, color=ACCENT,
                    hover=ACCENT_HOV, icon="📄").pack(side="left")
        label = "Excel" if HAS_XLSX else "CSV"
        make_button(btn, f"Экспорт в {label}", export, color=SUCCESS,
                    hover=SUCCESS_HOV, icon="⬇").pack(side="left", padx=8)
        tree.pack(fill="both", expand=True)
        build()
