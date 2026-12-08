import asyncio, os, random
from aiohttp import web
from google import genai
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

BOT_TOKEN = "9231479426:AAEEJQUg8EYQjjnMHPnXBOpTtxaIqqdcgTg"
GEMINI_KEY = "AQ.Ab8RN6LDMWbe-lhg9fxDcpubrxYq_Q4b0aBnjhgSnjtP1jnMtQ"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
ai_client = genai.Client(api_key=GEMINI_KEY)
users, likes, conf = {}, {}, {}

main_kb = ReplyKeyboardMarkup(keyboard=[
    [KeyboardButton(text="💑 Tanishuvlar (Juft topish)"), KeyboardButton(text="🤖 AI bilan sevgi suhbati")],
    [KeyboardButton(text="❤️ Ismlar testi"), KeyboardButton(text="♈ Burjlar mosligi")]
], resize_keyboard=True)

back_kb = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="🔙 Orqaga")]], resize_keyboard=True)
gen_kb = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="👨 Yigit"), KeyboardButton(text="👩 Qiz")], [KeyboardButton(text="🔙 Orqaga")]], resize_keyboard=True)
ph_kb = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="📱 Raqamni yuborish", request_contact=True)], [KeyboardButton(text="🔙 Orqaga")]], resize_keyboard=True)

burjlar = ["♈ Qoʻy", "♉ Buzoq", "♊ Egizaklar", "♋ Qisqichbaqa", "♌ Arslon", "♍ Parizod", "♎ Tarozi", "♏ Chayon", "♐ Oʻqotar", "♑ Togʻ echkisi", "♒ Qovgʻa", "♓ Baliq"]
burj_kb = ReplyKeyboardMarkup(keyboard=[
    [KeyboardButton(text="♈ Qoʻy"), KeyboardButton(text="♉ Buzoq"), KeyboardButton(text="♊ Egizaklar")],
    [KeyboardButton(text="♋ Qisqichbaqa"), KeyboardButton(text="♌ Arslon"), KeyboardButton(text="♍ Parizod")],
    [KeyboardButton(text="♎ Tarozi"), KeyboardButton(text="♏ Chayon"), KeyboardButton(text="♐ Oʻqotar")],
    [KeyboardButton(text="♑ Togʻ echkisi"), KeyboardButton(text="♒ Qovgʻa"), KeyboardButton(text="♓ Baliq")],
    [KeyboardButton(text="🔙 Orqaga")]
], resize_keyboard=True)

class St(StatesGroup):
    i1, i2, b1, b2, gen, name, age, city, ph, ai_chat = State(), State(), State(), State(), State(), State(), State(), State(), State(), State()

@dp.message(CommandStart())
async def cmd_start(m: types.Message, state: FSMContext):
    await state.clear()
    await m.answer("❤️ **Sevgi testi, Tanishuvlar va AI maslahatchi botiga xush kelibsiz!**", reply_markup=main_kb, parse_mode="Markdown")

@dp.message(F.text == "🔙 Orqaga")
async def cmd_back(m: types.Message, state: FSMContext):
    await state.clear()
    await m.answer("Asosiy menyu:", reply_markup=main_kb)

# 1. AI BILAN SEVGI SUHBATI
@dp.message(F.text == "🤖 AI bilan sevgi suhbati")
async def ai_start(m: types.Message, state: FSMContext):
    await state.clear()
    await m.answer("🤖 **AI Sevgi Maslahatchisi ishga tushdi!**\n\nSevgi, munosabatlar yoki tanishuv haqida istagan savolingizni yozing (chiqish uchun **🔙 Orqaga** bosing):", reply_markup=back_kb, parse_mode="Markdown")
    await state.set_state(St.ai_chat)

@dp.message(St.ai_chat)
async def ai_talk(m: types.Message, state: FSMContext):
    if not m.text: return
    wait = await m.answer("💭 Oʻylayapman...")
    try:
        prompt = f"Sen samimiy oʻzbek tilida gaplashadigan sevgi va munosabatlar psixologisan. Foydalanuvchiga iliq, tushunarli va qisqa maslahat ber. Savol: {m.text}"
        res = ai_client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
        await wait.edit_text(res.text)
    except Exception:
        await wait.edit_text("❌ AI bilan bogʻlanishda xatolik yuz berdi. API kalitni tekshiring yoki qayta urinib koʻring.")

# 2. TANISHUVLAR VA RAQAM ALMASHISH
@dp.message(F.text == "💑 Tanishuvlar (Juft topish)")
async def dating(m: types.Message, state: FSMContext):
    await state.clear()
    if m.from_user.id not in users:
        await m.answer("Jinsingizni tanlang:", reply_markup=gen_kb)
        await state.set_state(St.gen)
    else:
        await show_next(m, m.from_user.id)

@dp.message(St.gen)
async def s_gen(m: types.Message, state: FSMContext):
    if m.text not in ["👨 Yigit", "👩 Qiz"]: return
    await state.update_data(gen=m.text)
    await m.answer("Ismingizni kiriting:", reply_markup=types.ReplyKeyboardRemove())
    await state.set_state(St.name)

@dp.message(St.name)
async def s_name(m: types.Message, state: FSMContext):
    if not m.text: return
    await state.update_data(name=m.text.strip())
    await m.answer("Yoshingiz nechida? (raqam yozing):")
    await state.set_state(St.age)

@dp.message(St.age)
async def s_age(m: types.Message, state: FSMContext):
    if not m.text or not m.text.isdigit(): return
    await state.update_data(age=m.text.strip())
    await m.answer("Qaysi shahar/viloyatdansiz?")
    await state.set_state(St.city)

@dp.message(St.city)
async def s_city(m: types.Message, state: FSMContext):
    if not m.text: return
    await state.update_data(city=m.text.strip())
    await m.answer("Raqamingizni yuboring (faqat siz tasdiqlagan insonga koʻrinadi):", reply_markup=ph_kb)
    await state.set_state(St.ph)

@dp.message(St.ph)
async def s_ph(m: types.Message, state: FSMContext):
    ph = m.contact.phone_number if m.contact else (m.text.strip() if m.text and len(m.text) >= 9 else None)
    if not ph: return await m.answer("Pastdagi tugma orqali raqam yuboring:")
    d = await state.get_data()
    users[m.from_user.id] = {"gen": d["gen"], "name": d["name"], "age": d["age"], "city": d["city"], "ph": ph, "u": m.from_user.username}
    await state.clear()
    await m.answer("✅ Anketa saqlandi!", reply_markup=main_kb)
    await show_next(m, m.from_user.id)

async def show_next(m: types.Message, uid: int):
    me = users[uid]
    tg = "👩 Qiz" if me["gen"] == "👨 Yigit" else "👨 Yigit"
    cands = [(oid, inf) for oid, inf in users.items() if oid != uid and inf["gen"] == tg and oid not in likes.get(uid, set())]
    if not cands: return await m.answer("😔 Hozircha yangi anketalar yoʻq. Keyinroq tekshiring!", reply_markup=main_kb)
    tid, inf = random.choice(cands)
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="❤️ Maʼqul", callback_data=f"l_{tid}"), InlineKeyboardButton(text="👎 Keyingisi", callback_data="skip")]])
    await m.answer(f"👤 **Ism:** {inf['name']}\n🎂 **Yosh:** {inf['age']}\n📍 **Manzil:** {inf['city']}\n\nMaʼqulmi?", reply_markup=kb, parse_mode="Markdown")

@dp.callback_query(F.data == "skip")
async def cb_skip(c: types.CallbackQuery):
    await c.message.delete()
    await show_next(c.message, c.from_user.id)

@dp.callback_query(F.data.startswith("l_"))
async def cb_like(c: types.CallbackQuery):
    uid, tid = c.from_user.id, int(c.data.split("_")[1])
    if uid not in users or tid not in users: return
    likes.setdefault(uid, set()).add(tid)
    await c.message.delete()
    if uid in likes.get(tid, set()):
        pk = tuple(sorted([uid, tid]))
        conf[pk] = set()
        me, oth = users[uid], users[tid]
        k1 = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="✅ Raqam almashishni tasdiqlayman", callback_data=f"c_{tid}")]])
        k2 = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="✅ Raqam almashishni tasdiqlayman", callback_data=f"c_{uid}")]])
        await bot.send_message(uid, f"🎉 **Oʻzaro moslik!** **{oth['name']}** ({oth['age']} yosh) ham sizni maʼqul koʻrdi! Tasdiqlang:", reply_markup=k1, parse_mode="Markdown")
        await bot.send_message(tid, f"🎉 **Oʻzaro moslik!** **{me['name']}** ({me['age']} yosh) ham sizni maʼqul koʻrdi! Tasdiqlang:", reply_markup=k2, parse_mode="Markdown")
    else:
        await c.answer("❤️ Yoqtirish yuborildi!", show_alert=True)
        await show_next(c.message, uid)

@dp.callback_query(F.data.startswith("c_"))
async def cb_conf(c: types.CallbackQuery):
    uid, tid = c.from_user.id, int(c.data.split("_")[1])
    pk = tuple(sorted([uid, tid]))
    if pk not in conf: return
    conf[pk].add(uid)
    await c.message.edit_reply_markup(reply_markup=None)
    if len(conf[pk]) == 2:
        u1, u2 = users[uid], users[tid]
        l1 = f"@{u1['u']}" if u1['u'] else "Username yoʻq"
        l2 = f"@{u2['u']}" if u2['u'] else "Username yoʻq"
        await bot.send_message(uid, f"🔓 **Tasdiqlandi!**\n👤 {u2['name']}\n📞 `{u2['ph']}`\n💬 {l2}", parse_mode="Markdown")
        await bot.send_message(tid, f"🔓 **Tasdiqlandi!**\n👤 {u1['name']}\n📞 `{u1['ph']}`\n💬 {l1}", parse_mode="Markdown")
    else:
        await c.message.answer("⏳ Tasdiqlandi! Ikkinchi tomon javobini kuting...")

# 3. ISMLAR TESTI VA BURJLAR MOSLIGI
@dp.message(F.text == "❤️ Ismlar testi")
async def t_ism(m: types.Message, state: FSMContext):
    await state.clear()
    await m.answer("Birinchi ismni kiriting:")
    await state.set_state(St.i1)

@dp.message(St.i1)
async def t_i1(m: types.Message, state: FSMContext):
    if not m.text: return
    await state.update_data(i1=m.text.strip())
    await m.answer("Ikkinchi ismni kiriting:")
    await state.set_state(St.i2)

@dp.message(St.i2)
async def t_i2(m: types.Message, state: FSMContext):
    if not m.text: return
    d = await state.get_data()
    random.seed("".join(sorted([d["i1"].lower(), m.text.strip().lower()])))
    await m.answer(f"💞 **Natija:** {d['i1']} + {m.text.strip()} = **{random.randint(45, 100)}%**", reply_markup=main_kb, parse_mode="Markdown")
    await state.clear()

@dp.message(F.text == "♈ Burjlar mosligi")
async def t_burj(m: types.Message, state: FSMContext):
    await state.clear()
    await m.answer("Oʻz burjingizni tanlang:", reply_markup=burj_kb)
    await state.set_state(St.b1)

@dp.message(St.b1)
async def t_b1(m: types.Message, state: FSMContext):
    if m.text not in burjlar: return
    await state.update_data(b1=m.text)
    await m.answer("Juftingiz burjini tanlang:", reply_markup=burj_kb)
    await state.set_state(St.b2)

@dp.message(St.b2)
async def t_b2(m: types.Message, state: FSMContext):
    if m.text not in burjlar: return
    d = await state.get_data()
    
