"""Stdlib unittest wrapper around scripts/check_site.py. Run: python -m unittest discover -s tests -v"""
import importlib.util
import shutil
import tempfile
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



class CheckerRegressionTest(unittest.TestCase):
    """Each new check must actually fail on a mutated copy of the site."""

    def mutated_errors(self, mutate):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in check_site.PAGES:
                shutil.copy(ROOT / name, root / name)
            for rel in ("css/style.css", "js/main.js", "assets/car-placeholder.svg",
                        "assets/favicon.svg", "LICENSE", "README.md"):
                (root / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(ROOT / rel, root / rel)
            page = root / "index.html"
            page.write_text(mutate(page.read_text(encoding="utf-8")), encoding="utf-8")
            return check_site.check(root)

    def test_duplicate_id_is_caught(self):
        errors = self.mutated_errors(lambda t: t.replace(
            "</body>", '<span id="siteYear"></span></body>'))
        self.assertTrue(any("duplicate id 'siteYear'" in e for e in errors), errors)

    def test_blank_link_without_noopener_is_caught(self):
        errors = self.mutated_errors(lambda t: t.replace(
            "</body>", '<a href="https://example.com" target="_blank">x</a></body>'))
        self.assertTrue(any("without rel=noopener" in e for e in errors), errors)

    def test_dangling_label_for_is_caught(self):
        errors = self.mutated_errors(lambda t: t.replace(
            "</body>", '<label for="no-such-field">Name</label></body>'))
        self.assertTrue(any("no matching id" in e for e in errors), errors)

    def test_placeholder_only_field_is_caught(self):
        errors = self.mutated_errors(lambda t: t.replace(
            "</body>", '<input name="phone" placeholder="Your number"></body>'))
        self.assertTrue(any("has no label" in e for e in errors), errors)

    def test_wrapped_and_aria_labelled_fields_pass(self):
        errors = self.mutated_errors(lambda t: t.replace(
            "</body>",
            '<label>Phone <input name="phone"></label>'
            '<input name="town" aria-label="Town">'
            '<input type="submit" value="Send"></body>'))
        self.assertFalse(any("has no label" in e for e in errors), errors)

    def test_missing_viewport_is_caught(self):
        errors = self.mutated_errors(
            lambda t: t.replace('name="viewport"', 'name="not-viewport"'))
        self.assertTrue(any("viewport" in e for e in errors), errors)

    def test_wa_me_with_plus_or_local_number_is_caught(self):
        for bad in ("https://wa.me/+2340000000000", "https://wa.me/00000000000",
                    "https://wa.me/234 000 000 0000"):
            errors = self.mutated_errors(lambda t, bad=bad: t.replace(
                "</body>", f'<a href="{bad}">chat</a></body>'))
            self.assertTrue(any("wa.me link" in e for e in errors), (bad, errors))

    def test_tel_with_spaces_is_caught(self):
        errors = self.mutated_errors(lambda t: t.replace(
            "</body>", '<a href="tel:+234 000 000 0000">call</a></body>'))
        self.assertTrue(any("tel: link" in e for e in errors), errors)

    def test_mailto_without_address_is_caught(self):
        errors = self.mutated_errors(lambda t: t.replace(
            "</body>", '<a href="mailto:not-an-address">mail</a></body>'))
        self.assertTrue(any("mailto: link" in e for e in errors), errors)


if __name__ == "__main__":
    unittest.main()
