# -*- coding: utf-8 -*-
"""Демо-ошибка №1: неверная арифметическая операция в RateTable.convert()
(умножение на курс заменено делением). Исходные файлы не меняются – патч действует только в памяти."""
import sys
from _run import banner, run_all
import business


def broken_convert(self, amount, a, b, on_date=None):
    """Сломанная версия: деление вместо умножения."""
    r = self.get(a, b, on_date)
    return None if r is None else amount / r          # БЫЛО: amount * r


business.RateTable.convert = broken_convert
banner("Внесена ошибка №1: business.RateTable.convert()", "amount / r   (вместо amount * r)")
sys.exit(run_all())
