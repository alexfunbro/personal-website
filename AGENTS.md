# AGENTS.md — instructions for AI coding agents

## Scope
Static personal website of Iskander Bekishev (KBTU, Information Systems). Pages: Home, Education, Projects, Interests, Plans, Contact, 404. Three languages: Kazakh (`kk`), Russian (`ru`), English (`en`). Hosted on InfinityFree free hosting (Apache, static files + PHP only, no Node.js).

## Commands
- Run locally: `python3 -m http.server 8080` and open `http://localhost:8080`
- Test suite (19 automated checks incl. axe-core): `python3 tests/run_tests.py http://localhost:8080`
- Release: zip the web files (`*.html`, `css/`, `js/`, `fonts/`, `favicon.svg`, `.htaccess`) and upload to `htdocs/`

## Conventions
- Plain HTML5 + one stylesheet `css/style.css` + vanilla JS in `js/`. No frameworks, no npm packages, no build step.
- Every visible string, `aria-label`, `<title>` and meta description goes into `js/i18n.js` under a stable key, in all three languages. HTML elements reference keys with `data-i18n` / `data-i18n-attr`. English text in the HTML is only the no-JS fallback and must equal the `en` value.
- Write DOM text with `textContent` or `setAttribute`; never `innerHTML` with dynamic data.
- No inline `<script>`, no inline `style=""`, no inline event handlers (the Content-Security-Policy forbids them).
- External links: HTTPS only, `target="_blank" rel="noopener noreferrer"`.
- Visual style: pink & black theme. Colours, fonts and spacing come from CSS custom properties in `:root`; keep WCAG AA contrast. Every animation must be disabled under `prefers-reduced-motion: reduce`.
- Commit messages: `type(scope): summary` (feat, fix, refactor, docs, test, chore) and reference requirement IDs (FR-xx / NFR-xx) when relevant.

## Acceptance criteria (must stay true after any change)
- AC-01 Home shows name, programme and intro above the fold.
- AC-02/03 KZ/RU/EN buttons switch all text, title and `<html lang>`; the choice persists across pages and reloads.
- AC-04 Education shows KBTU, Information Systems, graduation 2028, School-Lyceum No. 1 (Ekibastuz) and completed subjects.
- AC-05 Projects show title, role, status; external links are safe.
- AC-06/07 Contact form shows localized errors and focuses the first invalid field; valid input opens a `mailto:` link.
- AC-08 No horizontal scroll at 320–375 px; hamburger menu works.
- AC-09 Skip link and visible focus for every interactive element.
- AC-10 Unknown URLs show the trilingual 404 page.

## Never do
- Never invent facts about the owner (awards, grades, jobs, technologies). If a fact is missing, ask or leave it out.
- Never publish phone numbers, home address, grades/GPA, student ID, document scans or photos of other people.
- Never add tracking, analytics, cookies, third-party scripts, or fonts loaded from other servers. Fonts are self-hosted in `fonts/` (OFL licences included) and must cover Kazakh Cyrillic.
- Never add a framework or a build step, or commit secrets/FTP passwords.
