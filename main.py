import os
import telebot
import database

TOKEN = os.environ.get("BOT_TOKEN")
if not TOKEN:
    raise SystemExit("BOT_TOKEN goýulmadyk. Termux-da: export BOT_TOKEN='sizin_token'")

bot = telebot.TeleBot(TOKEN)
database.init_db()

# Krizis ýagdaýynyň açar sözleri
CRISIS_WORDS = [
    "ölesim", "ölmek isleýärin", "ýaşamak islemok", "ýaşasym gelenok",
    "janyma gyýjak", "özümi öldür", "özümi ýaralamak", "intihar",
]

CRISIS_REPLY = (
    "Sizi eşidýärin we ýagdaýyňyz meniň üçin möhüm. 💛\n\n"
    "Şu wagt ýalňyz galmaň. Haýsydyr ýakyn adamyňyza (dosta, maşgala agzasyna) "
    "şu gün jaň ediň ýa-da ýanyna baryň. Howp bar bolsa, tiz kömek gullugyna jaň ediň "
    "ýa-da iň ýakyn lukmançylyk edarasyna ýüz tutuň.\n\n"
    "Men diňe bot, şeýle ýagdaýda hünärmeniň kömegi gerek."
)

WELCOME = (
    "Salam! Men Duýgy kömekçisi.\n\n"
    "⚠️ Men psixolog däl, diňe umumy maslahat berýän botdyryn. "
    "Diagnoz goýmaýaryn. Agyr ýagdaýda hünärmene ýüz tutuň.\n\n"
    "Özüňizi nähili duýýandygyňyzy ýazyň (meselem: 'stres', 'alada', 'uky', 'ýalňyzlyk')."
)


@bot.message_handler(commands=["start", "help"])
def start(message):
    bot.reply_to(message, WELCOME)


@bot.message_handler(func=lambda m: True)
def handle(message):
    text = (message.text or "").lower()

    if any(w in text for w in CRISIS_WORDS):
        bot.reply_to(message, CRISIS_REPLY)
        return

    result = database.search(text)
    if result:
        topic, advice = result
        bot.reply_to(message, f"📌 {topic.capitalize()}\n\n{advice}")
    else:
        bot.reply_to(
            message,
            "Doly düşünmedim. Biraz giňişleýin ýazyp bilersiňizmi? "
            "Meselem: 'stres', 'alada', 'uky', 'ynam', 'ýalňyzlyk'.",
        )


print("Bot işleýär...")
bot.infinity_polling()
