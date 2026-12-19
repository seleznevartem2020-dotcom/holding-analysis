# -*- coding: utf-8 -*-
"""Конфигурация приложения: темы, цвета, шрифты, пути к файлам."""

THEMES = {
    "Тёмная": {
        "BG":        "#0f172a",
        "BG_CARD":   "#1e293b",
        "BG_HOVER":  "#334155",
        "BG_INPUT":  "#0b1220",
        "BG_MENU":   "#0b1220",
        "BG_HEAD":   "#0b1220",
        "FG":        "#e2e8f0",
        "FG_MUTED":  "#94a3b8",
        "BORDER":    "#334155",
        "TREE_BG":   "#1e293b",
        "TREE_HEAD": "#0b1220",
    },
    "Светлая": {
        "BG":        "#f1f5f9",
        "BG_CARD":   "#ffffff",
        "BG_HOVER":  "#e2e8f0",
        "BG_INPUT":  "#f8fafc",
        "BG_MENU":   "#ffffff",
        "BG_HEAD":   "#ffffff",
        "FG":        "#0f172a",
        "FG_MUTED":  "#64748b",
        "BORDER":    "#cbd5e1",
        "TREE_BG":   "#ffffff",
        "TREE_HEAD": "#e2e8f0",
    },
}

# Акценты (одинаковы для обеих тем)
ACCENT      = "#0284c7"
ACCENT_HOV  = "#0369a1"
SUCCESS     = "#22c55e"
SUCCESS_HOV = "#16a34a"
WARNING     = "#f59e0b"
WARNING_HOV = "#d97706"
DANGER      = "#ef4444"
DANGER_HOV  = "#b91c1c"
PURPLE      = "#a855f7"

FONT       = "Segoe UI"
FONT_TITLE = (FONT, 22, "bold")
FONT_H1    = (FONT, 16, "bold")
FONT_H2    = (FONT, 13, "bold")
FONT_BODY  = (FONT, 11)
FONT_SMALL = (FONT, 9)

DATA_FILE = "data.json"      # можно переопределить: python main.py data_demo.json
BACKUP_DIR = "backups"
ICON_FILE = "icon.ico"
