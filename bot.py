import os
import json
import logging
from telegram import Update, KeyboardButton, ReplyKeyboardMarkup, WebAppInfo
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

logging.basicConfig(level=logging.INFO)

# Maxfiy qiymatlar muhit o'zgaruvchisidan olinadi (kodga yozmang!)
TOKEN = os.environ["BOT_TOKEN"]
ADMIN_ID = int(os.environ["ADMIN_ID"])
SHOP_URL = os.environ["SHOP_URL"]  # https://... saytingiz manzili


async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    # Mini App'dan buyurtma qaytishi uchun aynan klaviatura tugmasi kerak
    kb = ReplyKeyboardMarkup(
        [[KeyboardButton("🛒 Do‘kon", web_app=WebAppInfo(url=SHOP_URL))]],
        resize_keyboard=True,
    )
    await update.message.reply_text(
        "IronFuel sport oziq-ovqatlari do‘koniga xush kelibsiz! "
        "Pastdagi «Do‘kon» tugmasini bosing.",
        reply_markup=kb,
    )


async def order(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    msg = update.effective_message
    try:
        d = json.loads(msg.web_app_data.data)
    except Exception:
        await msg.reply_text("Buyurtmani o‘qib bo‘lmadi, qaytadan urinib ko‘ring.")
        return

    user = update.effective_user
    lines = [
        f"{i}. {it['name']} × {it['qty']} = {it['qty'] * it['price']:,} so‘m".replace(",", " ")
        for i, it in enumerate(d.get("items", []), 1)
    ]
    text = (
        "🆕 YANGI BUYURTMA\n\n"
        + "\n".join(lines)
        + f"\n\nJami: {d.get('total', 0):,} so‘m".replace(",", " ")
        + f"\n\n👤 {d.get('name')}\n📞 {d.get('phone')}\n📍 {d.get('address')}"
        + f"\n\nTelegram: {user.full_name}"
        + (f" (@{user.username})" if user.username else "")
        + f" | id {user.id}"
    )
    await ctx.bot.send_message(ADMIN_ID, text)
    await msg.reply_text("Rahmat! Buyurtmangiz qabul qilindi. Tez orada siz bilan bog‘lanamiz.")


def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.StatusUpdate.WEB_APP_DATA, order))
    app.run_polling()


if __name__ == "__main__":
    main()
