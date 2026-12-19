# -*- coding: utf-8 -*-
"""Главное окно приложения: вход, меню, переключение тем. Страницы – в пакете tabs."""
import os
import tkinter as tk
from tkinter import messagebox

from config import ACCENT, ACCENT_HOV, DANGER, DANGER_HOV, FONT, FONT_BODY, FONT_H1, FONT_H2, FONT_SMALL, FONT_TITLE, ICON_FILE, PURPLE, SUCCESS, THEMES, WARNING
from services import auth
from services.storage import load_data, normalize, save_data
from tabs.backup_tab import BackupTab
from tabs.dashboard_tab import DashboardTab
from tabs.dynamics_tab import DynamicsTab
from tabs.enterprises_tab import EnterprisesTab
from tabs.indicators_tab import IndicatorsTab
from tabs.monitoring_tab import MonitoringTab
from tabs.periods_tab import PeriodsTab
from tabs.rates_tab import RatesTab
from tabs.rating_tab import RatingTab
from tabs.reports_tab import ReportsTab
from tabs.search_tab import SearchTab
from tabs.settings_tab import SettingsTab
from tabs.users_tab import UsersTab
from tabs.values_tab import ValuesTab
from ui.helpers import PageHelpers
from ui.theme import T, apply_theme
from ui.widgets import animate_fade_in, make_button, setup_ttk_styles, styled_combo, styled_entry


class App(tk.Tk, PageHelpers, DashboardTab, EnterprisesTab, IndicatorsTab, PeriodsTab, ValuesTab, RatesTab, DynamicsTab, RatingTab, ReportsTab, SearchTab, UsersTab, BackupTab, MonitoringTab, SettingsTab):
    """Каркас приложения; содержимое страниц подмешивается из tabs/."""

    def __init__(self):
        super().__init__()
        self.title("Аналитическая система холдинга · Вариант №24")
        self.geometry("1250x760")
        self.minsize(1100, 650)

        # Иконка
        try:
            if os.path.exists(ICON_FILE):
                self.iconbitmap(ICON_FILE)
        except Exception:
            pass

        self.data = load_data()
        if normalize(self.data):             # данные старых версий приведены к текущему формату
            save_data(self.data)
        apply_theme(self.data["settings"].get("theme", "Тёмная"))
        setup_ttk_styles()
        self.current_user = None
        self.current_page_builder = None
        self.show_login()

    def clear(self):
        for w in self.winfo_children():
            w.destroy()

    def toggle_theme(self):
        new = "Светлая" if T["BG"] == THEMES["Тёмная"]["BG"] else "Тёмная"
        apply_theme(new)
        self.data["settings"]["theme"] = new
        save_data(self.data)
        setup_ttk_styles()
        if self.current_user:
            self.open_main(self.current_user)
        else:
            self.show_login()

    def show_login(self):
        self.clear(); self.configure(bg=T["BG"])

        left = tk.Frame(self, bg=T["BG_MENU"], width=520)
        left.pack(side="left", fill="y"); left.pack_propagate(False)

        tk.Label(left, text="📊", font=(FONT, 72),
                 bg=T["BG_MENU"], fg=ACCENT).pack(pady=(90, 10))
        tk.Label(left, text="АНАЛИТИЧЕСКИЙ ЦЕНТР", font=(FONT, 20, "bold"),
                 bg=T["BG_MENU"], fg=T["FG"]).pack()
        tk.Label(left, text="Мониторинг холдинга · Вариант №24",
                 font=FONT_BODY, bg=T["BG_MENU"], fg=T["FG_MUTED"]).pack(pady=8)
        tk.Frame(left, bg=ACCENT, height=3, width=120).pack(pady=25)
        tk.Label(left, text="Отслеживание динамики финансовых\nпоказателей предприятий",
                 font=FONT_BODY, bg=T["BG_MENU"], fg=T["FG_MUTED"],
                 justify="center").pack()

        # Переключатель темы
        make_button(left, f"Тема: {'☀' if T['BG'] == THEMES['Тёмная']['BG'] else '🌙'}",
                    self.toggle_theme, color=T["BG_HOVER"],
                    hover=ACCENT).pack(side="bottom", pady=20)

        right = tk.Frame(self, bg=T["BG"])
        right.pack(side="right", fill="both", expand=True)

        tk.Label(right, text="Добро пожаловать 👋", font=FONT_TITLE,
                 bg=T["BG"], fg=T["FG"]).pack(pady=(120, 5))
        tk.Label(right, text="Выберите роль для входа в систему",
                 font=FONT_BODY, bg=T["BG"], fg=T["FG_MUTED"]).pack(pady=(0, 35))

        roles_frame = tk.Frame(right, bg=T["BG"]); roles_frame.pack()

        roles = [
            ("Аналитик",              "analyst",  "🔬", ACCENT),
            ("Руководитель",          "manager",  "💼", SUCCESS),
            ("Сотрудник предприятия", "employee", "🏢", WARNING),
            ("Администратор",         "admin",    "⚙️",  PURPLE),
        ]

        cards = []
        for i, (name, role, icon, color) in enumerate(roles):
            cf = tk.Frame(roles_frame, bg=T["BG_CARD"], cursor="hand2",
                          highlightthickness=2, highlightbackground=T["BORDER"])
            cf.grid(row=i // 2, column=i % 2, padx=10, pady=10,
                    ipadx=25, ipady=18)
            tk.Label(cf, text=icon, font=(FONT, 28),
                     bg=T["BG_CARD"], fg=color).pack()
            tk.Label(cf, text=name, font=FONT_H2,
                     bg=T["BG_CARD"], fg=T["FG"]).pack(pady=(6, 0))

            def hover_in(_e, cf=cf, col=color):
                cf.configure(highlightbackground=col, bg=T["BG_HOVER"])
                for ch in cf.winfo_children(): ch.configure(bg=T["BG_HOVER"])
            def hover_out(_e, cf=cf):
                cf.configure(highlightbackground=T["BORDER"], bg=T["BG_CARD"])
                for ch in cf.winfo_children(): ch.configure(bg=T["BG_CARD"])
            def click(_e, r=role): self.role_login(r)

            for w in [cf] + list(cf.winfo_children()):
                w.bind("<Enter>", hover_in)
                w.bind("<Leave>", hover_out)
                w.bind("<Button-1>", click)
            cards.append(cf)

        # Анимация появления карточек
        for i, cf in enumerate(cards):
            animate_fade_in(cf, delay=i * 90)

        tk.Label(right, text="© 2026 · ИИФиРЭ СФУ · Вариант №24",
                 font=FONT_SMALL, bg=T["BG"], fg=T["FG_MUTED"]
                 ).pack(side="bottom", pady=20)

    def role_login(self, role):
        users = auth.users_by_role(self.data, role)
        if not users:
            messagebox.showerror("Ошибка", "Нет пользователей с этой ролью"); return

        win = self._dialog("Вход в систему", "420x330")
        tk.Label(win, text="🔐", font=(FONT, 36), bg=T["BG"], fg=ACCENT).pack(pady=(20, 5))
        tk.Label(win, text="Авторизация", font=FONT_H1,
                 bg=T["BG"], fg=T["FG"]).pack()
        tk.Label(win, text=f"Роль: {role}", font=FONT_SMALL,
                 bg=T["BG"], fg=T["FG_MUTED"]).pack(pady=(2, 20))

        box = self._card(win); box.pack(fill="x", padx=30)

        tk.Label(box, text="Учётная запись", font=FONT_SMALL,
                 bg=T["BG_CARD"], fg=T["FG_MUTED"]).pack(anchor="w", padx=15, pady=(15, 3))
        var = tk.StringVar(value=users[0]["username"])
        cb = styled_combo(box, [u["username"] for u in users], 30)
        cb.configure(textvariable=var); cb.pack(padx=15)

        tk.Label(box, text="Пароль", font=FONT_SMALL,
                 bg=T["BG_CARD"], fg=T["FG_MUTED"]).pack(anchor="w", padx=15, pady=(12, 3))
        pwd = styled_entry(box, 32, show="•"); pwd.pack(padx=15, pady=(0, 15), ipady=6)

        def do_login():
            try:
                user = auth.authenticate(self.data, var.get(), pwd.get(), role)
            except ValueError as ex:
                messagebox.showerror("Ошибка", str(ex)); return
            self.current_user = user; win.destroy()
            self.open_main(user)

        make_button(win, "Войти в систему", do_login,
                    color=ACCENT, hover=ACCENT_HOV, icon="→").pack(pady=20)

    def open_main(self, user):
        self.clear(); self.configure(bg=T["BG"])
        self.current_user = user

        sidebar = tk.Frame(self, bg=T["BG_MENU"], width=250)
        sidebar.pack(side="left", fill="y"); sidebar.pack_propagate(False)

        tk.Label(sidebar, text="📊  HOLDING", font=(FONT, 15, "bold"),
                 bg=T["BG_MENU"], fg=ACCENT).pack(pady=(25, 5), anchor="w", padx=20)
        tk.Label(sidebar, text="Аналитическая система", font=FONT_SMALL,
                 bg=T["BG_MENU"], fg=T["FG_MUTED"]).pack(anchor="w", padx=20)
        tk.Frame(sidebar, bg=T["BORDER"], height=1).pack(fill="x", pady=20, padx=15)

        role_names = {"analyst": "Аналитик", "manager": "Руководитель",
                      "employee": "Сотрудник", "admin": "Администратор"}
        role_icons = {"analyst": "🔬", "manager": "💼",
                      "employee": "🏢", "admin": "⚙️"}
        prof = tk.Frame(sidebar, bg=T["BG_MENU"]); prof.pack(fill="x", padx=15, pady=(0, 15))
        tk.Label(prof, text=f"{role_icons[user['role']]}  {user['username']}",
                 font=FONT_H2, bg=T["BG_MENU"], fg=T["FG"]).pack(anchor="w")
        tk.Label(prof, text=role_names[user["role"]], font=FONT_SMALL,
                 bg=T["BG_MENU"], fg=ACCENT).pack(anchor="w")
        tk.Frame(sidebar, bg=T["BORDER"], height=1).pack(fill="x", pady=15, padx=15)

        self.content = tk.Frame(self, bg=T["BG"])
        self.content.pack(side="right", fill="both", expand=True)

        menu_items = {
            "analyst": [
                ("🏠", "Обзор",       self.page_dashboard),
                ("🏢", "Предприятия",   self.page_enterprises),
                ("📈", "Показатели",    self.page_indicators),
                ("📅", "Периоды",       self.page_periods),
                ("✏️", "Ввод значений", self.page_values),
                ("💱", "Курсы валют",   self.page_rates),
                ("📊", "Динамика",      self.page_dynamics),
                ("🔎", "Поиск",         self.page_search),
                ("📄", "Отчёты",        self.page_reports),
            ],
            "manager": [
                ("🏠", "Обзор",  self.page_dashboard),
                ("📊", "Динамика", self.page_dynamics),
                ("🏆", "Рейтинг",  self.page_rating),
                ("🔎", "Поиск",    self.page_search),
                ("📄", "Отчёты",   self.page_reports),
            ],
            "employee": [
                ("🏠", "Обзор",       self.page_dashboard),
                ("✏️", "Ввод значений", self.page_values),
                ("📊", "Динамика",      self.page_dynamics),
            ],
            "admin": [
                ("🏠", "Обзор",         self.page_dashboard),
                ("👥", "Пользователи",    self.page_users),
                ("💱", "Курсы валют",     self.page_rates),
                ("💾", "Резервные копии", self.page_backup),
                ("📡", "Мониторинг",      self.page_monitoring),
                ("⚙️", "Настройки",       self.page_settings),
            ],
        }

        self.menu_buttons = []
        for icon, label, cmd in menu_items[user["role"]]:
            self._add_menu_button(sidebar, icon, label, cmd)

        # Переключатель темы + выход
        bottom = tk.Frame(sidebar, bg=T["BG_MENU"])
        bottom.pack(side="bottom", fill="x", padx=15, pady=15)
        theme_icon = "☀" if T["BG"] == THEMES["Тёмная"]["BG"] else "🌙"
        make_button(bottom, theme_icon, self.toggle_theme,
                    color=T["BG_HOVER"], hover=ACCENT).pack(fill="x", pady=(0, 8))
        make_button(bottom, "Выйти", self.logout,
                    color=DANGER, hover=DANGER_HOV, icon="⏻").pack(fill="x")

        if self.menu_buttons:
            self._select_menu(self.menu_buttons[0])

    def _add_menu_button(self, parent, icon, label, cmd):
        btn = tk.Frame(parent, bg=T["BG_MENU"], cursor="hand2")
        btn.pack(fill="x", padx=10, pady=2)
        inner = tk.Frame(btn, bg=T["BG_MENU"]); inner.pack(fill="x")
        li = tk.Label(inner, text=icon, font=(FONT, 13),
                      bg=T["BG_MENU"], fg=T["FG_MUTED"], width=3)
        li.pack(side="left", padx=(8, 0), pady=10)
        lt = tk.Label(inner, text=label, font=FONT_BODY,
                      bg=T["BG_MENU"], fg=T["FG"], anchor="w")
        lt.pack(side="left", fill="x", expand=True, pady=10)

        def on_in(_):
            if not getattr(btn, "selected", False):
                for w in [btn, inner, li, lt]: w.configure(bg=T["BG_HOVER"])
        def on_out(_):
            if not getattr(btn, "selected", False):
                for w in [btn, inner, li, lt]: w.configure(bg=T["BG_MENU"])
        def on_click(_):
            self._select_menu(btn); cmd()
        for w in [btn, inner, li, lt]:
            w.bind("<Enter>", on_in); w.bind("<Leave>", on_out)
            w.bind("<Button-1>", on_click)
        btn._all = [btn, inner, li, lt]
        btn.selected = False
        self.menu_buttons.append(btn)

    def _select_menu(self, selected):
        for b in self.menu_buttons:
            b.selected = False
            for w in b._all: w.configure(bg=T["BG_MENU"])
            b._all[2].configure(fg=T["FG_MUTED"])
        selected.selected = True
        for w in selected._all: w.configure(bg=T["BG_HOVER"])
        selected._all[2].configure(fg=ACCENT)

    def logout(self):
        self.current_user = None
        save_data(self.data)
        self.show_login()
