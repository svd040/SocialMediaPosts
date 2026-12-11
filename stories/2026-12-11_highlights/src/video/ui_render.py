"""Рендер слоёв интерфейса сторис (как на образце): фон, комментарий, карточка заказа, дорожка, подписи, галочки."""
import json, sys, os
from pathlib import Path
from playwright.sync_api import sync_playwright
CFG = json.load(open('ui_cfg.json'))
H = Path('ui.html').read_text()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 1080, 'height': 1920})
    for key in sys.argv[1:]:
        c = CFG[key]; out = f'ui/{key}'; os.makedirs(out, exist_ok=True)
        Path('_ui.html').write_text(H.replace('__CFG__', json.dumps(c, ensure_ascii=False)))
        pg.goto(Path('_ui.html').resolve().as_uri()); pg.wait_for_selector('body[data-ready="1"]')
        boxes = {}
        pg.evaluate("[...document.body.children].forEach(e=>{ if(e.id!=='bg' && e.tagName!=='SCRIPT') e.style.visibility='hidden'})")
        pg.screenshot(path=f'{out}/bg.png')
        pg.evaluate("[...document.body.children].forEach(e=>{ if(e.tagName!=='SCRIPT') e.style.visibility='visible'})")
        pg.evaluate("document.getElementById('bg').style.display='none'")
        pg.evaluate("document.getElementById('doneTxt').style.visibility='hidden'")
        for sel in ['comment', 'job', 'tl', 'pb', 'pa', 'br']:
            loc = pg.locator(f'#{sel}' if sel in ('comment', 'job', 'tl') else f'#{sel} > *').first
            # тень карточек — с запасом
            bb = loc.bounding_box(); pad = 40 if sel in ('comment', 'job', 'tl') else 16
            clip = {'x': max(0, bb['x'] - pad), 'y': max(0, bb['y'] - pad), 'width': bb['width'] + 2 * pad, 'height': bb['height'] + 2 * pad}
            pg.screenshot(path=f'{out}/{sel}.png', clip=clip, omit_background=True); boxes[sel] = [clip['x'], clip['y']]
        pg.evaluate("document.getElementById('doneTxt').style.visibility='visible'; ['comment','job','tl'].forEach(i=>{const e=document.getElementById(i); e.style.background='transparent'; e.style.border='none'; e.style.boxShadow='none'; [...e.children].forEach(ch=>{ if(ch.id!=='doneTxt') ch.style.visibility='hidden'});})")
        bb = pg.locator('#doneTxt').bounding_box()
        pg.screenshot(path=f'{out}/done.png', clip={'x': bb['x'] - 6, 'y': bb['y'] - 6, 'width': bb['width'] + 12, 'height': bb['height'] + 12}, omit_background=True)
        boxes['done'] = [bb['x'] - 6, bb['y'] - 6, bb['width']]
        # галочки ставим в строку «Gata»: справа от неё
        x0 = bb['x'] + bb['width'] + 14
        for i in range(len(c['chips'])):
            cb = pg.locator(f'#chip{i}').bounding_box()
            pg.locator(f'#chip{i}').screenshot(path=f'{out}/chip{i}.png', omit_background=True)
            boxes[f'chip{i}'] = [x0, bb['y'] + (bb['height'] - cb['height']) / 2]; x0 += cb['width'] + 10
        json.dump(boxes, open(f'{out}/boxes.json', 'w'))
        print(key, boxes)
    b.close()
