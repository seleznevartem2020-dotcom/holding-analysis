# -*- coding: utf-8 -*-
import unittest
import business
from services import auth
from tests.helpers import demo_data


class TestAuth(unittest.TestCase):
    def setUp(self): self.d = demo_data()

    def test_admin_login(self):
        """Тест 1: Вход администратора (admin / admin1)"""
        self.assertEqual(auth.authenticate(self.d, "admin", "admin1", "admin")["role"], "admin")

    def test_analyst_login(self):
        """Тест 2: Вход аналитика (analyst / analyst1)"""
        self.assertEqual(auth.authenticate(self.d, "analyst", "analyst1", "analyst")["username"], "analyst")

    def test_employee_and_manager_login(self):
        """Тест 3: Вход сотрудника и руководителя"""
        self.assertEqual(auth.authenticate(self.d, "employee", "employee1", "employee")["role"], "employee")
        self.assertEqual(auth.authenticate(self.d, "manager", "manager1", "manager")["role"], "manager")

    def test_wrong_password(self):
        """Тест 4: Неверный пароль – ошибка «Неверный пароль»"""
        with self.assertRaisesRegex(ValueError, "Неверный пароль"):
            auth.authenticate(self.d, "admin", "wrong", "admin")

    def test_wrong_role(self):
        """Тест 5: Верные логин и пароль, но неверная роль – ошибка"""
        with self.assertRaisesRegex(ValueError, "Неверная роль"):
            auth.authenticate(self.d, "admin", "admin1", "analyst")

    def test_empty_fields(self):
        """Тест 6: Пустые логин и пароль – ошибка"""
        for u, p in (("", ""), ("admin", ""), ("", "admin1"), ("   ", "x")):
            with self.assertRaises(ValueError):
                auth.authenticate(self.d, u, p, "admin")

    def test_unknown_user(self):
        """Тест 7: Несуществующий пользователь – ошибка"""
        with self.assertRaises(ValueError):
            auth.authenticate(self.d, "ghost", "1", "admin")

    def test_users_by_role(self):
        """Тест 8: Список учётных записей выбранной роли"""
        self.assertEqual([u["username"] for u in auth.users_by_role(self.d, "manager")], ["manager"])
        self.assertEqual(auth.users_by_role(self.d, "nobody"), [])


class TestPasswords(unittest.TestCase):
    def test_hash_is_salted_and_verifiable(self):
        """Тест 1: Хеш содержит соль, не содержит пароль, проверяется верно"""
        h = business.hash_password("secret")
        self.assertNotIn("secret", h)
        self.assertNotEqual(h, business.hash_password("secret"))
        self.assertTrue(business.verify_password("secret", h))
        self.assertFalse(business.verify_password("Secret", h))

    def test_legacy_plain_password(self):
        """Тест 2: Пароль в открытом виде (старый формат) проверяется и мигрирует"""
        d = {"users": {"1": {"password": "1"}}}
        self.assertTrue(business.verify_password("1", "1"))
        self.assertEqual(business.migrate_passwords(d), 1)
        self.assertTrue(business.verify_password("1", d["users"]["1"]["password"]))
        self.assertEqual(business.migrate_passwords(d), 0)


if __name__ == "__main__":
    unittest.main()
