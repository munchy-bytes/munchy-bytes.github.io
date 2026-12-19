"""Run in an isolated local HTTP server; never submit to production."""
import json
import os
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "review"
OUT.mkdir(exist_ok=True)
server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=ROOT / "docs"))
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}"
count = len(json.loads((ROOT / "docs/data/testimonials.json").read_text()))
try:
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ.get("CHROME") or None)
        for lang, path in [("en", "/memorial.html"), ("ar", "/ar/memorial.html")]:
            for width in (1440, 390):
                context = browser.new_context(viewport={"width": width, "height": 900}, reduced_motion="reduce")
                context.route("**/*", lambda route: route.continue_() if urlsplit(route.request.url).hostname == "127.0.0.1" else route.abort())
                page = context.new_page()
                page.goto(base + path, wait_until="domcontentloaded")
                expect(page.locator("html")).to_have_attribute("lang", lang)
                expect(page.locator("#words-grid .words-card")).to_have_count(count)
                expect(page.locator("#words-next")).to_be_visible()
                expect(page.locator("#words-form")).to_have_attribute("action", "#")
                overflow = page.evaluate("""() => ({width: innerWidth, scroll: document.documentElement.scrollWidth, elements: [...document.querySelectorAll('body *')].map(el=>({tag:el.tagName,id:el.id,cls:typeof el.className==='string'?el.className:'svg',l:Math.round(el.getBoundingClientRect().left),r:Math.round(el.getBoundingClientRect().right),w:Math.round(el.getBoundingClientRect().width)})).filter(el=>el.w>0&&(el.l<-2||el.r>innerWidth+2)).slice(0,30)})""")
                print("Layout:", lang, width, json.dumps(overflow), flush=True)
                assert overflow["scroll"] <= width + 2, f"{lang} {width}: horizontal overflow"
                page.screenshot(path=OUT / f"{lang}-{width}-hero.png", animations="disabled")
                page.locator("#words").scroll_into_view_if_needed()
                if lang == "ar":
                    expect(page.locator("html")).to_have_attribute("dir", "rtl")
                    button = page.locator(".words-card:not([hidden]) .words-original")
                    expect(button).to_be_visible()
                    quote = page.locator(".words-card:not([hidden]) blockquote")
                    expect(quote).to_have_attribute("lang", "ar")
                    button.click()
                    expect(quote).to_have_attribute("lang", "en")
                    button.click()
                    expect(quote).to_have_attribute("lang", "ar")
                page.screenshot(path=OUT / f"{lang}-{width}-words.png", animations="disabled")
                page.locator("#words-next").click()
                page.locator("#words-prev").click()
                page.locator("#words-directory-title").click()
                expect(page.locator("#words-directory")).to_have_attribute("open", "")
                page.locator("#encouragement-toggle").click()
                expect(page.locator("#encouragement-toggle")).to_have_attribute("aria-expanded", "true")
                page.locator("#encouragement-toggle").click()
                page.locator("#legacy").scroll_into_view_if_needed()
                page.screenshot(path=OUT / f"{lang}-{width}-legacy.png", animations="disabled")
                page.goto(base + path + "#words", wait_until="domcontentloaded")
                page.locator("#memorial-language-switch").click()
                expect(page).to_have_url(base + ("/ar/memorial.html" if lang == "en" else "/memorial.html") + "#words")
                context.close()
                print(f"PASS {lang} {width}px")
        browser.close()
finally:
    server.shutdown()
