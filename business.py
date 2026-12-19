# -*- coding: utf-8 -*-
"""Бизнес-логика без зависимости от GUI: валидация, пароли, курсы валют."""
import hashlib, hmac, os, re
from datetime import date, datetime

ITERATIONS = 100_000
ROLES = ("analyst", "manager", "employee", "admin")
CURRENCIES = ("RUB", "USD", "EUR")
BASE = "RUB"


# ---------- пароли ----------
def hash_password(password, salt=None):
    salt = salt or os.urandom(16).hex()
    h = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), ITERATIONS).hex()
    return f"pbkdf2${ITERATIONS}${salt}${h}"


def is_hashed(value):
    return isinstance(value, str) and value.startswith("pbkdf2$")


def verify_password(password, stored):
    if not is_hashed(stored):                    # старый формат: пароль в открытом виде
        return hmac.compare_digest(password, str(stored))
    _, it, salt, h = stored.split("$")
    calc = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), int(it)).hex()
    return hmac.compare_digest(calc, h)


def migrate_passwords(data):
    """Заменяет открытые пароли в data['users'] хешами. Возвращает число изменённых."""
    n = 0
    for u in data.get("users", {}).values():
        if not is_hashed(u.get("password", "")):
            u["password"] = hash_password(str(u.get("password", "")))
            n += 1
    return n


# ---------- даты ----------
def parse_date(s):
    """Принимает ГГГГ-ММ-ДД и ДД.ММ.ГГГГ, возвращает date или None."""
    s = (s or "").strip()
    for fmt in ("%Y-%m-%d", "%d.%m.%Y"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    return None


def iso(s):
    d = parse_date(s)
    return d.isoformat() if d else None


# ---------- валидация (возвращает список ошибок) ----------
def validate_enterprise(name, phone=""):
    err = []
    if not (name or "").strip():
        err.append("Введите название")
    if phone and not re.fullmatch(r"[\d\s+()\-]{5,25}", phone.strip()):
        err.append("Телефон содержит недопустимые символы")
    return err


def validate_indicator(name, unit, importance):
    err = []
    if not (name or "").strip():
        err.append("Введите название")
    if unit not in CURRENCIES:
        err.append("Единица измерения должна быть RUB, USD или EUR")
    try:
        if float(importance) <= 0:
            err.append("Важность должна быть положительным числом")
    except (TypeError, ValueError):
        err.append("Важность должна быть числом")
    return err


def validate_period(name, start, end):
    err = []
    if not (name or "").strip():
        err.append("Введите название")
    s, e = parse_date(start), parse_date(end)
    if not s:
        err.append("Дата начала: формат ГГГГ-ММ-ДД")
    if not e:
        err.append("Дата окончания: формат ГГГГ-ММ-ДД")
    if s and e and e < s:
        err.append("Дата окончания раньше даты начала")
    return err


def validate_rate(cur_from, cur_to, on_date, rate):
    err = []
    if cur_from == cur_to:
        err.append("Валюты должны различаться")
    if not parse_date(on_date):
        err.append("Дата: формат ГГГГ-ММ-ДД")
    try:
        if float(rate) <= 0:
            err.append("Курс должен быть больше нуля")
    except (TypeError, ValueError):
        err.append("Введите корректный курс")
    return err


def name_exists(existing, name):
    """Дубликат названия без учёта регистра (SQLite NOCASE не работает с кириллицей)."""
    key = " ".join((name or "").split()).casefold()
    return any(" ".join(x.split()).casefold() == key for x in existing)


def validate_user(username, role, existing=()):
    err = []
    if not (username or "").strip():
        err.append("Введите логин")
    elif username.strip().lower() in {x.lower() for x in existing}:
        err.append("Логин уже занят")
    if role not in ROLES:
        err.append("Недопустимая роль")
    return err


# ---------- курсы валют ----------
class RateTable:
    """rates: список dict {currency_from, currency_to (коды), date (ГГГГ-ММ-ДД), rate}."""

    def __init__(self, rates):
        self.rates = [(r["currency_from"], r["currency_to"], iso(r["date"]), float(r["rate"]))
                      for r in rates if iso(r["date"])]

    def _direct(self, a, b, on):
        best = None
        for f, t, d, r in self.rates:
            if d <= on:
                if f == a and t == b and (best is None or d > best[0]):
                    best = (d, r)
                elif f == b and t == a and (best is None or d > best[0]):
                    best = (d, 1.0 / r)
        return best[1] if best else None

    def get(self, a, b, on_date=None):
        """Курс a->b на дату (последний не позже даты). Прямой, обратный или через RUB."""
        if a == b:
            return 1.0
        on = iso(on_date) if on_date else date.today().isoformat()
        r = self._direct(a, b, on)
        if r is not None:
            return r
        ra, rb = self._direct(a, BASE, on), self._direct(b, BASE, on)
        if ra is not None and rb is not None:
            return ra / rb
        return None

    def convert(self, amount, a, b, on_date=None):
        r = self.get(a, b, on_date)
        return None if r is None else amount * r
