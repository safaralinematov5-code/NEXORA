#!/usr/bin/env python3
"""Telegram bot with Gemini/local AI replies and image-to-GIF support."""

from __future__ import annotations

import argparse
import asyncio
import hmac
import io
import logging
import math
import os
import secrets
import warnings

from aiohttp import web
from PIL import Image, ImageEnhance, ImageFilter, ImageOps, UnidentifiedImageError
import httpx
from telegram import InputFile, Update
from telegram.constants import ChatAction
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_IMAGE_PIXELS = 20_000_000
MAX_FRAME_SIZE = (480, 480)
FRAME_COUNT = 16
FRAME_DURATION_MS = 90
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "").strip()
BOT_OWNER_USERNAME = os.getenv("BOT_OWNER_USERNAME", "@nematov_tj_001")
BOT_STYLE = os.getenv(
    "BOT_STYLE",
    "Write in a friendly, natural, concise, conversational style. Reply in the language the user uses.",
)
MAX_HISTORY_MESSAGES = 12
GEMINI_API_BASE_URL = "https://generativelanguage.googleapis.com/v1beta"
_discovered_gemini_model: str | None = None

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
            f"Hi {user.first_name}! I'm an AI assistant running as a bot. "
            "Text you send is processed by the configured AI service; don't send passwords "
            "or sensitive information. You can chat with me or send an image for a GIF."
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    del context
    if update.message:
        await update.message.reply_text(
            "Send me a text message to chat with my AI assistant. "
            "Send a photo or image file to turn it into a looping GIF."
        )


async def cache_bot_identity(application: Application) -> None:
    bot_user = await application.bot.get_me()
    application.bot_data["bot_username"] = bot_user.username


def build_ai_messages(history: list[dict[str, str]], user_text: str) -> list[dict[str, str]]:
    system_prompt = (
        f"You are an AI assistant for Telegram user {BOT_OWNER_USERNAME}. "
        "You reply from a Telegram bot, not from the owner's personal account. "
        "Never claim to be the owner or to have sent a message as the owner. "
        "If asked, clearly say you are an AI assistant. "
        "If you are unsure, say so and label any best guess as an estimate; do not present guesses as facts. "
        f"Style instructions: {BOT_STYLE}"
    )
    return [
        {"role": "system", "content": system_prompt},
        *history[-MAX_HISTORY_MESSAGES:],
        {"role": "user", "content": user_text},
    ]


async def generate_ai_reply(messages: list[dict[str, str]]) -> str:
    """Request a response from Gemini when configured, otherwise local Ollama."""
    global _discovered_gemini_model
    async with httpx.AsyncClient(timeout=httpx.Timeout(120.0, connect=5.0)) as client:
        if GEMINI_API_KEY:
            model = GEMINI_MODEL or _discovered_gemini_model
            if not model:
                model = await discover_gemini_model(client)
                _discovered_gemini_model = model
            system_prompt = messages[0]["content"]
            contents = [
                {
                    "role": "model" if item["role"] == "assistant" else "user",
                    "parts": [{"text": item["content"]}],
                }
                for item in messages[1:]
            ]
            response = await client.post(
                f"{GEMINI_API_BASE_URL}/models/{model}:generateContent",
                headers={"x-goog-api-key": GEMINI_API_KEY},
                json={
                    "systemInstruction": {"parts": [{"text": system_prompt}]},
                    "contents": contents,
                    "generationConfig": {"temperature": 0.7, "maxOutputTokens": 512},
                },
            )
        else:
            response = await client.post(
                f"{OLLAMA_BASE_URL}/api/chat",
                json={"model": OLLAMA_MODEL, "messages": messages, "stream": False},
            )
        response.raise_for_status()
    payload = response.json()
    if GEMINI_API_KEY:
        parts = (
            payload.get("candidates", [{}])[0]
            .get("content", {})
            .get("parts", [])
        )
        answer = "".join(part.get("text", "") for part in parts).strip()
    else:
        answer = payload.get("message", {}).get("content", "").strip()
    if not answer:
        raise ValueError("The AI model returned an empty reply.")
    return answer


async def discover_gemini_model(client: httpx.AsyncClient) -> str:
    """Choose a generateContent model actually available to this API key."""
    response = await client.get(
        f"{GEMINI_API_BASE_URL}/models",
        headers={"x-goog-api-key": GEMINI_API_KEY},
    )
    response.raise_for_status()
    models = response.json().get("models", [])
    usable = []
    for model in models:
        name = model.get("name", "")
        methods = model.get("supportedGenerationMethods", [])
        if not name.startswith("models/") or "generateContent" not in methods:
            continue
        model_id = name.removeprefix("models/")
        if any(kind in model_id.casefold() for kind in ("tts", "audio", "embedding", "transcription")):
            continue
        usable.append(model_id)

    if GEMINI_MODEL:
        if GEMINI_MODEL in usable:
            return GEMINI_MODEL
        raise ValueError(f"Configured Gemini model {GEMINI_MODEL!r} is not available for this API key.")

    priorities = ("gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash")
    for preferred in priorities:
        match = next(
            (name for name in usable if name == preferred or name.startswith(f"{preferred}-")),
            None,
        )
        if match:
            return match

    flash_model = next((name for name in usable if "flash" in name.casefold()), None)
    if flash_model:
        return flash_model
    if usable:
        return usable[0]
    raise ValueError("No Gemini model with generateContent support is available for this API key.")


async def _keep_typing(context: ContextTypes.DEFAULT_TYPE, chat_id: int) -> None:
    while True:
        try:
            await context.bot.send_chat_action(chat_id=chat_id, action=ChatAction.TYPING)
        except Exception:
            logger.exception("Could not send typing status to chat %s", chat_id)
        await asyncio.sleep(4)


async def ai_message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.effective_message
    user = update.effective_user
    if not message or not user or not message.text:
        return

    chat = update.effective_chat
    bot_user = context.bot_data.get("bot_username")
    if chat and chat.type != "private":
        mentioned = bot_user and f"@{bot_user}".casefold() in message.text.casefold()
        replied_to_bot = bool(
            message.reply_to_message
            and message.reply_to_message.from_user
            and message.reply_to_message.from_user.is_bot
            and message.reply_to_message.from_user.username == bot_user
        )
        if not (mentioned or replied_to_bot):
            return

    history = context.chat_data.setdefault("ai_history", [])
    messages = build_ai_messages(history, message.text)
    typing_task = asyncio.create_task(_keep_typing(context, message.chat_id))
    try:
        answer = await generate_ai_reply(messages)
    except (httpx.HTTPError, ValueError):
        logger.exception("AI request failed for Telegram user ID %s", user.id)
        await message.reply_text(
            "My AI service is unavailable right now. Please try again in a moment."
        )
        return
    except Exception:
        logger.exception("Unexpected AI error for Telegram user ID %s", user.id)
        await message.reply_text("Sorry, I couldn't create a reply. Please try again.")
        return
    finally:
        typing_task.cancel()
        await asyncio.gather(typing_task, return_exceptions=True)

    history.extend(
        [
            {"role": "user", "content": message.text},
            {"role": "assistant", "content": answer},
        ]
    )
    del history[:-MAX_HISTORY_MESSAGES]
    for offset in range(0, len(answer), 4000):
        await message.reply_text(answer[offset : offset + 4000])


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
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, ai_message_handler))
    return application


async def run_bot(token: str, run_seconds: int = 0) -> None:
    application = build_application(token)
    await application.initialize()
    await cache_bot_identity(application)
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


def create_webhook_app(application: Application, webhook_secret: str) -> web.Application:
    web_app = web.Application(client_max_size=1024 * 1024)

    async def health_check(_: web.Request) -> web.Response:
        return web.Response(text="ok")

    async def receive_telegram_update(request: web.Request) -> web.Response:
        supplied_secret = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
        if not hmac.compare_digest(supplied_secret, webhook_secret):
            raise web.HTTPUnauthorized(text="Invalid webhook secret.")
        try:
            payload = await request.json()
        except (ValueError, web.HTTPException) as error:
            raise web.HTTPBadRequest(text="Invalid Telegram update JSON.") from error
        if not isinstance(payload, dict):
            raise web.HTTPBadRequest(text="Invalid Telegram update JSON.")
        update = Update.de_json(payload, application.bot)
        if update is None:
            raise web.HTTPBadRequest(text="Invalid Telegram update.")
        application.update_queue.put_nowait(update)
        return web.Response(text="ok")

    web_app.router.add_get("/healthz", health_check)
    web_app.router.add_post("/telegram", receive_telegram_update)
    return web_app


async def run_webhook(token: str, external_url: str, port: int) -> None:
    """Run the Telegram bot through an HTTPS webhook for hosted web services."""
    webhook_secret = os.getenv("TELEGRAM_WEBHOOK_SECRET", "").strip()
    if not webhook_secret:
        webhook_secret = secrets.token_urlsafe(32)
    if not 1 <= len(webhook_secret) <= 256 or not all(
        character.isalnum() or character in "_-" for character in webhook_secret
    ):
        raise ValueError("TELEGRAM_WEBHOOK_SECRET must use only letters, digits, '_' or '-'.")

    base_url = external_url.rstrip("/")
    if not base_url.startswith("https://"):
        raise ValueError("RENDER_EXTERNAL_URL must be an HTTPS URL.")

    application = build_application(token)
    await application.initialize()
    await cache_bot_identity(application)
    await application.start()

    runner = web.AppRunner(create_webhook_app(application, webhook_secret))
    try:
        await runner.setup()
        site = web.TCPSite(runner, host="0.0.0.0", port=port)
        await site.start()
        await application.bot.set_webhook(
            url=f"{base_url}/telegram",
            secret_token=webhook_secret,
            allowed_updates=Update.ALL_TYPES,
        )
        logger.info("Telegram webhook is active at %s/telegram.", base_url)
        await asyncio.Event().wait()
    finally:
        await runner.cleanup()
        await application.stop()
        await application.shutdown()


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the NEXORA Telegram GIF bot.")
    parser.add_argument(
        "--run-seconds",
        type=int,
        default=0,
        help="Stop after this many seconds (0 runs until interrupted).",
    )
    parser.add_argument(
        "--webhook",
        action="store_true",
        help="Serve Telegram updates via an HTTPS webhook (for Render and similar hosts).",
    )
    args = parser.parse_args()
    if args.run_seconds < 0:
        parser.error("--run-seconds must be zero or a positive integer.")

    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        parser.error("Set the TELEGRAM_BOT_TOKEN environment variable.")
    if args.webhook:
        external_url = os.getenv("RENDER_EXTERNAL_URL", "").strip()
        if not external_url:
            parser.error("Set RENDER_EXTERNAL_URL to the deployed HTTPS service URL.")
        port = int(os.getenv("PORT", "10000"))
        asyncio.run(run_webhook(token, external_url, port))
        return
    asyncio.run(run_bot(token, args.run_seconds))


if __name__ == "__main__":
    main()
