
from pathlib import Path

from telegram import Update
from telegram.ext import ContextTypes


BASE_DIR = Path(__file__).resolve().parent.parent
CV_FILE = BASE_DIR / "assets" / "cv" / "tirsit_cv.pdf"


async def cv_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not CV_FILE.exists():

        await update.message.reply_text(
            "Sorry, my CV is not available at the moment."
        )
        return

    await update.message.reply_text(
        "📄 Here is my professional CV.\n\n"
        "Thank you for taking the time to explore my background!"
    )

    with open(CV_FILE, "rb") as document:

        await update.message.reply_document(
            document=document,
            filename="Tirsit_Bizualem_CV.pdf",
            caption="📄 Tirsit Bizualem | Curriculum Vitae"
        )

