# -*- coding: utf-8 -*-
"""Рабочее хранилище данных (JSON-файл)."""
import json, os

import business
import config


def default_data():
    return {
        "enterprises": {}, "indicators": {}, "periods": {},
        "values": [], "exchange_rates": [],
        "currencies": {
            "1": {"id": 1, "code": "RUB", "name": "Российский рубль"},
            "2": {"id": 2, "code": "USD", "name": "Доллар США"},
            "3": {"id": 3, "code": "EUR", "name": "Евро"},
        },
        "users": {
            "1": {"id": 1, "username": "analyst",  "role": "analyst",  "password": business.hash_password("analyst1")},
            "2": {"id": 2, "username": "manager",  "role": "manager",  "password": business.hash_password("manager1")},
            "3": {"id": 3, "username": "employee", "role": "employee", "password": business.hash_password("employee1")},
            "4": {"id": 4, "username": "admin",    "role": "admin",    "password": business.hash_password("admin1")},
        },
        "settings": {"theme": "Тёмная", "min_indicators": 60,
                     "max_enterprises": 30, "autosave": 5},
        "next_ids": {"enterprise": 1, "indicator": 1, "period": 1,
                     "value": 1, "exchange_rate": 1, "user": 5},
    }


def load_data(path=None):
    path = path or config.DATA_FILE
    if not os.path.exists(path):
        d = default_data()
        save_data(d, path)
        return d
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data, path=None):
    with open(path or config.DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def next_id(data, key):
    n = data["next_ids"].get(key, 1)
    data["next_ids"][key] = n + 1
    return n


def normalize(data):
    """Приводит данные старых версий к текущему формату. Возвращает True, если что-то изменено."""
    changed = False
    s = data.setdefault("settings", {})
    for old, new in (("min_hours", "min_indicators"), ("max_students", "max_enterprises")):
        if old in s:
            s[new] = s.pop(old); changed = True
    if business.migrate_passwords(data):
        changed = True
    return changed
