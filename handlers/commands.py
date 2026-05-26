from telegram import Update
from telegram.ext import ContextTypes
from ai import ask_ai, insert_lightrag
from config import ALLOWED_USER_IDS


def _check_access(user_id: int) -> bool:
    return not ALLOWED_USER_IDS or user_id in ALLOWED_USER_IDS


async def plan(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not _check_access(user_id):
        return
    msg = await update.message.reply_text("⏳ Составляю план тренировок...")
    response = await ask_ai(
        "Составь детальную программу тренировок на неделю с учётом моей цели и ограничений.",
        system="Ты фитнес-тренер. Составь конкретный недельный план тренировок: день, упражнения, подходы, повторения. Учитывай профиль клиента.",
        user_id=user_id,
    )
    await msg.edit_text(response)
    await insert_lightrag(f"Выдан план тренировок: {response[:500]}", user_id)


async def nutrition(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not _check_access(user_id):
        return
    msg = await update.message.reply_text("⏳ Составляю план питания...")
    response = await ask_ai(
        "Составь план питания на день: завтрак, обед, ужин, перекусы с примерными КБЖУ.",
        system="Ты фитнес-тренер и нутрициолог. Составь конкретный план питания на день, учитывая цель клиента. Укажи КБЖУ для каждого приёма.",
        user_id=user_id,
    )
    await msg.edit_text(response)
    await insert_lightrag(f"Выдан план питания: {response[:500]}", user_id)


async def progress(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not _check_access(user_id):
        return

    if not context.args:
        await update.message.reply_text(
            "Запиши прогресс:\n"
            "/progress <данные>\n\n"
            "Примеры:\n"
            "• /progress вес 74кг, чувствую себя отлично\n"
            "• /progress сделал 3 тренировки за неделю"
        )
        return

    progress_text = " ".join(context.args)
    await insert_lightrag(f"Прогресс клиента: {progress_text}", user_id)

    response = await ask_ai(
        f"Клиент записал прогресс: {progress_text}. Дай короткую мотивирующую обратную связь.",
        user_id=user_id,
    )
    await update.message.reply_text(f"✅ Прогресс записан!\n\n{response}")


async def profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not _check_access(user_id):
        return
    msg = await update.message.reply_text("⏳ Загружаю профиль...")
    response = await ask_ai(
        "Покажи мой профиль: имя, цель, ограничения и последний записанный прогресс.",
        system="На основе контекста клиента выведи его профиль в структурированном виде.",
        user_id=user_id,
    )
    await msg.edit_text(response)
