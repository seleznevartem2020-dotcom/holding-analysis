# -*- coding: utf-8 -*-
"""Общие заготовки для тестов."""
import copy, os, shutil, tempfile, unittest

import create_db


def _build():
    conn = create_db.connect()
    create_db.create_schema(conn)
    create_db.load_demo(conn)
    return conn


_DEMO = create_db.export_json(_build())


def demo_data():
    """Свежая копия демонстрационных данных в формате data.json
    (3 предприятия, 3 показателя, 4 периода, 4 курса, 36 значений; пароли: analyst1, manager1, employee1, admin1)."""
    return copy.deepcopy(_DEMO)


def demo_conn():
    return _build()


class TmpDirCase(unittest.TestCase):
    """Тест с временной папкой, которая удаляется после теста."""
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="holding_test_")
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def path(self, name):
        return os.path.join(self.tmp, name)
