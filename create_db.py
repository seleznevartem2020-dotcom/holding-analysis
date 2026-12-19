# -*- coding: utf-8 -*-
"""Скрипт создания базы данных SQLite.
Запуск:  python create_db.py [--db holding.db] [--demo] [--from-json data.json] [--force]
"""
import argparse, json, os, sqlite3
import business

SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS currencies (
  id   INTEGER PRIMARY KEY,
  code TEXT NOT NULL UNIQUE CHECK (length(code) = 3),
  name TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS enterprises (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL COLLATE NOCASE UNIQUE CHECK (length(trim(name)) > 0),
  requisites TEXT DEFAULT '', phone TEXT DEFAULT '', contact_person TEXT DEFAULT '');
CREATE TABLE IF NOT EXISTS indicators (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL COLLATE NOCASE UNIQUE CHECK (length(trim(name)) > 0),
  currency_id INTEGER NOT NULL REFERENCES currencies(id) ON DELETE RESTRICT,
  importance REAL NOT NULL CHECK (importance > 0));
CREATE TABLE IF NOT EXISTS periods (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL COLLATE NOCASE UNIQUE,
  start_date TEXT NOT NULL, end_date TEXT NOT NULL,
  CHECK (end_date >= start_date));
CREATE TABLE IF NOT EXISTS indicator_values (
  id INTEGER PRIMARY KEY,
  enterprise_id INTEGER NOT NULL REFERENCES enterprises(id) ON DELETE CASCADE,
  indicator_id  INTEGER NOT NULL REFERENCES indicators(id)  ON DELETE RESTRICT,
  period_id     INTEGER NOT NULL REFERENCES periods(id)     ON DELETE RESTRICT,
  value REAL NOT NULL,
  UNIQUE (enterprise_id, indicator_id, period_id));
CREATE TABLE IF NOT EXISTS exchange_rates (
  id INTEGER PRIMARY KEY,
  currency_from INTEGER NOT NULL REFERENCES currencies(id),
  currency_to   INTEGER NOT NULL REFERENCES currencies(id),
  date TEXT NOT NULL,
  rate REAL NOT NULL CHECK (rate > 0),
  CHECK (currency_from <> currency_to),
  UNIQUE (currency_from, currency_to, date));
CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY,
  username TEXT NOT NULL COLLATE NOCASE UNIQUE,
  role TEXT NOT NULL CHECK (role IN ('analyst','manager','employee','admin')),
  password_hash TEXT NOT NULL,
  enterprise_id INTEGER REFERENCES enterprises(id) ON DELETE SET NULL);
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS ix_val_ent ON indicator_values(enterprise_id);
CREATE INDEX IF NOT EXISTS ix_val_ind ON indicator_values(indicator_id);
CREATE INDEX IF NOT EXISTS ix_val_per ON indicator_values(period_id);
CREATE INDEX IF NOT EXISTS ix_per_start ON periods(start_date);
CREATE INDEX IF NOT EXISTS ix_rate_lookup ON exchange_rates(currency_from, currency_to, date);
"""

CURRENCIES = [(1, "RUB", "Российский рубль"), (2, "USD", "Доллар США"), (3, "EUR", "Евро")]
DEFAULT_USERS = [("analyst", "analyst", "analyst1"), ("manager", "manager", "manager1"),
                 ("employee", "employee", "employee1"), ("admin", "admin", "admin1")]


def connect(path=":memory:"):
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


def create_schema(conn, with_users=True):
    conn.executescript(SCHEMA)
    conn.executemany("INSERT OR IGNORE INTO currencies VALUES (?,?,?)", CURRENCIES)
    if with_users:
        for name, role, pw in DEFAULT_USERS:
            conn.execute("INSERT OR IGNORE INTO users(username,role,password_hash) VALUES (?,?,?)",
                         (name, role, business.hash_password(pw)))
    conn.commit()


def load_demo(conn):
    ents = [("ОАО «Север»", "ИНН 2400000001", "+7(391)200-00-01", "Петров Пётр Петрович"),
            ("ООО «Восток-Инвест»", "ИНН 2400000002", "+7(391)200-00-02", "Иванова Анна Сергеевна"),
            ("ЗАО «Енисей-Торг»", "ИНН 2400000003", "+7(391)200-00-03", "Сидоров Олег Игоревич")]
    conn.executemany("INSERT INTO enterprises(name,requisites,phone,contact_person) VALUES (?,?,?,?)", ents)
    conn.executemany("INSERT INTO indicators(name,currency_id,importance) VALUES (?,?,?)",
                     [("Выручка", 1, 10), ("Чистая прибыль", 2, 2), ("Операционные расходы", 3, 5)])
    q = [("Q1 2025", "2025-01-01", "2025-03-31"), ("Q2 2025", "2025-04-01", "2025-06-30"),
         ("Q3 2025", "2025-07-01", "2025-09-30"), ("Q4 2025", "2025-10-01", "2025-12-31")]
    conn.executemany("INSERT INTO periods(name,start_date,end_date) VALUES (?,?,?)", q)
    conn.executemany("INSERT INTO exchange_rates(currency_from,currency_to,date,rate) VALUES (?,?,?,?)",
                     [(2, 1, "2025-01-01", 90.0), (2, 1, "2025-07-01", 84.0),
                      (3, 1, "2025-01-01", 98.0), (3, 1, "2025-07-01", 92.0)])
    rev = {1: [120e6, 130e6, 150e6, 170e6], 2: [80e6, 85e6, 82e6, 95e6], 3: [60e6, 70e6, 90e6, 88e6]}
    prof = {1: [1.2e6, 1.4e6, 1.9e6, 2.2e6], 2: [0.5e6, 0.7e6, 0.6e6, 0.9e6], 3: [0.3e6, 0.4e6, 0.8e6, 0.7e6]}
    cost = {1: [0.9e6, 1.0e6, 1.0e6, 1.1e6], 2: [0.7e6, 0.7e6, 0.8e6, 0.8e6], 3: [0.4e6, 0.5e6, 0.6e6, 0.6e6]}
    for e in (1, 2, 3):
        for p in range(4):
            for i, src in ((1, rev), (2, prof), (3, cost)):
                conn.execute("INSERT INTO indicator_values(enterprise_id,indicator_id,period_id,value) VALUES (?,?,?,?)",
                             (e, i, p + 1, src[e][p]))
    conn.commit()


def import_data(conn, data):
    """Заполняет БД из словаря формата data.json (миграция со старой версии)."""
    code2id = {c["code"]: c["id"] for c in data.get("currencies", {}).values()} or {c[1]: c[0] for c in CURRENCIES}
    id2code = {v: k for k, v in code2id.items()}
    for e in data.get("enterprises", {}).values():
        conn.execute("INSERT OR REPLACE INTO enterprises VALUES (?,?,?,?,?)",
                     (e["id"], e["name"], e.get("requisites", ""), e.get("phone", ""), e.get("contact_person", "").strip()))
    for i in data.get("indicators", {}).values():
        conn.execute("INSERT OR REPLACE INTO indicators VALUES (?,?,?,?)",
                     (i["id"], i["name"], code2id.get(i["unit"], 1), max(float(i["importance"]), 0.0001)))
    for p in data.get("periods", {}).values():
        s, e = business.iso(p["start_date"]) or p["start_date"], business.iso(p["end_date"]) or p["end_date"]
        conn.execute("INSERT OR REPLACE INTO periods VALUES (?,?,?,?)", (p["id"], p["name"], s, e))
    for v in data.get("values", []):
        conn.execute("INSERT OR REPLACE INTO indicator_values(enterprise_id,indicator_id,period_id,value) VALUES (?,?,?,?)",
                     (v["enterprise_id"], v["indicator_id"], v["period_id"], v["value"]))
    for r in data.get("exchange_rates", []):
        if r["currency_from"] != r["currency_to"] and float(r["rate"]) > 0:
            conn.execute("INSERT OR REPLACE INTO exchange_rates(currency_from,currency_to,date,rate) VALUES (?,?,?,?)",
                         (r["currency_from"], r["currency_to"], business.iso(r["date"]) or r["date"], float(r["rate"])))
    for u in data.get("users", {}).values():
        pw = u["password"] if business.is_hashed(u["password"]) else business.hash_password(str(u["password"]))
        conn.execute("INSERT OR REPLACE INTO users(id,username,role,password_hash) VALUES (?,?,?,?)",
                     (u["id"], u["username"], u["role"], pw))
    conn.commit()


def export_json(conn):
    """Выгружает БД в формат data.json (рабочее хранилище GUI)."""
    d = {"enterprises": {}, "indicators": {}, "periods": {}, "values": [], "exchange_rates": [],
         "currencies": {}, "users": {}, "settings": {"theme": "Тёмная", "min_indicators": 60,
                                                     "max_enterprises": 30, "autosave": 5}}
    code = {r["id"]: r["code"] for r in conn.execute("SELECT id, code FROM currencies")}
    for r in conn.execute("SELECT * FROM currencies"):
        d["currencies"][str(r["id"])] = {"id": r["id"], "code": r["code"], "name": r["name"]}
    for r in conn.execute("SELECT * FROM enterprises"):
        d["enterprises"][str(r["id"])] = dict(r)
        d["enterprises"][str(r["id"])]["contact_person"] = r["contact_person"]
    for r in conn.execute("SELECT * FROM indicators"):
        d["indicators"][str(r["id"])] = {"id": r["id"], "name": r["name"], "unit": code[r["currency_id"]],
                                         "importance": r["importance"]}
    for r in conn.execute("SELECT * FROM periods"):
        d["periods"][str(r["id"])] = {"id": r["id"], "name": r["name"], "start_date": r["start_date"], "end_date": r["end_date"]}
    for r in conn.execute("SELECT * FROM indicator_values"):
        d["values"].append(dict(r))
    for r in conn.execute("SELECT * FROM exchange_rates"):
        d["exchange_rates"].append(dict(r))
    for r in conn.execute("SELECT id, username, role, password_hash FROM users"):
        d["users"][str(r["id"])] = {"id": r["id"], "username": r["username"], "role": r["role"], "password": r["password_hash"]}
    n = {"enterprise": "enterprises", "indicator": "indicators", "period": "periods"}
    d["next_ids"] = {k: max([int(i) for i in d[v]] or [0]) + 1 for k, v in n.items()}
    d["next_ids"].update(value=max([x["id"] for x in d["values"]] or [0]) + 1,
                         exchange_rate=max([x["id"] for x in d["exchange_rates"]] or [0]) + 1,
                         user=max([int(i) for i in d["users"]] or [0]) + 1)
    return d


def main():
    ap = argparse.ArgumentParser(description="Создание базы данных системы анализа показателей")
    ap.add_argument("--db", default="holding.db")
    ap.add_argument("--demo", action="store_true", help="загрузить демонстрационные данные")
    ap.add_argument("--from-json", help="перенести данные из data.json")
    ap.add_argument("--export-json", help="после создания выгрузить БД в файл формата data.json")
    ap.add_argument("--force", action="store_true", help="пересоздать существующую БД")
    a = ap.parse_args()
    if os.path.exists(a.db):
        if not a.force:
            raise SystemExit(f"Файл {a.db} уже существует (используйте --force)")
        os.remove(a.db)
    conn = connect(a.db)
    create_schema(conn, with_users=not a.from_json)
    if a.from_json:
        with open(a.from_json, encoding="utf-8") as f:
            import_data(conn, json.load(f))
    if a.demo:
        load_demo(conn)
    if a.export_json:
        with open(a.export_json, "w", encoding="utf-8") as f:
            json.dump(export_json(conn), f, ensure_ascii=False, indent=2)
        print("Выгружено в", os.path.abspath(a.export_json))
    tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY 1")]
    print("База создана:", os.path.abspath(a.db))
    for t in tables:
        print(f"  {t:18s} {conn.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]} строк")


if __name__ == "__main__":
    main()
