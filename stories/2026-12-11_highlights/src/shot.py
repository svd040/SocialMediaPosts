"""Снимки сторис: python shot.py preturi cum cover-preturi … → ../<имя>.png (1080×1920)."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
with sync_playwright() as p:
    try: b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    except Exception: b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1080, 'height': 1920})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    for s in sys.argv[1:]:
        pg.goto((HERE / 'stories.html').as_uri() + f'?s={s}')
        pg.wait_for_selector('body[data-ready="1"]', timeout=20000); pg.wait_for_timeout(150)
        pg.locator('#st').screenshot(path=str(HERE.parent / f'{s}.png'))
    print('errors', errs); b.close()
