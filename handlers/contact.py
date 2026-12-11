
import sqlite3
from pathlib import Path

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup
)
from telegram.ext import ContextTypes

from config import ADMIN_ID
from data_loader import load_portfolio


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "messages.db"


def init_message_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS message_map (
                admin_message_id INTEGER PRIMARY KEY,
                visitor_chat_id INTEGER NOT NULL
            )
        """)


async def contact_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    portfolio = load_portfolio()
    socials = portfolio.get("socials", {})

    telegram_url = socials.get("telegram", "https://t.me/Attiti21")
    linkedin_url = socials.get("linkedin", "")
    email = socials.get("email", "")

    buttons = [
        [
            InlineKeyboardButton(
                "✈️ Telegram DM",
                url=telegram_url
            )
        ]
    ]

    if linkedin_url:
        buttons.append([
            InlineKeyboardButton(
                "💼 LinkedIn",
                url=linkedin_url
            )
        ])

    if email:
        buttons.append([
            InlineKeyboardButton(
                "📧 Email",
                url=f"https://mail.google.com/mail/?view=cm&to={email}"
            )
        ])

    await update.message.reply_text(
        "📬 <b>CONTACT & SOCIALS</b>\n\n"
        "I'd love to connect with you!\n\n"
        f"📧 Email: {email or 'Not available'}\n"
        "✈️ Telegram: @Attiti21\n\n"
        "You can reach me through any of the links below "
        "or send me a private message directly through this bot.",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(buttons)
    )

    keyboard = [
        ["💬 Send a Private Message"],
        ["⬅️ Back to Menu"]
    ]

    await update.message.reply_text(
        "Choose an option:",
        reply_markup=ReplyKeyboardMarkup(
            keyboard,
            resize_keyboard=True
        )
    )


async def start_private_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["awaiting_contact_message"] = True

    await update.message.reply_text(
        "💬 <b>Send a Private Message</b>\n\n"
        "Write your message below. It will be delivered "
        "privately to Tirsit.\n\n"
        "Send /cancel if you change your mind.",
        parse_mode="HTML"
    )


async def cancel_contact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["awaiting_contact_message"] = False

    await update.message.reply_text(
        "❌ Your message has been cancelled."
    )


async def receive_contact_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    visitor = update.effective_user
    visitor_chat_id = update.effective_chat.id
    visitor_message = update.message

    if visitor_chat_id == ADMIN_ID:
        context.user_data["awaiting_contact_message"] = False
        return

    username = f"@{visitor.username}" if visitor.username else "No username"

    admin_notification = (
        "📩 NEW PORTFOLIO MESSAGE\n\n"
        f"Name: {visitor.full_name}\n"
        f"Username: {username}\n"
        f"Visitor ID: {visitor.id}\n\n"
        "Reply directly to the copied message below "
        "to respond to this visitor."
    )

    try:
        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=admin_notification
        )

        copied_message = await context.bot.copy_message(
            chat_id=ADMIN_ID,
            from_chat_id=visitor_chat_id,
            message_id=visitor_message.message_id
        )

        with sqlite3.connect(DB_PATH) as connection:
            connection.execute(
                """
                INSERT OR REPLACE INTO message_map
                (admin_message_id, visitor_chat_id)
                VALUES (?, ?)
                """,
                (copied_message.message_id, visitor_chat_id)
            )

        context.user_data["awaiting_contact_message"] = False

        await visitor_message.reply_text(
            "✅ Your message has been sent to Tirsit. "
            "She will respond soon!"
        )

    except Exception as error:
        print(f"Contact message delivery error: {error}")

        await visitor_message.reply_text(
            "Sorry, I couldn't deliver your message. "
            "Please try again later."
        )


async def admin_reply_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    if not update.message.reply_to_message:
        return

    admin_message_id = update.message.reply_to_message.message_id

    with sqlite3.connect(DB_PATH) as connection:
        result = connection.execute(
            """
            SELECT visitor_chat_id
            FROM message_map
            WHERE admin_message_id = ?
            """,
            (admin_message_id,)
        ).fetchone()

    if not result:
        await update.message.reply_text(
            "I couldn't identify the original visitor. "
            "Please reply directly to a message copied by the bot."
        )
        return

    visitor_chat_id = result[0]

    if not update.message.text:
        await update.message.reply_text(
            "Please send your reply as a text message for now."
        )
        return

    try:
        await context.bot.send_message(
            chat_id=visitor_chat_id,
            text=f"💬 Message from Tirsit:\n\n{update.message.text}"
        )

        await update.message.reply_text(
            "✅ Your reply was delivered!"
        )

    except Exception as error:
        print(f"Admin reply delivery error: {error}")

        await update.message.reply_text(
            "Unable to deliver your reply."
        )
