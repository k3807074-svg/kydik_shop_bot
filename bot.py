import asyncio
import sqlite3
import os
from aiogram import Bot, Dispatcher, F, Router
from aiogram.types import (
    Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardMarkup, KeyboardButton
)
from aiogram.filters import CommandStart, Command
from aiogram.fsm.storage.memory import MemoryStorage

# --- НАСТРОЙКИ ---
# Вставьте ваш токен. В идеале использовать os.getenv("BOT_TOKEN")
BOT_TOKEN = "9280623703:AAHloRXGpyKgfkQH0rWvhWyO_wqG6NClEmY" 
OWNER_ID = 8107695425 # Новый ID владельца

DB_PATH = os.getenv("RAILWAY_VOLUME_MOUNT_PATH", "/tmp")
DB_FILE = os.path.join(DB_PATH, "kydik_shop.db")

# ВАША НОВАЯ КАРТИНКА
PHOTO_URL = "https://i.ibb.co/pr3w3hzN/Screenshot-20261129-070535-com-android-chrome-Custom-Tab-Activity-edit-1528101569584312.jpg"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())
router = Router()
dp.include_router(router)

# --- БАЗА ДАННЫХ ---
conn = sqlite3.connect(DB_FILE, check_same_thread=False)
cur = conn.cursor()
cur.execute("""CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY)""")
conn.commit()

# --- КЛАВИАТУРЫ ---
def main_menu_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Скрип создания оффера", callback_data="script_offer")],
        [InlineKeyboardButton(text="Фейк оффера на юз", callback_data="fake_offer")],
        [InlineKeyboardButton(text="Поддержка", url="https://t.me/Marazyet")]
    ])

def back_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="← Назад", callback_data="back_main")]
    ])

def buy_kb(chat_link, text_to_send):
    # Ссылка на чат с автоматическим текстом
    url = f"https://t.me/{chat_link}?text={text_to_send}"
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Купить", url=url)],
        [InlineKeyboardButton(text="← Назад", callback_data="back_main")]
    ])

# --- КОМАНДА START ---
@router.message(CommandStart())
async def start(message: Message):
    uid = message.from_user.id
    cur.execute("INSERT OR IGNORE INTO users (user_id) VALUES (?)", (uid,))
    conn.commit()

    text = "Приветствуем тебя в KYDIK SHOP. Выбери, что тебя интересует ниже..."
    await message.answer_photo(photo=PHOTO_URL, caption=text, reply_markup=main_menu_kb())

    # Если это владелец, показываем ему клавиатуру с командой /setnew
    if uid == OWNER_ID:
        kb = ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="/setnew")]],
            resize_keyboard=True,
            one_time_keyboard=False
        )
        await message.answer("Клавиатура владельца активирована.", reply_markup=kb)

# --- ПЛАВНЫЙ ПЕРЕХОД НАЗАД ---
@router.callback_query(F.data == "back_main")
async def back_main(call: CallbackQuery):
    text = "Приветствуем тебя в KYDIK SHOP. Выбери, что тебя интересует ниже..."
    try:
        await call.message.edit_caption(caption=text, reply_markup=main_menu_kb())
    except Exception:
        pass

# --- СКРИПТ ОФФЕРА ---
@router.callback_query(F.data == "script_offer")
async def script_offer(call: CallbackQuery):
    text = "Данная услуга стоит 249₽/200 звёзд."
    auto_text = "✨ Привет, хочу купить скрип на создание оффера."
    kb = buy_kb("operr00", auto_text)
    
    try:
        await call.message.edit_caption(caption=text, reply_markup=kb)
    except Exception:
        pass

# --- ФЕЙК ОФФЕРА ---
@router.callback_query(F.data == "fake_offer")
async def fake_offer(call: CallbackQuery):
    text = "Данная услуга стоит 349₽/300 звёзд."
    auto_text = "✨ Привет, хочу заказать фейк оффер на мой юз."
    kb = buy_kb("operr00", auto_text)
    
    try:
        await call.message.edit_caption(caption=text, reply_markup=kb)
    except Exception:
        pass

# --- КОМАНДА SETNEW (ТОЛЬКО ВЛАДЕЛЕЦ) ---
@router.message(Command("setnew"))
async def setnew(message: Message):
    if message.from_user.id != OWNER_ID:
        return

    text = message.text.replace("/setnew", "", 1).strip()
    if not text:
        return await message.answer("Формат: /setnew Текст рассылки")

    cur.execute("SELECT user_id FROM users")
    users = [r[0] for r in cur.fetchall()]
    
    status_msg = await message.answer(f"⏳ Начинаю рассылку для {len(users)} пользователей...")
    
    ok = 0
    for u in users:
        try:
            await bot.send_message(u, text)
            ok += 1
            await asyncio.sleep(0.05)
        except Exception:
            pass
            
    await status_msg.edit_text(f"✅ Рассылка завершена. Успешно: {ok} из {len(users)}")

async def main():
    print("Бот KYDIK SHOP запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
