# -*- coding: utf-8 -*-
import contextlib, csv, io, json, unittest

import create_db
from services import exporter
from tests.helpers import TmpDirCase, demo_conn, demo_data

try:
    import openpyxl
except ImportError:
    openpyxl = None


class TestExport(TmpDirCase):
    ROWS = [("ОАО «Север»", 4, 570000000.0), ("ООО «Восток»", 4, 342000000.0)]
    HEAD = ("Предприятие", "Записей", "Сумма")

    def test_csv(self):
        """Тест 1: Экспорт в CSV (разделитель «;», кодировка UTF-8)"""
        p = exporter.write_table(self.path("r.csv"), self.HEAD, self.ROWS)
        rows = list(csv.reader(open(p, encoding="utf-8-sig"), delimiter=";"))
        self.assertEqual(rows[0], list(self.HEAD)); self.assertEqual(rows[1][0], "ОАО «Север»"); self.assertEqual(len(rows), 3)

    @unittest.skipUnless(openpyxl, "openpyxl не установлен")
    def test_xlsx(self):
        """Тест 2: Экспорт в Excel: заголовок, данные, ширина колонок"""
        p = exporter.write_table(self.path("r.xlsx"), self.HEAD, self.ROWS)
        ws = openpyxl.load_workbook(p).active
        self.assertEqual([c.value for c in ws[1]], list(self.HEAD))
        self.assertEqual(ws["A2"].value, "ОАО «Север»"); self.assertTrue(ws["A1"].font.bold)
        self.assertGreater(ws.column_dimensions["A"].width, 10)

    def test_empty_table(self):
        """Тест 3: Экспорт пустой таблицы создаёт файл только с заголовком"""
        p = exporter.write_table(self.path("e.csv"), self.HEAD, [])
        self.assertEqual(len(list(csv.reader(open(p, encoding="utf-8-sig"), delimiter=";"))), 1)

    def test_default_extension(self):
        """Тест 4: Расширение по умолчанию зависит от наличия openpyxl"""
        self.assertEqual(exporter.default_extension(), ".xlsx" if exporter.HAS_XLSX else ".csv")


class TestJsonTransfer(TmpDirCase):
    def test_export_json_structure(self):
        """Тест 5: Выгрузка БД в JSON: все разделы и счётчики"""
        d = create_db.export_json(demo_conn())
        for k in ("enterprises", "indicators", "periods", "values", "exchange_rates", "currencies", "users", "settings", "next_ids"):
            self.assertIn(k, d)
        self.assertEqual((len(d["enterprises"]), len(d["values"]), len(d["exchange_rates"])), (3, 36, 4))
        self.assertEqual(d["indicators"]["2"]["unit"], "USD")

    def test_import_json_into_db(self):
        """Тест 6: Загрузка data.json в БД: единицы → валюты, даты → ISO, пароли хешируются"""
        c = create_db.connect(); create_db.create_schema(c, with_users=False)
        create_db.import_data(c, {
            "enterprises": {"1": {"id": 1, "name": "ОАО \"Пример\"", "requisites": "ИНН 1", "phone": "1", "contact_person": "И "}},
            "indicators": {"2": {"id": 2, "name": "Прибыль", "unit": "USD", "importance": 2.0}},
            "periods": {"1": {"id": 1, "name": "Q1", "start_date": "01.01.2025", "end_date": "31.03.2025"}},
            "values": [{"enterprise_id": 1, "indicator_id": 2, "period_id": 1, "value": 5}],
            "exchange_rates": [{"currency_from": 2, "currency_to": 1, "date": "2026-09-26", "rate": 84.0}],
            "users": {"1": {"id": 1, "username": "a", "role": "analyst", "password": "1"}}})
        self.assertEqual(c.execute("SELECT start_date FROM periods").fetchone()[0], "2025-01-01")
        self.assertEqual(c.execute("SELECT currency_id FROM indicators").fetchone()[0], 2)
        self.assertTrue(c.execute("SELECT password_hash FROM users").fetchone()[0].startswith("pbkdf2$"))

    def test_roundtrip(self):
        """Тест 7: Выгрузка и повторная загрузка сохраняют число записей"""
        c1 = demo_conn(); d = create_db.export_json(c1)
        c2 = create_db.connect(); create_db.create_schema(c2, with_users=False); create_db.import_data(c2, d)
        for t in ("enterprises", "indicators", "periods", "indicator_values", "exchange_rates"):
            self.assertEqual(c2.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0],
                             c1.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0], t)

    def test_script_creates_file(self):
        """Тест 8: Скрипт создаёт файл БД и выгружает JSON (запуск через main())"""
        import sys
        db, js = self.path("h.db"), self.path("d.json")
        old = sys.argv
        try:
            sys.argv = ["create_db.py", "--db", db, "--demo", "--export-json", js]
            with contextlib.redirect_stdout(io.StringIO()):          # вывод скрипта не нужен в журнале тестов
                create_db.main()
        finally:
            sys.argv = old
        self.assertEqual(len(json.load(open(js, encoding="utf-8"))["values"]), 36)
        with self.assertRaises(SystemExit):                      # повторный запуск без --force
            sys.argv = ["create_db.py", "--db", db]
            try:
                create_db.main()
            finally:
                sys.argv = old


if __name__ == "__main__":
    unittest.main()
