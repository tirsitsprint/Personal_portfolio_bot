
from telegram import Update
from telegram.ext import ContextTypes

from handlers.menu import get_about_menu


async def about_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    message = (
        "👋 <b>Hey there! I'm Tirsit!</b>\n\n"

        "Software Engineering student, AI enthusiast, "
        "and someone who loves turning ideas into things "
        "that actually work.\n\n"

        "I don't just want to learn how technology works. "
        "I want to build with it, experiment, break things, "
        "and understand how to make them better. 🚀\n\n"

        "<b>✨ What gets me excited?</b>\n\n"

        "• 🤖 Exploring AI and Machine Learning.\n"
        "• 💻 Building software that solves real problems.\n"
        "• 🔐 Understanding cybersecurity.\n"
        "• 💡 Discovering new technologies and creative ideas.\n\n"

        "<b>🧩 A little about my journey</b>\n\n"

        "Currently studying Software Engineering at AASTU, "
        "learning through projects, experiments, teamwork, "
        "and continuous exploration.\n\n"

        "<b>🎯 What's next?</b>\n\n"

        "To grow into an engineer who doesn't just follow "
        "technology, but helps create what comes next.\n\n"

        "<b>Choose what you'd like to explore:</b>"
    )

    await update.message.reply_text(
        message,
        parse_mode="HTML",
        reply_markup=get_about_menu()
    )
