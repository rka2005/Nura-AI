"""
Unit tests for Neura AI Image and Poster Generation, Google GenAI Integration,
Auto-Notification, and Auto-Display Capabilities.
"""

import os
import unittest
import base64
from unittest.mock import MagicMock, patch
from PIL import Image

from brain.intent_router import route_intent, IntentType
from brain.creative.image_engine import ImageEngine


class TestImageAndPosterGeneration(unittest.TestCase):
    def setUp(self):
        self.workspace = os.path.dirname(os.path.abspath(__file__))
        self.engine = ImageEngine(workspace=self.workspace)

    def test_intent_routing_image_generation(self):
        query = "generate an image of a cybernetic tiger in neon city"
        intent, meta = route_intent(query)
        self.assertEqual(intent, IntentType.CREATIVE_IMAGE_GEN)
        self.assertEqual(meta.get("artifact_type"), "image")
        self.assertIn("cybernetic tiger", meta.get("prompt", ""))

    def test_intent_routing_poster_generation(self):
        query = "generate poster of interstellar space journey"
        intent, meta = route_intent(query)
        self.assertEqual(intent, IntentType.CREATIVE_IMAGE_GEN)
        self.assertEqual(meta.get("artifact_type"), "poster")
        self.assertIn("interstellar space journey", meta.get("prompt", ""))

    def test_intent_routing_create_poster(self):
        query = "create a poster of futuristic cyberpunk city"
        intent, meta = route_intent(query)
        self.assertEqual(intent, IntentType.CREATIVE_IMAGE_GEN)
        self.assertEqual(meta.get("artifact_type"), "poster")
        self.assertIn("futuristic cyberpunk city", meta.get("prompt", ""))

    def test_get_image_api_key_resolution(self):
        with patch.dict(os.environ, {"gemini_image_api_key": "test_dedicated_key_123"}):
            key = self.engine.get_image_api_key()
            self.assertEqual(key, "test_dedicated_key_123")

    def test_generate_image_fallback_creates_valid_file(self):
        success, out_path, details = self.engine.generate_image_or_poster(
            prompt="A nano banana dish in a fancy restaurant with a Gemini theme",
            artifact_type="image",
            auto_display=False
        )
        self.assertTrue(success)
        self.assertTrue(os.path.exists(out_path))
        self.assertGreater(os.path.getsize(out_path), 0)

        # Check root generated_image.png
        root_img = os.path.join(self.workspace, "generated_image.png")
        self.assertTrue(os.path.exists(root_img))

        # Check valid PIL image
        with Image.open(out_path) as img:
            self.assertGreater(img.width, 0)
            self.assertGreater(img.height, 0)

    def test_generate_poster_fallback_creates_valid_file(self):
        success, out_path, details = self.engine.generate_image_or_poster(
            prompt="Cyberpunk AI Revolution Poster",
            artifact_type="poster",
            auto_display=False
        )
        self.assertTrue(success)
        self.assertTrue(os.path.exists(out_path))
        self.assertEqual(details.get("artifact_type"), "poster")

        # Check root generated_poster.png
        root_poster = os.path.join(self.workspace, "generated_poster.png")
        self.assertTrue(os.path.exists(root_poster))

    def test_mock_google_genai_interactions(self):
        # Create a small valid test PNG in memory to base64 encode
        import io
        buf = io.BytesIO()
        test_img = Image.new("RGB", (64, 64), color=(255, 0, 0))
        test_img.save(buf, format="PNG")
        b64_data = base64.b64encode(buf.getvalue()).decode("utf-8")

        mock_interaction = MagicMock()
        mock_output_img = MagicMock()
        mock_output_img.data = b64_data
        mock_interaction.output_image = mock_output_img

        mock_client = MagicMock()
        mock_client.interactions.create.return_value = mock_interaction

        with patch("google.genai.Client", return_value=mock_client):
            success, out_path, details = self.engine.generate_image_or_poster(
                prompt="Nano banana dish in fancy restaurant",
                artifact_type="image",
                auto_display=False
            )
            self.assertTrue(success)
            self.assertEqual(details.get("method"), "google_genai_nano_banana")
            self.assertTrue(os.path.exists(out_path))

    def test_display_image_safe_execution(self):
        dummy_file = os.path.join(self.workspace, "generated_image.png")
        if not os.path.exists(dummy_file):
            with open(dummy_file, "wb") as f:
                f.write(b"dummy")

        with patch("os.startfile", create=True) as mock_startfile:
            res = self.engine.display_image(dummy_file)
            self.assertTrue(res)
            mock_startfile.assert_called_once()


if __name__ == "__main__":
    unittest.main()
