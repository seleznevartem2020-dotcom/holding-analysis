# -*- coding: utf-8 -*-
import unittest
from services import repository as r
from services.repository import ValidationError
from tests.helpers import demo_data


def find(d, e, i, p):
    return [v for v in d["values"] if (v["enterprise_id"], v["indicator_id"], v["period_id"]) == (e, i, p)]


class TestValues(unittest.TestCase):
    def setUp(self):
        self.d = demo_data()
        self.d["values"] = []                      # чистый период для проверки вставки

    def test_insert(self):
        """Тест 1: Ввод значений создаёт записи"""
        self.assertEqual(r.save_values(self.d, 1, 1, {1: "100", 2: "5.5"}), 2)
        self.assertEqual(find(self.d, 1, 2, 1)[0]["value"], 5.5)

    def test_update_existing_no_duplicates(self):
        """Тест 2: Повторный ввод обновляет значение, дубликатов нет"""
        r.save_values(self.d, 1, 1, {1: "100"})
        r.save_values(self.d, 1, 1, {1: "250"})
        recs = find(self.d, 1, 1, 1)
        self.assertEqual(len(recs), 1); self.assertEqual(recs[0]["value"], 250)

    def test_comma_decimal(self):
        """Тест 3: Десятичная запятая принимается"""
        r.save_values(self.d, 1, 1, {1: "12,5"})
        self.assertEqual(find(self.d, 1, 1, 1)[0]["value"], 12.5)

    def test_negative_allowed(self):
        """Тест 4: Отрицательное значение (убыток) допустимо"""
        r.save_values(self.d, 1, 1, {2: "-300"})
        self.assertEqual(find(self.d, 1, 2, 1)[0]["value"], -300)

    def test_empty_input(self):
        """Тест 5: Все поля пусты – ошибка «Введите хотя бы одно значение»"""
        with self.assertRaises(ValidationError) as cm:
            r.save_values(self.d, 1, 1, {1: "", 2: "  "})
        self.assertIn("Введите хотя бы одно значение", cm.exception.messages)

    def test_not_a_number_saves_nothing(self):
        """Тест 6: Нечисловое значение – ошибка, ничего не сохраняется"""
        with self.assertRaises(ValidationError):
            r.save_values(self.d, 1, 1, {1: "100", 2: "abc"})
        self.assertEqual(self.d["values"], [])

    def test_empty_cells_skipped(self):
        """Тест 7: Пустые ячейки пропускаются, считаются только заполненные"""
        self.assertEqual(r.save_values(self.d, 2, 3, {1: "", 2: "7", 3: ""}), 1)


if __name__ == "__main__":
    unittest.main()
