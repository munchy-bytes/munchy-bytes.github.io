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
                page.evaluate("document.fonts.ready")
                switch = page.locator("#memorial-language-switch")
                expect(switch).to_have_text("English" if lang == "ar" else "عربي")
                expect(switch).to_have_css("border-top-width","1px")
                expect(switch).to_have_css("border-top-style","solid")
                expect(switch).to_have_css("height","38px")
                if lang == "ar":
                    gap=page.locator("#mb-bar").evaluate("el=>el.getBoundingClientRect().right-el.querySelector('#mb-open').getBoundingClientRect().right")
                    assert gap <= 25, f"Unexpected RTL header gutter: {gap}"

                expect(page.locator("#mb-bar .mb-settings #memorial-language-switch")).to_have_count(1)
                if lang == "ar":
                    expect(page.locator("#mb-bar nav")).to_have_css("justify-content", "center")
                    expect(page.locator("#mb-bar nav")).to_have_css("direction", "rtl")
                expect(switch).to_have_attribute("hreflang", "en" if lang == "ar" else "ar")
                assert switch.bounding_box()["width"] < 100
                research = page.locator("#research .publication-title, #research .publication-authors")
                expect(research).to_have_count(6)
                for entry in research.all():
                    expect(entry).to_have_attribute("lang","en")
                    expect(entry).to_have_attribute("dir","ltr")
                if lang == "ar":
                    for entry in research.all():
                        assert entry.evaluate("el=>getComputedStyle(el).textAlign") == "left"
                    for brand in page.locator(".site-header .brand, .footer-inner .brand").all():
                        assert brand.evaluate("el=>el.querySelector('img').getBoundingClientRect().left >= el.querySelector('strong').getBoundingClientRect().right")
                    expect(page.locator("#words-grid .words-card footer strong").filter(has_text="علي حامض")).to_have_count(1)
                    for footer in page.locator("#words-grid .words-card footer").all():
                        expect(footer).to_have_attribute("dir","rtl")
                        expect(footer.locator(".words-attribution")).to_have_css("text-align","right")
                        for detail in footer.locator("strong, small, .words-source").all():
                            expect(detail).to_have_css("text-align","right")
                    zahraa = page.locator("#words-grid .words-card").filter(has=page.locator("footer strong", has_text="زهراء سويدان"))
                    expect(zahraa).to_have_count(1)
                    expect(zahraa.locator("blockquote")).to_have_css("text-align","left")

                    page.locator("#research").screenshot(path=OUT / f"ar-{width}-research.png", animations="disabled")
                if lang == "ar":
                    # Font is real and loaded from the local preview, not a fallback.
                    result=page.evaluate("""async () => {
                        const heading=await document.fonts.load('700 24px "Noto Kufi Arabic"', 'أحمد');
                        const body=await document.fonts.load('400 16px "Noto Kufi Arabic"', 'أحمد');
                        return {heading:heading.length,body:body.length,family:getComputedStyle(document.body).fontFamily};
                    }""")
                    assert result["heading"] and result["body"] and "Noto Kufi Arabic" in result["family"], result
                    expect(page.locator(".hero-roles")).to_contain_text("خبير في هندسة البرمجيات")
                    expect(page.locator("#teaching")).to_contain_text("نظرية المخططات")
                    expect(page.locator("#student-achievements-title")).to_have_text("أثره في إنجازات طلابه")
                    expect(page.locator("#student-achievements-title")).to_have_css("text-align", "right")
                    expect(page.locator(".conference-post + figcaption a")).to_have_text("كلمة بعد تقديم البحث في المؤتمر على Linkedin")
                    expect(page.locator("#menacomm-translation summary")).to_have_text("اقرأ ترجمة المنشور")
                    expect(page.locator("#research")).to_contain_text("كود المصدر")
                    expect(page.locator("#cv-translation")).to_contain_text("عشر سنوات من الخبرة")
                    expect(page.locator("#cv-translation .cv-proverb")).to_contain_text("العلم كنز يرافق صاحبه أينما ذهب")
                    expect(page.locator("#journey-cv img")).to_have_attribute("src", "/FreeDevCertifications/assets/ahmad-traboulsi-cv-preview.png")
                    expect(page.locator(".conference-post img")).to_have_attribute("src", "assets/memorial/menacomm-hadi-tribute.jpg")
                else:
                    expect(page.locator("#cv-translation, #menacomm-translation")).to_have_count(0)
                footprint = page.locator("#digital-footprint")
                expect(footprint.locator("h2")).to_have_text("آثار رقمية باقية" if lang == "ar" else "A Lasting Digital Footprint")
                expect(footprint.locator(".footprint-card")).to_have_count(4)
                expect(footprint.locator("a")).to_have_count(4)
                expect(footprint.locator(".footprint-icon svg")).to_have_count(4)
                for icon in footprint.locator(".footprint-icon").all():
                    expect(icon).to_be_visible()
                    expect(icon).to_have_attribute("aria-hidden", "true")
                expect(page.locator('.chapter-nav a[href$="#digital-footprint"]')).to_have_count(1)
                expect(footprint).to_have_css("direction", "rtl" if lang == "ar" else "ltr")
                assert footprint.locator(".footprint-grid").evaluate("el=>getComputedStyle(el).gridTemplateColumns.split(' ').length") == (2 if width > 740 else 1)
                expect(footprint.locator(".footprint-copy")).to_have_count(4)
                graduation = page.locator(".conference-graduation")
                expect(graduation.locator("img")).to_have_attribute("src", "assets/memorial/lynn-graduation-tribute.png")
                expect(graduation.locator("figcaption a")).to_have_attribute("href", "https://www.linkedin.com/posts/lynn-el-moussaoui_yesterday-i-graduated-from-saint-joseph-university-activity-7483780627142725632-6E2_")
                expect(page.locator("#lynn-graduation-translation")).to_have_count(1 if lang == "ar" else 0)
                for card in footprint.locator(".footprint-card").all():
                    assert card.evaluate("el=>el.scrollWidth <= el.clientWidth + 1"), "Digital footprint card overflow"
                footprint.screenshot(path=OUT / f"{lang}-{width}-footprint.png", animations="disabled")
                flairs = page.locator("#flairs")
                expect(flairs.locator(".flair-choice")).to_have_count(3)
                prefix = "assets/memorial/flairs/" + ("ar/" if lang == "ar" else "")
                memorial_url = "https://munchy-bytes.github.io/" + ("ar/" if lang == "ar" else "") + "memorial.html"
                for appearance in ("light", "dark", "light"):
                    flairs.locator(f'input[name="flair-appearance"][value="{appearance}"]').check()
                    expect(flairs).to_have_attribute("data-flair-appearance", appearance)
                    suffix = "-dark" if appearance == "dark" else ""
                    for design in ("signature", "badge", "seal"):
                        card = flairs.locator(f'[data-flair-design="{design}"]')
                        file_path = f"{prefix}{design}{suffix}.svg"
                        expect(card.locator("img")).to_have_attribute("src", file_path)
                        expect(card.locator(".flair-stage a")).to_have_attribute("href", file_path)
                        code = card.locator("textarea").input_value()
                        assert f'href="{memorial_url}"' in code and f'/{file_path}"' in code
                        assert ('وفاءً لذكرى أحمد طرابلسي' in code) == (lang == "ar")
                        expect(card.locator("img")).to_have_attribute("height", "88" if design == "seal" and lang == "ar" else {"signature":"64","badge":"48","seal":"72"}[design])
                        assert (ROOT / "docs" / file_path).is_file(), file_path
                        card.locator("img").scroll_into_view_if_needed()
                        expect(card.locator("img")).to_be_visible()
                        assert card.locator("img").evaluate("async el=>{await el.decode();return el.naturalWidth>0}"), file_path
                    flairs.screenshot(path=OUT / f"{lang}-{width}-flairs-{appearance}.png", animations="disabled")

                overflow = page.evaluate("""() => ({width: innerWidth, scroll: document.documentElement.scrollWidth, elements: [...document.querySelectorAll('body *')].map(el=>({tag:el.tagName,id:el.id,cls:typeof el.className==='string'?el.className:'svg',l:Math.round(el.getBoundingClientRect().left),r:Math.round(el.getBoundingClientRect().right),w:Math.round(el.getBoundingClientRect().width)})).filter(el=>el.w>0&&(el.l<-2||el.r>innerWidth+2)).slice(0,30)})""")
                print("Layout:", lang, width, json.dumps(overflow), flush=True)
                assert overflow["scroll"] <= width + 2, f"{lang} {width}: horizontal overflow"
                page.evaluate("window.scrollTo(0,0)")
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
                if lang == "ar":
                    page.locator("#cv-translation").scroll_into_view_if_needed()
                    page.locator("#cv-translation").screenshot(path=OUT / f"{lang}-{width}-cv-translation.png", animations="disabled")
                    page.locator("#menacomm-translation summary").click()
                    expect(page.locator("#menacomm-translation")).to_have_attribute("open", "")
                    expect(page.locator("#menacomm-translation")).to_contain_text("قريتي الجنوبية")
                    page.locator("#menacomm-translation").screenshot(path=OUT / f"{lang}-{width}-menacomm-translation.png", animations="disabled")
                    assert page.evaluate("document.documentElement.scrollWidth") <= width + 2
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
