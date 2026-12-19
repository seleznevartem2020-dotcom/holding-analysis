# -*- coding: utf-8 -*-
"""Аналитика: пересчёт в рубли, рейтинг, отчёты, ряды динамики."""
import business


def rub_values(data):
    """Значения, пересчитанные в рубли по курсу на конец периода.
    Возвращает (список (запись, рубли), список предупреждений)."""
    codes = {c["id"]: c["code"] for c in data["currencies"].values()}
    table = business.RateTable([{"currency_from": codes[r["currency_from"]], "currency_to": codes[r["currency_to"]],
                                 "date": r["date"], "rate": r["rate"]} for r in data["exchange_rates"]])
    out, warns = [], []
    for v in data["values"]:
        ind = data["indicators"].get(str(v["indicator_id"]), {})
        per = data["periods"].get(str(v["period_id"]), {})
        rub = table.convert(v["value"], ind.get("unit", "RUB"), "RUB", per.get("end_date"))
        if rub is None:
            warns.append(f"Нет курса {ind.get('unit')}→RUB для периода {per.get('name', '?')}")
            continue
        out.append((v, rub))
    return out, sorted(set(warns))


def rating(data):
    """Взвешенная сумма (значение в RUB × важность) по предприятиям, по убыванию."""
    conv, warns = rub_values(data)
    res = []
    for e in data["enterprises"].values():
        total = 0.0
        for v, rub in conv:
            if v["enterprise_id"] == e["id"]:
                total += rub * data["indicators"].get(str(v["indicator_id"]), {}).get("importance", 1)
        res.append((e["name"], total))
    res.sort(key=lambda x: -x[1])
    return res, warns


def report_by_enterprise(data):
    conv, warns = rub_values(data)
    rows = []
    for e in data["enterprises"].values():
        vals = [rub for v, rub in conv if v["enterprise_id"] == e["id"]]
        rows.append((e["name"], len(vals), round(sum(vals), 2)))
    return rows, warns


def report_by_indicator(data):
    rows = []
    for i in data["indicators"].values():
        vals = [v["value"] for v in data["values"] if v["indicator_id"] == i["id"]]
        rows.append((i["name"], i["unit"], round(sum(vals) / len(vals), 2) if vals else 0))
    return rows


def dynamics_series(data, enterprise_id, indicator_id):
    """[(название периода, значение)] в хронологическом порядке (по дате начала)."""
    rows = []
    for v in data["values"]:
        if v["enterprise_id"] == enterprise_id and v["indicator_id"] == indicator_id:
            p = data["periods"].get(str(v["period_id"]), {})
            rows.append((p.get("start_date", ""), p.get("name", "?"), v["value"]))
    rows.sort(key=lambda x: x[0])
    return [(n, val) for _, n, val in rows]


def latest_values(data, limit=10):
    out = []
    for v in data["values"][-limit:][::-1]:
        out.append((data["enterprises"].get(str(v["enterprise_id"]), {}).get("name", "?"),
                    data["indicators"].get(str(v["indicator_id"]), {}).get("name", "?"),
                    data["periods"].get(str(v["period_id"]), {}).get("name", "?"), v["value"]))
    return out
