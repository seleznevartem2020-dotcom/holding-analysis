# -*- coding: utf-8 -*-
import unittest
import search_engine as s
from tests.helpers import demo_conn


class TestSearch(unittest.TestCase):
    def setUp(self): self.c = demo_conn()

    def test_all_rows(self):
        """Тест 1: Поиск без критериев возвращает все 36 записей"""
        self.assertEqual(len(s.search(self.c, s.Criteria()).rows), 36)

    def test_filters(self):
        """Тест 2: Фильтры по предприятию, показателю и периоду"""
        self.assertEqual(len(s.search(self.c, s.Criteria(enterprise_ids=[1], indicator_ids=[1])).rows), 4)
        r = s.search(self.c, s.Criteria(date_from="2025-04-01", date_to="2025-06-30"))
        self.assertEqual({x[2] for x in r.rows}, {"Q2 2025"})

    def test_value_range_in_rub(self):
        """Тест 3: Диапазон значения применяется к значению в рублях"""
        r = s.search(self.c, s.Criteria(indicator_ids=[1], value_min=100e6))
        self.assertEqual(len(r.rows), 4); self.assertTrue(all(x[5] >= 100e6 for x in r.rows))

    def test_conversion(self):
        """Тест 4: Пересчёт валют по курсу на конец периода"""
        r = s.search(self.c, s.Criteria(enterprise_ids=[1], indicator_ids=[2], period_ids=[1]))
        self.assertEqual(r.rows[0][5], 1.2e6 * 90)
        r = s.search(self.c, s.Criteria(enterprise_ids=[1], indicator_ids=[2], period_ids=[3], currency="USD"))
        self.assertEqual(r.rows[0][5], 1.9e6)

    def test_group_and_aggregates(self):
        """Тест 5: Группировка и функции: сумма, среднее, количество, минимум, максимум"""
        base = dict(indicator_ids=[1], group_by="enterprise")
        get = lambda agg: dict((x[0], x[2]) for x in s.search(self.c, s.Criteria(agg=agg, **base)).rows)["ОАО «Север»"]
        self.assertEqual(get("sum"), 570e6); self.assertEqual(get("avg"), 142.5e6); self.assertEqual(get("count"), 4)
        self.assertEqual(get("min"), 120e6); self.assertEqual(get("max"), 170e6)

    def test_period_order(self):
        """Тест 6: Группировка по периодам – в хронологическом порядке"""
        r = s.search(self.c, s.Criteria(group_by="period"))
        self.assertEqual([x[0] for x in r.rows], ["Q1 2025", "Q2 2025", "Q3 2025", "Q4 2025"])

    def test_sort_and_limit(self):
        """Тест 7: Сортировка по значению и ограничение числа строк"""
        r = s.search(self.c, s.Criteria(indicator_ids=[1], group_by="enterprise", sort_by="value", limit=2))
        self.assertEqual([x[0] for x in r.rows], ["ОАО «Север»", "ООО «Восток-Инвест»"])

    def test_fuzzy_text(self):
        """Тест 8: Нечёткий текстовый поиск: словоформы, несколько слов, нет совпадений"""
        self.assertTrue(s.search(self.c, s.Criteria(text="северу")).rows)
        self.assertTrue(s.search(self.c, s.Criteria(text="восток инвест")).rows)
        self.assertFalse(s.search(self.c, s.Criteria(text="qwertyuiop")).rows)

    def test_missing_rate_warning(self):
        """Тест 9: Нет курса – записи пропускаются, выдаётся предупреждение"""
        self.c.execute("DELETE FROM exchange_rates")
        r = s.search(self.c, s.Criteria(indicator_ids=[2]))
        self.assertEqual(r.rows, []); self.assertTrue(r.warnings)


class TestNaturalLanguage(unittest.TestCase):
    def setUp(self): self.c = demo_conn()

    def test_sum_by_enterprise(self):
        """Тест 1: «выручка по предприятиям за 2025»"""
        self.assertEqual(s.smart_search(self.c, "выручка по предприятиям за 2025").rows[0], ("ОАО «Север»", 4, 570e6))

    def test_top_n_currency(self):
        """Тест 2: «топ 2 предприятия по чистой прибыли в долларах»"""
        r = s.smart_search(self.c, "топ 2 предприятия по чистой прибыли в долларах")
        self.assertEqual(len(r.rows), 2); self.assertEqual(r.columns[2], "Сумма, USD"); self.assertEqual(r.rows[0][2], 6.7e6)

    def test_threshold_and_quarter(self):
        """Тест 3: «выручка больше 100 млн за 2 квартал 2025»"""
        self.assertEqual([x[0] for x in s.smart_search(self.c, "выручка больше 100 млн за 2 квартал 2025").rows], ["ОАО «Север»"])

    def test_range(self):
        """Тест 4: «выручка от 80 млн до 100 млн»"""
        cr, _ = s.parse_query(self.c, "выручка от 80 млн до 100 млн")
        self.assertEqual((cr.value_min, cr.value_max), (80e6, 100e6))

    def test_average(self):
        """Тест 5: «средняя выручка Север»"""
        self.assertEqual(s.smart_search(self.c, "средняя выручка Север").rows, [("Выручка", 4, 142.5e6)])

    def test_dynamics(self):
        """Тест 6: «динамика чистой прибыли восток инвест»"""
        r = s.smart_search(self.c, "динамика чистой прибыли восток инвест")
        self.assertEqual([x[0] for x in r.rows], ["Q1 2025", "Q2 2025", "Q3 2025", "Q4 2025"])

    def test_typo_and_wordform(self):
        """Тест 7: Словоформа в названии предприятия"""
        cr, _ = s.parse_query(self.c, "выручка предприятия северо")
        self.assertEqual(cr.enterprise_ids, [1])

    def test_fallback_to_text(self):
        """Тест 8: Нераспознанный запрос выполняется как текстовый поиск"""
        r = s.smart_search(self.c, "сидоров")
        self.assertTrue(r.rows); self.assertIn("не распознаны", r.explanation[0])

    def test_worst(self):
        """Тест 9: «худшие 1 предприятия по выручке»"""
        self.assertEqual(s.smart_search(self.c, "худшие 1 предприятия по выручке").rows[0][0], "ЗАО «Енисей-Торг»")

    def test_explanation_given(self):
        """Тест 10: Для распознанного запроса возвращается пояснение"""
        self.assertTrue(any("Период: 2025" in e for e in s.smart_search(self.c, "выручка за 2025").explanation))


if __name__ == "__main__":
    unittest.main()
