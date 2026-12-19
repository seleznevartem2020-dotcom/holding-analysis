# -*- coding: utf-8 -*-
"""Дымовые тесты интерфейса. Библиотеки tkinter и matplotlib подменяются заглушками, поэтому
проверяется выполнение кода страниц (имена, вызовы сервисов), а не внешний вид."""
import sys, unittest
from unittest import mock

from tests.helpers import demo_data


def _install_stubs():
    for n in ("tkinter", "tkinter.ttk", "tkinter.messagebox", "tkinter.filedialog", "matplotlib",
              "matplotlib.figure", "matplotlib.backends", "matplotlib.backends.backend_tkagg"):
        if not hasattr(sys.modules.get(n), "_is_stub"):
            m = mock.MagicMock(); m._is_stub = True; sys.modules[n] = m
    sys.modules["tkinter"].Tk = type("Tk", (), {"__getattr__": lambda self, n: mock.MagicMock()})


class FakeEntry(mock.MagicMock):
    def get(self): return "выручка по предприятиям за 2025"


class TestGuiSmoke(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            import tkinter
            real = not isinstance(tkinter, mock.MagicMock)
        except ImportError:
            real = False
        _install_stubs()
        import importlib
        cls.A = importlib.import_module("ui.app")
        import tabs.search_tab as st
        st.styled_entry = lambda *a, **k: FakeEntry()

    def app(self):
        a = self.A.App.__new__(self.A.App)
        a.data = demo_data(); a.current_user = a.data["users"]["1"]
        return a

    def test_all_pages_present(self):
        """Тест 1: В приложении собраны все 14 страниц"""
        pages = {m for m in dir(self.A.App) if m.startswith("page_")}
        self.assertEqual(len(pages), 14)

    def test_every_page_runs(self):
        """Тест 2: Код каждой страницы выполняется на демонстрационных данных"""
        for page in sorted(m for m in dir(self.A.App) if m.startswith("page_")):
            with self.subTest(page=page):
                getattr(self.app(), page)()

    def test_dialogs_build(self):
        """Тест 3: Окна добавления (предприятие, показатель, период, курс) строятся"""
        a = self.app(); refresh = lambda: None
        for m in ("_add_enterprise", "_add_indicator", "_add_period", "_add_rate"):
            with self.subTest(dialog=m):
                getattr(a, m)(refresh)

    def test_menu_targets_exist(self):
        """Тест 4: Все пункты меню ссылаются на существующие страницы"""
        import re
        src = open("ui/app.py", encoding="utf-8").read()
        for name in re.findall(r"self\.(page_\w+)", src):
            self.assertTrue(hasattr(self.A.App, name), name)


if __name__ == "__main__":
    unittest.main()
