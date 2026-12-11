"""Видео-сторис «до/после» (11.12, упрощено по просьбе Джозефа: «убери дорожки, оставь только до и после»):
тёмный фон с бликами, два ролика одновременно — ДО слева (наклонён, за ПОСЛЕ), ПОСЛЕ крупно справа,
на каждом плашка. Больше ничего. Звук — готового ролика.
python3 compose2.py ras cercei mona demo"""
import subprocess, sys, json
import numpy as np, cv2
from compose import S, frames, sketch, audio, FPS

W, H = 1080, 1920
BW, BH, BX, BY, BROT = 400, 711, 34, 624, -4.0         # карточка ДО
AW, AH, AX, AY = 650, 1156, 390, 382                     # карточка ПОСЛЕ
R = 26

def rgba(path): return cv2.imread(path, cv2.IMREAD_UNCHANGED)

def blend(fr, ov, x, y, alpha=1.0):
    h, w = ov.shape[:2]; x, y = int(round(x)), int(round(y))
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0 or alpha <= 0.01: return
    o = ov[y0 - y:y1 - y, x0 - x:x1 - x]
    a = (o[..., 3:4].astype(np.uint16) * int(alpha * 255)) // 255
    roi = fr[y0:y1, x0:x1]
    roi[:] = ((o[..., :3].astype(np.uint16) * a + roi.astype(np.uint16) * (255 - a)) // 255).astype(np.uint8)

def round_mask(w, h, r):
    m = np.zeros((h, w), np.uint8); cv2.rectangle(m, (r, 0), (w - r, h), 255, -1); cv2.rectangle(m, (0, r), (w, h - r), 255, -1)
    for cx, cy in [(r, r), (w - r - 1, r), (r, h - r - 1), (w - r - 1, h - r - 1)]: cv2.circle(m, (cx, cy), r, 255, -1, cv2.LINE_AA)
    return m

def shadow(w, h, r, blur=26, op=150):
    pad = blur * 3; m = np.zeros((h + 2 * pad, w + 2 * pad), np.uint8)
    m[pad:pad + h, pad:pad + w] = round_mask(w, h, r)
    m = cv2.GaussianBlur(m, (0, 0), blur); sh = np.zeros((*m.shape, 4), np.uint8); sh[..., 3] = (m.astype(np.uint16) * op // 255).astype(np.uint8)
    return sh, pad

def card(img, mask, pill, border=(255, 255, 255), bop=70):
    h, w = mask.shape; c = np.zeros((h, w, 4), np.uint8); c[..., :3] = img; c[..., 3] = mask
    # тонкая светлая рамка
    edge = cv2.subtract(mask, cv2.erode(mask, np.ones((5, 5), np.uint8)))
    a = (edge.astype(np.uint16) * bop // 255)[..., None]
    c[..., :3] = ((np.array(border, np.uint16) * a + c[..., :3].astype(np.uint16) * (255 - a)) // 255).astype(np.uint8)
    if pill is not None:
        ph, pw = pill.shape[:2]; x, y = 8, 10
        sub = c[y:y + ph, x:x + pw]; pa = pill[..., 3:4].astype(np.uint16)
        sub[..., :3] = ((pill[..., :3].astype(np.uint16) * pa + sub[..., :3].astype(np.uint16) * (255 - pa)) // 255).astype(np.uint8)
    return c

def rot(c, deg):
    h, w = c.shape[:2]; M = cv2.getRotationMatrix2D((w / 2, h / 2), deg, 1.0)
    cos, sin = abs(M[0, 0]), abs(M[0, 1]); nw, nh = int(h * sin + w * cos) + 2, int(h * cos + w * sin) + 2
    M[0, 2] += nw / 2 - w / 2; M[1, 2] += nh / 2 - h / 2
    return cv2.warpAffine(c, M, (nw, nh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0)), (nw - w) / 2, (nh - h) / 2

def ease(u): u = min(1, max(0, u)); return 1 - (1 - u) ** 3

def build(key):
    c = S[key]; n = int(round(c['dur'] * FPS)); D = c['dur']; ui = f'ui/{key}'; 
    bg = cv2.imread(f'{ui}/bg.png'); L = {k: rgba(f'ui/{k}.png') for k in ['pb', 'pa']}
    mB, mA = round_mask(BW, BH, R), round_mask(AW, AH, R)
    shB, pB = shadow(BW, BH, R); shA, pA = shadow(AW, AH, R, 34, 170); shB, _, _ = rot(shB, BROT)[0], 0, 0
    # видео: ПОСЛЕ — всегда из готового ролика; ДО — оригинал / набросок / голосовое
    aft = frames(c['after'], c['start'] + c['off'], n)
    bef = frames(c['before'], c['start'], n) if c['mode'] == 'video' else None
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', f'_{key}_v2.mp4'], stdin=subprocess.PIPE)
    for k in range(n):
        t = k / FPS
        fa = next(aft)
        if c['mode'] == 'video': fb = next(bef)
        elif c['mode'] == 'voice': fb = cv2.imread(f"{c['before']}/{min(k, 239):04d}.jpg")
        else: fb = sketch(fa)
        A = cv2.resize(fa, (AW, AH), interpolation=cv2.INTER_AREA); B = cv2.resize(fb, (BW, BH), interpolation=cv2.INTER_AREA)
        # фон медленно плывёт
        dx = -40 * t / D; M = np.float32([[1, 0, dx], [0, 1, 0]])
        fr = cv2.warpAffine(bg, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        e = lambda a, b: ease((t - a) / (b - a))
        # ДО (наклонён), под ПОСЛЕ
        cb, ox, oy = rot(card(B, mB, L['pb']), BROT); eb = e(-.12, .3); xB = BX - 160 * (1 - eb)
        blend(fr, shB, xB - ox - pB + 6, BY - oy - pB + 14, eb)
        blend(fr, cb, xB - ox, BY - oy, eb)
        ea = e(-.05, .4); yA = AY + 60 * (1 - ea)
        blend(fr, shA, AX - pA + 8, yA - pA + 18, ea)
        blend(fr, card(A, mA, L['pa']), AX, yA, ea)
        enc.stdin.write(fr.tobytes())
    enc.stdin.close(); enc.wait()
    # звук готового ролика
    mix = audio(c['after'], c['start'] + c['off'], D)
    if 'audio_end' in c:
        e2 = int(c['audio_end'] * 48000); mix[e2:] = 0; fo = int(c.get('fade', .25) * 48000); mix[e2 - fo:e2] *= np.linspace(1, 0, fo)[:, None]
    else:
        fo = int(.25 * 48000); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
    fi = int(.02 * 48000); mix[:fi] *= np.linspace(0, 1, fi)[:, None]
    mix.astype(np.float32).tofile(f'_{key}_a2.f32')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'_{key}_v2.mp4', '-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', f'_{key}_a2.f32',
                    '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000', '-c:a', 'aac', '-b:a', '192k',
                    '-t', f'{n / FPS:.4f}', '-movflags', '+faststart', f'out2/story_{key}.mp4'], check=True)
    print(key, 'ok', n)

if __name__ == '__main__':
    import os; os.makedirs('out2', exist_ok=True)
    for k in sys.argv[1:]: build(k)
