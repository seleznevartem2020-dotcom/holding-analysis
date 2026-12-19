# -*- coding: utf-8 -*-
"""Вкладка «Аналитический поиск»."""
import tkinter as tk
from datetime import datetime
from tkinter import messagebox

import create_db
import search_engine
from config import ACCENT, ACCENT_HOV, FONT_SMALL, SUCCESS, SUCCESS_HOV
from ui.dialogs import export_table
from ui.theme import T
from ui.widgets import make_button, styled_combo, styled_entry, styled_tree


class SearchTab:
    """Вкладка «Аналитический поиск»."""

    def page_search(self):
        body = self._page_header("Аналитический поиск",
                                 "Запрос на естественном языке или фильтры по любым критериям")
        try:                                  # актуальный слепок данных в SQLite (схема из create_db.py)
            conn = create_db.connect(); create_db.create_schema(conn, with_users=False)
            create_db.import_data(conn, self.data)
        except Exception as ex:
            messagebox.showerror("Ошибка БД", str(ex)); return

        q_card = self._card(body); q_card.pack(fill="x", pady=(0, 10))
        row = tk.Frame(q_card, bg=T["BG_CARD"]); row.pack(fill="x", padx=15, pady=12)
        q_entry = styled_entry(row, 70); q_entry.pack(side="left", ipady=6, fill="x", expand=True)
        q_entry.insert(0, "выручка по предприятиям за 2025")

        f_card = self._card(body); f_card.pack(fill="x", pady=(0, 10))
        fr = tk.Frame(f_card, bg=T["BG_CARD"]); fr.pack(fill="x", padx=15, pady=10)
        ents = ["Все"] + [f"{r['id']}: {r['name']}" for r in conn.execute("SELECT id,name FROM enterprises")]
        inds = ["Все"] + [f"{r['id']}: {r['name']}" for r in conn.execute("SELECT id,name FROM indicators")]
        pers = ["Все"] + [f"{r['id']}: {r['name']}" for r in conn.execute("SELECT id,name FROM periods ORDER BY start_date")]
        widgets = {}
        def combo(label, values, key, col, w=22):
            tk.Label(fr, text=label, font=FONT_SMALL, bg=T["BG_CARD"], fg=T["FG_MUTED"]
                     ).grid(row=0, column=col, sticky="w", padx=6)
            cb = styled_combo(fr, values, w); cb.current(0); cb.grid(row=1, column=col, padx=6)
            widgets[key] = cb
        def entry(label, key, col):
            tk.Label(fr, text=label, font=FONT_SMALL, bg=T["BG_CARD"], fg=T["FG_MUTED"]
                     ).grid(row=2, column=col, sticky="w", padx=6, pady=(8, 0))
            e = styled_entry(fr, 16); e.grid(row=3, column=col, padx=6, ipady=4); widgets[key] = e
        combo("Предприятие", ents, "ent", 0); combo("Показатель", inds, "ind", 1)
        combo("Период", pers, "per", 2); combo("Валюта пересчёта", ["RUB", "USD", "EUR"], "cur", 3, 10)
        entry("Значение от", "vmin", 0); entry("Значение до", "vmax", 1)
        combo("Группировка", ["Без группировки", "По предприятиям", "По показателям", "По периодам"], "grp", 2, 22)
        agg_cb = styled_combo(fr, ["Сумма", "Среднее", "Минимум", "Максимум", "Количество"], 10)
        agg_cb.current(0)
        tk.Label(fr, text="Функция", font=FONT_SMALL, bg=T["BG_CARD"], fg=T["FG_MUTED"]
                 ).grid(row=2, column=3, sticky="w", padx=6, pady=(8, 0))
        agg_cb.grid(row=3, column=3, padx=6)

        info = tk.Label(body, text="", font=FONT_SMALL, bg=T["BG"], fg=T["FG_MUTED"], justify="left", anchor="w")
        tree = styled_tree(body, ("a",), ("Результат",), None, height=14)
        current = {"cols": (), "rows": []}

        def show(res):
            current["cols"], current["rows"] = res.columns, res.rows
            tree["columns"] = res.columns
            for c in res.columns:
                tree.heading(c, text=c); tree.column(c, width=170, anchor="w")
            tree.delete(*tree.get_children())
            for r in res.rows:
                tree.insert("", "end", values=[f"{x:,.2f}" if isinstance(x, float) else x for x in r])
            txt = "Распознано: " + "; ".join(res.explanation) + "\n" if res.explanation else ""
            txt += f"Найдено строк: {len(res.rows)}"
            if res.warnings: txt += "\n⚠ " + "\n⚠ ".join(res.warnings[:3])
            info.configure(text=txt)

        def ids(key):
            v = widgets[key].get()
            return [] if v == "Все" else [int(v.split(":")[0])]

        def run_nl():
            show(search_engine.smart_search(conn, q_entry.get()))

        def run_filters():
            def num(k):
                t = widgets[k].get().strip().replace(",", ".")
                return float(t) if t else None
            try:
                vmin, vmax = num("vmin"), num("vmax")
            except ValueError:
                messagebox.showerror("Ошибка", "Границы значения должны быть числами"); return
            grp = {"Без группировки": None, "По предприятиям": "enterprise",
                   "По показателям": "indicator", "По периодам": "period"}[widgets["grp"].get()]
            agg = dict(zip(["Сумма", "Среднее", "Минимум", "Максимум", "Количество"],
                           ["sum", "avg", "min", "max", "count"]))[agg_cb.get()]
            res = search_engine.search(conn, search_engine.Criteria(
                enterprise_ids=ids("ent"), indicator_ids=ids("ind"), period_ids=ids("per"),
                value_min=vmin, value_max=vmax, currency=widgets["cur"].get(),
                group_by=grp, agg=agg, sort_by="value" if grp and grp != "period" else None))
            res.explanation = ["фильтры формы"]
            show(res)

        def export():
            if not current["rows"]:
                messagebox.showwarning("Внимание", "Сначала выполните поиск"); return
            p = export_table(current["cols"], current["rows"], f"Поиск_{datetime.now():%Y%m%d_%H%M%S}")
            if p: messagebox.showinfo("Успех", f"Файл сохранён:\n{p}")

        make_button(row, "Найти", run_nl, icon="🔎").pack(side="left", padx=(10, 0))
        btn = tk.Frame(body, bg=T["BG"]); btn.pack(fill="x", pady=(0, 8))
        make_button(btn, "Применить фильтры", run_filters, color=ACCENT, hover=ACCENT_HOV, icon="⚙").pack(side="left")
        make_button(btn, "Экспорт", export, color=SUCCESS, hover=SUCCESS_HOV, icon="⬇").pack(side="left", padx=8)
        info.pack(fill="x"); tree.pack(fill="both", expand=True, pady=(6, 0))
        q_entry.bind("<Return>", lambda e: run_nl())
        run_nl()
