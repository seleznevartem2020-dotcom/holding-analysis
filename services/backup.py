# -*- coding: utf-8 -*-
"""Резервное копирование и восстановление рабочего файла данных."""
import json, os, shutil
from datetime import datetime

REQUIRED = ("enterprises", "indicators", "periods", "values", "currencies", "users", "settings", "next_ids")


def create_backup(data_file, backup_dir, now=None):
    os.makedirs(backup_dir, exist_ok=True)
    now = now or datetime.now()
    path = os.path.join(backup_dir, f"backup_{now:%Y%m%d_%H%M%S}.json")
    shutil.copy(data_file, path)
    return path


def list_backups(backup_dir):
    if not os.path.isdir(backup_dir):
        return []
    return sorted((f for f in os.listdir(backup_dir) if f.endswith(".json")), reverse=True)


def check_backup(path):
    """Проверяет, что файл – корректный JSON нужной структуры. Иначе ValueError."""
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, json.JSONDecodeError) as ex:
        raise ValueError(f"Файл повреждён: {ex}")
    missing = [k for k in REQUIRED if k not in d]
    if missing:
        raise ValueError("В копии нет разделов: " + ", ".join(missing))


def restore_backup(path, data_file):
    check_backup(path)                   # повреждённая копия не должна затирать рабочие данные
    shutil.copy(path, data_file)
