"""Contrôle local des pages /app, sans contacter les boutiques."""
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
ROUTES = ("", "programs", "performance", "history", "pro", "trial", "goal")
CAMPAIGN = "utm_source=sessio&utm_medium=social&utm_campaign=demo"
EXTRA = "id=private_goal&email=private_mail&next=https%3A%2F%2Fexample.org"
STORES = {
    "app_store": "https://apps.apple.com/fr/app/sessio-carnet-de-musculation/id6769478512",
    "google_play": "https://play.google.com/store/apps/details?id=com.tymike94.sessio",
}


class LocalHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def check(browser, base, width, agent, preferred):
    page = browser.new_page(viewport={"width": width, "height": 840}, user_agent=agent)
    page.set_default_timeout(5000)
    external = []
    errors = []

    def intercept(route):
        request = route.request
        if request.url.startswith(base + "/"):
            return route.continue_()
        external.append((request.url, request.headers.get("referer")))
        return route.fulfill(status=204)

    page.route("**/*", intercept)
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
    for name in ROUTES:
        path = "/app/" + (name + "/" if name else "")
        # Les liens applicatifs peuvent arriver sans barre finale.
        full = base + path
        page.goto(full.rstrip("/") + "?" + CAMPAIGN + "&" + EXTRA + "#private_fragment")
        assert page.url == full + "?" + CAMPAIGN, page.url
        assert page.locator("h1").count() == 1
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert page.evaluate("!window.dataLayer && !localStorage.length && !sessionStorage.length")
        assert not external, external
        assert not errors, errors
        links = page.locator("a").evaluate_all("nodes => nodes.map(n => n.href)")
        assert all("private_" not in link for link in links), links
        assert [x for x in links if "utm_" in x] == (
            [base + "/app/?" + CAMPAIGN] if name else [])
        assert page.locator("[data-store]").first.get_attribute("data-store") == preferred
        for store, url in STORES.items():
            assert page.locator(f'[data-store="{store}"]').get_attribute("href") == url

    # Les clics externes sont interceptés localement, sans aucun envoi.
    for store, url in STORES.items():
        page.locator(f'[data-store="{store}"]').click()
        assert external.pop() == (url, None)
    page.locator('.nav-cta').click()
    assert page.url == base + "/app/?" + CAMPAIGN
    assert page.locator('a[href^="/app/"]').count() == 0
    for invalid in [EXTRA, CAMPAIGN + "&utm_campaign=dup",
                    CAMPAIGN.replace("demo", "private%40example.org"),
                    CAMPAIGN.replace("demo", "x" * 101)]:
        page.goto(base + "/app/goal/?" + invalid)
        assert page.url == base + "/app/goal/"
        assert page.locator(".nav-cta").get_attribute("href") == "/app/"
    assert not errors and not external, (errors, external)
    page.close()
    print(f"{width} px · {len(ROUTES)} pages OK")


def run():
    handler = partial(LocalHandler, directory=str(ROOT))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{server.server_port}"
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_EXECUTABLE"))
                check(browser, base, 360, "Mozilla/5.0 (Android 14)", "google_play")
                check(browser, base, 390, "Mozilla/5.0 (iPhone)", "app_store")
                check(browser, base, 1366, "Mozilla/5.0 (X11)", "app_store")
                browser.close()
        finally:
            server.shutdown()


if __name__ == "__main__":
    run()
