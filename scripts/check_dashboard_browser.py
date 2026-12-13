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
                # Test the fallback-font layout without any external requests.
                page.route('https://fonts.googleapis.com/**', lambda route: route.abort())
                page.route('https://fonts.gstatic.com/**', lambda route: route.abort())
                page.context.grant_permissions(['clipboard-read', 'clipboard-write'])
                errors = []
                page.on('pageerror', lambda error: errors.append(str(error)))
                response = page.goto(url, wait_until='load')
                assert response is not None and response.ok
                expect(page.locator('#start-here')).to_be_visible()
                expect(page.locator('.start-card')).to_have_count(4)
                expect(page.locator('.hero-actions a[href="#start-here"]')).to_be_visible()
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
                expect(page.locator('#verification-content')).to_be_visible()
                expect(page.locator('#verified')).to_have_text('Original dataset fingerprint matched')
                expect(page.locator('#revision')).to_have_text('9 October 2026')
                expect(page.locator('#verified-date')).to_have_text('13 December 2026')
                expect(page.locator('#fingerprint')).to_be_hidden()
                page.locator('#technical summary').click()
                expect(page.locator('#fingerprint')).to_be_visible()
                expect(page.locator('#fingerprint')).to_have_text(
                    '327f70a2230032d3966d6e9583ec5caf0e9416aa9fd91b444e02f6b8665c984d')
                page.locator('#copy-hash').click()
                expect(page.locator('#copy-status')).to_have_text('Copied')
                assert page.evaluate('navigator.clipboard.readText()') == page.locator('#fingerprint').inner_text()
                page.locator('#technical summary').click()
                expect(page.locator('#fingerprint')).to_be_hidden()
                assert not errors, errors
                page.evaluate('window.scrollTo(0,0)')
                page.screenshot(path=str(OUT / f'{name}.png'), full_page=True)
                # First-visit regression: navigate from the homepage tool card.
                page.locator('.start-card[data-tool="audit"] a.button').click()
                expect(page.locator('#workspace')).to_be_visible()
                assert page.url.endswith('data-lab.html#workspace')
                expect(page.locator('#results')).to_be_hidden()
                page.locator('#sample').click()
                expect(page.locator('#results')).to_be_visible()
                expect(page.locator('#result-metrics')).to_contain_text('6')
                expect(page.locator('#result-body tr')).to_have_count(3)
                page.locator('#finding-filter').select_option('error')
                expect(page.locator('#result-body tr')).to_have_count(2)
                expect(page.locator('#result-body')).to_contain_text('Unsupported mass unit')
                expect(page.locator('#result-body')).to_contain_text('positive decimal')
                with page.expect_download() as download_info:
                    page.locator('#download').click()
                report = download_info.value
                assert report.suggested_filename == 'openharvest-audit-report.json'
                page.locator('input[name="mode"][value="compare"]').check()
                expect(page.locator('#results')).to_be_hidden()
                page.locator('#sample').click()
                expect(page.locator('#result-body tr')).to_have_count(6)
                expect(page.locator('#result-body')).to_contain_text('001234')
                page.locator('#reset').click()
                expect(page.locator('#results')).to_be_hidden()
                page.locator('#before-file').set_input_files({'name':'original.csv','mimeType':'text/csv','buffer':b'row_id,value\n001,old\n'})
                page.locator('#after-file').set_input_files({'name':'edited.csv','mimeType':'text/csv','buffer':b'row_id,value\n001,new\n'})
                page.locator('#run').click()
                expect(page.locator('#result-body')).to_contain_text('old')
                expect(page.locator('#result-body')).to_contain_text('new')
                assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 1'), 'Data Lab horizontal overflow'
                assert not errors, errors
                page.evaluate('window.scrollTo(0,0)')
                page.screenshot(path=str(OUT / f'data-lab-{name}.png'), full_page=True)
                page.goto(url + 'harvest-atlas.html', wait_until='load')
                expect(page.locator('#atlas-content')).to_be_visible()
                expect(page.locator('#atlas-status')).to_contain_text('182 area codes')
                expect(page.locator('#atlas-detail-title')).to_have_text('India')
                expect(page.locator('#atlas-detail')).to_contain_text('5,665')
                page.locator('#atlas-search').fill('England')
                expect(page.locator('#atlas-rows')).to_contain_text('United Kingdom')
                page.locator('#atlas-rows button').first.click()
                expect(page.locator('#atlas-detail-title')).to_contain_text('United Kingdom')
                expect(page.locator('#atlas-detail')).to_contain_text('10,627')
                assert page.locator('#atlas-map path[data-area]').count() > 100
                page.locator('#atlas-mode').select_option('cereal')
                assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 1'), 'Atlas horizontal overflow'
                assert not errors, errors
                page.evaluate('window.scrollTo(0,0)')
                page.screenshot(path=str(OUT / f'harvest-atlas-{name}.png'), full_page=True)
                page.locator('#atlas-explore').click()
                expect(page.locator('#series-title')).to_contain_text('United Kingdom')
                expect(page.locator('#currency option')).to_have_count(3)
                page.locator('#currency').select_option('5530')
                expect(page.locator('#chart-unit')).to_contain_text('Local currency units/t')
                page.goto(url + 'crop-explorer.html', wait_until='load')
                expect(page.locator('#crop-results')).to_be_visible()
                expect(page.locator('#source-summary')).to_contain_text('annual price observations')
                expect(page.locator('#area option')).to_have_count(182)
                expect(page.locator('#crop-chart circle').first).to_be_visible()
                csv_fixture = (
                    'Area Code,Area,Item Code,Item,Element Code,Year,Months,Unit,Value,Flag,Note\n'
                    '001,Test area,15,Wheat,5532,2020,Annual value,USD,123.40,A,synthetic\n'
                    '001,Test area,15,Wheat,5532,2022,Annual value,USD,250.00,E,synthetic\n'
                ).encode('utf-8')
                page.locator('#crop-file').set_input_files({'name':'test.csv','mimeType':'text/csv','buffer':csv_fixture})
                page.locator('#crop-load').click()
                expect(page.locator('#crop-results')).to_be_visible()
                expect(page.locator('#source-summary')).to_contain_text('Local CSV loaded')
                expect(page.locator('#series-title')).to_have_text('Wheat · Test area')
                expect(page.locator('#crop-rows tr')).to_have_count(3)
                expect(page.locator('#crop-rows')).to_contain_text('123.40')
                expect(page.locator('#crop-rows')).to_contain_text('No reported observation')
                expect(page.locator('#crop-chart circle')).to_have_count(2)
                expect(page.locator('#crop-chart polyline')).to_have_count(0)
                with page.expect_download() as crop_download:
                    page.locator('#crop-download').click()
                assert crop_download.value.suggested_filename == 'openharvest-crop-series.json'
                assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 1'), 'Crop Explorer horizontal overflow'
                assert not errors, errors
                page.evaluate('window.scrollTo(0,0)')
                page.screenshot(path=str(OUT / f'crop-explorer-{name}.png'), full_page=True)
                page.goto(url + 'market-watch.html', wait_until='load')
                expect(page.locator('#msp-rows tr')).to_have_count(17)
                page.locator('#msp-search').fill('paddy')
                expect(page.locator('#msp-rows tr')).to_have_count(2)
                expect(page.locator('#msp-rows')).to_contain_text('2,441')
                page.locator('#msp-search').fill('')
                page.locator('#msp-season').select_option('rabi')
                expect(page.locator('#msp-rows tr')).to_have_count(6)
                expect(page.locator('#msp-rows')).to_contain_text('2,610')
                page.locator('input[name="watch"][value="mandi"]').check()
                fixture = ('State,District,Market,Commodity,Variety,Grade,Arrival_Date,Min Price,Max Price,Modal Price\n'
                           'Test State,Test District,Test Mandi,Maize,Local,A,2026-12-01,10,30,20\n'
                           'Test State,Test District,Test Mandi,Rice,Local,A,2026-12-02,30,10,0\n').encode()
                page.locator('#mandi-file').set_input_files({'name':'synthetic.csv','mimeType':'text/csv','buffer':fixture})
                page.locator('#mandi-unit').check()
                page.locator('#mandi-load').click()
                expect(page.locator('#mandi-results')).to_be_visible()
                expect(page.locator('#mandi-rows tr')).to_have_count(2)
                page.locator('#mandi-review').check()
                expect(page.locator('#mandi-rows tr')).to_have_count(1)
                expect(page.locator('#mandi-rows')).to_contain_text('Zero price')
                with page.expect_download() as national_download:
                    page.locator('#mandi-download').click()
                assert national_download.value.suggested_filename == 'openharvest-mandi-selection.json'
                page.locator('#mandi-clear').click()
                expect(page.locator('#mandi-results')).to_be_hidden()
                page.locator('input[name="watch"][value="uk"]').check()
                expect(page.locator('#uk-status')).to_contain_text('198 selected observations')
                expect(page.locator('#uk-results')).to_be_visible()
                expect(page.locator('#uk-series option')).to_have_count(6)
                expect(page.locator('#uk-chart circle')).to_have_count(33)
                expect(page.locator('#uk-metrics')).to_contain_text('125.43')
                page.locator('#uk-series').select_option('input|all_agricultural_inputs')
                expect(page.locator('#uk-metrics')).to_contain_text('137.5')
                with page.expect_download() as uk_download:
                    page.locator('#uk-download').click()
                assert uk_download.value.suggested_filename == 'openharvest-uk-index.json'
                assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 1'), 'Market Watch horizontal overflow'
                assert not errors, errors
                page.locator('input[name="watch"][value="msp"]').check()
                page.evaluate('window.scrollTo(0,0)')
                page.screenshot(path=str(OUT / f'market-watch-{name}.png'), full_page=True)
                for locale, filename, crop, rabi in [
                        ("te", "te.html", "వరి ధాన్యం", "గోధుమ"),
                        ("hi", "hi.html", "धान", "गेहूँ"),
                        ("es", "es.html", "Arroz con cáscara", "Trigo"),
                        ("fr", "fr.html", "Riz paddy (non décortiqué)", "Blé"),
                        ("pt", "pt.html", "Arroz em casca", "Trigo"),
                        ("ar", "ar.html", "الأرز غير المقشور", "القمح"),
                        ("zh-CN", "zh-cn.html", "稻谷", "小麦"),
                        ("bn", "bn.html", "ধান", "গম"),
                ]:
                    page.goto(url + filename, wait_until='load')
                    expect(page.locator('html')).to_have_attribute('lang', locale)
                    if locale == 'ar':
                        expect(page.locator('html')).to_have_attribute('dir', 'rtl')
                        assert page.locator('html').evaluate("(el) => getComputedStyle(el).direction") == 'rtl'
                    expect(page.locator('#locale-overview')).to_be_visible()
                    assert ''.join(c for c in page.locator('#locale-overview strong').first.inner_text() if c.isdigit()) == '1319583'
                    expect(page.locator('#locale-msp-rows tr')).to_have_count(17)
                    page.locator('#locale-search').fill(crop)
                    expect(page.locator('#locale-msp-rows tr')).to_have_count(2)
                    assert ''.join(c for c in page.locator('#locale-msp-rows tr').first.locator('td.num').inner_text() if c.isdigit()) == '2441'
                    expect(page.locator('#locale-msp-rows')).to_contain_text('Paddy')
                    page.locator('#locale-search').fill('paddy')
                    expect(page.locator('#locale-msp-rows tr')).to_have_count(2)
                    page.locator('#locale-search').fill('')
                    page.locator('#locale-season').select_option('rabi')
                    expect(page.locator('#locale-msp-rows tr')).to_have_count(6)
                    page.locator('#locale-search').fill(rabi)
                    expect(page.locator('#locale-msp-rows tr')).to_have_count(1)
                    assert ''.join(c for c in page.locator('#locale-msp-rows td.num').last.inner_text() if c.isdigit()) == '2610'
                    page.locator('.language-picker summary').click()
                    expect(page.locator('.language-options a')).to_have_count(9)
                    expect(page.locator('.language-options a[lang="en"]')).to_be_visible()
                    assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 1'), 'Locale overflow: ' + locale
                    assert not errors, errors
                    page.locator('#locale-search').fill('')
                    page.evaluate('window.scrollTo(0,0)')
                    page.screenshot(path=str(OUT / f'{locale}-{name}.png'), full_page=True)
                page.locator('.language-switch a[lang="en"]').click()
                expect(page.locator('html')).to_have_attribute('lang', 'en')
                # Regression: navigate via the actual shared language menu, not page.goto.
                for locale in ['hi', 'te', 'es', 'hi', 'en']:
                    page.locator('.language-picker summary').click()
                    expect(page.locator('.language-options a')).to_have_count(9)
                    link = page.locator('.language-options a[lang="' + locale + '"]')
                    expect(link).to_be_visible()
                    assert 'langrev=20261213-2' in link.get_attribute('href')
                    link.click()
                    expect(page.locator('html')).to_have_attribute('lang', locale)
                    assert 'langrev=20261213-2' in page.url
                    expect(page.locator('.language-options a[aria-current="page"]')).to_have_attribute('lang', locale)
                    page.evaluate('document.fonts.ready')
                    assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 1'), (
                        f'Language navigation overflow: {name} {locale}: ' +
                        str(page.evaluate("""() => [...document.querySelectorAll('body *')]
                          .filter(e => e.getBoundingClientRect().right > innerWidth + 1 &&
                            !e.closest('.scroll'))
                          .slice(0, 12).map(e => [e.tagName, e.id, String(e.className), e.getBoundingClientRect().right])""")))

                    assert not errors, errors
                page.close()
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
    print('Desktop and mobile dashboard smoke checks passed.')


if __name__ == '__main__':
    main()
