#!/usr/bin/env python3
"""Telegram bot that turns uploaded images into looping animated GIFs."""

from __future__ import annotations

import argparse
import asyncio
import io
import logging
import math
import os
import warnings

from PIL import Image, ImageEnhance, ImageFilter, ImageOps, UnidentifiedImageError
from telegram import InputFile, Update
from telegram.constants import ChatAction
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_IMAGE_PIXELS = 20_000_000
MAX_FRAME_SIZE = (480, 480)
FRAME_COUNT = 16
FRAME_DURATION_MS = 90

logging.basicConfig(
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
)
logger = logging.getLogger("nexora.gif_bot")


def build_gif(image_data: bytes) -> io.BytesIO:
    """Create a small looping zoom-and-pulse animation from one image."""
    if not image_data or len(image_data) > MAX_UPLOAD_BYTES:
        raise ValueError("The image must be smaller than 10 MB.")

    with warnings.catch_warnings():
        warnings.simplefilter("error", Image.DecompressionBombWarning)
        try:
            with Image.open(io.BytesIO(image_data)) as uploaded:
                if uploaded.width * uploaded.height > MAX_IMAGE_PIXELS:
                    raise ValueError("The image dimensions are too large.")
                uploaded.seek(0)
                uploaded.load()
                original = ImageOps.exif_transpose(uploaded).convert("RGB")
        except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as error:
            raise ValueError("I couldn't read that image. Please send a valid image file.") from error
        except Image.DecompressionBombWarning as error:
            raise ValueError("The image dimensions are too large.") from error

    original.thumbnail(MAX_FRAME_SIZE, Image.Resampling.LANCZOS)
    width, height = original.size
    background = ImageOps.fit(original, (width, height)).filter(ImageFilter.GaussianBlur(14))
    background = ImageEnhance.Brightness(background).enhance(0.55).convert("RGBA")
    frames: list[Image.Image] = []

    for frame_index in range(FRAME_COUNT):
        phase = frame_index / FRAME_COUNT
        pulse = (1 - math.cos(phase * 2 * math.pi)) / 2
        zoom = 1.0 + 0.075 * pulse
        angle = 1.4 * math.sin(phase * 2 * math.pi)
        scaled_size = (max(width, round(width * zoom)), max(height, round(height * zoom)))
        foreground = original.resize(scaled_size, Image.Resampling.LANCZOS)
        foreground = ImageEnhance.Brightness(foreground).enhance(0.96 + 0.08 * pulse)
        foreground = foreground.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)

        frame = background.copy()
        left = (width - foreground.width) // 2
        top = (height - foreground.height) // 2
        frame.alpha_composite(foreground.convert("RGBA"), (left, top))
        frame = frame.crop((0, 0, width, height)).convert("RGB")
        frames.append(frame)

    output = io.BytesIO()
    frames[0].save(
        output,
        format="GIF",
        save_all=True,
        append_images=frames[1:],
        duration=FRAME_DURATION_MS,
        loop=0,
        optimize=True,
    )
    output.seek(0)
    return output


def build_caption(user: object) -> str:
    """Build the same plain-text caption for both recipient chats."""
    first_name = getattr(user, "first_name", None) or "Telegram user"
    username = getattr(user, "username", None)
    handle = f"@{username}" if username else "no username"
    return f"GIF for {first_name} · {handle} · ID: {getattr(user, 'id')}"


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    del context
    user = update.effective_user
    if update.message and user:
        await update.message.reply_text(
            f"Hi {user.first_name}! Send me an image and I'll turn it into a looping GIF."
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    del context
    if update.message:
        await update.message.reply_text(
            "Send a photo or an image file to get a looping GIF. "
            "The bot reads your Telegram name, username, and ID automatically."
        )


def _image_file(update: Update) -> tuple[str, int | None] | None:
    message = update.effective_message
    if not message:
        return None
    if message.photo:
        photo = message.photo[-1]
        return photo.file_id, photo.file_size
    document = message.document
    if document and document.mime_type and document.mime_type.startswith("image/"):
        return document.file_id, document.file_size
    return None


async def image_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.effective_message
    user = update.effective_user
    if not message or not user:
        return

    file_info = _image_file(update)
    if not file_info:
        await message.reply_text("Please send a photo or an image file.")
        return

    file_id, file_size = file_info
    if file_size is not None and file_size > MAX_UPLOAD_BYTES:
        await message.reply_text("That image is too large. Please send one under 10 MB.")
        return

    try:
        await context.bot.send_chat_action(chat_id=message.chat_id, action=ChatAction.UPLOAD_PHOTO)
        telegram_file = await context.bot.get_file(file_id)
        image_bytes = bytes(await telegram_file.download_as_bytearray())
        gif = build_gif(image_bytes)
    except ValueError as error:
        await message.reply_text(str(error))
        return
    except Exception:
        logger.exception("Could not process an image from Telegram user ID %s", user.id)
        await message.reply_text("Sorry, I couldn't create that GIF. Please try another image.")
        return

    caption = build_caption(user)
    try:
        await context.bot.send_animation(
            chat_id=message.chat_id,
            animation=InputFile(gif, filename="nexora.gif"),
            caption=caption,
        )
        target_chat = os.getenv("TELEGRAM_TARGET_CHAT_ID", "").strip()
        if target_chat and target_chat != str(message.chat_id):
            gif.seek(0)
            await context.bot.send_animation(
                chat_id=target_chat,
                animation=InputFile(gif, filename="nexora.gif"),
                caption=caption,
            )
    except Exception:
        logger.exception("Could not deliver a GIF for Telegram user ID %s", user.id)
        await message.reply_text(
            "The GIF was created, but Telegram couldn't deliver it to a destination. "
            "Check the bot's permissions and target chat ID."
        )


def build_application(token: str) -> Application:
    application = Application.builder().token(token).build()
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(MessageHandler(filters.PHOTO | filters.Document.IMAGE, image_handler))
    return application


async def run_bot(token: str, run_seconds: int = 0) -> None:
    application = build_application(token)
    await application.initialize()
    await application.start()
    if not application.updater:
        await application.shutdown()
        raise RuntimeError("Telegram polling is unavailable.")
    await application.updater.start_polling(drop_pending_updates=True)
    logger.info("NEXORA GIF bot is polling.")
    try:
        if run_seconds > 0:
            await asyncio.sleep(run_seconds)
        else:
            await asyncio.Event().wait()
    finally:
        await application.updater.stop()
        await application.stop()
        await application.shutdown()
        logger.info("NEXORA GIF bot stopped.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the NEXORA Telegram GIF bot.")
    parser.add_argument(
        "--run-seconds",
        type=int,
        default=0,
        help="Stop after this many seconds (0 runs until interrupted).",
    )
    args = parser.parse_args()
    if args.run_seconds < 0:
        parser.error("--run-seconds must be zero or a positive integer.")

    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        parser.error("Set the TELEGRAM_BOT_TOKEN environment variable.")
    asyncio.run(run_bot(token, args.run_seconds))


if __name__ == "__main__":
    main()
