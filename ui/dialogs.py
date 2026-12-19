# -*- coding: utf-8 -*-
"""Диалоги, связанные с файловой системой."""
from tkinter import filedialog

from services.exporter import default_extension, write_table


def export_table(headers, rows, default_name="report"):
    """Запрашивает путь и сохраняет таблицу в Excel или CSV. Возвращает путь или None."""
    ext = default_extension()
    path = filedialog.asksaveasfilename(
        defaultextension=ext, initialfile=default_name,
        filetypes=[("Excel" if ext == ".xlsx" else "CSV", "*" + ext)])
    if not path:
        return None
    return write_table(path, headers, rows)
