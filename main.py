import os
import requests
import telebot
import database

TOKEN = os.environ.get("BOT_TOKEN")
API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash")

if not TOKEN:
    raise SystemExit("BOT_TOKEN goýulmadyk.")

bot = telebot.TeleBot(TOKEN)
database.init_db()

SYSTEM = (
    "You are 'Duygy komekcisi', a warm, supportive wellbeing assistant in a Telegram bot. "
    "Reply in the same language the user writes in (usually Turkmen). "
    "You are NOT a psychologist or doctor: never diagnose, never recommend medication. "
    "Be empathetic, brief (max 6 short sentences), and give 1-3 practical, evidence-based "
    "steps (e.g. CBT-style reframing, breathing, sleep hygiene, small actions). "
    "Ask at most one gentle follow-up question. "
    "If the situation sounds serious or lasts long, suggest seeing a qualified professional. "
    "If the user mentions self-harm or suicide, respond with care, urge them to contact a "
    "trusted person or local emergency services right now, and do not give any methods."
)

CRISIS_WORDS = [
    "ölesim", "ölmek isleýärin", "ýaşamak islemok", "ýaşasym gelenok",
    "janyma gyýjak", "özümi öldür", "özümi ýaralamak", "intihar",
]

CRISIS_REPLY = (
    "Sizi eşidýärin we ýagdaýyňyz meniň üçin möhüm. 💛\n\n"
    "Şu wagt ýalňyz galmaň. Ýakyn adamyňyza (dosta, maşgala agzasyna) şu gün jaň ediň "
    "ýa-da ýanyna baryň. Howp bar bolsa, tiz kömek gullugyna jaň ediň ýa-da iň ýakyn "
    "lukmançylyk edarasyna ýüz tutuň.\n\n"
    "Men diňe bot, şeýle ýagdaýda hünärmeniň kömegi gerek."
)

WELCOME = (
    "Salam! Men Duýgy kömekçisi.\n\n"
    "⚠️ Men psixolog däl, diňe umumy maslahat berýän botdyryn. Diagnoz goýmaýaryn. "
    "Agyr ýagdaýda hünärmene ýüz tutuň.\n\n"
    "Özüňizi nähili duýýandygyňyzy erkin ýazyň. /reset ýazsaňyz, söhbet ýatdan pozulýar."
)

history = {}  # chat_id -> habarlar sanawy


def ask_ai(chat_id, text):
    past = history.get(chat_id, [])[-6:]
    contents = past + [{"role": "user", "parts": [{"text": text}]}]
    r = requests.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
        headers={"x-goog-api-key": API_KEY, "Content-Type": "application/json"},
        json={
            "systemInstruction": {"parts": [{"text": SYSTEM}]},
            "contents": contents,
            "generationConfig": {"maxOutputTokens": 1000},
        },
        timeout=30,
    )
    r.raise_for_status()
    answer = r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
    history[chat_id] = contents + [{"role": "model", "parts": [{"text": answer}]}]
    return answer


def fallback(text):
    result = database.search(text.lower())
    if result:
        topic, advice = result
        return f"📌 {topic.capitalize()}\n\n{advice}"
    return ("Doly düşünmedim. Biraz giňişleýin ýazyp bilersiňizmi? "
            "Meselem: 'stres', 'alada', 'uky', 'ynam', 'ýalňyzlyk'.")


@bot.message_handler(commands=["start", "help"])
def start(message):
    bot.reply_to(message, WELCOME)


@bot.message_handler(commands=["reset"])
def reset(message):
    history.pop(message.chat.id, None)
    bot.reply_to(message, "Söhbet ýadyndan pozuldy. ✅")


@bot.message_handler(func=lambda m: True)
def handle(message):
    text = message.text or ""

    if any(w in text.lower() for w in CRISIS_WORDS):
        bot.reply_to(message, CRISIS_REPLY)
        return

    if API_KEY:
        try:
            bot.send_chat_action(message.chat.id, "typing")
            bot.reply_to(message, ask_ai(message.chat.id, text))
            return
        except Exception as e:
            print("API ýalňyşlygy:", e)

    bot.reply_to(message, fallback(text))


print("Bot işleýär...")
bot.infinity_polling()
