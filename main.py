# -*- coding: utf-8 -*-
"""Точка входа. Запуск:  python main.py [файл_данных.json]"""
import sys

import config

if len(sys.argv) > 1:                 # например: python main.py data_demo.json
    config.DATA_FILE = sys.argv[1]

from ui.app import App


if __name__ == "__main__":
    App().mainloop()
