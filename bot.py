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
ai = genai.Client(api_key=GEMINI_KEY)
users, likes, conf = {}, {}, {}

main_kb = ReplyKeyboardMarkup(keyboard=[
    [KeyboardButton(text="💑 Tanishuvlar"), KeyboardButton(text="🤖 AI sevgi suhbati")],
    [KeyboardButton(text="❤️ Ismlar testi"), KeyboardButton(text="♈ Burjlar mosligi")]
], resize_keyboard=True)

back_kb = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="🔙 Orqaga")]], resize_keyboard=True)
gen_kb = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="👨 Yigit"), KeyboardButton(text="👩 Qiz")], [KeyboardButton(text="🔙 Orqaga")]], resize_keyboard=True)
ph_kb = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="📱 Raqam yuborish", request_contact=True)], [KeyboardButton(text="🔙 Orqaga")]], resize_keyboard=True)
burjlar = ["♈ Qoʻy", "♉ Buzoq", "♊ Egizaklar", "♋ Qisqichbaqa", "♌ Arslon", "♍ Parizod", "♎ Tarozi", "♏ Chayon", "♐ Oʻqotar", "♑ Togʻ echkisi", "♒ Qovgʻa", "♓ Baliq"]
burj_kb = ReplyKeyboardMarkup(keyboard=[
    [KeyboardButton(text="♈ Qoʻy"), KeyboardButton(text="♉ Buzoq"), KeyboardButton(text="♊ Egizaklar")],
    [KeyboardButton(text="♋ Qisqichbaqa"), KeyboardButton(text="♌ Arslon"), KeyboardButton(text="♍ Parizod")],
    [KeyboardButton(text="♎ Tarozi"), KeyboardButton(text="♏ Chayon"), KeyboardButton(text="♐ Oʻqotar")],
    [KeyboardButton(text="♑ Togʻ echkisi"), KeyboardButton(text="♒ Qovgʻa"), KeyboardButton(text="♓ Baliq")],
    [KeyboardButton(text="🔙 Orqaga")]
], resize_keyboard=True)

class St(StatesGroup):
    i1, i2, b1, b2, gen, name, age, city, ph, chat = State(), State(), State(), State(), State(), State(), State(), State(), State(), State()

@dp.message(CommandStart())
async def cmd_start(m: types.Message, state: FSMContext):
    await state.clear()
    await m.answer("❤️ **Sevgi testi, Tanishuvlar va AI botiga xush kelibsiz!**", reply_markup=main_kb, parse_mode="Markdown")

@dp.message(F.text == "🔙 Orqaga")
async def cmd_back(m: types.Message, state: FSMContext):
    await state.clear()
    await m.answer("Asosiy menyu:", reply_markup=main_kb)

@dp.message(F.text == "🤖 AI sevgi suhbati")
async def ai_start(m: types.Message, state: FSMContext):
    await state.clear()
    await m.answer("🤖 **AI Sevgi Maslahatchisi!** Savolingizni yozing:", reply_markup=back_kb, parse_mode="Markdown")
    await state.set_state(St.chat)

@dp.message(St.chat)
async def ai_talk(m: types.Message):
    if not m.text: return
    w = await m.answer("💭 Oʻylayapman...")
    try:
        res = ai.models.generate_content(model="gemini-2.5-flash", contents=f"Sen oʻzbek tilida gaplashadigan samimiy sevgi psixologisan. Qisqa maslahat ber: {m.text}")
        await w.edit_text(res.text)
    except Exception:
        await w.edit_text("❌ Xatolik. API kalitni tekshiring.")

@dp.message(F.text == "💑 Tanishuvlar")
async def dating(m: types.Message, state: FSMContext):
    await state.clear()
    if m.from_user.id not in users:
        await m.answer("Jinsingiz:", reply_markup=gen_kb)
        await state.set_state(St.gen)
    else:
        await show_next(m, m.from_user.id)

@dp.message(St.gen)
async def s_gen(m: types.Message, state: FSMContext):
    if m.text not in ["👨 Yigit", "👩 Qiz"]: return
    await state.update_data(gen=m.text)
    await m.answer("Ismingiz:", reply_markup=types.ReplyKeyboardRemove())
    await state.set_state(St.name)

@dp.message(St.name)
async def s_name(m: types.Message, state: FSMContext):
    if not m.text: return
    await state.update_data(name=m.text.strip())
    await m.answer("Yoshingiz (raqam):")
    await state.set_state(St.age)

@dp.message(St.age)
async def s_age(m: types.Message, state: FSMContext):
    if not m.text or not m.text.isdigit(): return
    await state.update_data(age=m.text.strip())
    await m.answer("Shahringiz:")
    await state.set_state(St.city)

@dp.message(St.city)
async def s_city(m: types.Message, state: FSMContext):
    if not m.text: return
    await state.update_data(city=m.text.strip())
    await m.answer("Raqamingizni yuboring:", reply_markup=ph_kb)
    await state.set_state(St.ph)

@dp.message(St.ph)
async def s_ph(m: types.Message, state: FSMContext):
    ph = m.contact.phone_number if m.contact else (m.text.strip() if m.text and len(m.text) >= 9 else None)
    if not ph: return await m.answer("Tugma orqali raqam yuboring:")
    d = await state.get_data()
    users[m.from_user.id] = {"gen": d["gen"], "name": d["name"], "age": d["age"], "city": d["city"], "ph": ph, "u": m.from_user.username}
    await state.clear()
    await m.answer("✅ Anketa saqlandi!", reply_markup=main_kb)
    await show_next(m, m.from_user.id)

async def show_next(m: types.Message, uid: int):
    me = users[uid]
    tg = "👩 Qiz" if me["gen"] == "👨 Yigit" else "👨 Yigit"
    cands = [(oid, inf) for oid, inf in users.items() if oid != uid and inf["gen"] == tg and oid not in likes.get(uid, set())]
    if not cands: return await m.answer("😔 Yangi anketalar yoʻq!", reply_markup=main_kb)
    tid, inf = random.choice(cands)
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="❤️ Maʼqul", callback_data=f"l_{tid}"), InlineKeyboardButton(text="👎 Keyingisi", callback_data="skip")]])
    await m.answer(f"👤 {inf['name']}, {inf['age']} yosh ({inf['city']})\nMaʼqulmi?", reply_markup=kb)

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
        k1 = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="✅ Raqam almashishni tasdiqlash", callback_data=f"c_{tid}")]])
        k2 = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="✅ Raqam almashishni tasdiqlash", callback_data=f"c_{uid}")]])
        await bot.send_message(uid, f"🎉 **Moslik!** {users[tid]['name']} ham sizni tanladi! Tasdiqlang:", reply_markup=k1, parse_mode="Markdown")
        await bot.send_message(tid, f"🎉 **Moslik!** {users[uid]['name']} ham sizni tanladi! Tasdiqlang:", reply_markup=k2, parse_mode="Markdown")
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
        await bot.send_message(uid, f"🔓 **Tasdiqlandi!**\n👤 {u2['name']}\n📞 `{u2['ph']}`\n💬 @{u2['u'] or 'yoʻq'}", parse_mode="Markdown")
        await bot.send_message(tid, f"🔓 **Tasdiqlandi!**\n👤 {u1['name']}\n📞 `{u1['ph']}`\n💬 @{u1['u'] or 'yoʻq'}", parse_mode="Markdown")
    else:
        await c.message.answer("⏳ Tasdiqlandi! Ikkinchi tomonni kuting...")

@dp.message(F.text == "❤️ Ismlar testi")
async def t_ism(m: types.Message, state: FSMContext):
    await state.clear()
    await m.answer("1-ism:")
    await state.set_state(St.i1)

@dp.message(St.i1)
async def t_i1(m: types.Message, state: FSMContext):
    if not m.text: return
    await state.update_data(i1=m.text.strip())
    await m.answer("2-ism:")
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
    await m.answer("Oʻz burjingiz:", reply_markup=burj_kb)
    await state.set_state(St.b1)

@dp.message(St.b1)
async def t_b1(m: types.Message, state: FSMContext):
    if m.text not in burjlar: return
    await state.update_data(b1=m.text)
    await m.answer("Juftingiz burji:", reply_markup=burj_kb)
    await state.set_state(St.b2)

@dp.message(St.b2)
async def t_b2(m: types.Message, state: FSMContext):
    if m.text not in burjlar: return
    d = await state.get_data()
    random.seed("".join(sorted([d["b1"], m.text])))
    await m.answer(f"✨ **Burjlar mosligi:** {d['b1']} + {m.text} = **{random.randint(55, 99)}%**", reply_markup=main_kb, parse_mode="Markdown")
    await state.clear()

async def handle(r): return web.Response(text="OK")
async def main():
    app = web.Application()
    app.router.add_get("/", handle)
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", int(os.environ.get("PORT", 8080))).start()
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
    
