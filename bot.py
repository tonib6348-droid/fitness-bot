import logging
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ConversationHandler, filters
from config import BOT_TOKEN
from handlers.start import start, receive_name, receive_goal, receive_limits, cancel, NAME, GOAL, LIMITS
from handlers.chat import handle_chat
from handlers.commands import plan, nutrition, progress, profile

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    conv = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_name)],
            GOAL: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_goal)],
            LIMITS: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_limits)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(conv)
    app.add_handler(CommandHandler("plan", plan))
    app.add_handler(CommandHandler("nutrition", nutrition))
    app.add_handler(CommandHandler("progress", progress))
    app.add_handler(CommandHandler("profile", profile))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_chat))

    app.run_polling()


if __name__ == "__main__":
    main()
