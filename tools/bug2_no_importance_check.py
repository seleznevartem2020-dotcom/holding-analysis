# -*- coding: utf-8 -*-
"""Демо-ошибка №2: удалена проверка важности показателя в business.validate_indicator()."""
import sys
from _run import banner, run_all
import business


def broken_validate_indicator(name, unit, importance):
    """Сломанная версия: проверка «важность > 0» удалена."""
    err = []
    if not (name or "").strip():
        err.append("Введите название")
    if unit not in business.CURRENCIES:
        err.append("Единица измерения должна быть RUB, USD или EUR")
    # if float(importance) <= 0: err.append(...)       # УДАЛЕНО
    return err


business.validate_indicator = broken_validate_indicator
banner("Внесена ошибка №2: business.validate_indicator()", "Удалена проверка: важность должна быть > 0")
sys.exit(run_all())
