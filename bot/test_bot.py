import io
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer
from PIL import Image

from bot.bot import (
    FRAME_COUNT,
    build_ai_messages,
    build_caption,
    build_gif,
    create_webhook_app,
    discover_gemini_model,
    generate_ai_reply,
)


class GifBuilderTests(unittest.TestCase):
    def test_builds_a_looping_animation_from_one_image(self):
        source = io.BytesIO()
        Image.new("RGB", (160, 120), color=(45, 130, 210)).save(source, format="PNG")

        result = build_gif(source.getvalue())

        with Image.open(result) as animation:
            self.assertEqual(animation.format, "GIF")
            self.assertEqual(animation.n_frames, FRAME_COUNT)
            self.assertEqual(animation.info["loop"], 0)

    def test_rejects_non_image_data(self):
        with self.assertRaisesRegex(ValueError, "valid image"):
            build_gif(b"not an image")

    def test_caption_includes_username_and_telegram_id(self):
        user = SimpleNamespace(id=123456, username="gif_fan", first_name="Amina")

        self.assertEqual(build_caption(user), "GIF for Amina · @gif_fan · ID: 123456")

    def test_caption_handles_missing_username(self):
        user = SimpleNamespace(id=42, username=None, first_name="Ali")

        self.assertIn("no username", build_caption(user))
        self.assertIn("ID: 42", build_caption(user))


class AiReplyTests(unittest.IsolatedAsyncioTestCase):
    def test_prompt_is_transparent_and_uses_conversation_context(self):
        messages = build_ai_messages(
            [{"role": "user", "content": "Salom"}, {"role": "assistant", "content": "Salom!"}],
            "Yaxshimisiz?",
        )

        self.assertIn("@nematov_tj_001", messages[0]["content"])
        self.assertIn("Never claim to be the owner", messages[0]["content"])
        self.assertIn("label any best guess as an estimate", messages[0]["content"])
        self.assertEqual(messages[-1], {"role": "user", "content": "Yaxshimisiz?"})
        self.assertEqual(len(messages), 4)

    async def test_generate_ai_reply_uses_ollama_chat_endpoint(self):
        response = SimpleNamespace(
            raise_for_status=Mock(),
            json=Mock(return_value={"message": {"content": "Salom, yaxshimisiz?"}}),
        )
        client = SimpleNamespace(post=AsyncMock(return_value=response))
        client_context = AsyncMock()
        client_context.__aenter__.return_value = client
        client_context.__aexit__.return_value = False

        with patch("bot.bot.httpx.AsyncClient", return_value=client_context):
            answer = await generate_ai_reply([{"role": "user", "content": "Salom"}])

        self.assertEqual(answer, "Salom, yaxshimisiz?")
        self.assertEqual(client.post.await_args.args[0], "http://127.0.0.1:11434/api/chat")
        self.assertEqual(client.post.await_args.kwargs["json"]["model"], "qwen2.5:3b")

    async def test_generate_ai_reply_uses_gemini_when_key_is_configured(self):
        response = SimpleNamespace(
            raise_for_status=Mock(),
            json=Mock(
                return_value={
                    "candidates": [
                        {"content": {"parts": [{"text": "Salom!"}, {"text": " Qalaysiz?"}]}}
                    ]
                }
            ),
        )
        client = SimpleNamespace(post=AsyncMock(return_value=response))
        client_context = AsyncMock()
        client_context.__aenter__.return_value = client
        client_context.__aexit__.return_value = False
        messages = [
            {"role": "system", "content": "Be clear that you are an AI."},
            {"role": "user", "content": "Salom"},
            {"role": "assistant", "content": "Assalomu alaykum"},
            {"role": "user", "content": "Qalaysiz?"},
        ]

        with (
            patch("bot.bot.httpx.AsyncClient", return_value=client_context),
            patch("bot.bot.GEMINI_API_KEY", "test-api-key"),
            patch("bot.bot.GEMINI_MODEL", "gemini-2.5-flash"),
        ):
            answer = await generate_ai_reply(messages)

        self.assertEqual(answer, "Salom! Qalaysiz?")
        self.assertEqual(
            client.post.await_args.args[0],
            "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent",
        )
        request = client.post.await_args.kwargs
        self.assertEqual(request["headers"], {"x-goog-api-key": "test-api-key"})
        self.assertEqual(
            request["json"]["contents"],
            [
                {"role": "user", "parts": [{"text": "Salom"}]},
                {"role": "model", "parts": [{"text": "Assalomu alaykum"}]},
                {"role": "user", "parts": [{"text": "Qalaysiz?"}]},
            ],
        )

    async def test_discovers_a_supported_flash_model_for_the_api_key(self):
        response = SimpleNamespace(
            raise_for_status=Mock(),
            json=Mock(
                return_value={
                    "models": [
                        {
                            "name": "models/gemini-2.5-flash-preview-tts",
                            "supportedGenerationMethods": ["generateContent"],
                        },
                        {
                            "name": "models/gemini-2.0-flash-001",
                            "supportedGenerationMethods": ["generateContent"],
                        },
                        {
                            "name": "models/text-embedding-004",
                            "supportedGenerationMethods": ["embedContent"],
                        },
                    ]
                }
            ),
        )
        client = SimpleNamespace(get=AsyncMock(return_value=response))

        with patch("bot.bot.GEMINI_API_KEY", "test-api-key"):
            model = await discover_gemini_model(client)

        self.assertEqual(model, "gemini-2.0-flash-001")
        self.assertEqual(
            client.get.await_args.args[0],
            "https://generativelanguage.googleapis.com/v1beta/models",
        )


class WebhookTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.application = SimpleNamespace(
            bot=Mock(),
            update_queue=SimpleNamespace(put_nowait=Mock()),
        )
        self.client = TestClient(TestServer(create_webhook_app(self.application, "test-secret")))
        await self.client.start_server()

    async def asyncTearDown(self):
        await self.client.close()

    async def test_health_check(self):
        response = await self.client.get("/healthz")
        self.assertEqual(response.status, 200)
        self.assertEqual(await response.text(), "ok")

    async def test_webhook_rejects_missing_or_wrong_secret(self):
        response = await self.client.post(
            "/telegram",
            json={"update_id": 1},
            headers={"X-Telegram-Bot-Api-Secret-Token": "wrong-secret"},
        )
        self.assertEqual(response.status, 401)
        self.application.update_queue.put_nowait.assert_not_called()

    async def test_webhook_queues_a_valid_telegram_update(self):
        response = await self.client.post(
            "/telegram",
            json={"update_id": 1},
            headers={"X-Telegram-Bot-Api-Secret-Token": "test-secret"},
        )
        self.assertEqual(response.status, 200)
        self.application.update_queue.put_nowait.assert_called_once()


if __name__ == "__main__":
    unittest.main()
