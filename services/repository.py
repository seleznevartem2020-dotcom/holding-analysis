# -*- coding: utf-8 -*-
"""Операции над данными (добавление, удаление, сохранение значений) без GUI.
Ошибки проверки поднимаются как ValidationError со списком сообщений."""
import business
from services.storage import next_id


class ValidationError(Exception):
    def __init__(self, messages):
        self.messages = [messages] if isinstance(messages, str) else list(messages)
        super().__init__("\n".join(self.messages))


def _names(data, section):
    return [x["name"] for x in data[section].values()]


def add_enterprise(data, name, requisites="", phone="", contact_person=""):
    err = business.validate_enterprise(name, phone)
    if business.name_exists(_names(data, "enterprises"), name):
        err.append("Предприятие с таким названием уже есть")
    if len(data["enterprises"]) >= data["settings"].get("max_enterprises", 10 ** 9):
        err.append("Достигнут максимум предприятий (см. «Настройки»)")
    if err:
        raise ValidationError(err)
    eid = next_id(data, "enterprise")
    data["enterprises"][str(eid)] = {"id": eid, "name": name, "requisites": requisites,
                                     "phone": phone, "contact_person": contact_person}
    return eid


def add_indicator(data, name, unit, importance):
    err = business.validate_indicator(name, unit, importance)
    if business.name_exists(_names(data, "indicators"), name):
        err.append("Показатель с таким названием уже есть")
    if err:
        raise ValidationError(err)
    iid = next_id(data, "indicator")
    data["indicators"][str(iid)] = {"id": iid, "name": name, "unit": unit, "importance": float(importance)}
    return iid


def add_period(data, name, start, end):
    err = business.validate_period(name, start, end)
    if business.name_exists(_names(data, "periods"), name):
        err.append("Период с таким названием уже есть")
    if err:
        raise ValidationError(err)
    pid = next_id(data, "period")
    data["periods"][str(pid)] = {"id": pid, "name": name,
                                 "start_date": business.iso(start), "end_date": business.iso(end)}
    return pid


def add_rate(data, code_from, code_to, on_date, rate):
    err = business.validate_rate(code_from, code_to, on_date, rate)
    ids = {c["code"]: c["id"] for c in data["currencies"].values()}
    for code in (code_from, code_to):
        if code not in ids:
            err.append(f"Неизвестная валюта {code}")
    if err:
        raise ValidationError(err)
    rid = next_id(data, "exchange_rate")
    data["exchange_rates"].append({"id": rid, "currency_from": ids[code_from], "currency_to": ids[code_to],
                                   "date": business.iso(on_date), "rate": float(rate)})
    return rid


def save_values(data, enterprise_id, period_id, raw_values):
    """raw_values: {indicator_id: строка}. Пустые строки пропускаются.
    Существующая запись обновляется, иначе создаётся новая. Возвращает число сохранённых значений."""
    parsed = {}
    for iid, raw in raw_values.items():
        raw = str(raw).strip()
        if not raw:
            continue
        try:
            parsed[int(iid)] = float(raw.replace(",", "."))
        except ValueError:
            raise ValidationError(f"Некорректное значение для {iid}")
    if not parsed:
        raise ValidationError("Введите хотя бы одно значение")
    for iid, val in parsed.items():
        for rec in data["values"]:
            if (rec["enterprise_id"] == enterprise_id and rec["indicator_id"] == iid
                    and rec["period_id"] == period_id):
                rec["value"] = val
                break
        else:
            data["values"].append({"id": next_id(data, "value"), "enterprise_id": enterprise_id,
                                   "indicator_id": iid, "period_id": period_id, "value": val})
    return len(parsed)


def add_user(data, username, password, role):
    err = business.validate_user(username, role, [u["username"] for u in data["users"].values()])
    if not password:
        err.append("Введите пароль")
    if err:
        raise ValidationError(err)
    uid = next_id(data, "user")
    data["users"][str(uid)] = {"id": uid, "username": username, "role": role,
                               "password": business.hash_password(password)}
    return uid


def delete_user(data, user_id, current_user_id=None):
    if current_user_id is not None and str(current_user_id) == str(user_id):
        raise ValidationError("Нельзя удалить собственную учётную запись")
    if str(user_id) not in data["users"]:
        raise ValidationError("Пользователь не найден")
    del data["users"][str(user_id)]


def update_settings(data, min_indicators, max_enterprises, autosave, theme):
    try:
        nums = {"min_indicators": int(min_indicators), "max_enterprises": int(max_enterprises), "autosave": int(autosave)}
        if any(v <= 0 for v in nums.values()):
            raise ValueError
    except (TypeError, ValueError):
        raise ValidationError("Введите положительные целые числа")
    if theme not in ("Тёмная", "Светлая"):
        raise ValidationError("Недопустимая тема")
    data["settings"].update(nums); data["settings"]["theme"] = theme
