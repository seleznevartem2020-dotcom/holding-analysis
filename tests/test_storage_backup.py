# -*- coding: utf-8 -*-
import json, os, unittest
from datetime import datetime

import config
from services import backup, storage
from tests.helpers import TmpDirCase, demo_data


class TestStorage(TmpDirCase):
    def test_default_created_when_missing(self):
        """Тест 1: Нет файла данных – создаётся файл с данными по умолчанию"""
        p = self.path("data.json")
        d = storage.load_data(p)
        self.assertTrue(os.path.exists(p))
        self.assertEqual({u["role"] for u in d["users"].values()}, {"analyst", "manager", "employee", "admin"})
        self.assertEqual(d["enterprises"], {})

    def test_roundtrip_unicode(self):
        """Тест 2: Сохранение и загрузка без потерь (кириллица)"""
        p = self.path("d.json"); d = demo_data()
        storage.save_data(d, p)
        self.assertEqual(storage.load_data(p), d)
        self.assertIn("Выручка", open(p, encoding="utf-8").read())

    def test_next_id(self):
        """Тест 3: Выдача идентификаторов"""
        d = demo_data(); a = storage.next_id(d, "enterprise"); b = storage.next_id(d, "enterprise")
        self.assertEqual(b, a + 1)

    def test_data_file_override(self):
        """Тест 4: Файл данных можно переопределить (python main.py data_demo.json)"""
        p = self.path("other.json"); old = config.DATA_FILE
        try:
            config.DATA_FILE = p
            storage.save_data(demo_data())
            self.assertTrue(os.path.exists(p))
            self.assertEqual(len(storage.load_data()["enterprises"]), 3)
        finally:
            config.DATA_FILE = old

    def test_normalize_old_format(self):
        """Тест 5: Данные старого формата приводятся к текущему (настройки, пароли)"""
        d = demo_data()
        d["settings"].pop("min_indicators"); d["settings"].pop("max_enterprises")
        d["settings"].update(min_hours=60, max_students=30)
        d["users"]["1"]["password"] = "1"
        self.assertTrue(storage.normalize(d))
        self.assertEqual(d["settings"]["min_indicators"], 60)
        self.assertNotIn("max_students", d["settings"])
        self.assertTrue(d["users"]["1"]["password"].startswith("pbkdf2$"))
        self.assertFalse(storage.normalize(d))


class TestBackup(TmpDirCase):
    def setUp(self):
        super().setUp()
        self.data = self.path("data.json"); self.dir = self.path("backups")
        storage.save_data(demo_data(), self.data)

    def test_create(self):
        """Тест 1: Создание резервной копии (имя backup_ГГГГММДД_ЧЧММСС.json)"""
        p = backup.create_backup(self.data, self.dir, now=datetime(2026, 11, 7, 12, 30, 5))
        self.assertTrue(p.endswith("backup_20261107_123005.json")); self.assertTrue(os.path.exists(p))

    def test_list_sorted_newest_first(self):
        """Тест 2: Список копий – новые первыми; пустая папка – пустой список"""
        self.assertEqual(backup.list_backups(self.dir), [])
        backup.create_backup(self.data, self.dir, now=datetime(2026, 1, 1, 0, 0, 1))
        backup.create_backup(self.data, self.dir, now=datetime(2026, 2, 1, 0, 0, 1))
        self.assertEqual(backup.list_backups(self.dir)[0], "backup_20260201_000001.json")

    def test_restore(self):
        """Тест 3: Восстановление возвращает данные копии"""
        p = backup.create_backup(self.data, self.dir)
        d = demo_data(); d["enterprises"] = {}
        storage.save_data(d, self.data)
        backup.restore_backup(p, self.data)
        self.assertEqual(len(storage.load_data(self.data)["enterprises"]), 3)

    def test_corrupt_backup_rejected(self):
        """Тест 4: Повреждённая копия отклоняется и не затирает рабочие данные"""
        os.makedirs(self.dir); bad = os.path.join(self.dir, "backup_bad.json")
        open(bad, "w").write("{ не json")
        before = open(self.data, encoding="utf-8").read()
        with self.assertRaises(ValueError):
            backup.restore_backup(bad, self.data)
        self.assertEqual(open(self.data, encoding="utf-8").read(), before)

    def test_wrong_structure_rejected(self):
        """Тест 5: Файл без нужных разделов отклоняется"""
        os.makedirs(self.dir); bad = os.path.join(self.dir, "backup_x.json")
        json.dump({"foo": 1}, open(bad, "w"))
        with self.assertRaisesRegex(ValueError, "нет разделов"):
            backup.restore_backup(bad, self.data)


if __name__ == "__main__":
    unittest.main()
