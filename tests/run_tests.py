"""Automated test suite for the personal website (T6).
Usage: python3 tests/run_tests.py <base-url> [browser-executable]
Prints a results table and writes tests/results-<host>.json."""
import json, re, sys, urllib.parse, os
from playwright.sync_api import sync_playwright

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8080").rstrip("/")
EXE = sys.argv[2] if len(sys.argv) > 2 else "/usr/bin/google-chrome"
AXE = os.environ.get("AXE_PATH", "/opt/mm/node_modules/axe-core/axe.min.js")
PAGES = ["index", "education", "projects", "interests", "plans", "contact"]
results = []

def record(tid, name, ac, ok, detail=""):
    results.append({"id": tid, "name": name, "ac": ac, "result": "PASS" if ok else "FAIL", "detail": detail})

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=EXE, args=["--no-sandbox"])
    ctx = browser.new_context(viewport={"width": 1280, "height": 900}, locale="en-US")
    page = ctx.new_page()
    console_errors = []
    page.on("console", lambda m: m.type == "error" and console_errors.append(m.text))
    page.on("pageerror", lambda e: console_errors.append(str(e)))

    # TC-01 every page loads with HTTP 200 and an h1
    bad = []
    for n in PAGES:
        r = page.goto(f"{BASE}/{n}.html")
        if not r or r.status != 200 or page.locator("h1").count() != 1:
            bad.append(n)
    record("TC-01", "All 6 main pages load (HTTP 200, exactly one h1)", "AC-01, AC-04, AC-05", not bad, ", ".join(bad) or "6/6 pages OK")

    # TC-02 navigation: every nav link from every page reaches the right page
    bad = []
    for n in PAGES:
        page.goto(f"{BASE}/{n}.html")
        hrefs = page.eval_on_selector_all(".site-nav a", "els => els.map(e => e.getAttribute('href'))")
        if len(hrefs) != 6: bad.append(f"{n}: {len(hrefs)} links")
        cur = page.get_attribute(".site-nav a[aria-current='page']", "data-page-link")
        if cur != n: bad.append(f"{n}: aria-current={cur}")
    record("TC-02", "Navigation: 6 links on every page, active page marked with aria-current", "NFR-02", not bad, "; ".join(bad) or "36 links checked")

    # TC-03 language switching changes text, title and html lang
    page.goto(f"{BASE}/index.html")
    ok = True; det = []
    for code, word in [("kk", "Басты бет"), ("ru", "Главная"), ("en", "Home")]:
        page.click(f".lang-switch button[data-lang='{code}']")
        lang = page.evaluate("document.documentElement.lang")
        nav = page.inner_text(".site-nav a[data-page-link='index']")
        pressed = page.get_attribute(f".lang-switch button[data-lang='{code}']", "aria-pressed")
        if lang != code or nav != word or pressed != "true":
            ok = False; det.append(f"{code}: lang={lang} nav={nav} pressed={pressed}")
    record("TC-03", "Language switch KZ/RU/EN updates text, <html lang> and button state", "AC-02", ok, "; ".join(det) or "3 languages OK")

    # TC-04 persistence across pages and reload
    page.goto(f"{BASE}/index.html")
    page.click(".lang-switch button[data-lang='kk']")
    page.click(".site-nav a[data-page-link='education']")
    page.wait_for_load_state()
    l1 = page.evaluate("document.documentElement.lang")
    page.goto(f"{BASE}/plans.html")
    l2 = page.evaluate("document.documentElement.lang")
    page.reload()
    l3 = page.evaluate("document.documentElement.lang")
    record("TC-04", "Chosen language persists after navigation, direct URL and reload", "AC-03", l1 == l2 == l3 == "kk", f"{l1}/{l2}/{l3}")

    # TC-05 ?lang= URL parameter has priority
    page.goto(f"{BASE}/projects.html?lang=ru")
    t = page.title()
    record("TC-05", "?lang=ru opens Russian version with translated <title>", "AC-02", page.evaluate("document.documentElement.lang") == "ru" and "Проекты" in t, t)

    # TC-06 translation completeness
    dicts = page.evaluate("window.TRANSLATIONS")
    keys = {l: set(d) for l, d in dicts.items()}
    missing = {l: sorted(keys["en"] - k) for l, k in keys.items() if keys["en"] - k}
    empty = [f"{l}:{k}" for l, d in dicts.items() for k, v in d.items() if not str(v).strip()]
    used = set()
    for n in PAGES + ["404"]:
        page.goto(f"{BASE}/{n}.html")
        used |= set(page.eval_on_selector_all("[data-i18n]", "els => els.map(e => e.dataset.i18n)"))
        for a in page.eval_on_selector_all("[data-i18n-attr]", "els => els.map(e => e.dataset.i18nAttr)"):
            used |= {x.split(':')[1].strip() for x in a.split(';')}
    undefined = sorted(used - keys["en"])
    record("TC-06", "Translation completeness: same keys in kk/ru/en, no empty values, no undefined keys",
           "FR-08", not missing and not empty and not undefined,
           f"{len(keys['en'])} keys x 3 languages; missing={missing or 0}; empty={len(empty)}; undefined={undefined or 0}")

    # TC-07 Kazakh characters and UTF-8
    page.goto(f"{BASE}/education.html?lang=kk")
    txt = page.inner_text("body")
    letters = [c for c in "әғқңөұүі" if c in txt.lower()]
    charset = page.evaluate("document.characterSet")
    record("TC-07", "UTF-8 and Kazakh-specific letters render on Kazakh page", "NFR-08", charset == "UTF-8" and len(letters) >= 7, f"charset={charset}; letters found: {''.join(letters)}")

    # TC-08 responsive: no horizontal overflow at 320/375/768/1920
    bad = []
    for w in (320, 375, 768, 1024, 1140, 1920):
        page.set_viewport_size({"width": w, "height": 900})
        for n in PAGES:
            page.goto(f"{BASE}/{n}.html?lang=kk")
            sw = page.evaluate("document.documentElement.scrollWidth")
            if sw > w: bad.append(f"{n}@{w}px={sw}")
            hh = page.evaluate("document.querySelector('.site-header').offsetHeight")
            if w >= 1140 and hh > 80: bad.append(f"{n}@{w}px header wraps ({hh}px)")
    record("TC-08", "Responsive: no horizontal scroll at 320/375/768/1024/1140/1920 px and one-row header on desktop (Kazakh = longest text)", "AC-08", not bad, ", ".join(bad) or "36 page/width combinations OK")

    # TC-09 hamburger menu
    page.set_viewport_size({"width": 375, "height": 812})
    page.goto(f"{BASE}/index.html")
    hidden_before = not page.is_visible(".site-nav a[data-page-link='plans']")
    page.click(".menu-toggle")
    visible_after = page.is_visible(".site-nav a[data-page-link='plans']")
    exp = page.get_attribute(".menu-toggle", "aria-expanded")
    page.keyboard.press("Escape")
    closed = not page.is_visible(".site-nav a[data-page-link='plans']")
    record("TC-09", "Mobile hamburger opens/closes the menu, aria-expanded updates, Escape closes", "AC-08", hidden_before and visible_after and exp == "true" and closed, f"before hidden={hidden_before}, open={visible_after}, aria-expanded={exp}, esc closed={closed}")
    page.set_viewport_size({"width": 1280, "height": 900})

    # TC-10 form validation, empty submit
    page.goto(f"{BASE}/contact.html?lang=en")
    page.click("#contact-form button[type=submit]")
    focused = page.evaluate("document.activeElement.id")
    errs = [page.inner_text(f"#{f}-error") for f in ("name", "email", "message")]
    inv = [page.get_attribute(f"#{f}", "aria-invalid") for f in ("name", "email", "message")]
    record("TC-10", "Empty form: 3 error messages, aria-invalid, focus on first invalid field", "AC-06", all(errs) and inv == ["true"] * 3 and focused == "name", f"focus={focused}; aria-invalid={inv}")

    # TC-11 invalid email + localized errors after language switch
    page.fill("#name", "Test User"); page.fill("#email", "not-an-email"); page.fill("#message", "Hello, this is a test message.")
    page.click("#contact-form button[type=submit]")
    en_err = page.inner_text("#email-error"); focused = page.evaluate("document.activeElement.id")
    page.click(".lang-switch button[data-lang='kk']")
    kk_err = page.inner_text("#email-error")
    record("TC-11", "Invalid email rejected; error text re-translated when language changes", "AC-06", "valid email" in en_err and "пошта" in kk_err and focused == "email", f"en='{en_err}' | kk='{kk_err}'")

    # TC-12 valid form builds a correct mailto link (navigation intercepted)
    page.goto(f"{BASE}/contact.html?lang=en")
    page.fill("#name", "Aigerim"); page.fill("#email", "aigerim@example.com"); page.fill("#message", "Сәлем! Testing <script>alert(1)</script> & symbols.")
    page.click("#contact-form button[type=submit]")
    page.wait_for_timeout(500)
    status = page.inner_text("#form-status")
    record("TC-12", "Valid form: success status shown, no errors, mailto hand-off (no server request)", "AC-07",
           "email app" in status and not page.inner_text("#email-error"), f"status='{status}'")

    errors_before_404 = list(console_errors)
    # TC-13 404 page
    r = page.goto(f"{BASE}/this-page-does-not-exist-123.html")
    page.wait_for_timeout(300)
    del console_errors[len(errors_before_404):]  # the deliberate 404 request itself is expected
    is404 = r.status == 404
    has_link = page.locator("a[href^='/index.html']").count() > 0
    trilingual = "Бет табылмады" in page.inner_text("body")
    record("TC-13", "Unknown URL returns 404 with trilingual error page and link Home", "AC-10", is404 and has_link and trilingual, f"status={r.status}, home link={has_link}, kk text={trilingual}")

    # TC-14 keyboard: skip link first, visible focus
    page.goto(f"{BASE}/index.html")
    page.keyboard.press("Tab")
    first = page.evaluate("document.activeElement.className")
    outline = page.evaluate("getComputedStyle(document.activeElement).outlineStyle")
    page.keyboard.press("Enter")
    page.wait_for_timeout(200)
    at_main = page.evaluate("location.hash")
    record("TC-14", "Keyboard: Tab focuses skip link first with visible outline; Enter jumps to #main", "AC-09", "skip-link" in first and outline != "none" and at_main == "#main", f"first={first}, outline={outline}, hash={at_main}")

    # TC-15 automated accessibility scan (axe-core, WCAG 2.1 A/AA)
    axe_src = open(AXE, encoding="utf-8").read()
    viol = {}
    axe_ctx = browser.new_context(viewport={"width": 1280, "height": 900}, bypass_csp=True)  # CSP would block the injected axe script
    apage = axe_ctx.new_page()
    for n in PAGES + ["404"]:
        for lang in ("en", "kk"):
            apage.goto(f"{BASE}/{n}.html?lang={lang}")
            apage.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            apage.wait_for_timeout(1500)  # let reveal/fade-in animations finish before measuring contrast
            apage.add_script_tag(content=axe_src)
            res = apage.evaluate("async () => (await axe.run(document, {runOnly: ['wcag2a','wcag2aa','wcag21a','wcag21aa']})).violations.map(v => v.id + ':' + v.nodes.length)")
            if res: viol[f"{n}/{lang}"] = res
    axe_ctx.close()
    record("TC-15", "axe-core WCAG 2.1 A/AA scan, 7 pages x 2 languages", "NFR-03", not viol, json.dumps(viol, ensure_ascii=False) if viol else "0 violations")

    # TC-16 external links safe, no http:// links
    bad = []
    for n in PAGES:
        page.goto(f"{BASE}/{n}.html")
        for a in page.eval_on_selector_all("a[href]", "els => els.map(e => [e.getAttribute('href'), e.target, e.rel])"):
            href, target, rel = a
            if href.startswith("http://"): bad.append(f"{n}: http link {href}")
            if href.startswith("https://") and (target != "_blank" or "noopener" not in rel): bad.append(f"{n}: unsafe {href}")
    record("TC-16", "Links: no http:// links; external links use target=_blank rel=noopener", "NFR-05, AC-05", not bad, "; ".join(bad) or "all links OK")

    # TC-17 security: CSP present; served HTML has no inline scripts, styles or event handlers
    bad = []
    for n in PAGES + ["404"]:
        resp = page.goto(f"{BASE}/{n}.html")
        src = resp.text()
        if 'http-equiv="Content-Security-Policy"' not in src: bad.append(f"{n}: no CSP")
        if re.search(r"\sstyle=|\son[a-z]+=", src): bad.append(f"{n}: inline style/handler")
        if re.search(r"<script(?![^>]*\ssrc=)[^>]*>", src): bad.append(f"{n}: inline script")
    record("TC-17", "Security: CSP meta on every page; served HTML has no inline scripts, styles or event handlers", "NFR-05", not bad, "; ".join(bad) or "7 pages OK")

    # TC-18 page weight
    sizes = {}
    for n in PAGES:
        total = [0]
        def on_resp(resp, total=total):
            try: total[0] += len(resp.body())
            except Exception: pass
        page.on("response", on_resp)
        page.goto(f"{BASE}/{n}.html", wait_until="networkidle")
        page.remove_listener("response", on_resp)
        sizes[n] = round(total[0] / 1024, 1)
    record("TC-18", "Performance: total transferred size per page < 500 KB", "NFR-06", max(sizes.values()) < 500, f"max {max(sizes.values())} KB ({json.dumps(sizes)})")

    record("TC-19", "No JavaScript console errors during the whole run", "NFR-07", not console_errors, "; ".join(console_errors[:5]) or "0 errors")
    browser.close()

w = max(len(r["name"]) for r in results)
for r in results:
    print(f'{r["id"]}  {r["result"]}  {r["name"]}\n        {r["detail"]}')
passed = sum(r["result"] == "PASS" for r in results)
print(f"\n{passed}/{len(results)} passed")
host = urllib.parse.urlparse(BASE).netloc.replace(":", "_")
os.makedirs("tests", exist_ok=True)
json.dump(results, open(f"tests/results-{host}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
