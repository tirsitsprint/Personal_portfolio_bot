
import logging

from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters
)

from config import BOT_TOKEN

from handlers.start import start_command, menu_command
from handlers.navigation import navigation_handler
from handlers.contact import init_message_db

from handlers.certificates import (
    get_certificate_conversation_handler,
    list_certificates_command
)


# Enable logging to see incoming updates and errors
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

logger = logging.getLogger(__name__)

app = Application.builder().token(BOT_TOKEN).build()


app.add_handler(CommandHandler("start", start_command))
app.add_handler(CommandHandler("menu", menu_command))

# Certificate management
app.add_handler(get_certificate_conversation_handler())

app.add_handler(
    CommandHandler("listcertificates", list_certificates_command)
)

# Normal menu navigation
app.add_handler(
    MessageHandler(
        filters.TEXT & ~filters.COMMAND,
        navigation_handler
    )
)


if __name__ == "__main__":
    init_message_db()

    print("Portfolio Bot is running...", flush=True)

    app.run_polling(drop_pending_updates=False)
