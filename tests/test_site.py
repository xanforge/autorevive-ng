"""Stdlib unittest wrapper around scripts/check_site.py. Run: python -m unittest discover -s tests -v"""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("check_site", ROOT / "scripts" / "check_site.py")
check_site = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_site)


class SiteTest(unittest.TestCase):
    def test_site_checks_pass(self):
        self.assertEqual(check_site.check(ROOT), [])

    def test_all_pages_labelled_demo_with_placeholder(self):
        for name in check_site.PAGES:
            text = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn("demo template", text.lower(), name)
            self.assertIn("2340000000000", text, name)
            self.assertNotIn("unsplash", text.lower(), name)

    def test_license_and_readme_offer(self):
        self.assertIn("MIT License", (ROOT / "LICENSE").read_text(encoding="utf-8"))
        self.assertIn("Blxkhearted Xvn", (ROOT / "LICENSE").read_text(encoding="utf-8"))
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for needle in ("xandamaestro@gmail.com", "+2347037950212", "$200", "$150"):
            self.assertIn(needle, readme)


if __name__ == "__main__":
    unittest.main()
