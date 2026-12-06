# Iskander Bekishev — personal website

Trilingual (Kazakh / Russian / English) static personal website, built for the KBTU Software Engineering assignment **TSIS #01 "Vibe-Coded Personal Website"** with an AI coding assistant (Claude, Anthropic).

- **Live:** see `04_Demo.txt` in the submission (InfinityFree subdomain, HTTPS)
- **Stack:** HTML5, one CSS file, vanilla JavaScript. No framework, no build step, no backend.
- **Look:** pink & black, display font Unbounded, animated marquee, sticker cards, moving blobs, letter wobble; all motion is switched off for visitors who ask for reduced motion.

## Structure

```
index.html  education.html  projects.html  interests.html  plans.html  contact.html  404.html
css/style.css        design tokens (CSS custom properties), layout, dark mode, animations
js/i18n.js           all translatable strings: window.TRANSLATIONS = { en, ru, kk }
js/main.js           language engine, mobile menu, active link, reveal animation
js/contact.js        contact form validation and mailto: hand-off
fonts/               self-hosted Unbounded, Onest, JetBrains Mono (woff2 + OFL licences)
favicon.svg          site icon (original)
.htaccess            UTF-8, custom 404, HTTPS redirect, security headers
docs/                requirements, design notes, Mermaid UML sources (docs/diagrams/*.mmd)
AGENTS.md            instructions for AI coding agents
```

## Run locally

Any static file server works, for example:

```bash
python3 -m http.server 8080
# open http://localhost:8080
```

Opening the files directly with `file://` also works, except that `localStorage` may be disabled by some browsers.

## Deploy to InfinityFree

1. Create a free InfinityFree account and a hosting account with a free subdomain (no purchased domain).
2. Open **Control Panel → Online File Manager** (or connect by FTP with the credentials from the client area).
3. Upload the contents of the release ZIP (HTML files, `css/`, `js/`, `fonts/`, `favicon.svg`, `.htaccess`) into the `htdocs/` folder. `.htaccess` must be uploaded too.
4. In the client area, make sure SSL is active for the subdomain, then open the `https://` address.
5. Check every page in all three languages on desktop and on a phone.

If the HTTPS redirect in `.htaccess` causes a redirect loop before SSL is active, comment out the `mod_rewrite` block until the certificate is issued.

## Add or edit a translation

1. Open `js/i18n.js`.
2. Every key exists in `en`, `ru` and `kk`. Edit the value, never the key.
3. To add a language (e.g. `tr`), copy the `en` object, translate all values, add `"tr"` to `SUPPORTED` in `js/main.js` and add a `<button data-lang="tr">` to the language switcher on every page.
4. Elements are linked to keys with `data-i18n="key"` (text) or `data-i18n-attr="aria-label:key"` (attributes). Titles and meta descriptions use `meta.<page>.title` / `meta.<page>.desc`.

## Licence

Code: MIT (see `LICENSE`). Personal text content © 2026 Iskander Bekishev. Icons are original inline SVG.

Third-party components (only these):

| Component | Source | Licence |
|---|---|---|
| Unbounded font (weight 800) | googlefonts/unbounded via @fontsource/unbounded | SIL Open Font License 1.1 (`fonts/LICENSE-unbounded.txt`) |
| Onest font (400, 700) | simpals/onest via @fontsource/onest | SIL Open Font License 1.1 (`fonts/LICENSE-onest.txt`) |
| JetBrains Mono font (500) | JetBrains/JetBrainsMono via @fontsource/jetbrains-mono | SIL Open Font License 1.1 (`fonts/LICENSE-jetbrains-mono.txt`) |
