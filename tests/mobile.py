"""Run from the repository root with Python, playwright and Chromium."""
import shutil
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright

class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=shutil.which("chromium"))
    page = browser.new_page(viewport={"width": 360, "height": 800})
    page.set_default_timeout(6000)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    url = f"http://localhost:{server.server_port}/"
    import sys
    sys.path.insert(0, "scripts")
    from build_news import render_page, datetime, KST

    body = "".join(f'<section id="{key}"><article class="story">{headline}</article></section>'
                   for key, headline in [("one", "오늘 경제"), ("two", "내일 경제")])
    html = render_page(datetime.now(KST), body, '<a href="#one">1</a><a href="#two">2</a>',
                       {"outlets": 2, "items": 2}, "", [], "", "", "")
    page.set_content(html)
    page.fill("#findStory", "경제   내일")
    assert page.locator(".story:visible").all_text_contents() == ["내일 경제"]
    page.fill("#findStory", "없는단어")
    assert not page.locator(".story:visible").count()
    page.fill("#findStory", "")
    assert page.locator(".story:visible").all_text_contents() == ["오늘 경제"]
    assert not errors, errors
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    browser.close()
server.shutdown()
