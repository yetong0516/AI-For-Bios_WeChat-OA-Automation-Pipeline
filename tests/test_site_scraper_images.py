import hashlib
import importlib.util
import io
import tempfile
import unittest
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "site_scraper", ROOT / "scripts" / "site_scraper.py"
)
SCRAPER = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(SCRAPER)


class ImageManifestTests(unittest.TestCase):
    def test_srcset_orders_largest_candidate_first(self):
        urls = SCRAPER.SiteScraper._parse_srcset(
            "small.jpg 320w, original.jpg 1800w, medium.jpg 900w"
        )
        self.assertEqual(urls, ["original.jpg", "medium.jpg", "small.jpg"])

    def test_saved_image_records_dimensions_and_sha256(self):
        buffer = io.BytesIO()
        Image.new("RGB", (1200, 600), "navy").save(buffer, format="PNG")
        data = buffer.getvalue()
        with tempfile.TemporaryDirectory() as tmpdir:
            scraper = SCRAPER.SiteScraper(
                "https://example.org/paper", tmpdir, render="never", quiet=True
            )
            scraper.img_dir.mkdir(parents=True)
            scraper._save_image_bytes(
                data,
                "https://example.org/F1.full.png",
                "https://example.org/paper",
                "download",
                "image/png",
            )
            record = scraper.manifest["images"][0]
            self.assertEqual((record["width"], record["height"]), (1200, 600))
            self.assertEqual(record["sha256"], hashlib.sha256(data).hexdigest())
            self.assertEqual(record["method"], "download")


if __name__ == "__main__":
    unittest.main()
