# -*- coding: utf-8 -*-
"""Общие виджеты и оформление ttk."""
import tkinter as tk
from tkinter import ttk

from config import ACCENT, ACCENT_HOV, FONT, FONT_BODY
from ui.theme import T, lerp_color


def make_button(parent, text, command, color=ACCENT, hover=ACCENT_HOV,
                width=None, icon=""):
    label = f"{icon}  {text}".strip() if icon else text
    btn = tk.Label(parent, text=label, bg=color, fg="#ffffff",
                   font=(FONT, 10, "bold"), padx=16, pady=8,
                   cursor="hand2")
    if width: btn.configure(width=width)
    btn.bind("<Enter>", lambda e: btn.configure(bg=hover))
    btn.bind("<Leave>", lambda e: btn.configure(bg=color))
    btn.bind("<Button-1>", lambda e: command())
    return btn


def styled_entry(parent, width=30, show=None):
    e = tk.Entry(parent, width=width, bg=T["BG_INPUT"], fg=T["FG"],
                 insertbackground=T["FG"], relief="flat", font=FONT_BODY,
                 highlightthickness=1, highlightbackground=T["BORDER"],
                 highlightcolor=ACCENT)
    if show: e.configure(show=show)
    return e


def setup_ttk_styles():
    s = ttk.Style(); s.theme_use("clam")
    s.configure("T.TCombobox", fieldbackground=T["BG_INPUT"],
                background=T["BG_INPUT"], foreground=T["FG"],
                arrowcolor=T["FG"], borderwidth=0,
                selectbackground=ACCENT, selectforeground="#fff")
    s.map("T.TCombobox",
          fieldbackground=[("readonly", T["BG_INPUT"])],
          foreground=[("readonly", T["FG"])])
    s.configure("T.Treeview",
                background=T["TREE_BG"], fieldbackground=T["TREE_BG"],
                foreground=T["FG"], rowheight=30, borderwidth=0,
                font=FONT_BODY)
    s.configure("T.Treeview.Heading",
                background=T["TREE_HEAD"], foreground=ACCENT,
                font=(FONT, 10, "bold"), relief="flat", padding=8)
    s.map("T.Treeview", background=[("selected", ACCENT)],
          foreground=[("selected", "#fff")])
    s.map("T.Treeview.Heading", background=[("active", T["BG_HOVER"])])


def styled_combo(parent, values, width=25, state="readonly"):
    cb = ttk.Combobox(parent, values=values, width=width,
                      state=state, style="T.TCombobox", font=FONT_BODY)
    return cb


def styled_tree(parent, columns, headings, widths=None, height=15):
    tree = ttk.Treeview(parent, columns=columns, show="headings",
                        height=height, style="T.Treeview")
    for i, (c, h) in enumerate(zip(columns, headings)):
        tree.heading(c, text=h)
        w = widths[i] if widths else 150
        tree.column(c, width=w, anchor="w")
    return tree


def _collect(w):
    yield w
    for ch in w.winfo_children():
        yield from _collect(ch)


def animate_fade_in(widget, delay=0, steps=8, interval=28):
    """Плавное проявление карточки: цвет фона идёт от цвета родителя к целевому."""
    parent_bg = widget.master.cget("bg")
    targets = {}
    for w in _collect(widget):
        try:
            targets[w] = w.cget("bg")
        except tk.TclError:
            pass

    def step(i):
        t = min(i / steps, 1.0)
        for w, tb in targets.items():
            try:
                w.configure(bg=lerp_color(parent_bg, tb, t))
            except tk.TclError:
                pass
        if i < steps:
            widget.after(interval, lambda: step(i + 1))

    for w in targets:
        try:
            w.configure(bg=parent_bg)
        except tk.TclError:
            pass
    widget.after(delay, lambda: step(0))
