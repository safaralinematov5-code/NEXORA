import io
import unittest
from types import SimpleNamespace

from PIL import Image

from bot.bot import FRAME_COUNT, build_caption, build_gif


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


if __name__ == "__main__":
    unittest.main()
