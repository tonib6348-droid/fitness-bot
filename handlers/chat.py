from telegram import Update
from telegram.ext import ContextTypes
from ai import ask_ai, insert_lightrag
from config import ALLOWED_USER_IDS


async def handle_chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if ALLOWED_USER_IDS and user_id not in ALLOWED_USER_IDS:
        await update.message.reply_text("⛔ Доступ запрещён.")
        return

    question = update.message.text
    msg = await update.message.reply_text("⏳ Думаю...")

    await insert_lightrag(f"Вопрос: {question}", user_id)
    response = await ask_ai(question, user_id=user_id)
    await insert_lightrag(f"Ответ тренера: {response}", user_id)

    await msg.edit_text(response)
