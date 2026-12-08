import asyncio
import logging
import os
import random
from aiohttp import web
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

# @BotFather dan olingan tokenni shu yerga qo'ying
TOKEN = "9231479426:AAEEJQUg8EYQjjnMHPnXBOpTtxaIqqdcgTg"

logging.basicConfig(level=logging.INFO)
bot = Bot(token=TOKEN)
dp = Dispatcher()

# Asosiy menyu tugmalari
main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="❤️ Ismlar testi"), KeyboardButton(text="♈ Burjlar mosligi")],
        [KeyboardButton(text="💌 Kunlik bashorat"), KeyboardButton(text="💡 Sevgini topish tavsiyalari")]
    ],
    resize_keyboard=True
)

# 12 ta burj tugmalari
burj_list = [
    "♈ Qoʻy", "♉ Buzoq", "♊ Egizaklar",
    "♋ Qisqichbaqa", "♌ Arslon", "♍ Parizod",
    "♎ Tarozi", "♏ Chayon", "♐ Oʻqotar",
    "♑ Togʻ echkisi", "♒ Qovgʻa", "♓ Baliq"
]

burj_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="♈ Qoʻy"), KeyboardButton(text="♉ Buzoq"), KeyboardButton(text="♊ Egizaklar")],
        [KeyboardButton(text="♋ Qisqichbaqa"), KeyboardButton(text="♌ Arslon"), KeyboardButton(text="♍ Parizod")],
        [KeyboardButton(text="♎ Tarozi"), KeyboardButton(text="♏ Chayon"), KeyboardButton(text="♐ Oʻqotar")],
        [KeyboardButton(text="♑ Togʻ echkisi"), KeyboardButton(text="♒ Qovgʻa"), KeyboardButton(text="♓ Baliq")],
        [KeyboardButton(text="🔙 Orqaga")]
    ],
    resize_keyboard=True
)

class LoveTest(StatesGroup):
    ism1 = State()
    ism2 = State()
    burj1 = State()
    burj2 = State()

@dp.message(CommandStart())
async def start_cmd(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "❤️ **Sevgi testi va maslahatlar botiga xush kelibsiz!**\n\n"
        "Quyidagi menyudan kerakli boʻlimni tanlang:",
        reply_markup=main_menu,
        parse_mode="Markdown"
    )

@dp.message(F.text == "🔙 Orqaga")
async def go_back(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("Asosiy menyuga qaytdingiz:", reply_markup=main_menu)

# 1. ISMLAR TESTI
@dp.message(F.text == "❤️ Ismlar testi")
async def start_name_test(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("Birinchi ismni kiriting:")
    await state.set_state(LoveTest.ism1)

@dp.message(LoveTest.ism1)
async def get_ism1(message: types.Message, state: FSMContext):
    if not message.text or message.text in ["♈ Burjlar mosligi", "💌 Kunlik bashorat", "💡 Sevgini topish tavsiyalari"]:
        await message.answer("Iltimos, birinchi ismni yozing:")
        return
    await state.update_data(ism1=message.text.strip())
    await message.answer("Endi ikkinchi ismni kiriting:")
    await state.set_state(LoveTest.ism2)

@dp.message(LoveTest.ism2)
async def get_ism2(message: types.Message, state: FSMContext):
    if not message.text:
        await message.answer("Iltimos, ikkinchi ismni yozing:")
        return
    data = await state.get_data()
    ism1 = data.get("ism1")
    ism2 = message.text.strip()

    combo = "".join(sorted([ism1.lower(), ism2.lower()]))
    random.seed(combo)
    foiz = random.randint(45, 100)

    if foiz >= 90:
        izoh = "🔥 Ajoyib juftlik! Sizlar bir-biringiz uchun yaratilgansiz."
    elif foiz >= 70:
        izoh = "💖 Juda yaxshi moslik! Munozaralarni oson hal qila olasiz."
    else:
        izoh = "✨ Yaxshi boshlanish, bir-biringizni koʻproq tushunishga harakat qiling."

    await message.answer(
        f"💞 **Ismlar mosligi natijasi:**\n"
        f"👤 {ism1} + 👤 {ism2} = **{foiz}%**\n\n"
        f"{izoh}",
        reply_markup=main_menu,
        parse_mode="Markdown"
    )
    await state.clear()

# 2. BURJLAR MOSLIGI
@dp.message(F.text == "♈ Burjlar mosligi")
async def start_zodiac_test(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("Oʻzingizning burjingizni tugmalardan tanlang:", reply_markup=burj_menu)
    await state.set_state(LoveTest.burj1)

@dp.message(LoveTest.burj1)
async def get_burj1(message: types.Message, state: FSMContext):
    if message.text not in burj_list:
        await message.answer("Iltimos, pastdagi tugmalardan oʻz burjingizni tanlang:")
        return
    await state.update_data(burj1=message.text)
    await message.answer("Endi juftingizning burjini tanlang:", reply_markup=burj_menu)
    await state.set_state(LoveTest.burj2)

@dp.message(LoveTest.burj2)
async def get_burj2(message: types.Message, state: FSMContext):
    if message.text not in burj_list:
        await message.answer("Iltimos, pastdagi tugmalardan juftingiz burjini tanlang:")
        return
    data = await state.get_data()
    b1 = data.get("burj1")
    b2 = message.text

    combo = "".join(sorted([b1, b2]))
    random.seed(combo)
    foiz = random.randint(55, 99)

    if foiz >= 85:
        izoh = "🌟 Yulduzlar sizlarni bir-biringizga juda mos deb koʻrsatmoqda. Oʻzaro tushunish kuchli."
    elif foiz >= 70:
        izoh = "💫 Yaxshi uygʻunlik! Agar bir-biringizni tinglay olsangiz, munosabatlar mustahkam boʻladi."
    else:
        izoh = "🌙 Xarakterlaringiz turlicha, lekin aynan shu farqlar sizlarni bir-biringizga tortadi."

    await message.answer(
        f"✨ **Burjlar mosligi natijasi:**\n"
        f"{b1} + {b2} = **{foiz}%**\n\n"
        f"{izoh}",
        reply_markup=main_menu,
        parse_mode="Markdown"
    )
    await state.clear()

# 3. KUNLIK SEVGI BASHORATI
@dp.message(F.text == "💌 Kunlik bashorat")
async def daily_love(message: types.Message, state: FSMContext):
    await state.clear()
    bashoratlar = [
        "🌹 Bugun sizni kutilmagan yoqimli xabar yoki uchrashuv kutmoqda!",
        "💌 Yaqin insoningizga iliq soʻz aytish uchun eng yaxshi kun — kichik eʼtibor katta quvonch keltiradi.",
        "✨ Yangi tanishuvlar ehtimoli yuqori, bugun ochiqkoʻngil va samimiy boʻling.",
        "💖 Bugun his-tuygʻularingizni yashirmang, rostgoʻylik sizga omad keltiradi.",
        "🔥 Sevgan insoningiz bilan oʻrtadagi tushunmovchiliklar bugun oʻz yechimini topadi.",
        "🌸 Oʻzingizga vaqt ajrating — ichki xotirjamlik eng yaxshi insonlarni hayotingizga jalb qiladi.",
        "💫 Bugun eski tanishlardan biri sizni eslab xabar yozishi mumkin."
    ]
    await message.answer(
        f"🔮 **Bugungi sevgi bashoratingiz:**\n\n{random.choice(bashoratlar)}",
        reply_markup=main_menu,
        parse_mode="Markdown"
    )

# 4. SEVGINI TOPISH UCHUN TAVSIYALAR
@dp.message(F.text == "💡 Sevgini topish tavsiyalari")
async def love_tips(message: types.Message, state: FSMContext):
    await state.clear()
    tavsiyalar = [
        "1️⃣ **Oʻzingizni boringizcha koʻrsating:** Boshqalarga yoqish uchun niqob taqmang. Haqiqiy baxt sizni asl holingizda qabul qiladigan inson bilan quriladi.",
        "2️⃣ **Yangi davralarga qoʻshiling:** Oʻzingiz qiziqqan kurslar, tadbirlar yoki kitobxonlar davrasiga boring — u yerda fikrlashingiz mos insonni uchratish osonroq.",
        "3️⃣ **Tinglashni oʻrganing:** Suhbatdoshga chin dildan qiziqish bildirish va uni boʻlmasdan tinglash har qanday insonda iliq taassurot qoldiradi.",
        "4️⃣ **Oʻtmishni qoʻyib yuboring:** Eski munosabatlardagi xafagarchiliklarni yangi tanishuvlarga olib kirmang. Har bir inson — yangi sahifa.",
        "5️⃣ **Shoshilmang, lekin yopilib ham qolmang:** Munosabatlar asta-sekin ishonch ustiga quriladi. Birinchi qadamni tashlashdan yoki samimiy tabassum qilishdan qoʻrqmang.",
        "6️⃣ **Oʻzingizni hurmat qiling:** Oʻz qadrini bilgan va hayotdan zavqlanib yashaydigan insonlar har doim atrofdagilarni oʻziga tortadi."
    ]
    await message.answer(
        f"💡 **Sevgingizni topish uchun oltin tavsiya:**\n\n{random.choice(tavsiyalar)}\n\n"
        f"*(Yana boshqa tavsiya olish uchun tugmani qayta bosing)*",
        reply_markup=main_menu,
        parse_mode="Markdown"
    )

# Render Web Service o'chib qolmasligi uchun kichik veb-server
async def handle(request):
    return web.Response(text="Bot ishlayapti!")

async def start_web_server():
    app = web.Application()
    app.router.add_get("/", handle)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 8080))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()

async def main():
    await start_web_server()
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
