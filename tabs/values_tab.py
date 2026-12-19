# -*- coding: utf-8 -*-
"""Вкладка «Ввод значений показателей»."""
import tkinter as tk
from tkinter import messagebox

from config import FONT_BODY, FONT_SMALL, SUCCESS, SUCCESS_HOV
from services import repository
from services.repository import ValidationError
from services.storage import save_data
from ui.theme import T
from ui.widgets import make_button, styled_combo, styled_tree


class ValuesTab:
    """Вкладка «Ввод значений показателей»."""

    def page_values(self):
        body = self._page_header("Ввод значений",
                                 "Заполнение показателей по предприятию и периоду")
        top = self._card(body); top.pack(fill="x", pady=(0, 15))
        row = tk.Frame(top, bg=T["BG_CARD"]); row.pack(padx=15, pady=12)

        tk.Label(row, text="Предприятие", font=FONT_SMALL,
                 bg=T["BG_CARD"], fg=T["FG_MUTED"]).pack(side="left")
        e_var = tk.StringVar()
        e_cb = styled_combo(row, [], 28); e_cb.configure(textvariable=e_var)
        e_cb.pack(side="left", padx=(8, 20))

        tk.Label(row, text="Период", font=FONT_SMALL,
                 bg=T["BG_CARD"], fg=T["FG_MUTED"]).pack(side="left")
        p_var = tk.StringVar()
        p_cb = styled_combo(row, [], 20); p_cb.configure(textvariable=p_var)
        p_cb.pack(side="left", padx=(8, 0))

        tree = styled_tree(body, ("id", "name", "unit", "val"),
                           ("ID", "Показатель", "Ед.", "Значение"),
                           (80, 300, 100, 150), height=14)
        tree.pack(fill="both", expand=True)

        def refresh_combos():
            e_cb["values"] = [f"{e['id']}: {e['name']}"
                              for e in self.data["enterprises"].values()]
            p_cb["values"] = [f"{p['id']}: {p['name']}"
                              for p in self.data["periods"].values()]
            if e_cb["values"] and not e_var.get(): e_cb.current(0)
            if p_cb["values"] and not p_var.get(): p_cb.current(0)

        def load(*_):
            tree.delete(*tree.get_children())
            if not e_var.get() or not p_var.get(): return
            eid = int(e_var.get().split(":")[0])
            pid = int(p_var.get().split(":")[0])
            for i in self.data["indicators"].values():
                v = ""
                for rec in self.data["values"]:
                    if (rec["enterprise_id"] == eid and rec["indicator_id"] == i["id"]
                            and rec["period_id"] == pid):
                        v = rec["value"]
                tree.insert("", "end", values=(i["id"], i["name"], i["unit"], v))

        def edit_cell(event):
            item = tree.identify_row(event.y)
            col = tree.identify_column(event.x)
            if not item or col != "#4": return
            x, y, w, h = tree.bbox(item, col)
            v = tree.set(item, "value")
            ent = tk.Entry(tree, bg=T["BG_INPUT"], fg=T["FG"],
                           insertbackground=T["FG"], relief="flat", font=FONT_BODY)
            ent.insert(0, v); ent.place(x=x, y=y, width=w, height=h); ent.focus()
            def commit(_=None):
                tree.set(item, "value", ent.get()); ent.destroy()
            ent.bind("<Return>", commit); ent.bind("<FocusOut>", commit)

        tree.bind("<Double-1>", edit_cell)

        def save_values():
            if not e_var.get() or not p_var.get():
                messagebox.showerror("Ошибка", "Выберите предприятие и период"); return
            eid = int(e_var.get().split(":")[0])
            pid = int(p_var.get().split(":")[0])
            raw = {int(tree.set(item, "id")): tree.set(item, "value") for item in tree.get_children()}
            try:
                cnt = repository.save_values(self.data, eid, pid, raw)
            except ValidationError as ex:
                messagebox.showwarning("Внимание", "\n".join(ex.messages)); return
            save_data(self.data)
            messagebox.showinfo("Успех", f"Сохранено значений: {cnt}")

        btn_row = tk.Frame(body, bg=T["BG"]); btn_row.pack(fill="x", pady=10)
        make_button(btn_row, "Сохранить", save_values,
                    color=SUCCESS, hover=SUCCESS_HOV, icon="💾").pack(side="left")
        make_button(btn_row, "Обновить список", lambda: (refresh_combos(), load()),
                    color="#475569", hover="#64748b", icon="⟳").pack(side="left", padx=8)

        e_cb.bind("<<ComboboxSelected>>", load)
        p_cb.bind("<<ComboboxSelected>>", load)
        refresh_combos(); load()
