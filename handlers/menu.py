
from telegram import KeyboardButton, ReplyKeyboardMarkup


def get_main_menu():
    keyboard = [
        [
            KeyboardButton("👤 About Me"),
            KeyboardButton("💻 Technical Skills")
        ],
        [
            KeyboardButton("🚀 Projects"),
            KeyboardButton("📄 My CV")
        ],
        [
            KeyboardButton("🏆 Certificates"),
            KeyboardButton("🌍 Activities")
        ],
        [
            KeyboardButton("📬 Contact & Socials")
        ]
    ]

    return ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True,
        one_time_keyboard=True,
        input_field_placeholder="Explore my portfolio..."
    )


def get_about_menu():
    keyboard = [
        [KeyboardButton("💻 My Developer Side")],
        [KeyboardButton("🤖 My AI Journey")],
        [KeyboardButton("💡 My Ideas")],
        [KeyboardButton("⬅️ Back to Menu")]
    ]

    return ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True,
        one_time_keyboard=True,
        input_field_placeholder="Explore more about me..."
    )
