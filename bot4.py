"""
Bot oligarch 
Версия: 1.2.0
Автор: Belyeng

Структура файла помечена, чтобы было понятно:
1️⃣ Импорты
2️⃣ Настройки бота и диспетчера
3️⃣ Игровая база (игроки, бизнесы, дома, тачки)
4️⃣ Команды /start, /menu и тд
5️⃣ Колбэки для кнопок (покупка бизнеса, тачек, админка)
6️⃣ Админские команды
7️⃣ Запуск бота
"""

# ===================== 1️⃣ ИМПОРТЫ =====================
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from datetime import datetime, timedelta
from random import randint

# ===================== 2️⃣ НАСТРОЙКИ ===================== API_TOKEN ="8514015754:AAFlcriiYyPDkjPUDR4ISdOcS0wJV8cQ_qI"  # ← сюда вставь токен
bot = Bot(token=API_TOKEN)
dp = Dispatcher()

# ===================== 3️⃣ ИГРОВАЯ БАЗА =====================
players = {}  # словарь с данными игроков
cooldowns = {}  # кд на ограбления
rob_cooldown = timedelta(minutes=40)
warehouse_cooldown = timedelta(minutes=10)

# Бизнесы
BUSINESSES = {
    "PVZ": 200_000,
    "🛒 Магазины": 10_000_000,
    "🛢️ Нефтяная компания": 50_000_000
}

# Дома
HOMES = ["🏚 Старый дом", "🏠 Средний дом", "🏡 Вилла"]

# Тачки
CARS = ["🚗 Старое корыто", "🚙 Универсал", "🏎️ Спорткар"]

# Админы
ADMINS = {5454985521}  # ← поставь свой Telegram ID

# ===================== 4️⃣ КОМАНДЫ =====================

# /start — приветствие и инфа о игроке
@dp.message(Command("start"))
async def start(message: types.Message):
    user_id = message.from_user.id
    if user_id not in players:
        players[user_id] = {
            "money": 2000,
            "car": CARS[0],
            "home": HOMES[0],
            "business": None,
            "warehouse": 0,
            "raw_material": 0
        }
    await message.answer(
        f"👋 Привет, {message.from_user.first_name}!\n"
        f"💰 Баланс: {players[user_id]['money']}$\n"
        f"🚗 Тачка: {players[user_id]['car']}\n"
        f"🏠 Дом: {players[user_id]['home']}\n\n"
        "Используй команду /menu для управления."
    )

# /menu — главное меню с кнопками
@dp.message(Command("menu"))
async def menu(message: types.Message):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💼 Бизнесы", callback_data="menu_deal")],
        [InlineKeyboardButton(text="🚗 Тачки", callback_data="menu_wheels")],
        [InlineKeyboardButton(text="💰 Ограбление", callback_data="menu_rob")],
        [InlineKeyboardButton(text="🏭 Склад", callback_data="menu_warehouse")],
        [InlineKeyboardButton(text="🚚 Перевозка", callback_data="menu_transport")],
        [InlineKeyboardButton(text="🛠 Админка", callback_data="menu_admin")]
    ])
    await message.answer("🎮 GTA MENU", reply_markup=keyboard)

# ===================== 5️⃣ КОЛБЭКИ ДЛЯ КНОПОК =====================

# Меню бизнеса
@dp.callback_query(lambda c: c.data == "menu_deal")
async def menu_deal(callback: types.CallbackQuery):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"📦 {biz} — {price}$", callback_data=f"buy_{biz}")] for biz, price in BUSINESSES.items()
    ])
    await callback.message.answer("💼 Выбери бизнес для покупки:", reply_markup=keyboard)
    await callback.answer()

# Покупка бизнеса по кнопке
@dp.callback_query(lambda c: c.data.startswith("buy_"))
async def buy_business(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    biz = callback.data.replace("buy_", "")
    price = BUSINESSES.get(biz, 0)
    if players[user_id]["money"] < price:
        await callback.message.answer("❌ Недостаточно денег")
        await callback.answer()
        return
    players[user_id]["money"] -= price
    players[user_id]["business"] = biz
    players[user_id]["warehouse"] = 0
    await callback.message.answer(f"✅ Бизнес куплен: {biz} за {price}$")
    await callback.answer()

# Меню тачек
@dp.callback_query(lambda c: c.data == "menu_wheels")
async def menu_wheels(callback: types.CallbackQuery):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"{car}", callback_data=f"buy_car_{i}")] for i, car in enumerate(CARS)
    ])
    await callback.message.answer("🚗 Выбери тачку:", reply_markup=keyboard)
    await callback.answer()

# Покупка тачки по кнопке
@dp.callback_query(lambda c: c.data.startswith("buy_car_"))
async def buy_car(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    car_index = int(callback.data.replace("buy_car_", ""))
    car = CARS[car_index]
    players[user_id]["car"] = car
    await callback.message.answer(f"✅ Ты купил тачку: {car}")
    await callback.answer()

# Ограбление
@dp.callback_query(lambda c: c.data == "menu_rob")
async def menu_rob(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    now = datetime.now()
    if user_id in cooldowns and now < cooldowns[user_id]:
        rem = cooldowns[user_id] - now
        await callback.message.answer(f"⏱ Ограбление ещё на КД. Жди {rem.seconds//60} мин")
        await callback.answer()
        return
    reward = randint(50_000, 120_000)
    players[user_id]["money"] += reward
    cooldowns[user_id] = now + rob_cooldown
    await callback.message.answer(f"💰 Ограбление прошло! Получено {reward}$")
    await callback.answer()

# Склад
@dp.callback_query(lambda c: c.data == "menu_warehouse")
async def menu_warehouse(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    if not players[user_id]["business"]:
        await callback.message.answer("❌ Сначала купи бизнес")
        await callback.answer()
        return
    now = datetime.now()
    last = players[user_id].get("last_warehouse", datetime.min)
    if now - last < warehouse_cooldown:
        await callback.message.answer("⏱ Склад на КД. Подожди немного")
        await callback.answer()
        return
    gain = randint(5, 20)
    players[user_id]["raw_material"] += gain
    players[user_id]["last_warehouse"] = now
    await callback.message.answer(f"🏭 Собрано {gain} единиц сырья. Всего: {players[user_id]['raw_material']}")
    await callback.answer()

# Перевозка сырья
@dp.callback_query(lambda c: c.data == "menu_transport")
async def menu_transport(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    if not players[user_id]["business"]:
        await callback.message.answer("❌ Сначала купи бизнес")
        await callback.answer()
        return
    transported = players[user_id]["raw_material"]
    if transported == 0:
        await callback.message.answer("❌ Сырья нет")
        await callback.answer()
        return
    profit = transported * randint(1000, 3000)
    players[user_id]["money"] += profit
    players[user_id]["raw_material"] = 0
    await callback.message.answer(f"🚚 Сырьё доставлено в бизнес. Получено {profit}$")
    await callback.answer()

# ===================== 6️⃣ АДМИНКА =====================

@dp.callback_query(lambda c: c.data == "menu_admin")
async def menu_admin(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    if user_id not in ADMINS:
        await callback.answer("❌ Только админы", show_alert=True)
        return
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💸 Выдать 100k", callback_data="admin_give")],
        [InlineKeyboardButton(text="🧹 Обнулить игрока", callback_data="admin_reset")]
    ])
    await callback.message.answer("🛠 Админка", reply_markup=keyboard)
    await callback.answer()

@dp.callback_query(lambda c: c.data == "admin_give")
async def admin_give(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    # выдаём 100к себе для теста
    players[user_id]["money"] += 100_000
    await callback.message.answer("💸 Выдано 100 000$")
    await callback.answer()

@dp.callback_query(lambda c: c.data == "admin_reset")
async def admin_reset(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    players[user_id]["money"] = 2000
    players[user_id]["car"] = CARS[0]
    players[user_id]["business"] = None
    players[user_id]["warehouse"] = 0
    players[user_id]["raw_material"] = 0
    await callback.message.answer("🧹 Данные сброшены")
    await callback.answer()

# ===================== 7️⃣ ЗАПУСК БОТА =====================
async def main():
    print("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())