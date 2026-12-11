"""Плашки ÎNAINTE · до / DUPĂ · после для сторис «до/после» — отдельно, на прозрачном фоне."""
from pathlib import Path
from playwright.sync_api import sync_playwright
H = """<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:'Montserrat';font-weight:100 900;src:url(fonts/montserrat-latin-wght-normal.woff2) format('woff2');unicode-range:U+0000-00FF,U+2000-206F}
@font-face{font-family:'Montserrat';font-weight:100 900;src:url(fonts/montserrat-latin-ext-wght-normal.woff2) format('woff2');unicode-range:U+0100-02AF,U+0218-021B}
@font-face{font-family:'Montserrat';font-weight:100 900;src:url(fonts/montserrat-cyrillic-wght-normal.woff2) format('woff2');unicode-range:U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116}
html,body{margin:0;background:transparent;font-family:Montserrat}
.pill{position:absolute;left:20px;display:inline-flex;align-items:center;gap:10px;padding:12px 24px;border-radius:999px;font-weight:800;font-size:30px;letter-spacing:.08em;text-transform:uppercase;box-shadow:0 6px 14px rgba(0,0,0,.3)}
.pill i{font-style:normal;font-weight:600;opacity:.85;letter-spacing:.04em}
</style></head><body>
<span id="pb" class="pill" style="top:20px;background:#0F2D1F;color:#FDF5EA;border:2px solid rgba(255,255,255,.3)">Înainte <i>· до</i></span>
<span id="pa" class="pill" style="top:200px;background:#FF8234;color:#fff">După <i>· после</i></span>
</body></html>"""
Path('_pills.html').write_text(H)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 800, 'height': 400})
    pg.goto(Path('_pills.html').resolve().as_uri()); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
    for k in ['pb', 'pa']:
        bb = pg.locator('#' + k).bounding_box()
        pg.screenshot(path=f'ui/{k}.png', clip={'x': bb['x'] - 14, 'y': bb['y'] - 10, 'width': bb['width'] + 28, 'height': bb['height'] + 28}, omit_background=True)
    b.close()
