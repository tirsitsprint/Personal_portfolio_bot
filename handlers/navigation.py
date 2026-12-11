
from telegram import Update
from telegram.ext import ContextTypes

from config import ADMIN_ID

from handlers.about import about_handler
from handlers.skills import skills_handler
from handlers.about_sections import (
    developer_side_handler,
    ai_journey_handler,
    ideas_handler
)
from handlers.projects import projects_handler
from handlers.cv import cv_handler
from handlers.certificates import certificates_handler
from handlers.activities import activities_handler
from handlers.menu import get_main_menu

from handlers.contact import (
    contact_start,
    start_private_message,
    receive_contact_message,
    admin_reply_handler
)


async def navigation_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if not update.message or not update.message.text:
        return

    selected_option = update.message.text

    # Handle replies from the administrator first.
    if update.effective_user.id == ADMIN_ID:
        if update.message.reply_to_message:
            await admin_reply_handler(update, context)
            return

    # These are menu buttons, not private messages.
    menu_options = [
        "👤 About Me",
        "💻 Technical Skills",
        "🚀 Projects",
        "📄 My CV",
        "🏆 Certificates",
        "🌍 Activities",
        "✉️ Contact Me",
        "📬 Contact & Socials",
        "💬 Send a Private Message",
        "💻 My Developer Side",
        "🤖 My AI Journey",
        "💡 My Ideas",
        "⬅️ Back to Menu"
    ]

    # If someone is writing a private message, accept normal
    # text, but allow them to navigate away using menu buttons.
    if context.user_data.get("awaiting_contact_message"):
        if selected_option not in menu_options:
            await receive_contact_message(update, context)
            return

        context.user_data["awaiting_contact_message"] = False

    # Main navigation
    if selected_option == "👤 About Me":
        await about_handler(update, context)

    elif selected_option == "💻 Technical Skills":
        await skills_handler(update, context)

    elif selected_option == "🚀 Projects":
        await projects_handler(update, context)

    elif selected_option == "📄 My CV":
        await cv_handler(update, context)

    elif selected_option == "🏆 Certificates":
        await certificates_handler(update, context)

    elif selected_option == "🌍 Activities":
        await activities_handler(update, context)

    elif selected_option in [
        "✉️ Contact Me",
        "📬 Contact & Socials"
    ]:
        await contact_start(update, context)

    elif selected_option == "💬 Send a Private Message":
        await start_private_message(update, context)

    # About Me submenu
    elif selected_option == "💻 My Developer Side":
        await developer_side_handler(update, context)

    elif selected_option == "🤖 My AI Journey":
        await ai_journey_handler(update, context)

    elif selected_option == "💡 My Ideas":
        await ideas_handler(update, context)

    elif selected_option == "⬅️ Back to Menu":
        await update.message.reply_text(
            "🏠 Welcome back! Choose a section:",
            reply_markup=get_main_menu()
        )

    else:
        await update.message.reply_text(
            "Please select an option from the portfolio menu."
        )
