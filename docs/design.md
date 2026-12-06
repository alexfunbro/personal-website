## T3. Software design and UML

### 3.1 Sitemap

```
Home (index.html)
├── Education (education.html)   — KBTU, major, high school, completed subjects
├── Projects (projects.html)     — project cards, skills
├── Interests (interests.html)   — hobbies, achievements, extracurricular
├── Plans (plans.html)           — future study and career
├── Contact (contact.html)       — links, form, privacy statement
└── 404 (404.html)               — error page, link Home
Every page: header (name · nav · KZ | RU | EN) and footer (© · privacy link)
```

### 3.2 Low-fidelity wireframes

```
DESKTOP (≥ 768 px)                          MOBILE (< 768 px)
+------------------------------------------+ +----------------------+
| Iskander B.  Home Edu Proj Int Plans Con | | Iskander B.  [≡]     |
|                           [KZ][RU][EN]   | | [KZ][RU][EN]         |
+------------------------------------------+ +----------------------+
|  H1  Name                                | | H1 Name              |
|  Short intro paragraph ........          | | intro ......         |
|  [ View projects ]  [ Contact ]          | | [View projects]      |
|                                          | | [Contact]            |
|  +--------+ +--------+ +--------+        | | +------------------+ |
|  | card   | | card   | | card   |        | | | card             | |
|  +--------+ +--------+ +--------+        | | +------------------+ |
|                                          | | | card             | |
+------------------------------------------+ +----------------------+
| © 2026 Iskander Bekishev · Privacy       | | © 2026 · Privacy     |
+------------------------------------------+ +----------------------+
```

Contact page: two-column (links | form) on desktop, stacked on mobile; form fields Name, Email, Message, Send; error text appears under each field.

### 3.3 UML diagrams (editable PlantUML source in `docs/diagrams/`)

- `use_case.puml` — use-case diagram (Visitor and Site owner)
- `sequence_language_switch.puml` — sequence diagram of language detection and switching
- `component.puml` — component diagram of pages, scripts, stylesheet and storage

{{DIAGRAM_IMAGES}}

### 3.4 Architecture

- **Static multi-page site.** Seven HTML pages share one stylesheet (`css/style.css`) and scripts in `js/`. There is no server code; InfinityFree only serves files.
- **Page / component structure.** Each page has the same header (brand, `<nav>` with links, language buttons, hamburger toggle), a `<main id="main">` with sections, and a footer. Shared behaviour (menu toggle, active link, reveal animation, language engine) is in `js/main.js`.
- **Navigation.** Flat navigation: every page is one click from every other page (NFR-02). The current page link gets `aria-current="page"`.
- **Language switching.** Elements carry `data-i18n="key"` (text) or `data-i18n-attr="attr:key"` (alt, placeholder, aria-label). On load `main.js` resolves the language in the order `?lang=` → `localStorage` → browser language → English, then sets `<html lang>`, the title, meta description and all texts from `js/i18n.js`. Clicking KZ/RU/EN re-renders without reload, stores the choice and updates the URL, and nav links carry `?lang=` so shared links open in the same language.
- **Storage.** Only `localStorage["lang"]` on the visitor's device. No cookies, no database, no server-side storage. Source files are backed up in the Bolt project, in a downloaded ZIP archive and on the hosting.

### 3.5 Design decisions and trade-offs

| ID | Decision | Alternatives | Trade-off |
|---|---|---|---|
| D1 | One JS dictionary (`i18n.js`) + `data-i18n` attributes | Three copies of every page (`/kk/`, `/ru/`, `/en/`) | + one HTML structure, translations can't drift structurally, easy to add a language. − Content is rendered by JS, so search engines and no-JS users see the default (English) text first. |
| D2 | Plain HTML/CSS/vanilla JS, no framework or build | React/Vite (Bolt default), Tailwind CDN | + runs on InfinityFree as-is, tiny page weight, nothing to rebuild. − More manual code for components; no hot module reloading. |
| D3 | No authentication / private area | PHP session login on InfinityFree | + no attack surface, nothing private to protect, no password storage. − Cannot show private photos (none are needed). |
| D4 | Contact form via `mailto:` | PHP `mail()` (blocked/limited on InfinityFree free plan), third-party form service | + no stored personal data, no third-party tracking. − Depends on visitor having a mail client; no delivery confirmation. |

**Reuse and licences:** no third-party libraries or components are used. All code was generated for this project in Bolt.new and reviewed/edited by me. Licence: MIT for code (see `LICENSE`), personal text content © Iskander Bekishev.
