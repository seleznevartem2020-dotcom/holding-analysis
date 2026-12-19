# -*- coding: utf-8 -*-
import unittest
from services import repository as r
from services.repository import ValidationError
from tests.helpers import demo_data


class TestIndicators(unittest.TestCase):
    def setUp(self): self.d = demo_data()

    def test_add(self):
        """Тест 1: Добавление показателя"""
        iid = r.add_indicator(self.d, "EBITDA", "EUR", "3.5")
        self.assertEqual(self.d["indicators"][str(iid)]["importance"], 3.5)
        self.assertEqual(self.d["indicators"][str(iid)]["unit"], "EUR")

    def test_importance_must_be_positive(self):
        """Тест 2: Важность 0 и отрицательная – ошибка"""
        for imp in ("0", "-5"):
            with self.assertRaises(ValidationError):
                r.add_indicator(self.d, "Х", "RUB", imp)

    def test_importance_must_be_number(self):
        """Тест 3: Нечисловая важность – ошибка"""
        with self.assertRaises(ValidationError):
            r.add_indicator(self.d, "Х", "RUB", "много")

    def test_bad_unit(self):
        """Тест 4: Недопустимая единица измерения – ошибка"""
        with self.assertRaises(ValidationError):
            r.add_indicator(self.d, "Х", "JPY", "1")

    def test_duplicate(self):
        """Тест 5: Дубликат названия – ошибка"""
        with self.assertRaises(ValidationError):
            r.add_indicator(self.d, "выручка", "RUB", "1")


if __name__ == "__main__":
    unittest.main()
