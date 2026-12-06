import sys
from playwright.sync_api import sync_playwright
base = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8080"
out = "/home/claude/tests/shots"
pages = ["index","education","projects","interests","plans","contact"]
errs = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    for vp, size in [("desktop",(1280,900)),("mobile",(375,812))]:
        ctx = b.new_context(viewport={"width":size[0],"height":size[1]}, locale="en-US", reduced_motion="reduce")
        pg = ctx.new_page()
        pg.on("console", lambda m: m.type in ("error","warning") and errs.append(f"{vp} {m.text}"))
        pg.on("pageerror", lambda e: errs.append(f"{vp} PAGEERROR {e}"))
        for name in pages:
            pg.goto(f"{base}/{name}.html?lang=kk" if vp=="mobile" else f"{base}/{name}.html")
            pg.wait_for_timeout(300)
            sw = pg.evaluate("document.documentElement.scrollWidth")
            if sw > size[0]: errs.append(f"{vp} {name} horizontal overflow {sw}")
            pg.screenshot(path=f"{out}/{vp}_{name}.png", full_page=True)
        ctx.close()
    b.close()
print("\n".join(errs) or "no errors")
