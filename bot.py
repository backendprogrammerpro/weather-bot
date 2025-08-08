import logging
import asyncio
import httpx

from aiogram import Bot, Dispatcher, types, F
from aiogram.enums import ParseMode
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters import CommandStart
from aiogram.types import Message
from aiogram.client.default import DefaultBotProperties
from aiogram.filters import Command
from database import create_pool, upsert_user, get_user
from datetime import datetime

API_TOKEN = "7534796161:AAGZXWYXdq_9NUi3dtxHajBtxoKlsIYxU_U"
OPENWEATHER_API_KEY = "5236abcfb55f27841394aefeaddd987c"

bot = Bot(token=API_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()
db_pool = None

@dp.message(CommandStart())
async def start(message: Message):
    global db_pool
    user = await get_user(db_pool, message.from_user.id)


    if not user or not user.get("language"):
        await upsert_user(db_pool, message.from_user.id)
        bttn = ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="UZ 🇺🇿")],
                [KeyboardButton(text="RUS 🇷🇺")],
                [KeyboardButton(text="ENG 🇬🇧")]
            ],
            resize_keyboard=True
        )
        await message.answer(
            "Assalomu alaykum! Tilni tanlang\nЗдравствуйте! Выберите язык\nHello! Choose a language",
            reply_markup=bttn
        )
    else:

        lang = user["language"]
        menu = ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="Ob-havo ma'lumoti" if lang == "UZ 🇺🇿" else "Погода" if lang == "RUS 🇷🇺" else "Weather info")],
                [KeyboardButton(text="⚙️ Sozlamalar" if lang == "UZ 🇺🇿" else "⚙️ Настройки" if lang == "RUS 🇷🇺" else "⚙️ Settings")]
            ],
            resize_keyboard=True
        )
        await message.answer(
            "Yana qaytganingizdan xursandmiz!" if lang == "UZ 🇺🇿"
            else "Рады видеть вас снова!" if lang == "RUS 🇷🇺"
            else "Welcome back!",
            reply_markup=menu
        )
async def send_language_menu(message: Message):
    bttn = ReplyKeyboardMarkup(
        keyboard = [
            [KeyboardButton(text = "UZ 🇺🇿")],
            [KeyboardButton(text = "RUS 🇷🇺")],
            [KeyboardButton(text = "ENG 🇬🇧")]
        ],
        resize_keyboard = True
    )
    await message.answer(
        "Assalomu alaykum Tilni tanlang\nЗдравствуйте, выберите язык\nHello, please choose a language",
        reply_markup=bttn
    )

@dp.message(Command("settings"))
async def cmd_settings(message: Message):
    tilbttn = ReplyKeyboardMarkup(
        keyboard = [
            [KeyboardButton(text = "language")]
        ],
        resize_keyboard = True
    )
    await message.answer("tilni ozgartiring", reply_markup=tilbttn)

@dp.message(F.text.lower() == "language")
async def language_handler(message: Message):
    await send_language_menu(message)

@dp.message(Command("info"))
async def cmd_info(message: Message):

    user = await get_user(db_pool, message.from_user.id)
    lang = user["language"]

    if lang == "UZ 🇺🇿":
        text = (
            "Bu bot ob‑havo ma'lumotlarini olishga yordam beradi. "
            "Kerakli tilni tanlash uchun menyu bo‘limidan Settings ni tanlang, "
            "keyin necha kunlik ob‑havo ma’lumotlari kerakligini tugma orqali belgilang."
        )
    elif lang == "RUS 🇷🇺":
        text = (
            "Этот бот помогает получать информацию о погоде. "
            "Чтобы выбрать язык, откройте меню Settings, "
            "затем выберите, на сколько дней нужен прогноз, кнопкой."
        )
    else:
        text = (
            "This bot helps you get weather information. "
            "To choose the language, open the Settings menu, "
            "then select how many days of forecast you need by button."
        )

    await message.answer(text)

@dp.message(F.text.in_(["UZ 🇺🇿", "RUS 🇷🇺", "ENG 🇬🇧"]))
async def tilset(message: Message):
    bttn = message.text
    global db_pool
    await upsert_user(db_pool, message.from_user.id, language=bttn)
    user = await get_user(db_pool, message.from_user.id)
    lang = user["language"]
    goonbttn = ReplyKeyboardMarkup(
        keyboard = [
            [KeyboardButton(text="Ob-havo ma'lumoti" if lang == "UZ 🇺🇿" else "Погода" if lang == "RUS 🇷🇺" else "Weather info")],
            [KeyboardButton(text="⚙️ Sozlamalar" if lang == "UZ 🇺🇿" else "⚙️ Настройки" if lang == "RUS 🇷🇺" else "⚙️ Settings")]
        ],
        resize_keyboard=True
    )
    await message.answer("Til muvaffaqiyatli tanlandi" if lang == "UZ 🇺🇿" else "Язык успешно выбран" if lang == "RUS 🇷🇺" else "Language successfully selected", reply_markup=goonbttn)

@dp.message(F.text.in_(["Ob-havo ma'lumoti", "Погода", "Weather info"]))
async def keep_WAy(message: Message):

    user = await get_user(db_pool, message.from_user.id)
    lang = user["language"]

    if lang == "UZ 🇺🇿":
        days_bttn = ReplyKeyboardMarkup(
            keyboard = [
                [KeyboardButton(text = "2 kunlik")],
                [KeyboardButton(text = "4 kunlik")],
                [KeyboardButton(text = "6 kunlik")]
            ],
            resize_keyboard = True
        )
        await message.answer("Necha kunlik malumot kerak", reply_markup=days_bttn)

    elif lang == "RUS 🇷🇺":
        days_bttn = ReplyKeyboardMarkup(
            keyboard = [
                [KeyboardButton(text = "2 дней")],
                [KeyboardButton(text = "4 дней")],
                [KeyboardButton(text = "6 дней")]
            ],
            resize_keyboard = True
        )
        await message.answer("На сколько дней нужна погода?", reply_markup=days_bttn)

    elif lang == "ENG 🇬🇧":
        days_bttn = ReplyKeyboardMarkup(
            keyboard = [
                [KeyboardButton(text = "2 days")],
                [KeyboardButton(text = "4 days")],
                [KeyboardButton(text = "6 days")]
            ],
            resize_keyboard = True
        )
        await message.answer("For how many days do you want the forecast?", reply_markup=days_bttn)

@dp.message(F.text.in_(["2 kunlik", "4 kunlik", "6 kunlik", "2 дней", "4 дней", "6 дней", "2 days", "4 days", "6 days"]))
async def lakatsiya(message: Message):
    global db_pool
    await upsert_user(db_pool, message.from_user.id, days=message.text)
    user = await get_user(db_pool, message.from_user.id)
    lang = user["language"]

    if lang == "UZ 🇺🇿":
        msg = "Iltimos, lokatsiyangizni yuboring"
        btn = "📍 Lokatsiyani yuborish"

    elif lang == "RUS 🇷🇺":
        msg = "Пожалуйста, отправьте свою локацию"
        btn = "📍 Отправить локацию"
    else:
        msg = "Please send your location"
        btn = "📍 Send location"

    button = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=btn, request_location=True)]
        ],
        resize_keyboard=True
    )

    await message.answer(msg, reply_markup=button)

@dp.message(F.text.in_(["🏠 Bosh menu", "🏠 Главное меню", "🏠 Main menu"]))
async def MENU(message: Message):
    user = await get_user(db_pool, message.from_user.id)
    lang = user["language"]

    Menu_button = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Ob-havo ma'lumoti" if lang == "UZ 🇺🇿" else "Погода" if lang == "RUS 🇷🇺" else "Weather info")],
            [KeyboardButton(text="⚙️ Sozlamalar" if lang == "UZ 🇺🇿" else "⚙️ Настройки" if lang == "RUS 🇷🇺" else "⚙️ Settings")]
        ],
        resize_keyboard=True
    )
    await message.answer("Bosh menuga hush kelibsiz" if lang=="UZ 🇺🇿" else "Добро пожаловать в Главное меню" if lang=="RUS 🇷🇺" else "Welcome to the  Main menu", reply_markup=Menu_button)

@dp.message(F.text.in_(["Ob-havo ma'lumoti", "Погода", "Weather info"]))
async def Repeat(message: Message):
    await keep_WAy(message)

@dp.message(F.text.in_(["⚙️ Sozlamalar", "⚙️ Настройки", "⚙️ Settings"]))
async def settings(message: Message):
    await cmd_settings(message)

@dp.message(F.text.in_(["🔙 Orqaga", "🔙 Назад", "🔙 Go back"]))
async def back(message: Message):
    await keep_WAy(message)

   # user = await get_user(db_pool, message.from_user.id)
   # lang = user["language"]
#
 #   if lang == "RUS 🇷🇺":
  #      prompt = "На сколько дней нужна погода?"
   #     options = ["2 дня", "4 дня", "6 дней"]
    #elif lang == "ENG 🇬🇧":
    #   prompt = "For how many days do you want the forecast?"
    #    options = ["2 days", "4 days", "6 days"]
    #else:
       # prompt = "Necha kunlik ma’lumot kerak?"
        #options = ["2 kunlik", "4 kunlik", "6 kunlik"]

   # kb = ReplyKeyboardMarkup(
     #   keyboard=[[KeyboardButton(text=opt)] for opt in options],
      #  resize_keyboard=True
    #)

   # await message.answer(prompt, reply_markup=kb)

LANG_MAP = {
    "UZ 🇺🇿": "en",
    "RUS 🇷🇺": "ru",
    "ENG 🇬🇧": "en",
}

@dp.message(F.location)
async def location_handler(message: types.Message):
    lat = message.location.latitude
    lon = message.location.longitude

    user = await get_user(db_pool, message.from_user.id)
    days_text = user["days"]
    lang = user["language"]
    days = int(days_text.split()[0])
    lang_code = LANG_MAP.get(lang, "en")

    url = (
        f"https://api.openweathermap.org/data/2.5/onecall"
        f"?lat={lat}&lon={lon}"
        f"&exclude=minutely,hourly,alerts,current"
        f"&units=metric"
        f"&lang={lang_code}"
        f"&appid={OPENWEATHER_API_KEY}"
    )

    if lang == "UZ 🇺🇿":
        keyboard = ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="🏠 Bosh menu")],
                [KeyboardButton(text="🔙 Orqaga")]
            ],
            resize_keyboard=True
        )
    elif lang == "RUS 🇷🇺":
        keyboard = ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="🏠 Главное меню")],
                [KeyboardButton(text="🔙 Назад")]
            ],
            resize_keyboard=True
        )
    else:
        keyboard = ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="🏠 Main menu")],
                [KeyboardButton(text="🔙 Go back")]
            ],
            resize_keyboard=True
        )

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, timeout=10.0)
            data = response.json()

        parts = []
        for i in range(days):
            try:
                day = data["daily"][i]
                dat+e = datetime.fromtimestamp(day["dt"]).strftime("%Y-%m-%d")
                description = day["weather"][0]["description"].capitalize()
                temp_min = day["temp"]["min"]
                temp_max = day["temp"]["max"]
                parts.append(f"{date}: {description}, 🌡 {temp_min:.1f}°C…{temp_max:.1f}°C")
            except (KeyError, IndexError):
                continue

        if parts:
            await message.answer("\n".join(parts), reply_markup=keyboard)
        else:
            await message.answer("Ob-havo ma'lumotlari mavjud emas.", reply_markup=keyboard)
    except Exception as e:
        await message.answer("❗️ Xatolik: ob-havo ma'lumotlarini olishda muammo yuz berdi.", reply_markup=keyboard)
        print(f"[XATO] Ob-havo API: {e}")

async def main():
    global db_pool
    db_pool = await create_pool()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

