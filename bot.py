import asyncio
import logging
import random
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

# @BotFather dan olingan tokenni shu yerga qo'ying
TOKEN = "9231479426:AAEEJQUg8EYQjjnMHPnXBOpTtxaIqqdcgTg"

logging.basicConfig(level=logging.INFO)
bot = Bot(token=TOKEN)
dp = Dispatcher()

class LoveTest(StatesGroup):
    ism1 = State()
    ism2 = State()

@dp.message(CommandStart())
async def start_cmd(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "❤️ **Sevgi testi botiga xush kelibsiz!**\n\n"
        "Birinchi ismni kiriting:",
        parse_mode="Markdown"
    )
    await state.set_state(LoveTest.ism1)

@dp.message(LoveTest.ism1)
async def get_ism1(message: types.Message, state: FSMContext):
    if not message.text:
        await message.answer("Iltimos, ismni matn koʻrinishida yozing:")
        return
    await state.update_data(ism1=message.text.strip())
    await message.answer("Endi ikkinchi ismni kiriting:")
    await state.set_state(LoveTest.ism2)

@dp.message(LoveTest.ism2)
async def get_ism2(message: types.Message, state: FSMContext):
    if not message.text:
        await message.answer("Iltimos, ikkinchi ismni matn koʻrinishida yozing:")
        return

    data = await state.get_data()
    ism1 = data.get("ism1")
    ism2 = message.text.strip()

    # Bir xil ismlar uchun doim bir xil natija chiqishi uchun
    combo = "".join(sorted([ism1.lower(), ism2.lower()]))
    random.seed(combo)
    foiz = random.randint(40, 100)

    if foiz >= 90:
        izoh = "🔥 Ajoyib juftlik! Sizlar bir-biringiz uchun yaratilgansiz."
    elif foiz >= 70:
        izoh = "💖 Juda yaxshi moslik! Munozaralarni oson hal qila olasiz."
    else:
        izoh = "✨ Yaxshi boshlanish, lekin bir-biringizni koʻproq tushunishga harakat qiling."

    javob = (
        f"💞 **Natija:**\n"
        f"👤 {ism1} + 👤 {ism2} = **{foiz}%**\n\n"
        f"{izoh}\n\n"
        f"Yana tekshirish uchun /start bosing."
    )
    await message.answer(javob, parse_mode="Markdown")
    await state.clear()

async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
  
