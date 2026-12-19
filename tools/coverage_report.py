# -*- coding: utf-8 -*-
"""Измерение покрытия строк кода комплектом тестов (только стандартная библиотека).
Запуск из корня проекта:  python tools/coverage_report.py
Исполняемые строки определяются по байт-коду, выполненные – трассировкой sys.settrace."""
import dis, os, sys, types, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT); os.chdir(ROOT)
SKIP = ("tests", "tools", "run_tests.py")


def project_files():
    out = []
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in ("tests", "tools", "__pycache__")]
        for f in files:
            if f.endswith(".py") and f not in ("run_tests.py", "__init__.py"):
                out.append(os.path.join(base, f))
    return sorted(out)


def executable_lines(path):
    code = compile(open(path, encoding="utf-8").read(), path, "exec")
    lines, stack = set(), [code]
    while stack:
        c = stack.pop()
        lines.update(l for _, l in dis.findlinestarts(c) if l)
        stack.extend(k for k in c.co_consts if isinstance(k, types.CodeType))
    return lines


def main():
    files = {p: executable_lines(p) for p in project_files()}
    hit = {p: set() for p in files}

    def tracer(frame, event, arg):
        fn = frame.f_code.co_filename
        if fn in hit:
            if event == "line":
                hit[fn].add(frame.f_lineno)
            return tracer
        return None

    real_stdout, devnull = sys.stdout, open(os.devnull, "w")
    sys.settrace(tracer)                       # трассировка включается до импорта модулей проекта
    sys.stdout = devnull
    try:
        suite = unittest.defaultTestLoader.discover("tests", top_level_dir=".")
        res = unittest.TextTestRunner(verbosity=0, stream=devnull).run(suite)
    finally:
        sys.settrace(None); sys.stdout = real_stdout
    print(f"Тестов: {res.testsRun}, ошибок: {len(res.errors)}, провалов: {len(res.failures)}\n")
    print(f"{'Модуль':34s}{'Строк':>7s}{'Выполнено':>11s}{'Покрытие':>10s}")
    tot_e = tot_h = 0
    rows = []
    for p, ex in files.items():
        h = len(ex & hit[p]); tot_e += len(ex); tot_h += h
        rows.append((os.path.relpath(p, ROOT).replace(os.sep, "/"), len(ex), h))
        print(f"{rows[-1][0]:34s}{len(ex):7d}{h:11d}{100 * h / max(len(ex), 1):9.0f}%")
    print(f"{'ИТОГО':34s}{tot_e:7d}{tot_h:11d}{100 * tot_h / tot_e:9.0f}%")
    return rows


if __name__ == "__main__":
    main()
