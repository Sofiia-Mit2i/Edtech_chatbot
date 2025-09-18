import os
import logging
import asyncio
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import FSInputFile, ReplyKeyboardRemove

logger = logging.getLogger(__name__)
load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
if not TELEGRAM_TOKEN:
    logger.error("Missing required environment variables")
    raise SystemExit(1)

bot = Bot(token=TELEGRAM_TOKEN)
dp = Dispatcher()

# -----------------------------
# Состояния пользователя
# -----------------------------
class MarathonStates(StatesGroup):
    DAY1_WAIT = State()
    DAY2_WAIT_PHOTO = State()
    DAY3_WAIT_NUMBER = State()


# -----------------------------
# /start
# -----------------------------
@dp.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):
    await state.clear()  # сброс всех предыдущих состояний
    kb = types.ReplyKeyboardMarkup(
        keyboard=[[types.KeyboardButton(text="👉 Да, начинаем"),
                   types.KeyboardButton(text="👉 Нет, позже")]],
        resize_keyboard=True
    )
    await message.answer("Привет! 🚀 Добро пожаловать в мини-марафон по таргету. Поехали?", reply_markup=kb)


# -----------------------------
# День 1
# -----------------------------
@dp.message(F.text == "👉 Да, начинаем")
async def yes_button(message: types.Message, state: FSMContext):
    kb = types.ReplyKeyboardMarkup(keyboard=[[types.KeyboardButton(text="Старт")]], resize_keyboard=True)
    await message.answer("Вот твоя первая лекция: [Лекция](https://google.com)\nНажми старт, как будешь готов проверить свои знания👇", reply_markup=kb)


@dp.message(F.text == "Старт")
async def start_quiz(message: types.Message, state: FSMContext):
    kb = types.ReplyKeyboardMarkup(
        keyboard=[[types.KeyboardButton(text="Ads Manager"), types.KeyboardButton(text="Google Ads")],
                  [types.KeyboardButton(text="VK Реклама")]],
        resize_keyboard=True
    )
    await message.answer("Вопрос 1: Какой инструмент отвечает за запуск рекламы в Meta?", reply_markup=kb)
    await state.set_state(MarathonStates.DAY1_WAIT)


@dp.message(F.text.in_({"Ads Manager", "Google Ads", "VK Реклама"}))
async def answer_question_1(message: types.Message, state: FSMContext):
    if await state.get_state() != MarathonStates.DAY1_WAIT:
        return  # игнорируем, если не в правильном состоянии

    if message.text == "Ads Manager":
        kb = types.ReplyKeyboardMarkup(
            keyboard=[[types.KeyboardButton(text="Да"), types.KeyboardButton(text="Нет")],
                      [types.KeyboardButton(text="Не знаю")]],
            resize_keyboard=True
        )
        await message.answer("Правильно! 🎉\nВопрос 2: Meta реклама - это хорошо для бизнеса?", reply_markup=kb)
    else:
        await message.answer("Неправильно. Попробуй еще раз.")


@dp.message(F.text.in_({"Да", "Нет", "Не знаю"}))
async def answer_question_2(message: types.Message, state: FSMContext):
    if await state.get_state() != MarathonStates.DAY1_WAIT:
        return

    if message.text == "Да":
        await message.answer("Правильно! 🎉\nТы справился!\nВстретимся завтра на следующей лекции. Не пропусти! 😉", reply_markup=ReplyKeyboardRemove())
        await state.set_state(MarathonStates.DAY2_WAIT_PHOTO)
        asyncio.create_task(day2_task(message.from_user.id, state))
    else:
        await message.answer("Неправильно. Попробуй еще раз.")


# -----------------------------
# День 2
# -----------------------------
async def day2_task(user_id: int, state: FSMContext):
    await asyncio.sleep(10)  # вместо суток
    try:
        await bot.send_message(user_id,
                               "Отлично, ты справился с первым днём! 💪\nДержи чек-лист по настройке Business Manager 👇\n📂 (файл можно заменить)")
        await bot.send_message(user_id,
                               "Твоё ДЗ: пришли скриншот правильно настроенного Business Manager.")

        # ждём фото
        logger.info(f"User {user_id} should send photo now")
        # через 30 секунд проверка пропуска
        await asyncio.sleep(30)
        current_state = await state.get_state()
        if current_state == MarathonStates.DAY2_WAIT_PHOTO:
            await bot.send_message(user_id,
                                   "Ты пропустил второй день 😔 Без Business Manager дальше не получится работать!\nНапиши менеджеру и он даст тебе дополнительную жизнь.")
            await state.clear()
    except Exception as e:
        logger.error(f"Error in day2_task for {user_id}: {e}")


@dp.message(F.photo)
async def day2_check(message: types.Message, state: FSMContext):
    if await state.get_state() != MarathonStates.DAY2_WAIT_PHOTO:
        return

    await message.answer("🔥 Отлично, идём дальше!", reply_markup=ReplyKeyboardRemove())
    await state.set_state(MarathonStates.DAY3_WAIT_NUMBER)
    asyncio.create_task(day3_task(message.from_user.id))


# -----------------------------
# День 3
# -----------------------------
async def day3_task(user_id: int):
    try:
        await asyncio.sleep(10)
        await bot.send_message(user_id,
                               "Теперь время запускать рекламу 🚀\nВот формула:\n**1 продукт = 1 кампания = 1 адсет = 3 креатива**\n📈 Бюджет: **$5 в день**")

        photo_path = "photo.jpg"
        if os.path.exists(photo_path):
            await bot.send_photo(user_id, FSInputFile(photo_path))
        else:
            await bot.send_message(user_id, "📷 (тут должно быть фото, пока заглушка)")

        await bot.send_message(user_id, "Напиши, сколько лидов ты получил с этой настройки.")
        logger.info(f"User {user_id} should send number now")
    except Exception as e:
        logger.error(f"Error in day3_task for {user_id}: {e}")


@dp.message()
async def day3_check(message: types.Message, state: FSMContext):
    if await state.get_state() != MarathonStates.DAY3_WAIT_NUMBER:
        return

    text = message.text.strip()
    if text.isdigit():
        leads = int(text)
        await message.answer(
            f"🎉 Поздравляю с успешным прохождением мини-курса!\nТы указал {leads} лидов.\nВот твоя награда — 15% скидка на полный курс 👉 [Оплатить курс](https://google.com)",
            reply_markup=ReplyKeyboardRemove(),
            disable_web_page_preview=True
        )
        await state.clear()  # завершили весь марафон
        asyncio.create_task(day4_task(message.from_user.id))
    else:
        await message.answer("Пожалуйста, введи число (например: 7).")


# -----------------------------
# День 4 (скидки)
# -----------------------------
async def day4_task(user_id: int):
    try:
        await asyncio.sleep(10)
        await bot.send_message(user_id, "Мы заметили, что ты пока не оплатил 😔 Скидка теперь только 10%.")
        await asyncio.sleep(10)
        await bot.send_message(user_id, "Скидка падает до 5%! ⏳ Успей купить.")
        await asyncio.sleep(10)
        kb = types.ReplyKeyboardMarkup(
            keyboard=[[types.KeyboardButton(text="👉 Да, хочу ещё раз"),
                       types.KeyboardButton(text="👉 Нет")]],
            resize_keyboard=True
        )
        await bot.send_message(user_id,
                               "Скидка сгорела ❌ Но у тебя есть шанс пройти марафон заново и снова получить бонус 🎁. Хочешь начать сначала?",
                               reply_markup=kb)
    except Exception as e:
        logger.error(f"Error in day4_task for {user_id}: {e}")

@dp.message(F.text == "👉 Да, хочу ещё раз")
async def restart_marathon(message: types.Message, state: FSMContext):
    # Сбрасываем все состояния
    await state.clear()
    
    kb = types.ReplyKeyboardMarkup(
        keyboard=[[types.KeyboardButton(text="👉 Да, начинаем"),
                   types.KeyboardButton(text="👉 Нет, позже")]],
        resize_keyboard=True
    )
    
    await message.answer(
        "Отлично! 🚀 Давай начнем марафон заново. Готовы?",
        reply_markup=kb
    )


@dp.message(F.text == "👉 Нет")
async def decline_restart(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("Окей 😔 Спасибо за участие! Если захочешь попробовать снова, просто напиши /start.", reply_markup=ReplyKeyboardRemove())


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO,
                        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    asyncio.run(dp.start_polling(bot, skip_updates=True))
