import io
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from fastapi.testclient import TestClient
from PIL import Image

from app.config import Settings
from app.main import app


class LogoTests(TestCase):
    def setUp(self) -> None:
        self.base_dir = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch("app.config.BASE_DIR", self.base_dir))
        self.settings = Settings(_env_file=None)
        self.enterContext(patch("app.main.get_settings", return_value=self.settings))
        self.client = self.enterContext(TestClient(app))

    def _write_legacy_logo(self) -> None:
        directory = self.base_dir / "static" / "img"
        directory.mkdir(parents=True)
        (directory / "logo.svg").write_text("<svg></svg>", encoding="utf-8")

    def test_custom_logo_takes_precedence_and_is_served(self) -> None:
        self._write_legacy_logo()
        buffer = io.BytesIO()
        Image.new("RGB", (1, 1)).save(buffer, format="PNG")
        payload = buffer.getvalue()
        path = self.settings.customizations_dir / "logo.png"
        path.parent.mkdir()
        path.write_bytes(payload)

        page = self.client.get("/")
        self.assertEqual(page.status_code, 200)
        self.assertIn('src="/customizations/logo.png"', page.text)
        self.assertNotIn('src="/static/img/logo.svg"', page.text)

        response = self.client.get("/customizations/logo.png")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["content-type"], "image/png")
        self.assertEqual(response.content, payload)

    def test_custom_svg_is_preferred_over_png_and_is_served(self) -> None:
        directory = self.settings.customizations_dir
        directory.mkdir()
        payload = b'<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1"></svg>'
        (directory / "logo.svg").write_bytes(payload)
        (directory / "logo.png").write_bytes(b"png")

        page = self.client.get("/")
        self.assertEqual(page.status_code, 200)
        self.assertIn('src="/customizations/logo.svg"', page.text)
        self.assertNotIn('src="/customizations/logo.png"', page.text)

        response = self.client.get("/customizations/logo.svg")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["content-type"], "image/svg+xml")
        self.assertEqual(response.content, payload)

    def test_legacy_logo_is_used_when_custom_logo_is_missing(self) -> None:
        self._write_legacy_logo()

        page = self.client.get("/")

        self.assertEqual(page.status_code, 200)
        self.assertIn('src="/static/img/logo.svg"', page.text)
        self.assertNotIn('src="/customizations/logo.png"', page.text)

    def test_missing_logo_keeps_wordmark_and_returns_404(self) -> None:
        page = self.client.get("/")

        self.assertEqual(page.status_code, 200)
        self.assertIn('class="brand__wordmark"', page.text)
        self.assertNotIn('class="brand__logo"', page.text)

        response = self.client.get("/customizations/logo.png")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json(), {"detail": "Logo nao encontrado."})

    def test_other_customization_files_are_not_served(self) -> None:
        directory = self.settings.customizations_dir
        directory.mkdir()
        (directory / "settings.json").write_text("{}", encoding="utf-8")

        response = self.client.get("/customizations/settings.json")

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json(), {"detail": "Logo nao encontrado."})
