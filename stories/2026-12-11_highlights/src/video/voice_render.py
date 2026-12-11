import re
from pathlib import Path
from playwright.sync_api import sync_playwright
h = Path('voice.html').read_text(); h = re.sub(r'"dur": [0-9.]+', '"dur": 18.834375', h); Path('_voice.html').write_text(h)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 1080, 'height': 1920})
    pg.goto(Path('_voice.html').resolve().as_uri()); pg.wait_for_selector('body[data-ready="1"]')
    pg.evaluate('''document.body.insertAdjacentHTML('beforeend', `<div style="position:absolute;left:0;right:0;top:500px;text-align:center;font-family:Montserrat;color:#0F2D1F"><div style="font-size:84px;font-weight:800;line-height:1.05">Doar un<br>mesaj vocal</div><div style="font-size:52px;font-weight:600;opacity:.6;margin-top:18px">Только голосовое</div></div>`)''')
    pg.wait_for_timeout(200)
    for k in range(240):
        pg.evaluate(f'upd({k/30})'); pg.screenshot(path=f'voice_frames/{k:04d}.jpg', type='jpeg', quality=90)
    b.close()
