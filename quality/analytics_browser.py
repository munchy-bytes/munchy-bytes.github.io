"""Browser regression for shared consent, using the assembled local Pages site.

Intercept the production hostname and Google tag: never transmit test analytics.
"""
import os
from pathlib import Path
from urllib.parse import unquote, urlsplit
from playwright.sync_api import sync_playwright

ROOT = Path("site").resolve()
ORIGIN = "https://munchy-bytes.github.io"
KEY = "mb-community-analytics-consent-v1"
TAG = "G-KPLMJVE136"
PAGES = ["/", "/memorial.html", "/FreeDevCertifications/",
         "/FreeDevCertifications/archive.html", "/FreeDevCertifications/discounts.html",
         "/CommunityWriterPrograms/", "/CommunityWriterPrograms/guide.html",
         "/CommunityWriterPrograms/ai-detectors.html", "/ProfileCompass/"]


def check(browser, width):
    context = browser.new_context(viewport={"width": width, "height": 850})
    tag_requests = []

    def intercept(route):
        url = urlsplit(route.request.url)
        if url.hostname == "www.googletagmanager.com" and url.path == "/gtag/js":
            tag_requests.append(route.request.url)
            route.fulfill(status=200, content_type="application/javascript", body="/* analytics stub; no analytics transmitted */")
        elif url.hostname == "munchy-bytes.github.io":
            target = (ROOT / unquote(url.path).lstrip("/")).resolve()
            if target.is_dir():
                target /= "index.html"
            if target.is_relative_to(ROOT) and target.is_file():
                route.fulfill(path=str(target))
            else:
                route.fulfill(status=404, body="Not found")
        else:
            route.abort()

    context.route("**/*", intercept)
    page = context.new_page()
    page.goto(ORIGIN + "/memorial.html?test_private=not-collected#words", wait_until="domcontentloaded")
    panel = page.locator("#mb-analytics-consent")
    panel.wait_for(state="visible")
    assert not tag_requests, "Tag loaded before consent"
    assert page.evaluate("window.dataLayer === undefined"), "Analytics queues created before consent"
    assert panel.get_by_role("button", name="Decline").is_visible()
    rect = panel.bounding_box()
    assert abs(rect["x"]) < 2 and abs(rect["width"] - width) < 2, "Consent bar must span viewport"
    assert abs(rect["y"] + rect["height"] - 850) < 2, "Consent bar must sit at viewport bottom"
    assert rect["height"] < (90 if width > 600 else 145), f"Consent bar too tall: {rect}"
    assert panel.get_by_role("button", name="Allow").bounding_box()["width"] == panel.get_by_role("button", name="Decline").bounding_box()["width"], "Choices must have equal prominence"
    panel.get_by_role("button", name="Allow").click()
    page.wait_for_function("window.dataLayer?.some(x => x[0] === 'event' && x[1] === 'page_view')")
    page.wait_for_function("document.querySelector('script[src*=googletagmanager]') !== null")
    assert page.evaluate("localStorage.getItem('" + KEY + "')") == "granted"
    assert page.evaluate("Array.from(dataLayer.find(x=>x[0]==='event'&&x[1]==='page_view'))[2].page_location") == ORIGIN + "/memorial.html"

    for path in PAGES:
        page.goto(ORIGIN + path, wait_until="domcontentloaded")
        page.wait_for_function("window.dataLayer?.some(x => x[0] === 'event' && x[1] === 'page_view')")
        assert page.locator("#mb-analytics-consent").is_hidden(), path
        events = page.evaluate("dataLayer.filter(x=>x[0]==='event'&&x[1]==='page_view').length")
        assert events == 1, f"{path}: {events} page views"
        assert page.get_by_role("button", name="Privacy settings").count() == 1, path

    page.get_by_role("button", name="Privacy settings").click()
    page.locator("#mb-analytics-consent").get_by_role("button", name="Decline").click()
    assert page.evaluate("window['ga-disable-" + TAG + "']") is True
    page.goto(ORIGIN + "/", wait_until="domcontentloaded")
    page.wait_for_selector("#mb-analytics-consent", state="attached")
    assert page.locator("#mb-analytics-consent").is_hidden()
    assert page.evaluate("window.dataLayer === undefined")
    assert page.evaluate("localStorage.getItem('" + KEY + "')") == "denied"
    context.close()
    print(f"PASS {width}px: nine page routes, explicit consent, one sanitized page view, shared choice, and withdrawal")


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=os.environ.get("CHROME") or None, args=["--no-sandbox"])
    check(browser, 1280)
    check(browser, 390)
    browser.close()
