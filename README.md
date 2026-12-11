# AutoRevive NG — Auto Repair Website Demo Template

A polished, 7-page static website **template/demo for auto repair, restyling and
custom-build businesses**, built by **XanForge**. No build step, no framework,
no package installation — plain HTML, CSS and a little vanilla JavaScript.

> **Honest status:** AutoRevive NG is a **fictional demo brand, not a real
> workshop or client**. Every page is labelled as a demo template. The WhatsApp
> number (`+234 000 000 0000`), email (`hello@example.com`), images and example
> copy are **placeholders** — they do not reach a real business and make no real
> claim about services, prices, results or turnaround. Replace them with your
> own verified details before launch. The only real contact details in this
> repo are XanForge's, in the footer credit and below, for buying/customising
> the template.

## Pages & features

| File | Purpose |
|---|---|
| `index.html` | Hero, trust points, service cards, gallery preview, process, WhatsApp CTA |
| `services.html` | Four example service areas with anchor links (`#exterior`, `#interior`, `#technology`, `#wheels`) |
| `gallery.html` | Gallery grid — placeholder illustrations to swap for your own photos |
| `how-it-works.html` | 5-step enquiry-to-handover process |
| `about.html` | Where a real business tells its story (placeholder copy) |
| `faq.html` | Accessible `<details>` FAQ, including "Is this a real business? No." |
| `contact.html` | Enquiry form that prepares a prefilled WhatsApp message (nothing is stored on a server) |
| `404.html` | Branded not-found page for GitHub Pages |

- **WhatsApp enquiry CTA** on every page (floating button + hero/footer links)
  and a contact form that opens WhatsApp with the enquiry prefilled for the
  visitor to review and send. Service cards deep-link into the form
  (`contact.html?service=...`).
- **No hotlinked/copyrighted imagery:** all photos were replaced with one
  original local SVG placeholder (`assets/car-placeholder.svg`) and the Google
  Fonts import was removed in favour of a system font stack, so the site makes
  **zero third-party asset requests** and works offline/from `file://`.
- **Accessibility:** skip link, semantic landmarks, labelled nav with
  `aria-expanded`/`aria-current`, visible focus rings, alt text, live-region
  form status, `prefers-reduced-motion` support, responsive mobile menu
  (closes on link tap, Escape, outside tap, or resize).
- **SEO/social meta:** unique title + description per page, Open Graph and
  Twitter Card tags, SVG favicon, `robots.txt`.
- **Quality gate:** `scripts/check_site.py` (Python standard library only)
  verifies internal links/anchors, meta/OG tags, demo labelling, placeholder
  contacts, alt text, and that no hotlinked assets or old contact details
  creep back in. CI runs it plus the unit tests on every push/PR.

## Customise it for a real business (checklist)

1. **Brand:** search-and-replace `AutoRevive NG` and the `AR` mark
   (`assets/favicon.svg`, `.brand-mark`) with the real business name/logo.
2. **WhatsApp number (important):** replace the demo placeholder
   `2340000000000` everywhere — every `wa.me/2340000000000` link in the HTML
   pages and `DEMO_WHATSAPP_NUMBER` at the top of `js/main.js` — with the real
   number in international format, digits only (e.g. `2348xxxxxxxxx`). Until
   you do, enquiries go to a non-existent placeholder number.
3. **Email:** replace `hello@example.com` with the real business email.
4. **Photos:** replace `assets/car-placeholder.svg` references with photos you
   own or are licensed to use, and update the alt text/captions. Never present
   stock or someone else's work as your completed jobs.
5. **Copy & claims:** rewrite services, prices, turnaround, location, opening
   hours, qualifications and FAQs with facts you can evidence. Remove the demo
   banner/credit once the site is genuinely the business's own.
6. **Domain/meta:** set your real domain in `robots.txt` (and add a sitemap),
   and make `og:image` an absolute URL on your domain for reliable link previews.
7. Re-run the checker: `python3 scripts/check_site.py` (note: it asserts the
   demo placeholder is present — update `DEMO_NUMBER` in the script, or the
   check, once you go live with a real number).

## Run locally

```bash
python3 -m http.server 8000   # then open http://localhost:8000
python3 scripts/check_site.py # link/HTML/demo-labelling checks
python3 -m unittest discover -s tests -v
```

## Deploy with GitHub Pages

A ready-made workflow is included (`.github/workflows/pages.yml`); it stages
only the site files (`*.html`, `css/`, `js/`, `assets/`, `robots.txt`) and
deploys them, while `.github/workflows/ci.yml` runs the checker + tests.

1. Push this repository to GitHub.
2. In the repo, open **Settings → Pages** and set **Source: GitHub Actions**.
3. Push to `main` (or run the **Deploy to GitHub Pages** workflow manually
   from the Actions tab).
4. Open the published URL and test every page, the mobile menu, and the
   WhatsApp form on a real phone before sharing it.

Any static host works too (Netlify, Cloudflare Pages, a plain web server) —
just upload the HTML/CSS/JS/assets files; there is nothing to build.

## Want this for your workshop? (XanForge website offer)

XanForge builds and customises small-business websites like this one —
your branding, services, photos, real WhatsApp number and domain, deployed
and handed over with the source files.

- **Standard website: $200–$500** depending on pages, copywriting and extras.
- **Pilot offer: $150–$250** for a limited number of first clients, in
  exchange for honest feedback (and a testimonial only if you're happy).
- No fake reviews, no invented results: what you see in this demo is the
  actual template quality, and your site will only claim what your business
  can prove.

Contact **XanForge**: [xandamaestro@gmail.com](mailto:xandamaestro@gmail.com)
· WhatsApp/phone **+2347037950212**

## Licence

MIT — see [`LICENSE`](LICENSE). Copyright © 2026 Godbless Niboro.
You may use and adapt this template, including commercially; keep the licence
notice. The placeholder artwork is original to this template.
