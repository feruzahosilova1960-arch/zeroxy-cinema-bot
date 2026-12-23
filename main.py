import os
import json
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, ContextTypes, filters
)

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
CHANNEL = os.getenv("CHANNEL", "@ZeroxyTV")

movies = {}

def save_movies():
    with open("movies.json", "w") as f:
        json.dump(movies, f)

def load_movies():
    global movies
    try:
        with open("movies.json", "r") as f:
            movies = json.load(f)
    except:
        movies = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    try:
        member = await context.bot.get_chat_member(CHANNEL, user.id)
        if member.status not in ["member", "administrator", "creator"]:
            keyboard = [[InlineKeyboardButton(
                "📢 Kanalga obuna bo‘lish",
                url=f"https://t.me/{CHANNEL.replace('@', '')}"
            )], [InlineKeyboardButton(
                "✅ Tekshirish", callback_data="check"
            )]]
            await update.message.reply_text(
                "Botdan foydalanish uchun kanalga obuna bo‘ling.",
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
            return
    except:
        await update.message.reply_text("Kanal sozlamalarini tekshiring.")
        return

    await update.message.reply_text(
        "🎬 Zeroxy Cinema Botga xush kelibsiz!\n\n"
        "🔎 Kino kodini yuboring."
    )

async def check(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await start(update, context)

async def admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    await update.message.reply_text(
        "👨‍💻 ADMIN PANEL\n\n"
        "/add - Kino qo‘shish\n"
        "/stats - Kinolar soni"
    )

async def add(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    if not context.args:
        await update.message.reply_text(
            "Foydalanish: /add KINO_KODI"
        )
        return

    context.user_data["add_code"] = context.args[0]
    await update.message.reply_text(
        "Endi kino videosini yuboring."
    )

async def video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    code = context.user_data.get("add_code")
    if not code:
        return

    movies[code] = update.message.video.file_id
    save_movies()
    context.user_data.pop("add_code", None)

    await update.message.reply_text(
        f"✅ Kino saqlandi!\nKodi: {code}"
    )

async def search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    code = update.message.text.strip()

    if code in movies:
        await update.message.reply_video(
            movies[code],
            caption="🎬 Zeroxy Cinema"
        )
    else:
        await update.message.reply_text(
            "❌ Bunday kino kodi topilmadi."
        )

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    await update.message.reply_text(
        f"🎬 Bazadagi kinolar: {len(movies)}"
    )

def main():
    load_movies()

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("admin", admin))
    app.add_handler(CommandHandler("add", add))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CallbackQueryHandler(check, pattern="^check$"))
    app.add_handler(MessageHandler(filters.VIDEO, video))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, search))

    app.run_polling()

if __name__ == "__main__":
    main()
