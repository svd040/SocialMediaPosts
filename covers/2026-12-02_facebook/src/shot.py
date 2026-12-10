"""Снимок обложки: python shot.py a [b c]  → cover_a.png рядом (1640×720). Нужны playwright и Chrome."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
with sync_playwright() as p:
    try:
        b = p.chromium.launch(channel="chrome")
    except Exception:
        b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1640, "height": 720})
    for v in sys.argv[1:] or ["a"]:
        pg.goto((HERE / "cover.html").as_uri() + f"?v={v}")
        pg.wait_for_selector('body[data-ready="1"]', timeout=20000)
        pg.wait_for_timeout(200)
        pg.locator("#cv").screenshot(path=str(HERE / f"cover_{v}.png"))
        print("готово:", HERE / f"cover_{v}.png")
    b.close()
