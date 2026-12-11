
from telegram import Update
from telegram.ext import ContextTypes

from handlers.menu import get_main_menu


async def start_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    welcome_message = (
        "Hello! Welcome to my personal portfolio.\n\n"
        "I'm a Software Engineering student passionate "
        "about software development, AI, and emerging technologies.\n\n"
        "Use the menu below to explore my portfolio."
    )

 
async def menu_command(update, context):

    await update.message.reply_text(
        "Here is the portfolio menu. Select a section:",
        reply_markup=get_main_menu()
    )
