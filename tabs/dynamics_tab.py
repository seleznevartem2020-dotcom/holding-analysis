# -*- coding: utf-8 -*-
"""Вкладка «Динамика показателей»."""
import tkinter as tk

import matplotlib
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from config import ACCENT, ACCENT_HOV, FONT_SMALL
from services import analytics
from ui.theme import T
from ui.widgets import make_button, styled_combo


matplotlib.use("TkAgg")


class DynamicsTab:
    """Вкладка «Динамика показателей»."""

    def page_dynamics(self):
        body = self._page_header("Динамика показателей",
                                 "Визуализация изменения показателя по периодам")
        ctrl = self._card(body); ctrl.pack(fill="x", pady=(0, 15))
        row = tk.Frame(ctrl, bg=T["BG_CARD"]); row.pack(padx=15, pady=12)

        tk.Label(row, text="Предприятие", font=FONT_SMALL,
                 bg=T["BG_CARD"], fg=T["FG_MUTED"]).pack(side="left")
        e_var = tk.StringVar()
        e_cb = styled_combo(row, [], 26); e_cb.configure(textvariable=e_var)
        e_cb.pack(side="left", padx=(8, 20))

        tk.Label(row, text="Показатель", font=FONT_SMALL,
                 bg=T["BG_CARD"], fg=T["FG_MUTED"]).pack(side="left")
        i_var = tk.StringVar()
        i_cb = styled_combo(row, [], 26); i_cb.configure(textvariable=i_var)
        i_cb.pack(side="left", padx=(8, 0))

        chart_card = self._card(body); chart_card.pack(fill="both", expand=True)
        fig = Figure(figsize=(9, 4.5), dpi=90, facecolor=T["BG_CARD"])
        ax = fig.add_subplot(111, facecolor=T["BG_CARD"])
        canvas = FigureCanvasTkAgg(fig, master=chart_card)
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

        def style_axes():
            ax.tick_params(colors=T["FG_MUTED"], labelsize=9)
            for sp in ax.spines.values(): sp.set_color(T["BORDER"])
            ax.grid(True, color=T["BORDER"], linestyle="--", alpha=0.4)

        def refresh_combos():
            e_cb["values"] = [f"{e['id']}: {e['name']}"
                              for e in self.data["enterprises"].values()]
            i_cb["values"] = [f"{i['id']}: {i['name']}"
                              for i in self.data["indicators"].values()]
            if e_cb["values"] and not e_var.get(): e_cb.current(0)
            if i_cb["values"] and not i_var.get(): i_cb.current(0)

        def draw():
            ax.clear(); style_axes()
            if not e_var.get() or not i_var.get():
                ax.text(0.5, 0.5, "Нет данных", ha="center", color=T["FG_MUTED"],
                        transform=ax.transAxes, fontsize=13)
                canvas.draw(); return
            eid = int(e_var.get().split(":")[0])
            iid = int(i_var.get().split(":")[0])
            rows = analytics.dynamics_series(self.data, eid, iid)
            if not rows:
                ax.text(0.5, 0.5, "Нет данных для выбранной пары",
                        ha="center", color=T["FG_MUTED"],
                        transform=ax.transAxes, fontsize=13)
                canvas.draw(); return
            labels = [r[0] for r in rows]; vals = [r[1] for r in rows]
            ax.plot(labels, vals, marker="o", color=ACCENT,
                    linewidth=2.5, markersize=9,
                    markerfacecolor=ACCENT_HOV, markeredgecolor=ACCENT)
            ax.fill_between(range(len(labels)), vals, alpha=0.15, color=ACCENT)
            for i, v in enumerate(vals):
                ax.annotate(f"{v:g}", (i, v), textcoords="offset points",
                            xytext=(0, 10), ha="center",
                            color=T["FG"], fontsize=9)
            ax.set_title(i_var.get().split(": ", 1)[1],
                         color=T["FG"], fontsize=12, pad=15)
            ax.set_xlabel("Период", color=T["FG_MUTED"])
            ax.set_ylabel("Значение", color=T["FG_MUTED"])
            canvas.draw()

        make_button(body, "Построить график", draw, color=ACCENT,
                    hover=ACCENT_HOV, icon="📊").pack(anchor="w", pady=10)
        e_cb.bind("<<ComboboxSelected>>", lambda e: draw())
        i_cb.bind("<<ComboboxSelected>>", lambda e: draw())
        refresh_combos(); style_axes(); draw()
