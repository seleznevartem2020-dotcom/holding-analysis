# -*- coding: utf-8 -*-
"""Общая часть демо-скриптов: запуск всего комплекта тестов после внесения ошибки в память."""
import os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT); os.chdir(ROOT)


def banner(title, *lines):
    print("=" * 60); print(" " + title)
    for l in lines: print(" " + l)
    print("=" * 60)


def run_all():
    suite = unittest.defaultTestLoader.discover("tests", top_level_dir=".")
    res = unittest.TextTestRunner(verbosity=1).run(suite)
    return 0 if res.wasSuccessful() else 1
