# -*- coding: utf-8 -*-
"""Запуск комплекта тестов:  python run_tests.py   (из папки проекта)"""
import sys, time, unittest


class Result(unittest.TextTestResult):
    def getDescription(self, test):
        doc = test.shortDescription()
        return f"{test.__class__.__name__}.{test._testMethodName}\n    {doc}" if doc else str(test)


def main():
    suite = unittest.defaultTestLoader.discover("tests", top_level_dir=".")
    t0 = time.time()
    res = unittest.TextTestRunner(verbosity=2, resultclass=Result).run(suite)
    ok = res.testsRun - len(res.failures) - len(res.errors) - len(res.skipped)
    print("\n" + "=" * 60 + "\n РЕЗУЛЬТАТЫ ТЕСТИРОВАНИЯ\n" + "=" * 60)
    print(f" Запущено тестов: {res.testsRun}\n Успешно: {ok}\n Пропущено: {len(res.skipped)}")
    print(f" Ошибок: {len(res.errors)}\n Провалено: {len(res.failures)}\n Время: {time.time() - t0:.2f} c")
    print("=" * 60)
    print(" ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО!" if res.wasSuccessful() else " ЕСТЬ ПРОВАЛЕННЫЕ ТЕСТЫ")
    return 0 if res.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
