# -*- coding: utf-8 -*-
import unittest
from services import repository as r
from services.repository import ValidationError
from tests.helpers import demo_data


class TestEnterprises(unittest.TestCase):
    def setUp(self): self.d = demo_data()

    def test_add(self):
        """Тест 1: Добавление предприятия"""
        n = len(self.d["enterprises"])
        eid = r.add_enterprise(self.d, "ООО «Новое»", "ИНН 1", "+7 900 000-00-00", "Иванов И. И.")
        self.assertEqual(len(self.d["enterprises"]), n + 1)
        self.assertEqual(self.d["enterprises"][str(eid)]["contact_person"], "Иванов И. И.")

    def test_ids_unique_and_growing(self):
        """Тест 2: Идентификаторы не повторяются"""
        a = r.add_enterprise(self.d, "А1"); b = r.add_enterprise(self.d, "Б1")
        self.assertNotEqual(a, b); self.assertGreater(b, a)

    def test_empty_name(self):
        """Тест 3: Пустое название – ошибка «Введите название»"""
        with self.assertRaises(ValidationError) as cm:
            r.add_enterprise(self.d, "  ")
        self.assertIn("Введите название", cm.exception.messages)

    def test_duplicate(self):
        """Тест 4: Дубликат (другой регистр) – ошибка"""
        with self.assertRaises(ValidationError) as cm:
            r.add_enterprise(self.d, "оао «север»")
        self.assertIn("Предприятие с таким названием уже есть", cm.exception.messages)

    def test_limit(self):
        """Тест 5: Превышение максимума предприятий из настроек – ошибка"""
        self.d["settings"]["max_enterprises"] = 3
        with self.assertRaises(ValidationError):
            r.add_enterprise(self.d, "Четвёртое")

    def test_bad_phone_does_not_change_data(self):
        """Тест 6: При ошибке данные не изменяются"""
        n, nid = len(self.d["enterprises"]), dict(self.d["next_ids"])
        with self.assertRaises(ValidationError):
            r.add_enterprise(self.d, "Х", phone="abc")
        self.assertEqual(len(self.d["enterprises"]), n); self.assertEqual(self.d["next_ids"], nid)


if __name__ == "__main__":
    unittest.main()
