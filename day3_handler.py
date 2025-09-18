# day3_handler.py
import logging
from aiogram import types, Dispatcher
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
import asyncio

logger = logging.getLogger(__name__)

async def day3_check(message: types.Message, user_state: dict, bot, day4_task):
    user_id = message.from_user.id
    state = user_state.get(user_id, {})
    logger.info(f"Checking day3 response from user {user_id}, state: {state}")

    # Проверяем, что пользователь в процессе Дня 3
    if state.get("day3_waiting"):
        text = message.text.strip()
        if text.isdigit():
            leads = int(text)
            await message.answer(
                f"🎉 Поздравляю с успешным прохождением мини-курса!\n"
                f"Ты указал {leads} лидов.\n"
                f"Вот твоя награда — 15% скидка на полный курс 👉 [Оплатить курс](https://google.com)",
                disable_web_page_preview=True
            )
            user_state[user_id]["day3_waiting"] = False
            user_state[user_id]["day3_done"] = True
            logger.info(f"User {user_id} completed day3")
            asyncio.create_task(day4_task(user_id, user_state, bot))
        else:
            await message.answer("Пожалуйста, введи число (например: 7).")

def register_handlers(dp: Dispatcher, user_state: dict, bot, day4_task):
    @dp.message(F.text)
    async def wrapped_day3_check(message: types.Message):
        await day3_check(message, user_state, bot, day4_task)
