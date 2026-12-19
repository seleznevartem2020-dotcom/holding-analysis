# -*- coding: utf-8 -*-
"""Аутентификация пользователей."""
import business


def users_by_role(data, role):
    return [u for u in data["users"].values() if u["role"] == role]


def authenticate(data, username, password, role=None):
    """Возвращает запись пользователя или поднимает ValueError с текстом для пользователя."""
    if not (username or "").strip() or not password:
        raise ValueError("Введите логин и пароль")
    user = next((u for u in data["users"].values() if u["username"] == username), None)
    if user is None or not business.verify_password(password, user["password"]):
        raise ValueError("Неверный пароль")
    if role is not None and user["role"] != role:
        raise ValueError("Неверная роль")
    return user
