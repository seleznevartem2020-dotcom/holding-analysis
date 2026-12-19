# -*- coding: utf-8 -*-
import sqlite3, unittest
from tests.helpers import demo_conn


class TestDatabase(unittest.TestCase):
    def setUp(self): self.c = demo_conn()

    def bad(self, sql):
        with self.assertRaises(sqlite3.IntegrityError):
            self.c.execute(sql)

    def test_demo_counts(self):
        """Тест 1: Демонстрационные данные: 3 предприятия, 3 показателя, 4 периода, 36 значений"""
        n = lambda t: self.c.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        self.assertEqual((n("enterprises"), n("indicators"), n("periods"), n("indicator_values"), n("currencies")), (3, 3, 4, 36, 3))

    def test_importance_check(self):
        """Тест 2: CHECK: важность показателя больше нуля"""
        self.bad("INSERT INTO indicators(name,currency_id,importance) VALUES ('X',1,0)")

    def test_rate_checks(self):
        """Тест 3: CHECK: курс больше нуля, валюты различны"""
        self.bad("INSERT INTO exchange_rates(currency_from,currency_to,date,rate) VALUES (2,1,'2026-01-01',-1)")
        self.bad("INSERT INTO exchange_rates(currency_from,currency_to,date,rate) VALUES (2,2,'2026-01-01',1)")

    def test_period_check(self):
        """Тест 4: CHECK: конец периода не раньше начала"""
        self.bad("INSERT INTO periods(name,start_date,end_date) VALUES ('Z','2025-02-01','2025-01-01')")

    def test_unique(self):
        """Тест 5: UNIQUE: предприятие, и тройка «предприятие–показатель–период»"""
        self.bad("INSERT INTO enterprises(name) VALUES ('ОАО «Север»')")
        self.bad("INSERT INTO indicator_values(enterprise_id,indicator_id,period_id,value) VALUES (1,1,1,5)")

    def test_foreign_key(self):
        """Тест 6: FOREIGN KEY: значение несуществующего предприятия отклоняется"""
        self.bad("INSERT INTO indicator_values(enterprise_id,indicator_id,period_id,value) VALUES (99,1,1,5)")

    def test_role_check(self):
        """Тест 7: CHECK: роль только из четырёх допустимых"""
        self.bad("INSERT INTO users(username,role,password_hash) VALUES ('u','root','x')")

    def test_restrict_and_cascade(self):
        """Тест 8: Удаление показателя со значениями запрещено; удаление предприятия каскадное"""
        self.bad("DELETE FROM indicators WHERE id=1")
        self.c.execute("DELETE FROM enterprises WHERE id=1")
        self.assertEqual(self.c.execute("SELECT COUNT(*) FROM indicator_values WHERE enterprise_id=1").fetchone()[0], 0)


if __name__ == "__main__":
    unittest.main()
