
from telegram import Update
from telegram.ext import ContextTypes

from data_loader import load_portfolio


async def skills_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    portfolio = load_portfolio()
    skills = portfolio["skills"]

    message = "💻 MY TECHNICAL SKILLS\n\n"

    for category, items in skills.items():

        message += f"🔹 {category}\n"

        for skill in items:
            message += f"   • {skill}\n"

        message += "\n"

    await update.message.reply_text(message)
