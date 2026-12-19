# -*- coding: utf-8 -*-
"""Вспомогательные методы построения страниц (карточки, заголовки, диалоги)."""
import tkinter as tk

from config import ACCENT, FONT, FONT_BODY, FONT_SMALL, FONT_TITLE
from ui.theme import T
from ui.widgets import animate_fade_in, styled_entry


class PageHelpers:
    """Миксин: общие элементы страниц."""

    def _card(self, parent, **kw):
        return tk.Frame(parent, bg=T["BG_CARD"], highlightthickness=1,
                        highlightbackground=T["BORDER"], **kw)

    def _page_header(self, title, subtitle=""):
        for w in self.content.winfo_children():
            w.destroy()
        head = tk.Frame(self.content, bg=T["BG"])
        head.pack(fill="x", padx=30, pady=(25, 10))
        tk.Label(head, text=title, font=FONT_TITLE,
                 bg=T["BG"], fg=T["FG"]).pack(anchor="w")
        if subtitle:
            tk.Label(head, text=subtitle, font=FONT_BODY,
                     bg=T["BG"], fg=T["FG_MUTED"]).pack(anchor="w", pady=(2, 0))
        body = tk.Frame(self.content, bg=T["BG"])
        body.pack(fill="both", expand=True, padx=30, pady=(10, 25))
        return body

    def _stat_card(self, parent, icon, title, value, color=ACCENT, delay=0):
        f = tk.Frame(parent, bg=T["BG_CARD"], highlightthickness=1,
                     highlightbackground=T["BORDER"])
        f.pack(side="left", fill="both", expand=True, padx=6, ipady=15)
        tk.Label(f, text=icon, font=(FONT, 22),
                 bg=T["BG_CARD"], fg=color).pack(anchor="w", padx=15)
        tk.Label(f, text=str(value), font=(FONT, 24, "bold"),
                 bg=T["BG_CARD"], fg=T["FG"]).pack(anchor="w", padx=15, pady=(5, 0))
        tk.Label(f, text=title, font=FONT_SMALL,
                 bg=T["BG_CARD"], fg=T["FG_MUTED"]).pack(anchor="w", padx=15)
        animate_fade_in(f, delay=delay)
        return f

    def _dialog(self, title, size="420x460"):
        win = tk.Toplevel(self); win.title(title); win.geometry(size)
        win.configure(bg=T["BG"]); win.grab_set(); win.transient(self)
        return win

    def _form_fields(self, win, fields):
        entries = {}
        for label, default in fields:
            tk.Label(win, text=label, font=FONT_SMALL, bg=T["BG"], fg=T["FG_MUTED"]
                     ).pack(anchor="w", padx=30, pady=(12, 3))
            e = styled_entry(win, 35); e.pack(padx=30, ipady=6)
            if default: e.insert(0, default)
            entries[label] = e
        return entries
