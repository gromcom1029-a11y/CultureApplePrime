import tkinter as tk
from tkinter import messagebox, ttk
import threading
import time
import json
import os
from enum import Enum
import random


class GameMode(Enum):
    NORMAL = "normal"
    HARDCORE = "hardcore"


class AppleClickerULTIMATE:
    def __init__(self, root):
        self.root = root
        self.root.title("🍎 APPLE CLICKER - ULTIMATE EDITION 🍎")
        self.root.geometry("1000x800")
        self.root.resizable(False, False)
        self.root.configure(bg="#0a0e27")

        # ===== ПЕРЕМЕННЫЕ ИГРЫ =====
        self.score = 0
        self.total_score = 0  # Общее количество за всю игру
        self.level = 1
        self.experience = 0
        self.game_mode = GameMode.NORMAL
        self.start_time = time.time()

        # Улучшения
        self.autoclickers = 0
        self.multipliers = 0
        self.rain_boosters = 0
        self.combo_boosters = 0
        self.pet_workers = 0
        self.quantum_generators = 0

        # Прогрессирующие цены
        self.autoclicker_price = 50
        self.multiplier_price = 200
        self.rain_price = 500
        self.combo_price = 1000
        self.pet_price = 2000
        self.quantum_price = 5000

        # Параметры клика
        self.click_power = 1
        self.click_multiplier = 1
        self.combo_counter = 0
        self.combo_multiplier = 1.0
        self.last_click_time = 0

        # Достижения
        self.achievements = {
            "first_click": False,
            "hundred_clicks": False,
            "first_upgrade": False,
            "millionaire": False,
            "level_10": False,
            "hardcore_master": False
        }

        # Загрузка сохраненной игры
        self.load_game()

        # ===== СОЗДАНИЕ ИНТЕРФЕЙСА =====
        self.create_notebook()  # Табы
        self.setup_main_ui()
        self.setup_upgrades_ui()
        self.setup_stats_ui()
        self.setup_achievements_ui()

        # Фоновые потоки
        self.running = True
        threading.Thread(target=self.autoclicker_job, daemon=True).start()
        threading.Thread(target=self.rain_job, daemon=True).start()
        threading.Thread(target=self.pet_job, daemon=True).start()
        threading.Thread(target=self.quantum_job, daemon=True).start()
        threading.Thread(target=self.combo_reset_job, daemon=True).start()

    def create_notebook(self):
        """Создание вкладок"""
        self.notebook = ttk.Notebook(self.root, style="Dark.TNotebook")
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.main_frame = tk.Frame(self.notebook, bg="#0a0e27")
        self.upgrades_frame = tk.Frame(self.notebook, bg="#0a0e27")
        self.stats_frame = tk.Frame(self.notebook, bg="#0a0e27")
        self.achievements_frame = tk.Frame(self.notebook, bg="#0a0e27")

        self.notebook.add(self.main_frame, text="🎮 ИГРА")
        self.notebook.add(self.upgrades_frame, text="🛒 МАГАЗИН")
        self.notebook.add(self.stats_frame, text="📊 СТАТИСТИКА")
        self.notebook.add(self.achievements_frame, text="🏆 ДОСТИЖЕНИЯ")

    def setup_main_ui(self):
        """Основной интерфейс игры"""
        # Заголовок
        title = tk.Label(self.main_frame, text="🍎 APPLE CLICKER ULTIMATE 🍎",
                         font=("Arial", 32, "bold"), fg="#00ff88", bg="#0a0e27")
        title.pack(pady=20)

        # Информационная панель
        info_frame = tk.Frame(self.main_frame, bg="#1a1f3a", relief=tk.RAISED, bd=2)
        info_frame.pack(pady=15, padx=20, fill=tk.BOTH)

        # Уровень и опыт
        level_info = tk.Frame(info_frame, bg="#1a1f3a")
        level_info.pack(side=tk.LEFT, padx=20, pady=10)

        self.level_label = tk.Label(level_info, text=f"🏆 УРОВЕНЬ: {self.level}",
                                    font=("Arial", 16, "bold"), fg="#ffaa00", bg="#1a1f3a")
        self.level_label.pack()

        self.exp_label = tk.Label(level_info, text=f"⭐ XP: {self.experience}/1000",
                                  font=("Arial", 12), fg="#00d4ff", bg="#1a1f3a")
        self.exp_label.pack()

        # Основной счет
        score_info = tk.Frame(info_frame, bg="#1a1f3a")
        score_info.pack(side=tk.LEFT, padx=30, pady=10)

        self.score_label = tk.Label(score_info, text=f"🍎 ЯБЛОК: {self.score}",
                                    font=("Arial", 20, "bold"), fg="#00ff00", bg="#1a1f3a")
        self.score_label.pack()

        self.total_label = tk.Label(score_info, text=f"📈 ВСЕГО: {self.total_score}",
                                    font=("Arial", 12), fg="#ffffff", bg="#1a1f3a")
        self.total_label.pack()

        # Комбо
        combo_info = tk.Frame(info_frame, bg="#1a1f3a")
        combo_info.pack(side=tk.LEFT, padx=20, pady=10)

        self.combo_label = tk.Label(combo_info, text=f"🔥 КОМБО: x{self.combo_multiplier:.1f}",
                                    font=("Arial", 16, "bold"), fg="#ff6b6b", bg="#1a1f3a")
        self.combo_label.pack()

        self.combo_timer_label = tk.Label(combo_info, text="⏱️ Осталось: 5s",
                                          font=("Arial", 10), fg="#ffaa00", bg="#1a1f3a")
        self.combo_timer_label.pack()

        # Режим игры
        mode_info = tk.Frame(info_frame, bg="#1a1f3a")
        mode_info.pack(side=tk.RIGHT, padx=20, pady=10)

        self.mode_label = tk.Label(mode_info, text=f"⚙️ РЕЖИМ: {self.game_mode.value.upper()}",
                                   font=("Arial", 14, "bold"), fg="#00ffff", bg="#1a1f3a")
        self.mode_label.pack()

        mode_btn = tk.Button(mode_info, text="Переключить режим", command=self.toggle_hardcore,
                             font=("Arial", 10), bg="#ff9800", fg="white", relief=tk.RAISED)
        mode_btn.pack()

        # Большая кнопка яблока
        apple_frame = tk.Frame(self.main_frame, bg="#0a0e27")
        apple_frame.pack(pady=30)

        self.apple_btn = tk.Button(apple_frame, text="🍎", font=("Arial", 120),
                                   command=self.click, bg="#ff6b6b", fg="#ffffff",
                                   activebackground="#ff5252", activeforeground="#ffffff",
                                   bd=5, relief=tk.RAISED, cursor="hand2",
                                   width=3, height=2, padx=20, pady=20)
        self.apple_btn.pack()

        # Инфо о клике
        self.click_info = tk.Label(self.main_frame, text=f"💪 Сила клика: {self.click_power} × {self.click_multiplier}",
                                   font=("Arial", 14, "bold"), fg="#00d4ff", bg="#0a0e27")
        self.click_info.pack(pady=10)

        # Кнопки действий
        action_frame = tk.Frame(self.main_frame, bg="#0a0e27")
        action_frame.pack(pady=15)

        save_btn = tk.Button(action_frame, text="💾 СОХРАНИТЬ", command=self.save_game,
                             font=("Arial", 11, "bold"), bg="#28a745", fg="white", relief=tk.RAISED, padx=15)
        save_btn.pack(side=tk.LEFT, padx=10)

        reset_btn = tk.Button(action_frame, text="🔄 СБРОС", command=self.reset_game,
                              font=("Arial", 11, "bold"), bg="#dc3545", fg="white", relief=tk.RAISED, padx=15)
        reset_btn.pack(side=tk.LEFT, padx=10)

    def setup_upgrades_ui(self):
        """Интерфейс магазина"""
        title = tk.Label(self.upgrades_frame, text="🛒 МАГАЗИН УЛУЧШЕНИЙ",
                         font=("Arial", 24, "bold"), fg="#00ff88", bg="#0a0e27")
        title.pack(pady=15)
        # Канвас с прокруткой
        canvas = tk.Canvas(self.upgrades_frame, bg="#0a0e27", highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.upgrades_frame, orient=tk.VERTICAL, command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg="#0a0e27")

        scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # Карточки улучшений
        self.upgrade_cards = {}

        upgrades = [
            ("🤖", "АВТОКЛИКЕР", "Добавляет +1 яблоко в сек", "autoclicker", self.buy_autoclicker, "#28a745"),
            ("⚡", "УМНОЖИТЕЛЬ", "Увеличивает мощь клика", "multiplier", self.buy_multiplier, "#ffc107"),
            ("🌧️", "ДОЖДЬ ЯБЛОК", "Бонус яблок каждые 5 сек", "rain", self.buy_rain, "#17a2b8"),
            ("🔥", "КОМБО БУСТЕР", "Увеличивает ко  бо мультипликатор", "combo", self.buy_combo, "#ff6b6b"),
            ("🐕", "РАБОТАЮЩИЙ ПИТОМЕЦ", "Пассивный доход за 10 сек", "pet", self.buy_pet, "#9b59b6"),
            ("⚛️", "КВАНТОВЫЙ ГЕНЕРАТОР", "Удваивает весь доход за 15 сек", "quantum", self.buy_quantum, "#1abc9c"),
        ]

        for emoji, name, desc, key, cmd, color in upgrades:
            card = self.create_upgrade_card(scroll_frame, emoji, name, desc, cmd, color, key)
            self.upgrade_cards[key] = card

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def create_upgrade_card(self, parent, emoji, name, desc, cmd, color, key):
        """Создание карточки улучшения"""
        card = tk.Frame(parent, bg=color, relief=tk.RAISED, bd=2)
        card.pack(pady=10, padx=10, fill=tk.X)

        # Заголовок
        header = tk.Frame(card, bg=color)
        header.pack(fill=tk.X, padx=10, pady=10)

        tk.Label(header, text=f"{emoji} {name}", font=("Arial", 14, "bold"),
                 fg="white", bg=color).pack(side=tk.LEFT)

        count_label = tk.Label(header, text="x0", font=("Arial", 12, "bold"),
                               fg="yellow", bg=color)
        count_label.pack(side=tk.RIGHT)

        # Описание
        tk.Label(card, text=desc, font=("Arial", 10), fg="white", bg=color).pack(padx=10)

        # Цена и кнопка
        footer = tk.Frame(card, bg=color)
        footer.pack(fill=tk.X, padx=10, pady=10)

        price_label = tk.Label(footer, text="Цена: 0", font=("Arial", 11, "bold"),
                               fg="#ffff00", bg=color)
        price_label.pack(side=tk.LEFT)

        buy_btn = tk.Button(footer, text="КУПИТЬ", command=cmd,
                            font=("Arial", 10, "bold"), bg="white", fg=color, relief=tk.RAISED)
        buy_btn.pack(side=tk.RIGHT)

        return {"card": card, "count": count_label, "price": price_label, "buy": buy_btn}

    def setup_stats_ui(self):
        """Интерфейс статистики"""
        title = tk.Label(self.stats_frame, text="📊 СТАТИСТИКА",
                         font=("Arial", 24, "bold"), fg="#00ff88", bg="#0a0e27")
        title.pack(pady=20)

        stats_panel = tk.Frame(self.stats_frame, bg="#1a1f3a", relief=tk.RAISED, bd=2)
        stats_panel.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)

        self.stats_text = tk.Text(stats_panel, font=("Courier", 12), fg="#00ff00",
                                  bg="#0a0e27", state=tk.DISABLED, relief=tk.SUNKEN)
        self.stats_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.update_stats()

    def setup_achievements_ui(self):
        """Интерфейс достижений"""
        title = tk.Label(self.achievements_frame, text="🏆 ДОСТИЖЕНИЯ",
                         font=("Arial", 24, "bold"), fg="#00ff88", bg="#0a0e27")
        title.pack(pady=20)

        ach_panel = tk.Frame(self.achievements_frame, bg="#0a0e27")
        ach_panel.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)

        achievements_list = [
            ("🎯 Первый клик", "first_click"),
            ("💯 100 кликов", "hundred_clicks"),
            ("📦 Первое улучшение", "first_upgrade"),
            ("💰 Миллионер", "millionaire"),
            ("⭐ Уровень 10", "level_10"),
            ("💪 Мастер Хардкора", "hardcore_master"),
        ]

        self.achievement_labels = {}
        for text, key in achievements_list:
            ach_frame = tk.Frame(ach_panel, bg="#1a1f3a", relief=tk.RAISED, bd=2)
            ach_frame.pack(pady=10, padx=10, fill=tk.X)

            status = "✅" if self.achievements[key] else "❌"
            label = tk.Label(ach_frame, text=f"{status} {text}", font=("Arial", 14, "bold"),
                             fg="#ffaa00" if self.achievements[key] else "#888888",
                             bg="#1a1f3a")
            label.pack(padx=15, pady=10)

            self.achievement_labels[key] = (label, ach_frame)

    # ===== ЛОГИКА ИГРЫ =====

    def click(self):
        """Нажатие на яблоко"""
        self.achievements["first_click"] = True

        # Расчет комбо
        current_time = time.time()
        if current_time - self.last_click_time < 2:  # Окно для комбо 2 секунды
            self.combo_counter += 1
            if self.combo_counter % 5 == 0:  # Каждый 5-й клик в комбо
                self.combo_multiplier += 0.2
        else:
            self.combo_counter = 1
            self.combo_multiplier = 1.0

        self.last_click_time = current_time

        # Добавление очков
        damage = self.click_power * self.click_multiplier * self.combo_multiplier

        if self.game_mode == GameMode.HARDCORE:
            damage *= 2  # В хардкоре урон в 2 раза больше

        self.score += int(damage)
        self.total_score += int(damage)
        self.experience += int(damage / 100)

        self.check_levelup()
        self.check_achievements()
        self.refresh_ui()

    def buy_autoclicker(self):
        if self.score >= self.autoclicker_price:
            self.score -= self.autoclicker_price
            self.autoclickers += 1
            self.autoclicker_price = int(self.autoclicker_price * 1.15)
            self.achievements["first_upgrade"] = True
            self.refresh_ui()
        else:
            messagebox.showwarning("❌ Не хватает яблок!",
                                   f"Нужно еще {self.autoclicker_price - self.score} яблок")

    def buy_multiplier(self):
        if self.score >= self.multiplier_price:
            self.score -= self.multiplier_price
            self.multipliers += 1
            self.click_multiplier += 0.5
            self.multiplier_price = int(self.multiplier_price * 1.2)
            self.achievements["first_upgrade"] = True
            self.refresh_ui()
        else:
            messagebox.showwarning("❌ Не хватает яблок!",
                                   f"Нужно еще {self.multiplier_price - self.score} яблок")

    def buy_rain(self):
        if self.score >= self.rain_price:
            self.score -= self.rain_price
            self.rain_boosters += 1
            self.rain_price = int(self.rain_price * 1.25)
            self.achievements["first_upgrade"] = True
            self.refresh_ui()
        else:
            messagebox.showwarning("❌ Не хватает яблок!",
                                   f"Нужно еще {self.rain_price - self.score} яблок")

    def buy_combo(self):
        if self.score >= self.combo_price:
            self.score -= self.combo_price
            self.combo_boosters += 1
            self.combo_price = int(self.combo_price * 1.3)
            self.achievements["first_upgrade"] = True
            self.refresh_ui()
        else:
            messagebox.showwarning("❌ Не хватает яблок!",
                                   f"Нужно еще {self.combo_price - self.score} яблок")

    def buy_pet(self):
        if self.score >= self.pet_price:
            self.score -= self.pet_price
            self.pet_workers += 1
            self.pet_price = int(self.pet_price * 1.4)
            self.achievements["first_upgrade"] = True
            self.refresh_ui()
        else:
            messagebox.showwarning("❌ Не хватает яблок!",
                                   f"Нужно еще {self.pet_price - self.score} яблок")

    def buy_quantum(self):
        if self.score >= self.quantum_price:
            self.score -= self.quantum_price
            self.quantum_generators += 1
            self.quantum_price = int(self.quantum_price * 1.5)
            self.achievements["first_upgrade"] = True
            self.refresh_ui()
        else:
            messagebox.showwarning("❌ Не хватает яблок!",
                                   f"Нужно еще {self.quantum_price - self.score} яблок")

    def check_levelup(self):
        """Проверка повышения уровня"""
        required_exp = 1000 * (self.level ** 1.5)
        if self.experience >= required_exp:
            self.experience = 0
            self.level += 1
            self.click_power += 2
            messagebox.showinfo("🎉 УРОВЕНЬ ПОВЫШЕН!", f"Ты достиг уровня {self.level}!\n💪 Сила клика +2")

            if self.level >= 10:
                self.achievements["level_10"] = True

    def toggle_hardcore(self):
        """Переключение режима"""
        if self.game_mode == GameMode.NORMAL:
            if messagebox.askyesno("⚠️ ХАРДКОР", "Включить режим ХАРДКОР?\n(Урон ×2, но нет сохранений)"):
                self.game_mode = GameMode.HARDCORE
        else:
            self.game_mode = GameMode.NORMAL

        self.refresh_ui()

    def check_achievements(self):
        """Проверка достижений"""
        if self.total_score >= 100:
            self.achievements["hundred_clicks"] = True
        if self.score >= 1000000:
            self.achievements["millionaire"] = True
        if self.game_mode == GameMode.HARDCORE and self.level >= 5:
            self.achievements["hardcore_master"] = True

    # ===== ФОНОВЫЕ РАБОТЫ =====

    def autoclicker_job(self):
        """Автокликер добавляет очки"""
        while self.running:
            if self.autoclickers > 0:
                bonus = self.autoclickers * self.click_multiplier
                self.score += bonus
                self.total_score += bonus
                self.refresh_ui()
            time.sleep(1)

    def rain_job(self):
        """Дождь яблок"""
        while self.running:
            if self.rain_boosters > 0:
                bonus = self.rain_boosters * 10 * self.click_multiplier
                self.score += bonus
                self.total_score += bonus
                self.refresh_ui()
            time.sleep(5)

    def pet_job(self):
        """Работающий питомец"""
        while self.running:
            if self.pet_workers > 0:
                bonus = self.pet_workers * 5 * self.click_multiplier
                self.score += bonus
                self.total_score += bonus
                self.refresh_ui()
            time.sleep(10)

    def quantum_job(self):
        """Квантовый генератор (удвоение доходов)"""
        while self.running:
            if self.quantum_generators > 0:
                # Удвоение всех доходов на 15 секунд
                bonus = (self.autoclickers + self.rain_boosters * 2 + self.pet_workers) * self.click_multiplier * 15
                self.score += bonus
                self.total_score += bonus
            time.sleep(15)

    def combo_reset_job(self):
        """Сброс комбо если нет кликов"""
        while self.running:
            if time.time() - self.last_click_time > 5:
                self.combo_counter = 0
                self.combo_multiplier = 1.0
            time.sleep(0.5)

    # ===== UI ОБНОВЛЕНИЕ =====

    def refresh_ui(self):
        """Обновление всех элементов UI"""
        self.score_label.config(text=f"🍎 ЯБЛОК: {self.score:,}")
        self.total_label.config(text=f"📈 ВСЕГО: {self.total_score:,}")
        self.level_label.config(text=f"🏆 УРОВЕНЬ: {self.level}")
        self.exp_label.config(text=f"⭐ XP: {int(self.experience)}/{int(1000 * (self.level ** 1.5))}")
        self.combo_label.config(text=f"🔥 КОМБО: x{self.combo_multiplier:.1f}")
        self.mode_label.config(text=f"⚙️ РЕЖИМ: {self.game_mode.value.upper()}")
        self.click_info.config(text=f"💪 Сила клика: {self.click_power} × {self.click_multiplier:.1f}")

        # Обновление карточек улучшений
        if hasattr(self, 'upgrade_cards'):
            self.upgrade_cards["autoclicker"]["count"].config(text=f"x{self.autoclickers}")
            self.upgrade_cards["autoclicker"]["price"].config(text=f"Цена: {self.autoclicker_price:,}")

            self.upgrade_cards["multiplier"]["count"].config(text=f"x{self.multipliers}")
            self.upgrade_cards["multiplier"]["price"].config(text=f"Цена: {self.multiplier_price:,}")

            self.upgrade_cards["rain"]["count"].config(text=f"x{self.rain_boosters}")
            self.upgrade_cards["rain"]["price"].config(text=f"Цена: {self.rain_price:,}")

            self.upgrade_cards["combo"]["count"].config(text=f"x{self.combo_boosters}")
            self.upgrade_cards["combo"]["price"].config(text=f"Цена: {self.combo_price:,}")

            self.upgrade_cards["pet"]["count"].config(text=f"x{self.pet_workers}")
            self.upgrade_cards["pet"]["price"].config(text=f"Цена: {self.pet_price:,}")

            self.upgrade_cards["quantum"]["count"].config(text=f"x{self.quantum_generators}")
            self.upgrade_cards["quantum"]["price"].config(text=f"Цена: {self.quantum_price:,}")

        self.update_stats()
        self.update_achievements()

    def update_stats(self):
        """Обновление статистики"""
        elapsed = int(time.time() - self.start_time)
        hours = elapsed // 3600
        minutes = (elapsed % 3600) // 60
        seconds = elapsed % 60

        stats_text = f"""
╔════════════════════════════════════╗
║         📊 ОБЩАЯ СТАТИСТИКА        ║
╠════════════════════════════════════╣
║ 🍎 Текущие яблоки:    {self.score:>20,} ║
║ 📈 Всего получено:    {self.total_score:>20,} ║
║ 🏆 Уровень:          {self.level:>23} ║
║ ⭐ Опыт:             {int(self.experience):>23} ║
║ 🔥 Комбо мультипликатор: {self.combo_multiplier:>14.1f}x ║
║ ⏱️  Время в игре:      {hours:02d}:{minutes:02d}:{seconds:02d} ║
╠══════════════════════════   ═════════╣
║        🛒 УЛУЧШЕНИЯ                ║
╠════════════════════════════════════╣
║ 🤖 Автокликеры:      {self.autoclickers:>23} ║
║ ⚡ Умножители:        {self.multipliers:>23} ║
║ 🌧️  Дождь яблок:      {self.rain_boosters:>23} ║
║ 🔥 Комбо бустеры:     {self.combo_boosters:>23} ║
║ 🐕 Рабочие питомцы:   {self.pet_workers:>23} ║
║ ⚛️  Квантовые генераторы: {self.quantum_generators:>15} ║
╠════════════════════════════════════╣
║         💪 МОЩНОСТЬ                ║
╠════════════════════════════════════╣
║ Сила клика:          {self.click_power:>23} ║
║ Множитель клика:     {self.click_multiplier:>23.1f}x ║
║ Итоговая сила:       {int(self.click_power * self.click_multiplier):>23} ║
╚════════════════════════════════════╝
        """

        self.stats_text.config(state=tk.NORMAL)
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.insert(1.0, stats_text)
        self.stats_text.config(state=tk.DISABLED)

    def update_achievements(self):
        """Обновление достижений"""
        for key, (label, frame) in self.achievement_labels.items():
            if self.achievements[key]:
                label.config(fg="#ffaa00")
                text = label.cget("text")
                if text.startswith("❌"):
                    new_text = text.replace("❌", "✅")
                    label.config(text=new_text)

    # ===== СОХРАНЕНИЕ / ЗАГРУЗКА =====

    def save_game(self):
        """Сохранение игры"""
        if self.game_mode == GameMode.HARDCORE:
            messagebox.showwarning("⚠️", "Сохранение в хардкоре запрещено!")
            return

        data = {
            "score": self.score,
            "total_score": self.total_score,
            "level": self.level,
            "experience": self.experience,
            "autoclickers": self.autoclickers,
            "multipliers": self.multipliers,
            "rain_boosters": self.rain_boosters,
            "combo_boosters": self.combo_boosters,
            "pet_workers": self.pet_workers,
            "quantum_generators": self.quantum_generators,
            "click_power": self.click_power,
            "click_multiplier": self.click_multiplier,
            "autoclicker_price": self.autoclicker_price,
            "multiplier_price": self.multiplier_price,
            "rain_price": self.rain_price,
            "combo_price": self.combo_price,
            "pet_price": self.pet_price,
            "quantum_price": self.quantum_price,
            "achievements": self.achievements,
        }

        with open("apple_clicker_save.json", "w") as f:
            json.dump(data, f, indent=4)

        messagebox.showinfo("💾 Сохранено!", "Игра успешно сохранена!")

    def load_game(self):
        """Загрузка сохраненной игры"""
        if os.path.exists("apple_clicker_save.json"):
            try:
                with open("apple_clicker_save.json", "r") as f:
                    data = json.load(f)
                    self.score = data.get("score", 0)
                    self.total_score = data.get("total_score", 0)
                    self.level = data.get("level", 1)
                    self.experience = data.get("experience", 0)
                    self.autoclickers = data.get("autoclickers", 0)
                    self.multipliers = data.get("multipliers", 0)
                    self.rain_boosters = data.get("rain_boosters", 0)
                    self.combo_boosters = data.get("combo_boosters", 0)
                    self.pet_workers = data.get("pet_workers", 0)
                    self.quantum_generators = data.get("quantum_generators", 0)
                    self.click_power = data.get("click_power", 1)
                    self.click_multiplier = data.get("click_multiplier", 1)
                    self.autoclicker_price = data.get("autoclicker_price", 50)
                    self.multiplier_price = data.get("multiplier_price", 200)
                    self.rain_price = data.get("rain_price", 500)
                    self.combo_price = data.get("combo_price", 1000)
                    self.pet_price = data.get("pet_price", 2000)
                    self.quantum_price = data.get("quantum_price", 5000)
                    self.achievements = data.get("achievements", {
                        "first_click": False,
                        "hundred_clicks": False,
                        "first_upgrade": False,
                        "millionaire": False,
                        "level_10": False,
                        "hardcore_master": False
                    })
            except:
                pass

    def reset_game(self):
        """Сброс игры"""
        if messagebox.askyesno("⚠️ ВНИМАНИЕ!", "Вы уверены? Это удалит все сохраненные данные!"):
            self.score = 0
            self.total_score = 0
            self.level = 1
            self.experience = 0
            self.autoclickers = 0
            self.multipliers = 0
            self.rain_boosters = 0
            self.combo_boosters = 0
            self.pet_workers = 0
            self.quantum_generators = 0
            self.click_power = 1
            self.click_multiplier = 1

            if os.path.exists("apple_clicker_save.json"):
                os.remove("apple_clicker_save.json")

            self.refresh_ui()
            messagebox.showinfo("✅ Готово!", "Игра сброшена!")

    def on_closing(self):
        """Завершение игры"""
        self.save_game()
        self.running = False
        self.root.destroy()


# ===== ЗАПУСК ИГРЫ =====

if __name__ == "__main__":
    root = tk.Tk()  # СНАЧАЛА создаем окно

    # ПОТОМ настраиваем стиль
    style = ttk.Style()
    style.theme_use('clam')
    style.configure("Dark.TNotebook", background="#0a0e27", borderwidth=0)
    style.configure("Dark.TNotebook.Tab", padding=[20, 10], font=("Arial", 11, "bold"))
    style.map("Dark.TNotebook.Tab", background=[("selected", "#1a1f3a")])

    # ПОТОМ создаем приложение, передав root
    app = AppleClickerULTIMATE(root)

    # Обработчик события закрытия окна
    root.protocol("WM_DELETE_WINDOW", app.on_closing)

    # Запуск главного цикла
    root.mainloop()