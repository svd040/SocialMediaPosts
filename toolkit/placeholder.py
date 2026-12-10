#!/usr/bin/env python3
"""
Рамка-заглушка под фото для черновика карусели.

    python toolkit/placeholder.py <файл.png> "ФОТО 1" "Ты за ноутбуком, вертикально" [--size 1600x1000]

На черновике сразу видно, какое фото куда пойдёт. Когда Джосеф пришлёт фото —
кладём его в assets/ под тем же именем (или меняем путь в content.json) и пересобираем.
"""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

INK, SAGE, PAPER = (15, 45, 31), (163, 191, 111), (253, 245, 234)
FONTS = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/arialbd.ttf",
         "/Library/Fonts/Arial Bold.ttf"]


def font(size):
    for f in FONTS:
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def wrap(draw, text, fnt, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + [cur]


def make(out, label, desc, w, h, yfrac=0.36):
    bg = tuple(round(s * 0.28 + p * 0.72) for s, p in zip(SAGE, PAPER))
    im = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(im)
    m = max(18, w // 40)
    # пунктирная рамка
    step, dash = 34, 18
    for x in range(m, w - m, step):
        d.line([(x, m), (min(x + dash, w - m), m)], fill=INK, width=4)
        d.line([(x, h - m), (min(x + dash, w - m), h - m)], fill=INK, width=4)
    for y in range(m, h - m, step):
        d.line([(m, y), (m, min(y + dash, h - m))], fill=INK, width=4)
        d.line([(w - m, y), (w - m, min(y + dash, h - m))], fill=INK, width=4)
    # иконка фотоаппарата
    cx, cy, r = w // 2, int(h * yfrac), min(w, h) // 9
    d.rounded_rectangle([cx - r * 1.5, cy - r, cx + r * 1.5, cy + r], radius=r // 3, outline=INK, width=6)
    d.ellipse([cx - r * 0.6, cy - r * 0.6, cx + r * 0.6, cy + r * 0.6], outline=INK, width=6)
    d.rectangle([cx - r * 0.7, cy - r * 1.3, cx - r * 0.1, cy - r], fill=INK)
    f1, f2 = font(max(28, w // 18)), font(max(20, w // 30))
    y = cy + r + h // 14
    for line in wrap(d, label, f1, w - 4 * m):
        d.text((w / 2, y), line, font=f1, fill=INK, anchor="mt")
        y += f1.size * 1.2
    y += f2.size * 0.4
    for line in wrap(d, desc, f2, w - 5 * m):
        d.text((w / 2, y), line, font=f2, fill=INK, anchor="mt")
        y += f2.size * 1.3
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    im.save(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("label")
    ap.add_argument("desc")
    ap.add_argument("--size", default="1600x1000")
    ap.add_argument("--y", type=float, default=0.36, help="где по высоте иконка (0..1); для фото на весь фон — 0.22")
    a = ap.parse_args()
    w, h = map(int, a.size.lower().split("x"))
    make(a.out, a.label, a.desc, w, h, a.y)
