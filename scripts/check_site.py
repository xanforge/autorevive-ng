#!/usr/bin/env python3
"""Stdlib-only checker for this static demo template.

Fails (exit 1) if: a page lacks lang/title/meta description/OG/demo labelling,
an internal link or anchor is broken, an id is duplicated, a target="_blank"
link lacks rel="noopener", a <label for> points at a missing id, a form field
has no label (a placeholder is not a label), the viewport meta is missing or
not device-width (most customers arrive on a phone), an image
lacks alt text, an image/font is hotlinked, a contact link is malformed
(wa.me needs digits-only international format — no '+', spaces or a local
0… number; tel: needs +<digits>; mailto: needs a real address), or the old
unverified contact details reappear.
External links are not fetched — no network needed.
"""
from __future__ import annotations

import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
PAGES = ["index.html", "services.html", "gallery.html", "how-it-works.html",
         "about.html", "faq.html", "contact.html", "404.html"]
FORBIDDEN = ["unsplash", "9133064152", "fonts.googleapis.com", "images.unsplash"]
DEMO_NUMBER = "2340000000000"


class Page(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.links: list[str] = []
        self.ids: set[str] = set()
        self.imgs_without_alt: list[str] = []
        self.duplicate_ids: list[str] = []
        self.unsafe_blank_links: list[str] = []
        self.label_fors: list[str] = []
        self.fields: list[dict] = []
        self._label_depth = 0
        self.lang = None
        self.title = ""
        self._in_title = False
        self.metas: dict[str, str] = {}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "title":
            self._in_title = True
        if tag == "meta":
            key = a.get("name") or a.get("property")
            if key:
                self.metas[key] = a.get("content", "")
        if a.get("id"):
            if a["id"] in self.ids and a["id"] not in self.duplicate_ids:
                self.duplicate_ids.append(a["id"])
            self.ids.add(a["id"])
        if tag == "a" and (a.get("target") or "").lower() == "_blank":
            if "noopener" not in (a.get("rel") or "").lower().split():
                self.unsafe_blank_links.append(a.get("href", "?"))
        if tag == "label":
            self._label_depth += 1
            if a.get("for"):
                self.label_fors.append(a["for"])
        if tag in ("input", "textarea", "select"):
            field_type = (a.get("type") or "text").lower()
            if not (tag == "input" and field_type in
                    ("hidden", "submit", "button", "reset", "image")):
                self.fields.append({
                    "ident": a.get("id") or a.get("name") or field_type,
                    "id": a.get("id"),
                    "wrapped": self._label_depth > 0,
                    "aria_label": (a.get("aria-label") or "").strip(),
                    "aria_labelledby": (a.get("aria-labelledby") or "").split(),
                })
        for attr in ("href", "src"):
            if a.get(attr):
                self.links.append(a[attr])
        if tag == "img" and not (a.get("alt") or "").strip():
            self.imgs_without_alt.append(a.get("src", "?"))

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag == "label" and self._label_depth:
            self._label_depth -= 1

    def handle_data(self, data):
        if self._in_title:
            self.title += data


def check(root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    parsed: dict[str, Page] = {}
    for name in PAGES:
        path = root / name
        if not path.exists():
            errors.append(f"{name}: missing")
            continue
        text = path.read_text(encoding="utf-8")
        page = Page()
        page.feed(text)
        parsed[name] = page
        if page.lang != "en":
            errors.append(f"{name}: <html lang> is not 'en'")
        if not page.title.strip():
            errors.append(f"{name}: missing <title>")
        for meta in ("description", "og:title", "og:description", "og:image"):
            if not page.metas.get(meta):
                errors.append(f"{name}: missing meta {meta}")
        viewport = (page.metas.get("viewport") or "").lower().replace(" ", "")
        if "width=device-width" not in viewport:
            errors.append(f"{name}: viewport meta missing or not width=device-width "
                          "(page renders zoomed-out on phones)")
        if "Demo template" not in text and "demo template" not in text:
            errors.append(f"{name}: not labelled as a demo template")
        if DEMO_NUMBER not in text:
            errors.append(f"{name}: demo WhatsApp placeholder CTA missing")
        for bad in FORBIDDEN:
            if bad in text.lower():
                errors.append(f"{name}: forbidden hotlink/old contact {bad!r} present")
        for dup in page.duplicate_ids:
            errors.append(f"{name}: duplicate id {dup!r} (anchors/labels/JS become ambiguous)")
        for href in page.unsafe_blank_links:
            errors.append(f"{name}: target=_blank link without rel=noopener: {href}")
        for target in page.label_fors:
            if target not in page.ids:
                errors.append(f"{name}: <label for={target!r}> has no matching id")
        for field in page.fields:
            labelled = (field["wrapped"] or field["aria_label"]
                        or (field["id"] and field["id"] in page.label_fors)
                        or (field["aria_labelledby"]
                            and all(ref in page.ids for ref in field["aria_labelledby"])))
            if not labelled:
                errors.append(f"{name}: form field {field['ident']!r} has no label "
                              "(a placeholder is not a label)")
        for src in page.imgs_without_alt:
            errors.append(f"{name}: <img> without alt: {src}")
        for link in page.links:
            if re.match(r"^(https?:)?//", link):
                if re.search(r"\.(png|jpe?g|gif|webp|svg|css|js|woff2?)(\?|$)", link):
                    errors.append(f"{name}: hotlinked asset {link}")
                parts = urlsplit(link)
                if (parts.hostname or "") == "wa.me":
                    number = parts.path.strip("/")
                    if not re.fullmatch(r"[1-9]\d{6,14}", number):
                        errors.append(
                            f"{name}: wa.me link {link!r} is not digits-only "
                            "international format (no '+', spaces, or local 0… number)")
                continue
            if link.startswith("tel:"):
                if not re.fullmatch(r"tel:\+\d{7,15}", link):
                    errors.append(f"{name}: tel: link {link!r} is not +<digits> "
                                  "(spaces/local format break tap-to-call)")
                continue
            if link.startswith("mailto:"):
                address = unquote(link[len("mailto:"):].split("?", 1)[0])
                if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", address):
                    errors.append(f"{name}: mailto: link {link!r} has no valid address")
                continue
            if link.startswith(("data:", "javascript:")):
                continue
            parts = urlsplit(link)
            target = unquote(parts.path) or name
            if not (root / target).exists():
                errors.append(f"{name}: broken internal link {link!r}")
            elif parts.fragment and target.endswith(".html"):
                target_page = parsed.get(target)
                if target_page is None and (root / target).exists():
                    target_page = Page()
                    target_page.feed((root / target).read_text(encoding="utf-8"))
                    parsed[target] = target_page
                if target_page and parts.fragment not in target_page.ids:
                    errors.append(f"{name}: broken anchor {link!r}")
    for rel in ("css/style.css", "js/main.js", "assets/car-placeholder.svg",
                "assets/favicon.svg", "LICENSE", "README.md"):
        if not (root / rel).exists():
            errors.append(f"missing required file {rel}")
    css = (root / "css/style.css").read_text(encoding="utf-8") if (root / "css/style.css").exists() else ""
    if "http" in css:
        errors.append("css/style.css: external URL (hotlink) present")
    js = (root / "js/main.js").read_text(encoding="utf-8") if (root / "js/main.js").exists() else ""
    if DEMO_NUMBER not in js:
        errors.append("js/main.js: DEMO_WHATSAPP_NUMBER placeholder missing")
    return errors


def main() -> int:
    errors = check()
    if errors:
        print("Site check FAILED:")
        for e in errors:
            print(" -", e)
        return 1
    print(f"Site check passed: {len(PAGES)} pages, internal links/anchors OK, "
          "demo labelling + placeholder contacts present, no hotlinked assets.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
