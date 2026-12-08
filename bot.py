import os
import subprocess
import sys

# Kerakli kutubxonalarni avtomatik tekshirish va o'rnatish
for package, import_name in [
    ("google-genai", "google.genai"),
    ("pyTelegramBotAPI", "telebot"),
]:
    try:
        __import__(import_name)
    except ImportError:
        print(f"⏳ {package} o'rnatilmoqda, biroz kuting...")
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-U", package]
        )

import telebot
from google import genai

# =====================================================================
# 1. SHU IKKITA QATORGA O'Z KALITLARINGIZNI YOZING:
TELEGRAM_TOKEN = "9231479426:AAEEJQUg8EYQjjnMHPnXBOpTtxaIqqdcgTg"
GEMINI_API_KEY = "AQ.Ab8RN6KvaDOPWdnC4hBBXt5GXnV2WtGQnIOuDqEdNqNvJU_0WA"
# =====================================================================

bot = telebot.TeleBot(TELEGRAM_TOKEN)
client = genai.Client(api_key=GEMINI_API_KEY)

SYSTEM_PROMPT = (
    "Sen quvnoq, samimiy va biroz hazilkash AI suhbatdosh hamda 'Sevgi testi' mutaxassisisan. "
    "Agar foydalanuvchi ikkita ism yozsa (masalan: Ali va Vali yoki Ali + Laylo), "
    "ularning moslik foizini (0% dan 100% gacha) hisoblab, qiziqarli va yoqimli bashorat ber. "
    "Boshqa barcha savol va suhbatlarga o'zbek tilida chiroyli, qisqa va tushunarli javob qaytar."
)


@bot.message_handler(commands=["start", "help"])
def send_welcome(message):
    text = (
        "👋 Salom! Men **AI suhbatdosh** va **Sevgi testi** botiman!\n\n"
        "❤️ **Sevgi testini tekshirish uchun:** ikkita ism yozing (masalan: *Aziz va Madina*)\n"
        "💬 **Suhbatlashish uchun:** istalgan savolingizni yozib yuboring!"
    )
    bot.reply_to(message, text, parse_mode="Markdown")


@bot.message_handler(func=lambda message: True)
def handle_message(message):
    try:
        bot.send_chat_action(message.chat.id, "typing")

        interaction = client.interactions.create(
            model="gemini-4-hydrogen",
            input=f"{SYSTEM_PROMPT}\n\nFoydalanuvchi xabari: {message.text}",
        )

        bot.reply_to(message, interaction.output_text)

    except Exception as e:
        bot.reply_to(message, f"❌ Xatolik yuz berdi:\n{e}")


if __name__ == "__main__":
    print("✅ Bot muvaffaqiyatli ishga tushdi!")
    bot.infinity_polling(skip_pending=True)
    
