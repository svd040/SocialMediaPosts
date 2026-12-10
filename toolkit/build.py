#!/usr/bin/env python3
"""
Сборщик каруселей.

    python toolkit/build.py carousels/<папка-карусели>            # все языки
    python toolkit/build.py carousels/<папка> --lang ro            # один язык
    python toolkit/build.py carousels/<папка> --no-png             # только HTML

Берёт content.<язык>.json из папки карусели + brands/<бренд>/brand.json,
подставляет в toolkit/template.html и делает:
    carousel.<язык>.html   — самодостаточная страница (шрифты, лого, картинки внутри),
                             с кнопками «Править», «Скачать PNG», «Сохранить HTML»
    slides/<язык>/01.png…  — готовые слайды 1080×1350 (или 1080×1440)
    preview.<язык>.png     — все слайды на одном листе (для быстрого просмотра)
    caption.<язык>.txt     — подпись к посту + хэштеги
и печатает проверку (QA): где текст не влез, где пришлось ужать и т.п.

Нужно: python 3.10+, jinja2, pillow, playwright (+ Chrome/Chromium).
"""
from __future__ import annotations

import argparse, base64, html, io, json, math, os, re, shutil, sys
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, Undefined
from PIL import Image

TOOLKIT = Path(__file__).resolve().parent
ROOT = TOOLKIT.parent
FORMATS = {"4x5": (1080, 1350), "3x4": (1080, 1440), "1x1": (1080, 1080)}

# поля слайда, которые НЕ являются текстом (не обрабатываем разметку)
NON_TEXT = {"type", "theme", "image", "bg_image", "avatar", "icon", "graphic", "align", "decor",
            "image_fit", "image_pos", "kicker_icon", "tip_icon", "note_icon", "marker", "overlay",
            "title_width", "text_width", "bars", "split", "columns", "lined", "kicker_fill",
            "swipe", "tagline_off", "comment", "before", "after",
            "image_focus", "before_focus", "after_focus", "bg_focus", "ratio",
            "thread", "button_icon", "button_bottom", "swipe_label", "video", "videos", "start", "end",
            "duration", "poster_t", "label", "side", "hint_icon", "full"}


# ───────────────────────── утилиты ─────────────────────────
def b64(path: Path, mime: str | None = None) -> str:
    data = path.read_bytes()
    if mime is None:
        mime = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp",
                ".svg": "image/svg+xml", ".woff2": "font/woff2"}.get(path.suffix.lower(), "application/octet-stream")
    return f"data:{mime};base64,{base64.b64encode(data).decode()}"


def image_uri(ref: str, base: Path, max_side: int = 1800) -> str:
    """Картинку из папки карусели → data URI. Большие ужимаем, PNG с прозрачностью сохраняем."""
    if ref.startswith("data:"):
        return ref
    p = Path(ref)
    if not p.is_absolute():
        for cand in (base / ref, base / "assets" / ref, ROOT / ref):
            if cand.exists():
                p = cand
                break
    if not p.exists():
        raise FileNotFoundError(f"Картинка не найдена: {ref}")
    if p.suffix.lower() == ".svg":
        return b64(p)
    im = Image.open(p)
    has_alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
    if max(im.size) > max_side:
        im.thumbnail((max_side, max_side), Image.LANCZOS)
    buf = io.BytesIO()
    if has_alpha:
        im.convert("RGBA").save(buf, "PNG", optimize=True)
        mime = "image/png"
    else:
        im.convert("RGB").save(buf, "JPEG", quality=88, optimize=True)
        mime = "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(buf.getvalue()).decode()}"


def md(text) -> str:
    """Мини-разметка в текстах:
       *слово*   → акцентный цвет        **слово** → жирный
       ==слово== → маркер-выделение      ~слово~   → рукописный шрифт
       пустая строка → новый абзац       \\n → перенос строки"""
    if text is None:
        return ""
    if not isinstance(text, str):
        return text
    t = html.escape(text, quote=False)
    # типографика: короткие слова (в, на, și, în, 5…) не висят в конце строки — привязываем к следующему
    t = re.sub(r"(?<![\w&;])(\w{1,2}) (?=\S)", "\\1\u00a0", t)
    # слова через дефис (într-o, like-uri, s-o) не рвём по дефису; стрелку и «+» не оставляем в начале строки
    t = re.sub(r"(\w+(?:-\w+)+)", '\x00\\1\x01', t)
    t = t.replace(" → ", "\u00a0→ ").replace(" + ", "\u00a0+\u00a0")
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t, flags=re.S)
    t = re.sub(r"\*(.+?)\*", r"<em>\1</em>", t, flags=re.S)
    t = re.sub(r"==(.+?)==", r'<span class="hl">\1</span>', t, flags=re.S)
    t = re.sub(r"~(.+?)~", r'<span class="scr">\1</span>', t, flags=re.S)
    t = t.replace("\x00", '<span style="white-space:nowrap">').replace("\x01", "</span>")
    paras = [p for p in re.split(r"\n\s*\n", t) if p.strip()]
    if len(paras) > 1:
        return "".join(f"<p>{p.strip().replace(chr(10), '<br>')}</p>" for p in paras)
    return t.strip().replace("\n", "<br>")


def fonts_css() -> str:
    out = []
    for f in json.loads((TOOLKIT / "fonts" / "fonts.json").read_text(encoding="utf-8")):
        uri = b64(TOOLKIT / "fonts" / f["file"], "font/woff2")
        out.append("@font-face{font-family:'%s';font-style:normal;font-display:block;font-weight:%s;"
                   "src:url(%s) format('woff2');unicode-range:%s}" % (f["family"], f["weight"], uri, f["unicodeRange"]))
    return "\n".join(out)


_ICONS: dict | None = None


def icon(name: str) -> str:
    global _ICONS
    if _ICONS is None:
        _ICONS = json.loads((TOOLKIT / "icons" / "lucide.json").read_text(encoding="utf-8"))
    inner = _ICONS.get(name)
    if inner is None:
        WARN.append(f"Иконка «{name}» не найдена в lucide — подставлен кружок. Список: https://lucide.dev/icons")
        inner = _ICONS["circle"]
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round">{inner}</svg>')


def mix(a: str, b: str, k: float) -> str:
    """Смешать два hex-цвета: k=0.4 → 40% цвета a + 60% цвета b."""
    pa = [int(a.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    pb = [int(b.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    return "#" + "".join(f"{round(x * k + y * (1 - k)):02X}" for x, y in zip(pa, pb))


def catmull_rom(points: list[tuple[float, float]]) -> str:
    """Плавная кривая через точки (для «нити роста» через все слайды)."""
    d = f"M{points[0][0]:.1f} {points[0][1]:.1f}"
    for i in range(len(points) - 1):
        p0 = points[i - 1] if i > 0 else points[i]
        p1, p2 = points[i], points[i + 1]
        p3 = points[i + 2] if i + 2 < len(points) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{c1[0]:.1f} {c1[1]:.1f}, {c2[0]:.1f} {c2[1]:.1f}, {p2[0]:.1f} {p2[1]:.1f}"
    return d


def thread_path(n: int, W: int, H: int, end: str = "arrow") -> str:
    """Линия идёт по низу всех слайдов (переходит через стык — тянет листать).
    end="arrow": на последнем слайде поднимается стрелкой вверх (рост).
    end="flat":  уходит за край ровной волной — когда финал зовёт вниз, в комментарии."""
    base = H - 128
    pts = [(-40, base + 18)]
    for i in range(n - 1):
        x0 = i * W
        pts.append((x0 + W * 0.30, base - 40 if i % 2 == 0 else base + 34))
        pts.append((x0 + W * 0.74, base + 30 if i % 2 == 0 else base - 36))
    x0 = (n - 1) * W
    if end == "flat":
        i = n - 1
        pts += [(x0 + W * 0.30, base - 40 if i % 2 == 0 else base + 34),
                (x0 + W * 0.74, base + 30 if i % 2 == 0 else base - 36), (x0 + W + 80, base)]
    else:
        pts += [(x0 + W * 0.22, base + 8), (x0 + W * 0.56, base - 22), (x0 + W * 0.78, base - 150), (x0 + W * 0.875, H * 0.62)]
    return catmull_rom(pts)


def find_chrome() -> str | None:
    cands = [os.environ.get("CAROUSEL_CHROME"), shutil.which("google-chrome"), shutil.which("chromium"),
             shutil.which("chromium-browser"), shutil.which("chrome"),
             r"C:\Program Files\Google\Chrome\Application\chrome.exe",
             r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
             r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
             "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
    for c in cands:
        if c and Path(c).exists():
            return c
    return None




# ───────────────────────── видео-слайды ─────────────────────────
def probe(path: Path) -> dict:
    import subprocess
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height:format=duration", "-of", "json", str(path)],
                         capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    st = j["streams"][0]
    has_audio = bool(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
                                     "stream=index", "-of", "csv=p=0", str(path)],
                                    capture_output=True, text=True).stdout.strip())
    return {"w": st["width"], "h": st["height"], "dur": float(j["format"]["duration"]), "audio": has_audio}


def resolve_media(ref: str, base: Path) -> Path:
    p = Path(ref)
    if not p.is_absolute():
        for cand in (base / ref, base / "assets" / ref, ROOT / ref):
            if cand.exists():
                return cand
    if p.exists():
        return p
    raise FileNotFoundError(f"Видео не найдено: {ref} (пути исходников — в content.json → _video_sources)")


def prepare_videos(raw: dict, base: Path) -> list[dict]:
    """video: "путь"  или  videos: [{src, label, start, end, crop}] → список с постером и пропорцией окна."""
    import subprocess
    items = raw.get("videos") or [{"src": raw["video"], "start": raw.get("start"), "end": raw.get("end"),
                                   "label": raw.get("label"), "ratio": raw.get("ratio"), "poster_t": raw.get("poster_t")}]
    out = []
    cache = base / ".cache"
    cache.mkdir(exist_ok=True)
    for it in items:
        src = resolve_media(it["src"], base)
        info = probe(src)
        start = float(it.get("start") or 0)
        end = float(it.get("end") or info["dur"])
        ratio = it.get("ratio") or f'{info["w"]}/{info["h"]}'
        pt = float(it["poster_t"]) if it.get("poster_t") is not None else start + min(1.5, (end - start) / 3)
        poster = cache / f"{src.stem}_{pt:.2f}.jpg"
        if not poster.exists():
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{pt:.2f}", "-i", str(src), "-frames:v", "1",
                            "-vf", "scale='min(1080,iw)':-2", "-q:v", "3", str(poster)], check=True)
        out.append({"src": str(src), "start": start, "end": end, "ratio": ratio, "audio": info["audio"],
                    "label": md(it.get("label")) if it.get("label") else "", "poster": image_uri(str(poster), base)})
    return out


def compose_video(bg_png: Path, vids: list[dict], rects: list[dict], out_mp4: Path, W: int, H: int,
                  duration: float | None, fps: int = 30) -> float:
    """Фон (PNG слайда) + ролики в окнах со скруглёнными углами → MP4 1080×1350, H.264 + AAC."""
    import subprocess
    single = len(vids) == 1
    dur = duration or min(60.0, max(v["end"] - v["start"] for v in vids))
    args = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(fps), "-i", str(bg_png)]
    for k, v in enumerate(vids):
        if single:
            args += ["-ss", f'{v["start"]:.2f}', "-t", f'{v["end"] - v["start"]:.2f}', "-i", v["src"]]
        else:
            # плитка коллажа: сначала вырезаем ровно [start, end] (ничего лишнего из ролика не попадёт в кадр),
            # потом этот кусок крутится по кругу
            r = rects[k]
            clip = out_mp4.parent / f'.clip_{out_mp4.stem}_{k}.mp4'
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f'{v["start"]:.2f}', "-t", f'{v["end"] - v["start"]:.2f}',
                            "-i", v["src"], "-an", "-vf", f"fps={fps},scale={r['w']}:{r['h']}:force_original_aspect_ratio=increase,"
                            f"crop={r['w']}:{r['h']},setsar=1", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
                            "-pix_fmt", "yuv420p", str(clip)], check=True)
            v["_clip"] = clip
            args += ["-stream_loop", "-1", "-t", f"{dur:.2f}", "-i", str(clip)]
    masks = []
    for k, r in enumerate(rects):
        m = out_mp4.parent / f".mask_{out_mp4.stem}_{k}.png"
        im = Image.new("L", (r["w"], r["h"]), 0)
        from PIL import ImageDraw
        ImageDraw.Draw(im).rounded_rectangle([0, 0, r["w"] - 1, r["h"] - 1], radius=r["rad"], fill=255)
        im.save(m)
        masks.append(m)
        args += ["-loop", "1", "-i", str(m)]
    n = len(vids)
    f = []
    last = "0:v"
    for k, r in enumerate(rects):
        vi, mi = 1 + k, 1 + n + k
        f.append(f"[{vi}:v]fps={fps},scale={r['w']}:{r['h']}:force_original_aspect_ratio=increase,"
                 f"crop={r['w']}:{r['h']},setsar=1,format=rgba[v{k}]")
        f.append(f"[{mi}:v]format=gray[m{k}]")
        f.append(f"[v{k}][m{k}]alphamerge[a{k}]")
        f.append(f"[{last}][a{k}]overlay={r['x']}:{r['y']}:shortest=0:eof_action=pass[t{k}]")
        last = f"t{k}"
    f.append(f"[{last}]format=yuv420p,scale={W}:{H}[out]")
    args += ["-filter_complex", ";".join(f), "-map", "[out]"]
    if single and vids[0]["audio"]:
        args += ["-map", "1:a:0", "-c:a", "aac", "-b:a", "160k"]
    else:
        args += ["-an"]
    args += ["-t", f"{dur:.2f}", "-r", str(fps), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
             "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out_mp4)]
    subprocess.run(args, check=True)
    for m in masks:
        m.unlink(missing_ok=True)
    for v in vids:
        if v.get("_clip"):
            v["_clip"].unlink(missing_ok=True)
    return dur

WARN: list[str] = []


# ───────────────────────── сборка ─────────────────────────
def build_lang(cdir: Path, content_file: Path, make_png: bool) -> None:
    data = json.loads(content_file.read_text(encoding="utf-8"))
    lang = data.get("lang") or (content_file.stem.split(".")[1] if "." in content_file.stem else "ro")
    brand_dir = ROOT / "brands" / data.get("brand", "hai-facem")
    brand = json.loads((brand_dir / "brand.json").read_text(encoding="utf-8"))
    fmt = data.get("format", brand.get("defaults", {}).get("format", "4x5"))
    W, H = FORMATS[fmt]
    thread_on = data.get("thread", brand.get("defaults", {}).get("thread", True))
    blobs_on = data.get("blobs", brand.get("defaults", {}).get("blobs", True))
    t = brand["text"].get(lang, next(iter(brand["text"].values())))
    logos = {k: b64(brand_dir / v) for k, v in brand["logo"].items()}

    slides_in = data["slides"]
    n = len(slides_in)
    slides = []
    for i, raw in enumerate(slides_in):
        s = {}
        for k, v in raw.items():
            if k in ("image", "bg_image", "avatar", "before", "after") and v:
                s[k] = image_uri(v, cdir)
            elif k == "items":
                s[k] = [{kk: (vv if kk in NON_TEXT else md(vv)) for kk, vv in it.items()} for it in v]
            elif k in NON_TEXT:
                s[k] = v
            else:
                s[k] = md(v)
        if raw.get("type") == "video":
            s["vlist"] = prepare_videos(raw, cdir)
            s["_vids"] = s["vlist"]
        s.setdefault("type", "text")
        s.setdefault("theme", {"cover": "paper", "cta": "ink"}.get(s["type"], "paper"))
        s.setdefault("align", "")
        s.setdefault("decor", "c" if s["type"] == "cover" else "auto")
        s["i"], s["total"], s["last"] = i, n, i == n - 1
        s["logo"] = logos["white"] if s["theme"] == "ink" else (
            logos["ink"] if s["theme"] in ("sage", "accent") else logos["color"])
        if s["type"] == "number" and "tip" in s and "tip_label" not in s:
            s["tip_label"] = {"ro": "Ce să faci", "ru": "Что делать"}.get(lang, "")
        if s["type"] == "beforeafter":
            s.setdefault("before_label", {"ro": "Înainte", "ru": "До"}.get(lang, "Before"))
            s.setdefault("after_label", {"ro": "După", "ru": "После"}.get(lang, "After"))
        if s["type"] == "compare":
            s.setdefault("bad_label", {"ro": "Așa nu", "ru": "Так нет"}.get(lang, "✗"))
            s.setdefault("good_label", {"ro": "Așa da", "ru": "Так да"}.get(lang, "✓"))
        slides.append(s)

    class Quiet(Undefined):  # пустые поля просто не выводятся
        def __str__(self): return ""
        def __bool__(self): return False
        def __eq__(self, other): return other is None or other is False or other == ""
        def __ne__(self, other): return not self.__eq__(other)
        def __hash__(self): return 0

    env = Environment(loader=FileSystemLoader(str(TOOLKIT)), autoescape=False, undefined=Quiet,
                      trim_blocks=True, lstrip_blocks=True)
    tpl = env.get_template("template.html")
    out_html = tpl.render(
        lang=lang, title=data.get("title", cdir.name), brand=brand, c=brand["colors"], t=t,
        handle=data.get("handle", brand.get("handle", "")), W=W, H=H, slides=slides,
        fonts_css=fonts_css(), icon=icon, mix=mix, blobs_on=blobs_on,
        thread_path=thread_path(n, W, H, data.get("thread_end", "arrow")) if thread_on else None,
        bottom_safe=236 if thread_on else 200,
        vendor_js=(TOOLKIT / "vendor" / "html-to-image.js").read_text(encoding="utf-8"),
    )
    html_path = cdir / f"carousel.{lang}.html"
    html_path.write_text(out_html, encoding="utf-8")
    print(f"[{lang}] HTML: {html_path.relative_to(ROOT)}  ({html_path.stat().st_size // 1024} KB, {n} слайдов)")

    # подпись
    cap = data.get("caption")
    if cap:
        tags = " ".join(data.get("hashtags", []))
        (cdir / f"caption.{lang}.txt").write_text(cap.strip() + ("\n\n" + tags if tags else "") + "\n", encoding="utf-8")

    if not make_png:
        return
    from playwright.sync_api import sync_playwright
    out_dir = cdir / "slides" / lang
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    with sync_playwright() as p:
        exe = find_chrome()
        try:
            browser = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
        except Exception:
            browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        page.goto(html_path.resolve().as_uri() + "?render=1")
        page.wait_for_selector("body[data-ready='1']", timeout=30000)
        page.wait_for_timeout(250)
        qa = page.evaluate("window.__qa || []")
        files = []
        for k, el in enumerate(page.query_selector_all("section.slide"), 1):
            f = out_dir / f"{k:02d}.png"
            el.screenshot(path=str(f))
            files.append(f)
        vrects = page.evaluate("""() => [...document.querySelectorAll('section.slide')].map(sl => {
            const b = sl.getBoundingClientRect();
            return [...sl.querySelectorAll('.vid')].map(v => { const r = v.getBoundingClientRect();
              return {x: Math.round(r.left - b.left), y: Math.round(r.top - b.top), w: Math.round(r.width) & ~1,
                      h: Math.round(r.height) & ~1, rad: parseFloat(getComputedStyle(v).borderTopLeftRadius) || 0}; });
        })""")
        browser.close()
    # видео-слайды: PNG остаётся как постер, рядом MP4 для публикации
    for k, s in enumerate(slides):
        if s.get("_vids"):
            mp4 = out_dir / f"{k + 1:02d}.mp4"
            dur = compose_video(files[k], s["_vids"], vrects[k], mp4, W, H, slides_in[k].get("duration"))
            print(f"[{lang}] видео-слайд {k + 1:02d}.mp4 — {dur:.1f} с")
            if dur > 60:
                WARN.append(f"Слайд {k + 1:02d}: видео {dur:.0f} с — в карусели максимум 60 с, обрезать (start/end).")

    # лист-превью
    th_w = 360
    th_h = int(th_w * H / W)
    cols = min(5, len(files))
    rows = math.ceil(len(files) / cols)
    gap = 24
    sheet = Image.new("RGB", (cols * th_w + (cols + 1) * gap, rows * th_h + (rows + 1) * gap), (231, 226, 219))
    for k, f in enumerate(files):
        im = Image.open(f).convert("RGB").resize((th_w, th_h), Image.LANCZOS)
        sheet.paste(im, (gap + (k % cols) * (th_w + gap), gap + (k // cols) * (th_h + gap)))
    sheet.save(cdir / f"preview.{lang}.png")
    print(f"[{lang}] PNG: {len(files)} шт. → {out_dir.relative_to(ROOT)}   превью: preview.{lang}.png")

    report = list(dict.fromkeys(qa + WARN))
    (cdir / f"qa.{lang}.txt").write_text("\n".join(report) or "OK", encoding="utf-8")
    if report:
        print(f"[{lang}] ПРОВЕРКА:\n  - " + "\n  - ".join(report))
    else:
        print(f"[{lang}] ПРОВЕРКА: всё влезло, замечаний нет.")


def main():
    ap = argparse.ArgumentParser(description="Сборка карусели: JSON → HTML → PNG")
    ap.add_argument("folder", help="папка карусели (где лежит content.<язык>.json)")
    ap.add_argument("--lang", help="собрать только этот язык (ro, ru, …)")
    ap.add_argument("--no-png", action="store_true", help="не рендерить PNG")
    a = ap.parse_args()
    cdir = Path(a.folder)
    if not cdir.is_absolute():
        cdir = (Path.cwd() / cdir) if (Path.cwd() / cdir).exists() else (ROOT / cdir)
    files = sorted(cdir.glob("content*.json"))
    if a.lang:
        files = [f for f in files if f.stem.endswith("." + a.lang) or json.loads(f.read_text(encoding="utf-8")).get("lang") == a.lang]
    if not files:
        sys.exit(f"Нет content*.json в {cdir}")
    for f in files:
        WARN.clear()
        build_lang(cdir, f, not a.no_png)


if __name__ == "__main__":
    main()
