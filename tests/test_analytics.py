# -*- coding: utf-8 -*-
import unittest
from services import analytics as an
from tests.helpers import demo_data


class TestAnalytics(unittest.TestCase):
    def setUp(self): self.d = demo_data()

    def test_rub_conversion(self):
        """Тест 1: Пересчёт в рубли по курсу на конец периода"""
        conv, warns = an.rub_values(self.d)
        self.assertEqual(warns, [])
        by = {(v["enterprise_id"], v["indicator_id"], v["period_id"]): rub for v, rub in conv}
        self.assertEqual(by[(1, 2, 1)], 1.2e6 * 90)       # USD, Q1, курс 90
        self.assertEqual(by[(1, 2, 3)], 1.9e6 * 84)       # USD, Q3, курс 84
        self.assertEqual(by[(1, 1, 1)], 120e6)            # RUB без изменений

    def test_missing_rate_warning(self):
        """Тест 2: Нет курса – запись исключается, выдаётся предупреждение"""
        self.d["exchange_rates"] = []
        conv, warns = an.rub_values(self.d)
        self.assertTrue(warns)
        self.assertTrue(all(self.d["indicators"][str(v["indicator_id"])]["unit"] == "RUB" for v, _ in conv))

    def test_rating_values_and_order(self):
        """Тест 3: Рейтинг – взвешенная сумма в рублях, порядок по убыванию"""
        res, warns = an.rating(self.d)
        self.assertEqual([n for n, _ in res], ["ОАО «Север»", "ООО «Восток-Инвест»", "ЗАО «Енисей-Торг»"])
        self.assertAlmostEqual(res[0][1], 8_753_800_000.0)
        self.assertAlmostEqual(res[1][1], 5_310_000_000.0)
        self.assertAlmostEqual(res[2][1], 4_451_000_000.0)

    def test_rating_empty_enterprise(self):
        """Тест 4: Предприятие без значений получает 0"""
        self.d["values"] = []
        res, _ = an.rating(self.d)
        self.assertTrue(all(s == 0 for _, s in res))

    def test_report_by_enterprise(self):
        """Тест 5: Отчёт по предприятиям (количество и сумма в рублях)"""
        rows, warns = an.report_by_enterprise(self.d)
        north = [r for r in rows if r[0] == "ОАО «Север»"][0]
        self.assertEqual(north[1], 12)
        self.assertGreater(north[2], 0)

    def test_report_by_indicator(self):
        """Тест 6: Отчёт по показателям (среднее значение в единице показателя)"""
        rows = {r[0]: r for r in an.report_by_indicator(self.d)}
        self.assertEqual(rows["Выручка"][1], "RUB")
        self.assertAlmostEqual(rows["Выручка"][2], (570e6 + 342e6 + 308e6) / 12, places=2)

    def test_report_indicator_without_values(self):
        """Тест 7: Показатель без значений – среднее 0, без деления на ноль"""
        self.d["values"] = []
        self.assertTrue(all(r[2] == 0 for r in an.report_by_indicator(self.d)))

    def test_dynamics_chronological(self):
        """Тест 8: Динамика отсортирована по дате начала периода, а не по названию"""
        self.d["periods"]["1"]["name"] = "Я-период"           # по алфавиту был бы последним
        series = an.dynamics_series(self.d, 1, 1)
        self.assertEqual([n for n, _ in series], ["Я-период", "Q2 2025", "Q3 2025", "Q4 2025"])
        self.assertEqual([v for _, v in series], [120e6, 130e6, 150e6, 170e6])

    def test_dynamics_no_data(self):
        """Тест 9: Нет данных для пары – пустой ряд"""
        self.assertEqual(an.dynamics_series(self.d, 99, 1), [])

    def test_latest_values(self):
        """Тест 10: Последние значения – не более 10, новые первыми"""
        rows = an.latest_values(self.d)
        self.assertEqual(len(rows), 10)
        self.assertEqual(rows[0][3], self.d["values"][-1]["value"])


if __name__ == "__main__":
    unittest.main()
