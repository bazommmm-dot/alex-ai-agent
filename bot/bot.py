import os
import sys
import asyncio
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv
from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo

from core.database import init_db

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")
MINI_APP_URL = os.getenv("MINI_APP_URL", "http://127.0.0.1:8000")

bot = Bot(token=TOKEN)
dp = Dispatcher()

menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🌐 Открыть Mini App")],
        [KeyboardButton(text="📈 Реклама"), KeyboardButton(text="🤖 Бидер")],
    ],
    resize_keyboard=True,
)


@dp.message(Command("start"))
async def start(message: Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🌐 Открыть WB Bidder", web_app=WebAppInfo(url=MINI_APP_URL))]
    ])
    await message.answer("🚀 WB Bidder запущен", reply_markup=menu)
    await message.answer("Открыть приложение:", reply_markup=kb)


@dp.message()
async def handle(message: Message):
    if message.text == "🌐 Открыть Mini App":
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🌐 Открыть WB Bidder", web_app=WebAppInfo(url=MINI_APP_URL))]
        ])
        await message.answer("Нажми кнопку:", reply_markup=kb)
    else:
        await message.answer("Выбери действие 👇", reply_markup=menu)


async def main():
    init_db()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
