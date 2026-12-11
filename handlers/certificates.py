
import uuid
from pathlib import Path

from telegram.ext import (
    ContextTypes,
    ConversationHandler,
    CommandHandler,
    MessageHandler,
    filters
)

from config import ADMIN_ID
from data_loader import load_portfolio, save_portfolio


BASE_DIR = Path(__file__).resolve().parent.parent

(
    CERTIFICATE_TITLE,
    CERTIFICATE_ORGANIZATION,
    CERTIFICATE_YEAR,
    CERTIFICATE_DESCRIPTION,
    CERTIFICATE_FILE,
    EDIT_CERTIFICATE_ID,
    EDIT_FIELD,
    EDIT_VALUE,
    DELETE_CERTIFICATE_ID,
    DELETE_CONFIRMATION,
    EDIT_FILE
) = range(11)


def is_admin(update):
    return str(update.effective_user.id) == str(ADMIN_ID)


# --------------------------------------------------
# FILE HELPERS
# --------------------------------------------------

def get_certificate_file_path(certificate):
    relative_path = (
        certificate.get("file")
        or certificate.get("image", "")
    )

    if not relative_path:
        return None

    return BASE_DIR / relative_path


async def save_uploaded_file(update, context):
    """Save an uploaded certificate image or PDF."""

    if update.message.photo:
        telegram_file_id = update.message.photo[-1].file_id
        extension = ".jpg"
        media_type = "image"

    elif update.message.document:
        document = update.message.document
        extension = Path(document.file_name or "").suffix.lower()

        allowed_extensions = {
            ".pdf", ".jpg", ".jpeg", ".png", ".webp"
        }

        if extension not in allowed_extensions:
            await update.message.reply_text(
                "Unsupported file type.\n"
                "Upload PDF, JPG, JPEG, PNG, or WEBP."
            )
            return None

        telegram_file_id = document.file_id
        media_type = "pdf" if extension == ".pdf" else "image"

    else:
        await update.message.reply_text(
            "Please upload a certificate image or PDF."
        )
        return None

    unique_id = uuid.uuid4().hex[:12]
    filename = f"certificate_{unique_id}{extension}"

    certificate_folder = BASE_DIR / "assets" / "certificates"
    certificate_folder.mkdir(parents=True, exist_ok=True)

    destination = certificate_folder / filename

    telegram_file = await context.bot.get_file(telegram_file_id)

    await telegram_file.download_to_drive(
        custom_path=str(destination)
    )

    return {
        "path": f"assets/certificates/{filename}",
        "media_type": media_type
    }


def remove_old_file_if_unused(old_path, certificates):
    """Remove an old certificate file only if no certificate uses it."""

    if not old_path:
        return

    for certificate in certificates:
        current_path = (
            certificate.get("file")
            or certificate.get("image", "")
        )

        if current_path == old_path:
            return

    certificates_folder = (
        BASE_DIR / "assets" / "certificates"
    ).resolve()

    file_path = (BASE_DIR / old_path).resolve()

    try:
        if (
            file_path.is_relative_to(certificates_folder)
            and file_path.is_file()
        ):
            file_path.unlink()

    except (OSError, ValueError):
        pass


# --------------------------------------------------
# DISPLAY CERTIFICATES TO VISITORS
# --------------------------------------------------

async def certificates_handler(update, context):

    portfolio = load_portfolio()
    certificates = portfolio.get("certificates", [])

    if not certificates:
        await update.message.reply_text(
            "🏆 My certificates will be added soon!"
        )
        return

    await update.message.reply_text(
        "🏆 MY CERTIFICATES\n\n"
        "Here are some of my learning achievements."
    )

    for certificate in certificates:

        file_path = get_certificate_file_path(certificate)

        title = certificate.get("title", "Untitled Certificate")
        organization = certificate.get("organization", "Not specified")
        year = certificate.get("year", "Not specified")
        description = certificate.get("description", "")

        details = (
            f"🏆 {title}\n\n"
            f"Issued by: {organization}\n"
            f"Year: {year}\n\n"
            f"About this certificate:\n{description}"
        )

        if file_path and file_path.exists():

            with open(file_path, "rb") as certificate_file:

                if file_path.suffix.lower() == ".pdf":
                    await update.message.reply_document(
                        document=certificate_file,
                        filename=file_path.name,
                        caption=f"🏆 {title}"
                    )
                else:
                    await update.message.reply_photo(
                        photo=certificate_file,
                        caption=f"🏆 {title}"
                    )

        else:
            await update.message.reply_text(
                "Certificate file is currently unavailable."
            )

        await update.message.reply_text(details)


# --------------------------------------------------
# ADD CERTIFICATE
# --------------------------------------------------

async def add_certificate_start(update, context):

    if not is_admin(update):
        await update.message.reply_text("Not authorized.")
        return ConversationHandler.END

    context.user_data["new_certificate"] = {}

    await update.message.reply_text(
        "🏆 Enter the certificate title:"
    )

    return CERTIFICATE_TITLE


async def receive_title(update, context):

    context.user_data["new_certificate"]["title"] = update.message.text.strip()

    await update.message.reply_text(
        "Enter the issuing organization:"
    )

    return CERTIFICATE_ORGANIZATION


async def receive_organization(update, context):

    context.user_data["new_certificate"]["organization"] = update.message.text.strip()

    await update.message.reply_text(
        "Enter the certificate year:"
    )

    return CERTIFICATE_YEAR


async def receive_year(update, context):

    year = update.message.text.strip()

    if not year.isdigit() or len(year) != 4:
        await update.message.reply_text(
            "Enter a valid four-digit year, for example 2026."
        )
        return CERTIFICATE_YEAR

    context.user_data["new_certificate"]["year"] = year

    await update.message.reply_text(
        "Explain what you learned or achieved through this certificate:"
    )

    return CERTIFICATE_DESCRIPTION


async def receive_description(update, context):

    context.user_data["new_certificate"]["description"] = update.message.text.strip()

    await update.message.reply_text(
        "Upload the certificate as an image or PDF."
    )

    return CERTIFICATE_FILE


async def receive_certificate_file(update, context):

    uploaded = await save_uploaded_file(update, context)

    if not uploaded:
        return CERTIFICATE_FILE

    certificate = context.user_data["new_certificate"]

    certificate["id"] = uuid.uuid4().hex[:12]
    certificate["file"] = uploaded["path"]
    certificate["image"] = uploaded["path"]
    certificate["media_type"] = uploaded["media_type"]

    portfolio = load_portfolio()
    portfolio.setdefault("certificates", []).append(certificate)

    save_portfolio(portfolio)

    context.user_data.pop("new_certificate", None)

    await update.message.reply_text(
        "✅ Certificate added successfully!\n\n"
        f"Title: {certificate['title']}\n"
        f"ID: {certificate['id']}"
    )

    return ConversationHandler.END


# --------------------------------------------------
# CANCEL
# --------------------------------------------------

async def cancel_certificate(update, context):

    context.user_data.pop("new_certificate", None)
    context.user_data.pop("editing_certificate_id", None)
    context.user_data.pop("editing_field", None)
    context.user_data.pop("deleting_certificate_id", None)

    await update.message.reply_text(
        "Certificate operation cancelled."
    )

    return ConversationHandler.END


# --------------------------------------------------
# LIST CERTIFICATES
# --------------------------------------------------

async def list_certificates(update, context):

    if not is_admin(update):
        await update.message.reply_text("Not authorized.")
        return

    certificates = load_portfolio().get("certificates", [])

    if not certificates:
        await update.message.reply_text("No certificates found.")
        return

    message = "🏆 YOUR CERTIFICATES\n\n"

    for certificate in certificates:
        message += (
            f"Title: {certificate.get('title', 'Untitled')}\n"
            f"ID: {certificate.get('id', 'No ID')}\n"
            f"Organization: {certificate.get('organization', '')}\n"
            "----------------------\n"
        )

    await update.message.reply_text(message)


async def list_certificates_command(update, context):
    await list_certificates(update, context)


# --------------------------------------------------
# EDIT CERTIFICATE
# --------------------------------------------------

async def edit_certificate_start(update, context):

    if not is_admin(update):
        await update.message.reply_text("Not authorized.")
        return ConversationHandler.END

    await list_certificates(update, context)

    await update.message.reply_text(
        "Enter the ID of the certificate you want to edit.\n"
        "Send /cancel to stop."
    )

    return EDIT_CERTIFICATE_ID


async def receive_edit_id(update, context):

    certificate_id = update.message.text.strip()

    portfolio = load_portfolio()

    certificate = next(
        (
            item for item in portfolio.get("certificates", [])
            if item.get("id") == certificate_id
        ),
        None
    )

    if not certificate:
        await update.message.reply_text(
            "Certificate ID not found. Enter a valid ID:"
        )
        return EDIT_CERTIFICATE_ID

    context.user_data["editing_certificate_id"] = certificate_id

    await update.message.reply_text(
        "Which field do you want to edit?\n\n"
        "1. Title\n"
        "2. Organization\n"
        "3. Year\n"
        "4. Description\n"
        "5. Certificate image/PDF\n\n"
        "Send 1, 2, 3, 4, or 5."
    )

    return EDIT_FIELD


async def receive_edit_field(update, context):

    choices = {
        "1": "title",
        "2": "organization",
        "3": "year",
        "4": "description",
        "5": "file"
    }

    choice = update.message.text.strip()

    if choice not in choices:
        await update.message.reply_text(
            "Choose 1, 2, 3, 4, or 5."
        )
        return EDIT_FIELD

    field = choices[choice]

    context.user_data["editing_field"] = field

    if field == "file":
        await update.message.reply_text(
            "📎 Upload the new certificate image or PDF."
        )
        return EDIT_FILE

    await update.message.reply_text(
        f"Enter the new {field}:"
    )

    return EDIT_VALUE


async def receive_edit_value(update, context):

    new_value = update.message.text.strip()
    field = context.user_data["editing_field"]
    certificate_id = context.user_data["editing_certificate_id"]

    if field == "year" and (
        not new_value.isdigit() or len(new_value) != 4
    ):
        await update.message.reply_text(
            "Enter a valid four-digit year:"
        )
        return EDIT_VALUE

    portfolio = load_portfolio()

    for certificate in portfolio.get("certificates", []):
        if certificate.get("id") == certificate_id:
            certificate[field] = new_value
            break

    save_portfolio(portfolio)

    context.user_data.pop("editing_certificate_id", None)
    context.user_data.pop("editing_field", None)

    await update.message.reply_text(
        "✅ Certificate information updated successfully!"
    )

    return ConversationHandler.END


# --------------------------------------------------
# REPLACE CERTIFICATE IMAGE OR PDF
# --------------------------------------------------

async def receive_edit_file(update, context):

    uploaded = await save_uploaded_file(update, context)

    if not uploaded:
        return EDIT_FILE

    certificate_id = context.user_data.get(
        "editing_certificate_id"
    )

    portfolio = load_portfolio()
    certificates = portfolio.get("certificates", [])

    certificate = next(
        (
            item for item in certificates
            if item.get("id") == certificate_id
        ),
        None
    )

    if not certificate:
        await update.message.reply_text(
            "Certificate not found. The new file was not attached."
        )
        return ConversationHandler.END

    old_path = (
        certificate.get("file")
        or certificate.get("image", "")
    )

    # Update the existing certificate, not create a new one.
    certificate["file"] = uploaded["path"]
    certificate["image"] = uploaded["path"]
    certificate["media_type"] = uploaded["media_type"]

    try:
        save_portfolio(portfolio)

    except Exception:
        # Keep the old certificate file if saving fails.
        new_file = BASE_DIR / uploaded["path"]

        if new_file.exists():
            new_file.unlink()

        raise

    # Remove the old file only after saving the new path.
    remove_old_file_if_unused(old_path, certificates)

    context.user_data.pop("editing_certificate_id", None)
    context.user_data.pop("editing_field", None)

    await update.message.reply_text(
        "✅ Certificate image/PDF replaced successfully!\n\n"
        "Your certificate title, organization, year, and explanation "
        "have been preserved."
    )

    return ConversationHandler.END


# --------------------------------------------------
# DELETE CERTIFICATE
# --------------------------------------------------

async def delete_certificate_start(update, context):

    if not is_admin(update):
        await update.message.reply_text("Not authorized.")
        return ConversationHandler.END

    await list_certificates(update, context)

    await update.message.reply_text(
        "Enter the ID of the certificate you want to delete.\n"
        "Send /cancel to stop."
    )

    return DELETE_CERTIFICATE_ID


async def receive_delete_id(update, context):

    certificate_id = update.message.text.strip()

    portfolio = load_portfolio()

    certificate = next(
        (
            item for item in portfolio.get("certificates", [])
            if item.get("id") == certificate_id
        ),
        None
    )

    if not certificate:
        await update.message.reply_text(
            "Certificate ID not found. Enter a valid ID:"
        )
        return DELETE_CERTIFICATE_ID

    context.user_data["deleting_certificate_id"] = certificate_id

    await update.message.reply_text(
        f"Are you sure you want to delete:\n"
        f"{certificate.get('title', 'Untitled')}?\n\n"
        "Send YES to confirm or NO to cancel."
    )

    return DELETE_CONFIRMATION


async def receive_delete_confirmation(update, context):

    answer = update.message.text.strip().upper()

    if answer == "NO":
        context.user_data.pop("deleting_certificate_id", None)

        await update.message.reply_text("Deletion cancelled.")

        return ConversationHandler.END

    if answer != "YES":
        await update.message.reply_text(
            "Please send YES or NO."
        )
        return DELETE_CONFIRMATION

    certificate_id = context.user_data["deleting_certificate_id"]

    portfolio = load_portfolio()
    certificates = portfolio.get("certificates", [])

    certificate = next(
        (
            item for item in certificates
            if item.get("id") == certificate_id
        ),
        None
    )

    if not certificate:
        await update.message.reply_text(
            "Certificate no longer exists."
        )
        return ConversationHandler.END

    old_path = (
        certificate.get("file")
        or certificate.get("image", "")
    )

    portfolio["certificates"] = [
        item for item in certificates
        if item.get("id") != certificate_id
    ]

    save_portfolio(portfolio)

    remove_old_file_if_unused(
        old_path,
        portfolio["certificates"]
    )

    context.user_data.pop("deleting_certificate_id", None)

    await update.message.reply_text(
        "🗑️ Certificate deleted successfully."
    )

    return ConversationHandler.END


# --------------------------------------------------
# REGISTER CONVERSATION
# --------------------------------------------------

def get_certificate_conversation_handler():

    return ConversationHandler(

        entry_points=[
            CommandHandler("addcertificate", add_certificate_start),
            CommandHandler("editcertificate", edit_certificate_start),
            CommandHandler("deletecertificate", delete_certificate_start)
        ],

        states={

            CERTIFICATE_TITLE: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_title
                )
            ],

            CERTIFICATE_ORGANIZATION: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_organization
                )
            ],

            CERTIFICATE_YEAR: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_year
                )
            ],

            CERTIFICATE_DESCRIPTION: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_description
                )
            ],

            CERTIFICATE_FILE: [
                MessageHandler(
                    filters.PHOTO | filters.Document.ALL,
                    receive_certificate_file
                )
            ],

            EDIT_CERTIFICATE_ID: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_edit_id
                )
            ],

            EDIT_FIELD: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_edit_field
                )
            ],

            EDIT_VALUE: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_edit_value
                )
            ],

            EDIT_FILE: [
                MessageHandler(
                    filters.PHOTO | filters.Document.ALL,
                    receive_edit_file
                )
            ],

            DELETE_CERTIFICATE_ID: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_delete_id
                )
            ],

            DELETE_CONFIRMATION: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_delete_confirmation
                )
            ]
        },

        fallbacks=[
            CommandHandler("cancel", cancel_certificate)
        ],

        allow_reentry=True
    )
