from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import ContextTypes, ConversationHandler
from ai import insert_lightrag, ask_ai

NAME, GOAL, LIMITS = range(3)

GOALS_KEYBOARD = ReplyKeyboardMarkup(
    [["Похудение", "Набор массы", "Тонус и здоровье"]],
    one_time_keyboard=True,
    resize_keyboard=True,
)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text(
        "Привет! Я Алекс, твой персональный фитнес-тренер. 💪\n\n"
        "Помогаю с тренировками, питанием и достижением целей. "
        "Составлю программу под тебя и буду на связи каждый день.\n\n"
        "Давай создадим твой профиль. Как тебя зовут?",
        reply_markup=ReplyKeyboardRemove(),
    )
    return NAME


def _looks_like_name(text: str) -> bool:
    text = text.strip()
    if len(text) > 30:
        return False
    if "?" in text or len(text.split()) > 4:
        return False
    return True


async def receive_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()

    if not _looks_like_name(text):
        # User asked a question instead of giving name — answer it, then re-ask
        answer = await ask_ai(
            text,
            system=(
                "Ты персональный фитнес-тренер Алекс, живой человек с 8 годами опыта. "
                "НИКОГДА не упоминай что ты ИИ, бот или языковая модель. "
                "Ответь коротко и по делу на вопрос клиента."
            ),
            user_id=update.effective_user.id,
        )
        await update.message.reply_text(
            f"{answer}\n\nКстати, я ещё не знаю твоего имени — как тебя зовут?"
        )
        return NAME

    context.user_data["name"] = text
    await update.message.reply_text(
        f"Отлично, {context.user_data['name']}! Какая твоя цель?",
        reply_markup=GOALS_KEYBOARD,
    )
    return GOAL


async def receive_goal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["goal"] = update.message.text.strip()
    await update.message.reply_text(
        "Есть ли травмы или ограничения, которые нужно учитывать?\n"
        "(Напиши 'нет' если всё в порядке)",
        reply_markup=ReplyKeyboardRemove(),
    )
    return LIMITS


async def receive_limits(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["limits"] = update.message.text.strip()
    user_id = update.effective_user.id

    profile = context.user_data.copy()
    profile_str = (
        f"Профиль клиента: имя={profile.get('name')}, "
        f"цель={profile.get('goal')}, "
        f"ограничения={profile.get('limits')}"
    )
    await insert_lightrag(profile_str, user_id)

    await update.message.reply_text(
        f"Готово, {profile.get('name')}! Профиль сохранён.\n\n"
        "Доступные команды:\n"
        "/plan — программа тренировок на неделю\n"
        "/nutrition — план питания на день\n"
        "/progress — записать прогресс\n"
        "/profile — показать профиль\n\n"
        "Или просто пиши — отвечу на любой вопрос по фитнесу! 💪"
    )
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Заполнение профиля отменено. Напиши /start чтобы начать заново.",
        reply_markup=ReplyKeyboardRemove(),
    )
    return ConversationHandler.END
