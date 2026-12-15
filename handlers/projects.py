
from pathlib import Path
from html import escape

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)
from telegram.ext import ContextTypes

from data_loader import load_portfolio


# Project image paths are resolved from the main project folder.
BASE_DIR = Path(__file__).resolve().parent.parent


async def projects_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    portfolio = load_portfolio()
    projects = portfolio.get("projects", [])

    if not projects:
        await update.message.reply_text(
            "🚀 No projects have been added yet."
        )
        return

    await update.message.reply_text(
        "🚀 <b>My Projects</b>\n\n"
        "Here are some of the projects I have worked on:",
        parse_mode="HTML"
    )

    for project in projects:

        name = escape(str(project.get("name", "Untitled Project")))
        description = escape(
            str(project.get("description", "No description available."))
        )

        technologies = project.get("technologies", [])

        if isinstance(technologies, list):
            tech_text = ", ".join(
                escape(str(technology))
                for technology in technologies
            )
        else:
            tech_text = escape(str(technologies))

        message = (
            f"🚀 <b>{name}</b>\n\n"
            f"{description}\n\n"
            f"🛠 <b>Technologies:</b>\n{tech_text}"
        )

        status = project.get("status")

        if status:
            message += f"\n\n📌 <b>Status:</b> {escape(str(status))}"

        # Create buttons only when actual links exist.
        buttons = []

        github = project.get("github")
        demo = project.get("demo")

        if github:
            buttons.append(
                InlineKeyboardButton(
                    "💻 GitHub",
                    url=github
                )
            )

        if demo:
            buttons.append(
                InlineKeyboardButton(
                    "🌐 Live Demo",
                    url=demo
                )
            )

        keyboard = None

        if buttons:
            keyboard = InlineKeyboardMarkup([buttons])

        # Send the project image if one is available.
        image = project.get("image")

        if image:
            if image.startswith(("https://", "http://")):
                await update.message.reply_photo(
                    photo=image,
                    caption=message,
                    parse_mode="HTML",
                    reply_markup=keyboard
                )
                continue

            image_path = BASE_DIR / image

            if image_path.is_file():
                with image_path.open("rb") as photo:
                    await update.message.reply_photo(
                        photo=photo,
                        caption=message,
                        parse_mode="HTML",
                        reply_markup=keyboard
                    )
                continue

        # If there is no image, send a normal text message.
        await update.message.reply_text(
            message,
            parse_mode="HTML",
            reply_markup=keyboard
        )
