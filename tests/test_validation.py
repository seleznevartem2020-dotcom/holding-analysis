# -*- coding: utf-8 -*-
import unittest
import business as b


class TestValidation(unittest.TestCase):
    def test_enterprise_ok(self):
        """Тест 1: Корректное предприятие проходит проверку"""
        self.assertEqual(b.validate_enterprise("ОАО «Север»", "+7(391)200-00-01"), [])

    def test_enterprise_empty_name(self):
        """Тест 2: Пустое и пробельное название – ошибка"""
        self.assertTrue(b.validate_enterprise(""))
        self.assertTrue(b.validate_enterprise("   "))

    def test_enterprise_bad_phone(self):
        """Тест 3: Телефон с буквами – ошибка"""
        self.assertTrue(b.validate_enterprise("ОАО Х", "abc-123"))

    def test_indicator_ok(self):
        """Тест 4: Корректный показатель проходит проверку"""
        for unit in ("RUB", "USD", "EUR"):
            self.assertEqual(b.validate_indicator("Выручка", unit, "10"), [])

    def test_indicator_importance(self):
        """Тест 5: Важность 0, отрицательная и нечисловая – ошибки"""
        for imp in ("0", "-2", "abc", ""):
            self.assertTrue(b.validate_indicator("Выручка", "RUB", imp), imp)

    def test_indicator_unit(self):
        """Тест 6: Недопустимая единица измерения – ошибка"""
        self.assertTrue(b.validate_indicator("Выручка", "GBP", "1"))

    def test_period(self):
        """Тест 7: Период: корректные и некорректные даты"""
        self.assertEqual(b.validate_period("Q1", "2025-01-01", "2025-03-31"), [])
        self.assertEqual(b.validate_period("Q1", "01.01.2025", "31.03.2025"), [])
        self.assertTrue(b.validate_period("Q1", "2025-03-31", "2025-01-01"))
        self.assertTrue(b.validate_period("Q1", "31/12", "2025-01-01"))
        self.assertTrue(b.validate_period("", "2025-01-01", "2025-03-31"))

    def test_rate(self):
        """Тест 8: Курс: ноль, отрицательный, нечисловой, одинаковые валюты"""
        self.assertEqual(b.validate_rate("USD", "RUB", "2025-01-01", "90.5"), [])
        for r in ("0", "-1", "x", ""):
            self.assertTrue(b.validate_rate("USD", "RUB", "2025-01-01", r), r)
        self.assertTrue(b.validate_rate("USD", "USD", "2025-01-01", "1"))
        self.assertTrue(b.validate_rate("USD", "RUB", "2025-13-45", "1"))

    def test_user(self):
        """Тест 9: Пользователь: дубликат логина без учёта регистра и неверная роль"""
        self.assertTrue(b.validate_user("Admin", "admin", ["admin"]))
        self.assertTrue(b.validate_user("new", "root"))
        self.assertEqual(b.validate_user("new", "analyst", ["admin"]), [])
        self.assertTrue(b.validate_user("  ", "analyst"))

    def test_dates(self):
        """Тест 10: Разбор дат в двух форматах, неверная дата"""
        self.assertEqual(b.iso("24.10.2026"), "2026-10-24")
        self.assertEqual(b.iso("2026-10-24"), "2026-10-24")
        self.assertIsNone(b.iso("2026-13-40"))
        self.assertIsNone(b.iso(""))

    def test_duplicate_names(self):
        """Тест 11: Дубликат названия без учёта регистра и лишних пробелов"""
        self.assertTrue(b.name_exists(["ОАО «Север»"], "оао  «СЕВЕР»"))
        self.assertFalse(b.name_exists(["ОАО «Север»"], "ОАО «Юг»"))


if __name__ == "__main__":
    unittest.main()
