
from telegram import Update
from telegram.ext import ContextTypes


async def developer_side_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    message = (
        "💻 <b>MY DEVELOPER SIDE</b>\n\n"

        "I enjoy turning ideas into working software "
        "and understanding how applications are built.\n\n"

        "<b>My technical interests</b>\n"
        "• Python development\n"
        "• Java and Object-Oriented Programming\n"
        "• Web development\n"
        "• Backend engineering\n"
        "• Software architecture\n\n"

        "I believe the best way to learn programming "
        "is to build, experiment, and solve real problems.\n\n"

        "🚀 Explore my Projects section to see what I build."
    )

    await update.message.reply_text(
        message,
        parse_mode="HTML"
    )


async def ai_journey_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    message = (
        "🤖 <b>MY AI JOURNEY</b>\n\n"

        "Artificial Intelligence is one of the areas "
        "that motivates me to keep exploring technology.\n\n"

        "<b>What I'm exploring:</b>\n"
        "• Artificial Intelligence\n"
        "• Machine Learning\n"
        "• Deep Learning\n"
        "• Neural Networks\n"
        "• Generative AI\n\n"

        "My goal is to understand how intelligent systems "
        "work and how they can solve meaningful problems.\n\n"

        "I'm continuously learning through courses, "
        "experiments, and practical projects."
    )

    await update.message.reply_text(
        message,
        parse_mode="HTML"
    )


async def ideas_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    message = (
        "💡 <b>MY IDEAS</b>\n\n"

        "I'm curious about how technology can make "
        "everyday life better.\n\n"

        "I enjoy exploring ideas around:\n\n"

        "• 🤖 Intelligent applications.\n"
        "• 🌍 Technology for real-world problems.\n"
        "• 🔐 Safer digital experiences.\n"
        "• 📚 Educational technology.\n"
        "• 🚀 Creative software solutions.\n\n"

        "I believe every meaningful project starts "
        "with curiosity and a willingness to experiment."
    )

    await update.message.reply_text(
        message,
        parse_mode="HTML"
    )
