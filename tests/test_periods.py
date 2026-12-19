# -*- coding: utf-8 -*-
import unittest
from services import repository as r
from services.repository import ValidationError
from tests.helpers import demo_data


class TestPeriods(unittest.TestCase):
    def setUp(self): self.d = demo_data()

    def test_add_iso(self):
        """Тест 1: Добавление периода (даты в формате ГГГГ-ММ-ДД)"""
        pid = r.add_period(self.d, "Q1 2026", "2026-01-01", "2026-03-31")
        self.assertEqual(self.d["periods"][str(pid)]["end_date"], "2026-03-31")

    def test_add_ru_format_is_normalized(self):
        """Тест 2: Даты ДД.ММ.ГГГГ приводятся к ISO"""
        pid = r.add_period(self.d, "Q2 2026", "01.04.2026", "30.06.2026")
        self.assertEqual(self.d["periods"][str(pid)]["start_date"], "2026-04-01")

    def test_end_before_start(self):
        """Тест 3: Конец раньше начала – ошибка"""
        with self.assertRaises(ValidationError):
            r.add_period(self.d, "Х", "2026-03-31", "2026-01-01")

    def test_bad_date(self):
        """Тест 4: Некорректная дата – ошибка"""
        with self.assertRaises(ValidationError):
            r.add_period(self.d, "Х", "2026-02-30", "2026-03-01")

    def test_duplicate_name(self):
        """Тест 5: Дубликат названия – ошибка"""
        with self.assertRaises(ValidationError):
            r.add_period(self.d, "q1 2025", "2026-01-01", "2026-03-31")


if __name__ == "__main__":
    unittest.main()
