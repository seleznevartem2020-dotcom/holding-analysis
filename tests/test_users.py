# -*- coding: utf-8 -*-
import unittest
import business
from services import repository as r
from services.repository import ValidationError
from tests.helpers import demo_data


class TestUsers(unittest.TestCase):
    def setUp(self): self.d = demo_data()

    def test_add_user_hashed(self):
        """Тест 1: Администратор создаёт пользователя, пароль хранится хешем"""
        uid = r.add_user(self.d, "analyst2", "pass2", "analyst")
        u = self.d["users"][str(uid)]
        self.assertEqual((u["username"], u["role"], u["id"]), ("analyst2", "analyst", uid))
        self.assertTrue(business.is_hashed(u["password"])); self.assertNotIn("pass2", u["password"])
        self.assertTrue(business.verify_password("pass2", u["password"]))

    def test_new_user_can_login(self):
        """Тест 2: Новый пользователь может войти"""
        from services import auth
        r.add_user(self.d, "boss", "b0ss", "manager")
        self.assertEqual(auth.authenticate(self.d, "boss", "b0ss", "manager")["username"], "boss")

    def test_duplicate_login(self):
        """Тест 3: Дубликат логина (другой регистр) – ошибка"""
        with self.assertRaises(ValidationError):
            r.add_user(self.d, "ADMIN", "x", "admin")

    def test_empty_login_or_password(self):
        """Тест 4: Пустой логин или пароль – ошибка"""
        with self.assertRaises(ValidationError):
            r.add_user(self.d, "", "x", "admin")
        with self.assertRaises(ValidationError):
            r.add_user(self.d, "newone", "", "admin")

    def test_bad_role(self):
        """Тест 5: Недопустимая роль – ошибка"""
        with self.assertRaises(ValidationError):
            r.add_user(self.d, "newone", "x", "root")

    def test_delete(self):
        """Тест 6: Удаление пользователя"""
        r.delete_user(self.d, 3, current_user_id=4)
        self.assertNotIn("3", self.d["users"])

    def test_cannot_delete_self(self):
        """Тест 7: Нельзя удалить собственную учётную запись"""
        with self.assertRaises(ValidationError):
            r.delete_user(self.d, 4, current_user_id=4)
        self.assertIn("4", self.d["users"])

    def test_delete_missing(self):
        """Тест 8: Удаление несуществующего пользователя – ошибка"""
        with self.assertRaises(ValidationError):
            r.delete_user(self.d, 999)


class TestSettings(unittest.TestCase):
    def setUp(self): self.d = demo_data()

    def test_update(self):
        """Тест 1: Сохранение настроек"""
        r.update_settings(self.d, "10", "20", "3", "Светлая")
        s = self.d["settings"]
        self.assertEqual((s["min_indicators"], s["max_enterprises"], s["autosave"], s["theme"]), (10, 20, 3, "Светлая"))

    def test_invalid_numbers(self):
        """Тест 2: Нули, отрицательные и нечисловые значения – ошибка"""
        for bad in ("0", "-1", "abc", ""):
            with self.assertRaises(ValidationError):
                r.update_settings(self.d, bad, "20", "3", "Тёмная")

    def test_invalid_theme(self):
        """Тест 3: Неизвестная тема – ошибка"""
        with self.assertRaises(ValidationError):
            r.update_settings(self.d, "1", "1", "1", "Розовая")


if __name__ == "__main__":
    unittest.main()
