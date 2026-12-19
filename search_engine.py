# -*- coding: utf-8 -*-
"""Аналитический поиск по произвольным критериям + разбор запросов на естественном языке.
Работает поверх SQLite (см. create_db.py), не зависит от GUI."""
import re
from dataclasses import dataclass, field
from difflib import SequenceMatcher
from typing import List, Optional

import business

AGGS = {"sum": "Сумма", "avg": "Среднее", "min": "Минимум", "max": "Максимум", "count": "Количество"}
GROUPS = {"enterprise": "Предприятие", "indicator": "Показатель", "period": "Период"}


@dataclass
class Criteria:
    text: str = ""                                   # свободный текст (нечёткий поиск)
    enterprise_ids: List[int] = field(default_factory=list)
    indicator_ids: List[int] = field(default_factory=list)
    period_ids: List[int] = field(default_factory=list)
    date_from: Optional[str] = None                  # период пересекается с [date_from; date_to]
    date_to: Optional[str] = None
    value_min: Optional[float] = None                # по значению в целевой валюте
    value_max: Optional[float] = None
    currency: str = "RUB"                            # целевая валюта пересчёта
    group_by: Optional[str] = None                   # enterprise | indicator | period
    agg: str = "sum"
    sort_by: Optional[str] = None                    # 'value' | 'name' | 'period'
    desc: bool = True
    limit: Optional[int] = None


@dataclass
class Result:
    columns: List[str]
    rows: List[tuple]
    warnings: List[str] = field(default_factory=list)
    explanation: List[str] = field(default_factory=list)


# ---------- нормализация текста ----------
def norm(s):
    return re.sub(r"[^\w\s]", " ", (s or "").lower().replace("ё", "е"))


def stem(w):
    return w[:5] if len(w) > 5 else w


def _tok(s):
    return [t for t in norm(s).split() if t]


def _fuzzy_has(token, words):
    st = stem(token)
    for w in words:
        if stem(w) == st or (len(token) > 3 and SequenceMatcher(None, stem(w), st).ratio() >= 0.8):
            return True
    return False


def _text_match(text, haystack):
    toks = _tok(text)
    words = _tok(haystack)
    return all(_fuzzy_has(t, words) for t in toks) if toks else True


# ---------- основной поиск ----------
BASE_SQL = """
SELECT v.id, e.id AS eid, e.name AS ent, e.contact_person AS contact,
       i.id AS iid, i.name AS ind, i.importance, c.code AS cur,
       p.id AS pid, p.name AS per, p.start_date, p.end_date, v.value
FROM indicator_values v
JOIN enterprises e ON e.id = v.enterprise_id
JOIN indicators  i ON i.id = v.indicator_id
JOIN currencies  c ON c.id = i.currency_id
JOIN periods     p ON p.id = v.period_id
WHERE 1=1"""


def _rates(conn):
    rows = conn.execute("""SELECT cf.code AS currency_from, ct.code AS currency_to, r.date, r.rate
                           FROM exchange_rates r JOIN currencies cf ON cf.id=r.currency_from
                           JOIN currencies ct ON ct.id=r.currency_to""").fetchall()
    return business.RateTable([dict(r) for r in rows])


def search(conn, cr: Criteria) -> Result:
    sql, args = BASE_SQL, []
    for col, ids in (("e.id", cr.enterprise_ids), ("i.id", cr.indicator_ids), ("p.id", cr.period_ids)):
        if ids:
            sql += f" AND {col} IN ({','.join('?' * len(ids))})"
            args += list(ids)
    if cr.date_from:
        sql += " AND p.end_date >= ?"; args.append(cr.date_from)
    if cr.date_to:
        sql += " AND p.start_date <= ?"; args.append(cr.date_to)
    sql += " ORDER BY p.start_date, e.name, i.name"
    rates = _rates(conn)
    warnings, recs = [], []
    for r in conn.execute(sql, args).fetchall():
        if cr.text and not _text_match(cr.text, f"{r['ent']} {r['ind']} {r['per']} {r['contact']}"):
            continue
        conv = rates.convert(r["value"], r["cur"], cr.currency, r["end_date"])
        if conv is None:
            w = f"Нет курса {r['cur']}→{cr.currency} на {r['end_date']}: запись «{r['ent']} / {r['ind']} / {r['per']}» пропущена"
            if w not in warnings:
                warnings.append(w)
            continue
        if cr.value_min is not None and conv < cr.value_min:
            continue
        if cr.value_max is not None and conv > cr.value_max:
            continue
        recs.append((r, conv))

    if not cr.group_by:
        rows = [(r["ent"], r["ind"], r["per"], r["value"], r["cur"], round(v, 2)) for r, v in recs]
        cols = ["Предприятие", "Показатель", "Период", "Значение", "Ед.", f"В {cr.currency}"]
        key = {"value": lambda t: t[5], "name": lambda t: t[0].lower(), "period": None}.get(cr.sort_by)
        if key:
            rows.sort(key=key, reverse=cr.desc)
    else:
        gk = {"enterprise": "ent", "indicator": "ind", "period": "per"}[cr.group_by]
        groups, order = {}, {}
        for r, v in recs:
            groups.setdefault(r[gk], []).append(v)
            order.setdefault(r[gk], r["start_date"])
        fn = {"sum": sum, "avg": lambda x: sum(x) / len(x), "min": min, "max": max, "count": len}[cr.agg]
        rows = [(g, len(vs), round(fn(vs), 2)) for g, vs in groups.items()]
        cols = [GROUPS[cr.group_by], "Записей", f"{AGGS[cr.agg]}, {cr.currency}"]
        if cr.group_by == "period" and cr.sort_by != "value":
            rows.sort(key=lambda t: order[t[0]])
        else:
            rows.sort(key=lambda t: t[2], reverse=cr.desc)
    if cr.limit:
        rows = rows[:cr.limit]
    return Result(cols, rows, warnings)


# ---------- «интеллектуальный» разбор запроса на естественном языке ----------
MULT = {"тыс": 1e3, "тысяч": 1e3, "млн": 1e6, "миллион": 1e6, "млрд": 1e9, "миллиард": 1e9}
CUR_WORDS = {"RUB": ("рубл", "руб", "rub", "₽"), "USD": ("доллар", "usd", "$"), "EUR": ("евро", "eur", "€")}


def _num(s, mult=None):
    v = float(s.replace(" ", "").replace(",", "."))
    if mult:
        for k, m in MULT.items():
            if mult.startswith(k):
                return v * m
    return v


def _match_entities(conn, q_words, table):
    ids = []
    for row in conn.execute(f"SELECT id, name FROM {table}").fetchall():
        name_tokens = [t for t in _tok(row["name"]) if len(t) > 2 and t not in ("оао", "ооо", "зао", "пао")]
        if name_tokens and any(_fuzzy_has(t, q_words) for t in name_tokens if len(t) > 3):
            ids.append(row["id"])
    return ids


def parse_query(conn, text) -> (Criteria, List[str]):
    q = norm(text)
    raw = (text or "").lower().replace("ё", "е")
    cr, why = Criteria(), []
    words = q.split()

    explicit_agg = False
    # агрегаты
    for key, pats in (("avg", ("средн",)), ("max", ("максим", "наибольш", "лучш", "топ")),
                      ("min", ("миним", "наименьш", "худш")), ("count", ("количеств", "сколько")),
                      ("sum", ("сумм", "итог", "всего"))):
        if any(w.startswith(p) for w in words for p in pats):
            cr.agg = key
            explicit_agg = True
            break
    # группировка
    if re.search(r"по\s+предприят|предприятия\b|рейтинг|топ", q):
        cr.group_by = "enterprise"
    if re.search(r"по\s+показател", q):
        cr.group_by = "indicator"
    if re.search(r"по\s+период|динамик|по\s+квартал|по\s+кварталам", q):
        cr.group_by = "period"
        cr.agg = cr.agg if cr.agg != "max" else "sum"
    # топ N / худшие
    m = re.search(r"(?:топ|top|лучш\w*|худш\w*)\s*[-]?\s*(\d+)", q)
    if m:
        cr.limit = int(m.group(1)); cr.sort_by = "value"
        cr.desc = not re.search(r"худш", q)
        cr.group_by = cr.group_by or "enterprise"
        cr.agg = "sum" if cr.agg == "max" else cr.agg
        why.append(f"{'Лучшие' if cr.desc else 'Худшие'} {cr.limit} по значению")
    elif re.search(r"лучш|худш", q):
        cr.sort_by = "value"; cr.desc = not re.search(r"худш", q)
    # валюта
    for code, pats in CUR_WORDS.items():
        if re.search(r"\bв\s+(?:%s)" % "|".join(re.escape(p) for p in pats), raw):
            cr.currency = code
            why.append(f"Пересчёт в {code}")
    # числовые условия
    m = re.search(r"от\s+([\d\s.,]+?)\s*(тыс\w*|млн|млрд|миллион\w*|миллиард\w*)?\s+до\s+([\d\s.,]+?)\s*(тыс\w*|млн|млрд|миллион\w*|миллиард\w*)?(?:\s|$)", raw)
    if m:
        cr.value_min, cr.value_max = _num(m.group(1), m.group(2)), _num(m.group(3), m.group(4))
        why.append(f"Значение от {cr.value_min:,.0f} до {cr.value_max:,.0f}")
    else:
        m = re.search(r"(больше|более|свыше|выше|>)\s*([\d][\d\s.,]*?)\s*(тыс\w*|млн|млрд|миллион\w*|миллиард\w*)?(?:\s|$)", raw)
        if m:
            cr.value_min = _num(m.group(2), m.group(3)); why.append(f"Значение > {cr.value_min:,.0f}")
        m = re.search(r"(меньше|менее|ниже|<)\s*([\d][\d\s.,]*?)\s*(тыс\w*|млн|млрд|миллион\w*|миллиард\w*)?(?:\s|$)", raw)
        if m:
            cr.value_max = _num(m.group(2), m.group(3)); why.append(f"Значение < {cr.value_max:,.0f}")
    # периоды: квартал + год, год, «q2 2025»
    m = re.search(r"(?:q\s*([1-4])|([1-4])\s*-?\s*(?:й\s+)?квартал\w*)\s*(20\d\d)", raw)
    if m:
        qn, yr = int(m.group(1) or m.group(2)), int(m.group(3))
        sm = (qn - 1) * 3 + 1
        em = sm + 2
        last = {3: 31, 6: 30, 9: 30, 12: 31}[em]
        cr.date_from, cr.date_to = f"{yr}-{sm:02d}-01", f"{yr}-{em:02d}-{last}"
        why.append(f"Период: {qn} квартал {yr}")
    else:
        m = re.search(r"\b(20\d\d)\b", raw)
        if m:
            cr.date_from, cr.date_to = f"{m.group(1)}-01-01", f"{m.group(1)}-12-31"
            why.append(f"Период: {m.group(1)} год")
    # сущности по названиям (с нечётким сравнением)
    cr.enterprise_ids = _match_entities(conn, words, "enterprises")
    cr.indicator_ids = _match_entities(conn, words, "indicators")
    if cr.enterprise_ids:
        why.append("Предприятия: " + ", ".join(r["name"] for r in conn.execute(
            f"SELECT name FROM enterprises WHERE id IN ({','.join('?'*len(cr.enterprise_ids))})", cr.enterprise_ids)))
    if cr.indicator_ids:
        why.append("Показатели: " + ", ".join(r["name"] for r in conn.execute(
            f"SELECT name FROM indicators WHERE id IN ({','.join('?'*len(cr.indicator_ids))})", cr.indicator_ids)))
    if explicit_agg and not cr.group_by and cr.agg != "max":
        cr.group_by = "indicator" if cr.indicator_ids else "enterprise"
    if cr.group_by:
        why.append(f"Группировка по: {GROUPS[cr.group_by].lower()}, функция: {AGGS[cr.agg].lower()}")
    if not why:
        cr.text = text or ""
        why.append("Критерии не распознаны, выполнен полнотекстовый нечёткий поиск")
    return cr, why


def smart_search(conn, text) -> Result:
    cr, why = parse_query(conn, text)
    res = search(conn, cr)
    res.explanation = why
    return res
