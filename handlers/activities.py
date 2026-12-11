
from pathlib import Path

from telegram import Update
from telegram.ext import ContextTypes

from data_loader import load_portfolio


BASE_DIR = Path(__file__).resolve().parent.parent


async def activities_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    portfolio = load_portfolio()

    activities = portfolio.get("activities", [])

    if not activities:

        await update.message.reply_text(
            "🌍 My extracurricular activities will be added soon!"
        )
        return

    await update.message.reply_text(
        "🌍 EXTRACURRICULAR ACTIVITIES\n\n"
        "Beyond academics, I enjoy participating "
        "in communities and activities that help me grow."
    )

    for activity in activities:

        message = (
            f"🌟 <b>{activity['title']}</b>\n\n"
            f"<b>Organization:</b> {activity['organization']}\n"
            f"<b>Year:</b> {activity['year']}\n\n"
            f"{activity['description']}"
        )

        image = activity.get("image")

        if image:

            image_path = BASE_DIR / image

            if image_path.exists():

                with open(image_path, "rb") as photo:

                    await update.message.reply_photo(
                        photo=photo,
                        caption=message,
                        parse_mode="HTML"
                    )

                continue

        await update.message.reply_text(
            message,
            parse_mode="HTML"
        )
