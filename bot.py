import asyncio
import logging
import os
import random
from aiohttp import web
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton,
    InlineKeyboardMarkup, InlineKeyboardButton
)

# @BotFather dan olingan tokenni shu yerga qo'ying
TOKEN = "9231479426:AAEEJQUg8EYQjjnMHPnXBOpTtxaIqqdcgTg"

logging.basicConfig(level=logging.INFO)
bot = Bot(token=TOKEN)
dp = Dispatcher()

users_db = {}
likes_db = {}
confirm_db = {}

main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="💑 Tanishuvlar (Juft topish)")],
        [KeyboardButton(text="❤️ Ismlar testi"), KeyboardButton(text="♈ Burjlar mosligi")],
        [KeyboardButton(text="💌 Kunlik bashorat"), KeyboardButton(text="💡 Sevgini topish tavsiyalari")]
    ],
    resize_keyboard=True
)

gender_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="👨 Yigit"), KeyboardButton(text="👩 Qiz")],
        [KeyboardButton(text="🔙 Orqaga")]
    ],
    resize_keyboard=True
)

phone_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📱 Telefon raqamni yuborish", request_contact=True)],
        [KeyboardButton(text="🔙 Orqaga")]
    ],
    resize_keyboard=True
)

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

class BotStates(StatesGroup):
    ism1 = State()
    ism2 = State()
    burj1 = State()
    burj2 = State()
    reg_gender = State()
    reg_name = State()
    reg_age = State()
    reg_city = State()
    reg_phone = State()

@dp.message(CommandStart())
async def start_cmd(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "❤️ **Sevgi testi va Tanishuvlar botiga xush kelibsiz!**\n\n"
        "Oʻz juftingizni topishingiz yoki sevgi testlaridan foydalanishingiz mumkin:",
        reply_markup=main_menu,
        parse_mode="Markdown"
    )

@dp.message(F.text == "🔙 Orqaga")
async def go_back(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("Asosiy menyuga qaytdingiz:", reply_markup=main_menu)

@dp.message(F.text == "💑 Tanishuvlar (Juft topish)")
async def dating_menu(message: types.Message, state: FSMContext):
    await state.clear()
    uid = message.from_user.id
    if uid not in users_db:
        await message.answer(
            "Tanishuvlarni boshlash uchun avval qisqa anketa toʻldiring.\n\n"
            "Jinsingizni tanlang:",
            reply_markup=gender_menu
        )
        await state.set_state(BotStates.reg_gender)
    else:
        await show_next_profile(message, uid)

@dp.message(BotStates.reg_gender)
async def reg_gender(message: types.Message, state: FSMContext):
    if message.text not in ["👨 Yigit", "👩 Qiz"]:
        await message.answer("Iltimos, tugmalardan birini tanlang:")
        return
    await state.update_data(gender=message.text)
    await message.answer("Ismingizni kiriting:", reply_markup=types.ReplyKeyboardRemove())
    await state.set_state(BotStates.reg_name)

@dp.message(BotStates.reg_name)
async def reg_name(message: types.Message, state: FSMContext):
    if not message.text:
        return
    await state.update_data(name=message.text.strip())
    await message.answer("Yoshingiz nechida? (faqat raqam yozing, masalan: 21):")
    await state.set_state(BotStates.reg_age)

@dp.message(BotStates.reg_age)
async def reg_age(message: types.Message, state: FSMContext):
    if not message.text or not message.text.isdigit():
        await message.answer("Iltimos, yoshingizni raqam bilan yozing:")
        return
    await state.update_data(age=message.text.strip())
    await message.answer("Qaysi shahar yoki viloyatdansiz?")
    await state.set_state(BotStates.reg_city)

@dp.message(BotStates.reg_city)
async def reg_city(message: types.Message, state: FSMContext):
    if not message.text:
        return
    await state.update_data(city=message.text.strip())
    await message.answer(
        "Telefon raqamingizni yuboring (u faqat siz tasdiqlagan insonga koʻrinadi):",
        reply_markup=phone_menu
    )
    await state.set_state(BotStates.reg_phone)

@dp.message(BotStates.reg_phone)
async def reg_phone(message: types.Message, state: FSMContext):
    phone = None
    if message.contact:
        phone = message.contact.phone_number
    elif message.text and len(message.text) >= 9:
        phone = message.text.strip()
    else:
        await message.answer("Iltimos, pastdagi **📱 Telefon raqamni yuborish** tugmasini bosing:", parse_mode="Markdown")
        return

    data = await state.get_data()
    uid = message.from_user.id
    users_db[uid] = {
        "gender": data["gender"],
        "name": data["name"],
        "age": data["age"],
        "city": data["city"],
        "phone": phone,
        "username": message.from_user.username
    }
    await state.clear()
    await message.answer("✅ Anketangiz saqlandi! Endi mos juftlarni koʻrishingiz mumkin.", reply_markup=main_menu)
    await show_next_profile(message, uid)

async def show_next_profile(message: types.Message, uid: int):
    me = users_db[uid]
    target_gender = "👩 Qiz" if me["gender"] == "👨 Yigit" else "👨 Yigit"
    liked = likes_db.get(uid, set())

    candidates = [
        (other_id, info) for other_id, info in users_db.items()
        if other_id != uid and info["gender"] == target_gender and other_id not in liked
    ]

    if not candidates:
        await message.answer(
            "😔 Hozircha yangi anketalar tugadi. Keyinroq qayta tekshirib koʻring!",
            reply_markup=main_menu
        )
        return

    target_id, info = random.choice(candidates)
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="❤️ Maʼqul", callback_data=f"like_{target_id}"),
            InlineKeyboardButton(text="👎 Keyingisi", callback_data="skip_profile")
        ]
    ])
    text = (
        f"👤 **Ism:** {info['name']}\n"
        f"🎂 **Yosh:** {info['age']}\n"
        f"📍 **Manzil:** {info['city']}\n\n"
        f"Ushbu inson sizga maʼqulmi?"
    )
    await message.answer(text, reply_markup=kb, parse_mode="Markdown")

@dp.callback_query(F.data == "skip_profile")
async def skip_profile(call: types.CallbackQuery):
    await call.message.delete()
    await show_next_profile(call.message, call.from_user.id)

@dp.callback_query(F.data.startswith("like_"))
async def like_profile(call: types.CallbackQuery):
    uid = call.from_user.id
    target_id = int(call.data.split("_")[1])

    if uid not in users_db or target_id not in users_db:
        await call.answer("Anketa topilmadi.")
        return

    likes_db.setdefault(uid, set()).add(target_id)
    await call.message.delete()

    if uid in likes_db.get(target_id, set()):
        pair_key = tuple(sorted([uid, target_id]))
        confirm_db[pair_key] = set()

        me = users_db[uid]
        other = users_db[target_id]

        kb_for_me = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✅ Raqam almashishni tasdiqlayman", callback_data=f"confirm_{target_id}")]
        ])
        kb_for_other = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✅ Raqam almashishni tasdiqlayman", callback_data=f"confirm_{uid}")]
        ])

        await bot.send_message(
            uid,
            f"🎉 **Tabriklaymiz! Oʻzaro moslik (Match)!**\n\n"
            f"**{other['name']}** ({other['age']} yosh, {other['city']}) ham sizni maʼqul koʻrdi!\n"
            f"Telefon raqami va Telegram profilini almashish uchun tasdiqlang:",
            reply_markup=kb_for_me,
            parse_mode="Markdown"
        )
        await bot.send_message(
            target_id,
            f"🎉 **Tabriklaymiz! Oʻzaro moslik (Match)!**\n\n"
            f"**{me['name']}** ({me['age']} yosh, {me['city']}) ham sizni maʼqul koʻrdi!\n"
            f"Telefon raqami va Telegram profilini almashish uchun tasdiqlang:",
            reply_markup=kb_for_other,
            parse_mode="Markdown"
        )
    else:
        await call.answer("❤️ Yoqtirish yuborildi! Agar u ham sizni maʼqul koʻrsa, xabar beramiz.", show_alert=True)
        await show_next_profile(call.message, uid)

@dp.callback_query(F.data.startswith("confirm_"))
async def confirm_exchange(call: types.CallbackQuery):
    uid = call.from_user.id
    target_id = int(call.data.split("_")[1])
    pair_key = tuple(sorted([uid, target_id]))

    if pair_key not in confirm_db:
        await call.answer("Soʻrov muddati tugagan.")
        return

    confirm_db[pair_key].add(uid)
    await call.message.edit_reply_markup(reply_markup=None)

    if len(confirm_db[pair_key]) == 2:
        u1 = users_db[uid]
        u2 = users_db[target_id]

        link1 = f"@{u1['username']}" if u1['username'] else "Username yoʻq"
        link2 = f"@{u2['username']}" if u2['username'] else "Username yoʻq"

        await bot.send_message(
            uid,
            f"🔓 **Ikki tomonlama tasdiqlandi!**\n\n"
            f"👤 **Ism:** {u2['name']}\n"
            f"📞 **Telefon:** `{u2['phone']}`\n"
            f"💬 **Telegram:** {link2}\n\n"
            f"Endi bemalol bogʻlanishingiz mumkin!",
            reply_markup=main_menu, parse_mode="Markdown")
@dp.message(F.text == "💡 Sevgini topish tavsiyalari")
async def love_tips(message: types.Message, state: FSMContext):
await state.clear()
tavsiyalar = [
"1️⃣ Oʻzingizni boringizcha koʻrsating: Haqiqiy baxt sizni asl holingizda qabul qiladigan inson bilan quriladi.",
"2️⃣ Tinglashni oʻrganing: Suhbatdoshga chin dildan qiziqish bildirish iliq taassurot qoldiradi.",
"3️⃣ Shoshilmang: Munosabatlar asta-sekin ishonch ustiga quriladi."
]
await message.answer(f"💡 Tavsiya:\n\n{random.choice(tavsiyalar)}", reply_markup=main_menu, parse_mode="Markdown")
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
if name == "main":
asyncio.run(main())
Siz oldingi xabardagi kodning faqat yuqori yarmini yuboribsiz, pastki qismi qolib ketgan.
Quyida toʻliq, bitta yaxlit va boʻsh joylari (indentation) toʻgʻrilangan bot.py kodi berilgan — kod blokining oʻng yuqori burchagidagi nusxalash (Copy) tugmasini bosib, hammasini birdaniga koʻchiring:
python
import asyncio
import logging
import os
import random
from aiohttp import web
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton,
    InlineKeyboardMarkup, InlineKeyboardButton
)

# @BotFather dan olingan tokenni shu yerga qo'ying
TOKEN = "SIZNING_BOT_TOKENINGIZ"

logging.basicConfig(level=logging.INFO)
bot = Bot(token=TOKEN)
dp = Dispatcher()

users_db = {}
likes_db = {}
confirm_db = {}

main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="💑 Tanishuvlar (Juft topish)")],
        [KeyboardButton(text="❤️ Ismlar testi"), KeyboardButton(text="♈ Burjlar mosligi")],
        [KeyboardButton(text="💌 Kunlik bashorat"), KeyboardButton(text="💡 Sevgini topish tavsiyalari")]
    ],
    resize_keyboard=True
)

gender_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="👨 Yigit"), KeyboardButton(text="👩 Qiz")],
        [KeyboardButton(text="🔙 Orqaga")]
    ],
    resize_keyboard=True
)

phone_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📱 Telefon raqamni yuborish", request_contact=True)],
        [KeyboardButton(text="🔙 Orqaga")]
    ],
    resize_keyboard=True
)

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

class BotStates(StatesGroup):
    ism1 = State()
    ism2 = State()
    burj1 = State()
    burj2 = State()
    reg_gender = State()
    reg_name = State()
    reg_age = State()
    reg_city = State()
    reg_phone = State()

@dp.message(CommandStart())
async def start_cmd(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "❤️ **Sevgi testi va Tanishuvlar botiga xush kelibsiz!**\n\n"
        "Oʻz juftingizni topishingiz yoki sevgi testlaridan foydalanishingiz mumkin:",
        reply_markup=main_menu,
        parse_mode="Markdown"
    )

@dp.message(F.text == "🔙 Orqaga")
async def go_back(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("Asosiy menyuga qaytdingiz:", reply_markup=main_menu)

@dp.message(F.text == "💑 Tanishuvlar (Juft topish)")
async def dating_menu(message: types.Message, state: FSMContext):
    await state.clear()
    uid = message.from_user.id
    if uid not in users_db:
        await message.answer(
            "Tanishuvlarni boshlash uchun avval qisqa anketa toʻldiring.\n\n"
            "Jinsingizni tanlang:",
            reply_markup=gender_menu
        )
        await state.set_state(BotStates.reg_gender)
    else:
        await show_next_profile(message, uid)

@dp.message(BotStates.reg_gender)
async def reg_gender(message: types.Message, state: FSMContext):
    if message.text not in ["👨 Yigit", "👩 Qiz"]:
        await message.answer("Iltimos, tugmalardan birini tanlang:")
        return
    await state.update_data(gender=message.text)
    await message.answer("Ismingizni kiriting:", reply_markup=types.ReplyKeyboardRemove())
    await state.set_state(BotStates.reg_name)

@dp.message(BotStates.reg_name)
async def reg_name(message: types.Message, state: FSMContext):
    if not message.text:
        return
    await state.update_data(name=message.text.strip())
    await message.answer("Yoshingiz nechida? (faqat raqam yozing, masalan: 21):")
    await state.set_state(BotStates.reg_age)

@dp.message(BotStates.reg_age)
async def reg_age(message: types.Message, state: FSMContext):
    if not message.text or not message.text.isdigit():
        await message.answer("Iltimos, yoshingizni raqam bilan yozing:")
        return
    await state.update_data(age=message.text.strip())
    await message.answer("Qaysi shahar yoki viloyatdansiz?")
    await state.set_state(BotStates.reg_city)

@dp.message(BotStates.reg_city)
async def reg_city(message: types.Message, state: FSMContext):
    if not message.text:
        return
    await state.update_data(city=message.text.strip())
    await message.answer(
        "Telefon raqamingizni yuboring (u faqat siz tasdiqlagan insonga koʻrinadi):",
        reply_markup=phone_menu
    )
    await state.set_state(BotStates.reg_phone)

@dp.message(BotStates.reg_phone)
async def reg_phone(message: types.Message, state: FSMContext):
    phone = None
    if message.contact:
        phone = message.contact.phone_number
    elif message.text and len(message.text) >= 9:
        phone = message.text.strip()
    else:
        await message.answer("Iltimos, pastdagi **📱 Telefon raqamni yuborish** tugmasini bosing:", parse_mode="Markdown")
        return

    data = await state.get_data()
    uid = message.from_user.id
    users_db[uid] = {
        "gender": data["gender"],
        "name": data["name"],
        "age": data["age"],
        "city": data["city"],
        "phone": phone,
        "username": message.from_user.username
    }
    await state.clear()
    await message.answer("✅ Anketangiz saqlandi! Endi mos juftlarni koʻrishingiz mumkin.", reply_markup=main_menu)
    await show_next_profile(message, uid)

async def show_next_profile(message: types.Message, uid: int):
    me = users_db[uid]
    target_gender = "👩 Qiz" if me["gender"] == "👨 Yigit" else "👨 Yigit"
    liked = likes_db.get(uid, set())

    candidates = [
        (other_id, info) for other_id, info in users_db.items()
        if other_id != uid and info["gender"] == target_gender and other_id not in liked
    ]

    if not candidates:
        await message.answer(
            "😔 Hozircha yangi anketalar tugadi. Keyinroq qayta tekshirib koʻring!",
            reply_markup=main_menu
        )
        return

    target_id, info = random.choice(candidates)
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="❤️ Maʼqul", callback_data=f"like_{target_id}"),
            InlineKeyboardButton(text="👎 Keyingisi", callback_data="skip_profile")
        ]
    ])
    text = (
        f"👤 **Ism:** {info['name']}\n"
        f"🎂 **Yosh:** {info['age']}\n"
        f"📍 **Manzil:** {info['city']}\n\n"
        f"Ushbu inson sizga maʼqulmi?"
    )
    await message.answer(text, reply_markup=kb, parse_mode="Markdown")

@dp.callback_query(F.data == "skip_profile")
async def skip_profile(call: types.CallbackQuery):
    await call.message.delete()
    await show_next_profile(call.message, call.from_user.id)

@dp.callback_query(F.data.startswith("like_"))
async def like_profile(call: types.CallbackQuery):
    uid = call.from_user.id
    target_id = int(call.data.split("_")[1])

    if uid not in users_db or target_id not in users_db:
        await call.answer("Anketa topilmadi.")
        return

    likes_db.setdefault(uid, set()).add(target_id)
    await call.message.delete()

    if uid in likes_db.get(target_id, set()):
        pair_key = tuple(sorted([uid, target_id]))
        confirm_db[pair_key] = set()

        me = users_db[uid]
        other = users_db[target_id]

        kb_for_me = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✅ Raqam almashishni tasdiqlayman", callback_data=f"confirm_{target_id}")]
        ])
        kb_for_other = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✅ Raqam almashishni tasdiqlayman", callback_data=f"confirm_{uid}")]
        ])

        await bot.send_message(
            uid,
            f"🎉 **Tabriklaymiz! Oʻzaro moslik (Match)!**\n\n"
            f"**{other['name']}** ({other['age']} yosh, {other['city']}) ham sizni maʼqul koʻrdi!\n"
            f"Telefon raqami va Telegram profilini almashish uchun tasdiqlang:",
            reply_markup=kb_for_me,
            parse_mode="Markdown"
        )
        await bot.send_message(
            target_id,
            f"🎉 **Tabriklaymiz! Oʻzaro moslik (Match)!**\n\n"
            f"**{me['name']}** ({me['age']} yosh, {me['city']}) ham sizni maʼqul koʻrdi!\n"
            f"Telefon raqami va Telegram profilini almashish uchun tasdiqlang:",
            reply_markup=kb_for_other,
            parse_mode="Markdown"
        )
    else:
        await call.answer("❤️ Yoqtirish yuborildi! Agar u ham sizni maʼqul koʻrsa, xabar beramiz.", show_alert=True)
        await show_next_profile(call.message, uid)

@dp.callback_query(F.data.startswith("confirm_"))
async def confirm_exchange(call: types.CallbackQuery):
    uid = call.from_user.id
    target_id = int(call.data.split("_")[1])
    pair_key = tuple(sorted([uid, target_id]))

    if pair_key not in confirm_db:
        await call.answer("Soʻrov muddati tugagan.")
        return

    confirm_db[pair_key].add(uid)
    await call.message.edit_reply_markup(reply_markup=None)

    if len(confirm_db[pair_key]) == 2:
        u1 = users_db[uid]
        u2 = users_db[target_id]

        link1 = f"@{u1['username']}" if u1['username'] else "Username yoʻq"
        link2 = f"@{u2['username']}" if u2['username'] else "Username yoʻq"

        await bot.send_message(
            uid,
            f"🔓 **Ikki tomonlama tasdiqlandi!**\n\n"
            f"👤 **Ism:** {u2['name']}\n"
            f"📞 **Telefon:** `{u2['phone']}`\n"
            f"💬 **Telegram:** {link2}\n\n"
            f"Endi bemalol bogʻlanishingiz mumkin!",
Koddan ehtiyotkorlik bilan foydalaning.
parse_mode="Markdown"
)
await bot.send_message(
target_id,
f"🔓 Ikki tomonlama tasdiqlandi!\n\n"
f"👤 Ism: {u1['name']}\n"
f"📞 Telefon: {u1['phone']}\n"
f"💬 Telegram: {link1}\n\n"
f"Endi bemalol bogʻlanishingiz mumkin!",
parse_mode="Markdown"
)
else:
await call.message.answer("⏳ Sizning roziligingiz qabul qilindi. Ikkinchi tomon ham tasdiqlashini kuting...")
@dp.message(F.text == "❤️ Ismlar testi")
async def start_name_test(message: types.Message, state: FSMContext):
await state.clear()
await message.answer("Birinchi ismni kiriting:")
await state.set_state(BotStates.ism1)
@dp.message(BotStates.ism1)
async def get_ism1(message: types.Message, state: FSMContext):
if not message.text:
return
await state.update_data(ism1=message.text.strip())
await message.answer("Endi ikkinchi ismni kiriting:")
await state.set_state(BotStates.ism2)
@dp.message(BotStates.ism2)
async def get_ism2(message: types.Message, state: FSMContext):
if not message.text:
return
data = await state.get_data()
ism1 = data.get("ism1")
ism2 = message.text.strip()
combo = "".join(sorted([ism1.lower(), ism2.lower()]))
random.seed(combo)
foiz = random.randint(45, 100)
izoh = "🔥 Ajoyib juftlik!" if foiz >= 85 else "💖 Juda yaxshi moslik!"
await message.answer(
f"💞 Natija: {ism1} + {ism2} = {foiz}%\n{izoh}",
reply_markup=main_menu,
parse_mode="Markdown"
)
await state.clear()
@dp.message(F.text == "♈ Burjlar mosligi")
async def start_zodiac_test(message: types.Message, state: FSMContext):
await state.clear()
await message.answer("Oʻzingizning burjingizni tanlang:", reply_markup=burj_menu)
await state.set_state(BotStates.burj1)
@dp.message(BotStates.burj1)
async def get_burj1(message: types.Message, state: FSMContext):
if message.text not in burj_list:
return
await state.update_data(burj1=message.text)
await message.answer("Endi juftingizning burjini tanlang:", reply_markup=burj_menu)
await state.set_state(BotStates.burj2)
@dp.message(BotStates.burj2)
async def get_burj2(message: types.Message, state: FSMContext):
if message.text not in burj_list:
return
data = await state.get_data()
b1, b2 = data.get("burj1"), message.text
random.seed("".join(sorted([b1, b2])))
foiz = random.randint(55, 99)
await message.answer(
f"✨ Burjlar mosligi: {b1} + {b2} = {foiz}%",
reply_markup=main_menu,
parse_mode="Markdown"
)
await state.clear()
@dp.message(F.text == "💌 Kunlik bashorat")
async def daily_love(message: types.Message, state: FSMContext):
await state.clear()
bashoratlar = [
"🌹 Bugun sizni kutilmagan yoqimli xabar yoki uchrashuv kutmoqda!",
"💌 Yaqin insoningizga iliq soʻz aytish uchun eng yaxshi kun.",
"✨ Yangi tanishuvlar ehtimoli yuqori, ochiqkoʻngil boʻling.",
"💖 Bugun his-tuygʻularingizni yashirmang, rostgoʻylik omad keltiradi."
]
await message.answer(f"🔮 Bugungi bashorat:\n\n{random.choice(bashoratlar)}", reply_markup=main_menu, parse_mode="Markdown")
@dp.message(F.text == "💡 Sevgini topish tavsiyalari")
async def love_tips(message: types.Message, state: FSMContext):
await state.clear()
tavsiyalar = [
"1️⃣ Oʻzingizni boringizcha koʻrsating: Haqiqiy baxt sizni asl holingizda qabul qiladigan inson bilan quriladi.",
"2️⃣ Tinglashni oʻrganing: Suhbatdoshga chin dildan qiziqish bildirish iliq taassurot qoldiradi.",
"3️⃣ Shoshilmang: Munosabatlar asta-sekin ishonch ustiga quriladi."
]
await message.answer(f"💡 Tavsiya:\n\n{random.choice(tavsiyalar)}", reply_markup=main_menu, parse_mode="Markdown")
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
if name == "main":
asyncio.run(main())

### Muhim eslatma:
1. Kod oxiri **`asyncio.run(main())`** bilan tugashiga eʼtibor bering.
2. `TOKEN = "SIZNING_BOT_TOKENINGIZ"` qismiga oʻz tokeningizni qoʻying.
3. GitHub'da **Commit changes** ni bosing va 1–2 daqiqadan soʻng Telegramda `/start` yuboring.

<FollowUp>
Kodni toʻliq joylab saqlaganingizdan soʻng **Telegramda bot ishlagan-ishlamaganini** ayting yoki **Render logidan skrinshot** yuboring.
</FollowUp>
