"""Browser smoke checks for the static agricultural observatory (CI only)."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'browser-output'


def main():
    OUT.mkdir(exist_ok=True)
    server = ThreadingHTTPServer(('127.0.0.1', 0),
        partial(SimpleHTTPRequestHandler, directory=str(ROOT / 'docs')))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    url = f'http://127.0.0.1:{server.server_address[1]}/'
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            for name, size in [('desktop', {'width': 1440, 'height': 1000}),
                               ('mobile', {'width': 390, 'height': 844})]:
                page = browser.new_page(viewport=size, device_scale_factor=1)
                errors = []
                page.on('pageerror', lambda error: errors.append(str(error)))
                response = page.goto(url, wait_until='load')
                assert response is not None and response.ok
                expect(page.locator('#overview')).to_be_visible()
                expect(page.locator('#overview')).to_contain_text('1,319,583')
                expect(page.locator('#matches')).to_contain_text('56 zero')
                expect(page.locator('#load-error')).to_be_hidden()
                expect(page.locator('#elements tr')).to_have_count(3)
                page.locator('#element-filter').select_option('flagged')
                expect(page.locator('#elements tr')).to_have_count(1)
                page.locator('#element-filter').select_option('all')
                page.locator('#year-mode').select_option('share')
                expect(page.locator('#years')).to_contain_text('80.4%')
                page.locator('#year-mode').select_option('count')
                expect(page.locator('#years')).to_contain_text('45')
                assert page.locator('.hero-art img').evaluate('(img) => img.complete && img.naturalWidth > 0')
                assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 1'), 'Horizontal overflow'
                assert not errors, errors
                page.evaluate('window.scrollTo(0,0)')
                page.screenshot(path=str(OUT / f'{name}.png'), full_page=True)
                page.close()
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
    print('Desktop and mobile dashboard smoke checks passed.')


if __name__ == '__main__':
    main()
