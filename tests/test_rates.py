# -*- coding: utf-8 -*-
import unittest
import business as b
from services import repository as r
from services.repository import ValidationError
from tests.helpers import demo_data


class TestRates(unittest.TestCase):
    def setUp(self): self.d = demo_data()

    def test_add_rate(self):
        """Тест 1: Добавление курса"""
        n = len(self.d["exchange_rates"])
        rid = r.add_rate(self.d, "USD", "RUB", "2026-01-01", "95.5")
        self.assertEqual(len(self.d["exchange_rates"]), n + 1)
        self.assertEqual(self.d["exchange_rates"][-1]["rate"], 95.5)
        self.assertEqual(self.d["exchange_rates"][-1]["id"], rid)

    def test_zero_negative_text(self):
        """Тест 2: Курс 0, отрицательный и нечисловой – ошибка «Введите корректный курс» / «больше нуля»"""
        for rate in ("0", "-5", "много"):
            with self.assertRaises(ValidationError):
                r.add_rate(self.d, "USD", "RUB", "2026-01-01", rate)

    def test_same_currency(self):
        """Тест 3: Одинаковые валюты – ошибка"""
        with self.assertRaises(ValidationError):
            r.add_rate(self.d, "USD", "USD", "2026-01-01", "1")

    def test_unknown_currency(self):
        """Тест 4: Неизвестная валюта – ошибка"""
        with self.assertRaises(ValidationError):
            r.add_rate(self.d, "USD", "GBP", "2026-01-01", "1")

    def test_bad_date(self):
        """Тест 5: Некорректная дата – ошибка"""
        with self.assertRaises(ValidationError):
            r.add_rate(self.d, "USD", "RUB", "завтра", "1")


class TestRateTable(unittest.TestCase):
    R = b.RateTable([{"currency_from": "USD", "currency_to": "RUB", "date": "2025-01-01", "rate": 90},
                     {"currency_from": "USD", "currency_to": "RUB", "date": "2025-07-01", "rate": 84},
                     {"currency_from": "EUR", "currency_to": "RUB", "date": "2025-01-01", "rate": 100}])

    def test_latest_not_after_date(self):
        """Тест 6: Берётся последний курс не позже даты"""
        self.assertEqual(self.R.get("USD", "RUB", "2025-06-30"), 90)
        self.assertEqual(self.R.get("USD", "RUB", "2025-07-01"), 84)

    def test_inverse(self):
        """Тест 7: Обратный курс"""
        self.assertAlmostEqual(self.R.get("RUB", "USD", "2025-01-02"), 1 / 90)

    def test_cross(self):
        """Тест 8: Кросс-курс через рубль"""
        self.assertAlmostEqual(self.R.get("EUR", "USD", "2025-01-02"), 100 / 90)

    def test_same_currency(self):
        """Тест 9: Курс валюты к самой себе равен 1"""
        self.assertEqual(self.R.get("RUB", "RUB"), 1.0)

    def test_missing(self):
        """Тест 10: Курса на дату нет – None, конвертация не выдумывает значение"""
        self.assertIsNone(self.R.get("USD", "RUB", "2024-01-01"))
        self.assertIsNone(self.R.convert(5, "USD", "RUB", "2024-01-01"))
        self.assertEqual(self.R.convert(2, "USD", "RUB", "2025-02-01"), 180)


if __name__ == "__main__":
    unittest.main()
