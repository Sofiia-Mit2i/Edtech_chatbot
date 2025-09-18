import os
import logging
import asyncio
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InputFile

logger = logging.getLogger(__name__)
load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")

if not(TELEGRAM_TOKEN):
    logger.error("Missing required environment variables")
    raise SystemExit(1)

bot = Bot(token=TELEGRAM_TOKEN)
dp = Dispatcher()

user_state = {}


# /start
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    kb = types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="👉 Да, начинаем"), types.KeyboardButton(text="👉 Нет, позже")]
        ],
        resize_keyboard=True
    )
    await message.answer("Привет! 🚀 Добро пожаловать в мини-марафон по таргету."
    "Поехали?", reply_markup=kb)

@dp.message(F.text == "👉 Да, начинаем")
async def yes_button(message: types.Message):
    kb = types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="Старт")]
        ],
        resize_keyboard=True
    )
    await message.answer("Вот твоя первая лекция: [Лекция](https://google.com)\n"
                         "Нажми старт, как только будешь готов проверить свои знания👇", reply_markup=kb)
    
@dp.message(F.text == "Старт")
async def start_quiz(message: types.Message):
    kb = types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="Ads Manager"), types.KeyboardButton(text="Google Ads")],
            [types.KeyboardButton(text="VK Реклама")]
        ],
        resize_keyboard=True
    )
    await message.answer("Вопрос 1: Какой инструмент отвечает за запуск рекламы в Meta?", reply_markup=kb)

@dp.message(F.text.in_({"Ads Manager", "Google Ads", "VK Реклама"}))
async def answer_question_1(message: types.Message):
    if message.text == "Ads Manager":
        kb = types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="Да"), types.KeyboardButton(text="Нет")],
            [types.KeyboardButton(text="Не знаю")]
        ],
        resize_keyboard=True
    )
        await message.answer("Правильно! 🎉\n"
                             "Вопрос 2: Meta реклама - это хорошо для бизнеса?", reply_markup=kb)
    else:
        await message.answer("Неправильно. Попробуй еще раз.")

@dp.message(F.text.in_({"Да", "Нет", "Не знаю"}))
async def answer_question_1(message: types.Message):
    if message.text == "Да":
        await message.answer("Правильно! 🎉\n"
                             "Ты справился!"
                             "Встретимся завтра на следующей лекции. Не пропусти! 😉")
        user_state[message.from_user.id] = {"day1_done": True}
        asyncio.create_task(day2_task(message.from_user.id))
    else:
        await message.answer("Неправильно. Попробуй еще раз.")

async def day2_task(user_id: int):
    await asyncio.sleep(10)  # 10 секунд вместо 1 дня
    try:
        await bot.send_message(
            user_id,
            "Отлично, ты справился с первым днём! 💪\n"
            "Держи чек-лист по настройке Business Manager 👇\n📂 (файл можно заменить)"
        )
        await bot.send_message(
            user_id,
            "Твоё ДЗ: пришли скриншот правильно настроенного Business Manager."
        )
        # Ставим таймер на 30 секунд для проверки ответа
        user_state[user_id]["day2_waiting"] = True
        await asyncio.sleep(30)
        if user_state.get(user_id, {}).get("day2_waiting"):
            await bot.send_message(
                user_id,
                "Ты пропустил второй день 😔 Без Business Manager дальше не получится работать!"
                "Напиши менеджеру и он даст тебе дополнительную жизнь."
            )
            user_state[user_id]["day2_waiting"] = False
    except Exception as e:
        logger.error(f"Error in day2_task for {user_id}: {e}")


# Проверка ДЗ по фото
@dp.message(F.photo)
async def day2_check(message: types.Message):
    state = user_state.get(message.from_user.id, {})
    if state.get("day2_waiting"):
        await message.answer(f"🎉 Поздравляю с успешным прохождением мини-курса!\n"
        user_state[message.from_user.id]["day2_waiting"] = False
        user_state[message.from_user.id] = {"day2_done": True}
        asyncio.create_task(day4_task(message.from_user.id))


# Проверка других форматов
@dp.message(F.content_type.in_({"text", "video", "sticker", "document"}))
async def handle_other(message: types.Message):
    state = user_state.get(message.from_user.id, {})
    if state.get("day2_waiting"):
        await message.answer("Это не скриншот 🤔 Пожалуйста, переделай и загрузи фото.")


async def day4_task(user_id: int):
    try:
        # через 10 секунд
        await asyncio.sleep(10)
        await bot.send_message(
            user_id,
            "Мы заметили, что ты пока не оплатил 😔 Скидка теперь только 10%."
        )

        # ещё через 10 секунд
        await asyncio.sleep(10)
        await bot.send_message(
            user_id,
            "Скидка падает до 5%! ⏳ Успей купить."
        )

        # ещё через 10 секунд
        await asyncio.sleep(10)
        kb = types.ReplyKeyboardMarkup(
            keyboard=[
                [types.KeyboardButton(text="👉 Да, хочу ещё раз"), types.KeyboardButton(text="👉 Нет")]
            ],
            resize_keyboard=True
        )
        await bot.send_message(
            user_id,
            "Скидка сгорела ❌ Но у тебя есть шанс пройти марафон заново и снова получить бонус 🎁. Хочешь начать сначала?",
            reply_markup=kb
        )
    except Exception as e:
        logger.error(f"Error in day4_task for {user_id}: {e}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(dp.start_polling(bot, skip_updates=True))