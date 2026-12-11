
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from data_loader import load_portfolio


async def projects_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    portfolio = load_portfolio()
    projects = portfolio.get("projects", [])

    if not projects:
        await update.message.reply_text(
            "No projects have been added yet."
        )
        return

    for project in projects:

        technologies = ", ".join(
            project.get("technologies", [])
        )

        message = (
            f"🚀 <b>{project['name']}</b>\n\n"
            f"{project['description']}\n\n"
            f"<b>Technologies:</b>\n"
            f"{technologies}"
        )

        buttons = []

        github = project.get("github")
        demo = project.get("demo")

        if github:
            buttons.append(
                InlineKeyboardButton(
                    "GitHub Repository",
                    url=github
                )
            )

        if demo:
            buttons.append(
                InlineKeyboardButton(
                    "Live Demo",
                    url=demo
                )
            )

        keyboard = InlineKeyboardMarkup(
            [buttons]
        ) if buttons else None

        await update.message.reply_text(
            message,
            parse_mode="HTML",
            reply_markup=keyboard
        )
