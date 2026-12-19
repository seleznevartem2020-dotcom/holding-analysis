# -*- coding: utf-8 -*-
"""Демо-ошибка №3: неверный ключ словаря при создании пользователя (repository.add_user())."""
import sys
from _run import banner, run_all
import business
from services import repository
from services.storage import next_id


def broken_add_user(data, username, password, role):
    """Сломанная версия: ключ 'login' вместо 'username'."""
    err = business.validate_user(username, role, [u.get("username") for u in data["users"].values()])
    if not password:
        err.append("Введите пароль")
    if err:
        raise repository.ValidationError(err)
    uid = next_id(data, "user")
    data["users"][str(uid)] = {"id": uid, "login": username, "role": role,        # БЫЛО: "username"
                               "password": business.hash_password(password)}
    return uid


repository.add_user = broken_add_user
banner("Внесена ошибка №3: services.repository.add_user()", "Ключ 'login' вместо 'username'")
sys.exit(run_all())
