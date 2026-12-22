"""Optional browser smoke test. Run from repository root with python -m tests.browser."""
from threading import Thread

from playwright.sync_api import sync_playwright
from waitress import create_server

from app import application


def check(page, width):
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.set_viewport_size({"width": width, "height": 850})
    page.goto("http://127.0.0.1:8765")
    page.wait_for_selector("#rates tr")
    assert page.locator("#total").inner_text() == "$13.75"
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.select_option("#model", "claude-haiku-4-5-20251001")
    assert page.inner_text("#total") == "$40.00"
    page.select_option("#model", "gpt-5-mini")
    page.click("#theme")
    page.fill("#calls", "100")
    assert page.inner_text("#total") == "$0.1375"
    page.click("text=Token estimator")
    page.fill("#sample", "abcdefgh")
    page.click("#use")
    assert page.input_value("#tin") == "2"
    page.click("nav >> text=Playground")
    page.select_option("#repeat", "3")
    page.click("#run")
    page.wait_for_selector("text=6 successful calls")
    assert page.locator("#results pre").count() == 6
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert "solar panels" not in page.evaluate("JSON.stringify(localStorage)")
    page.locator("#results button").first.click()
    assert page.inner_text("#valid") == "Valid JSON"
    page.fill("#json", "{broken}")
    page.click("#validate")
    assert page.inner_text("#valid") != "Valid JSON"
    page.reload()
    page.click("nav >> text=Usage")
    assert "6 calls" in page.inner_text("#summary")
    with page.expect_download() as download:
        page.click("#export")
    assert download.value.suggested_filename == "openllm-usage.json"
    page.select_option("#mode", "live")
    assert "0 calls" in page.inner_text("#summary")
    page.once("dialog", lambda dialog: dialog.accept())
    page.click("#clear")
    page.select_option("#mode", "demo")
    assert "0 calls" in page.inner_text("#summary")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors, errors
    print("Browser passed", width)


if __name__ == "__main__":
    server = create_server(application, host="127.0.0.1", port=8765)
    Thread(target=server.run, daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel="chrome")
            for width in (1280, 375):
                check(browser.new_page(), width)
            browser.close()
    finally:
        server.close()
