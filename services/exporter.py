# -*- coding: utf-8 -*-
"""Запись таблицы в Excel (.xlsx) или CSV. Диалог выбора файла находится в интерфейсе."""
import csv

try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    HAS_XLSX = True
except ImportError:
    HAS_XLSX = False


def default_extension():
    return ".xlsx" if HAS_XLSX else ".csv"


def write_table(path, headers, rows):
    """Пишет таблицу; формат выбирается по расширению (.xlsx при наличии openpyxl, иначе CSV)."""
    if path.lower().endswith(".xlsx"):
        if not HAS_XLSX:
            raise RuntimeError("Для экспорта в Excel нужен пакет openpyxl")
        wb = Workbook(); ws = wb.active; ws.title = "Отчёт"
        ws.append(list(headers))
        for c in range(1, len(headers) + 1):
            cell = ws.cell(row=1, column=c)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", start_color="0284C7")
            cell.alignment = Alignment(horizontal="center")
        for r in rows:
            ws.append(list(r))
        for col in ws.columns:
            w = max(len(str(c.value)) for c in col if c.value is not None) + 2
            ws.column_dimensions[col[0].column_letter].width = w
        wb.save(path)
    else:
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(headers)
            w.writerows(rows)
    return path
