"""Видео-сторис «до/после» для актуального «Exemple» (1080×1920, 30 к/с, ≤ 10 с).
Шторка-слайдер: сначала «до» на весь экран → линия едет к центру (видны обе половины одного и того же момента)
→ уходит влево → «после» на весь экран. Звук непрерывный: голос «до» плавно переходит в звук готового ролика.
python3 compose.py ras cercei mona demo"""
import subprocess, sys, json
import numpy as np, cv2

W, H, FPS = 1080, 1920, 30
OV = 'ov'
S = {
    # before/after — файлы; off — на сколько готовый ролик отстаёт от оригинала (взаимная корреляция звука)
    'ras':    dict(before='ras_orig.mp4', after='ras_fin.mp4', start=0.0, dur=8.5, off=0.025, mode='video',
                   b='b_orig', a='a_anim', t=(2.2, 3.0, 4.3, 4.9)),
    'cercei': dict(before='cercei_orig.mp4', after='cercei_fin.mp4', start=0.0, dur=9.36, off=0.025, mode='video',
                   b='b_orig', a='a_anim', t=(2.0, 2.8, 4.4, 5.0)),
    # «Доска улик» (одобренный финал): 4,5–13,8 с — пустая стена, крюки, Мона Лиза на доске, «сняли», штамп «ЗАКРЫТ»
    'mona':   dict(before='doska.mp4', after='doska.mp4', start=4.50, dur=9.60, off=0.0, mode='sketch', fade=0.10, audio_end=9.31,
                   b='b_sketch', a='a_final', t=(2.0, 2.8, 4.2, 4.8)),
    'demo':   dict(before='voice_frames', after='demo.mp4', start=0.0, dur=7.95, off=0.0, mode='voice',
                   b='b_voice', a='a_anim', t=(2.0, 2.8, 4.0, 4.6), voice='/home/claude/socialmediaposts/video/2026-12-01_hai-facem-demo/src/voice1.mp3'),
}

def frames(src, ss, n):
    fps = f'fps={FPS},' if True else ''
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{ss:.3f}', '-i', src, '-frames:v', str(n),
           '-vf', f'{fps}scale={W}:{H}:flags=lanczos,setsar=1', '-pix_fmt', 'bgr24', '-f', 'rawvideo', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    for _ in range(n):
        buf = p.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        yield np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    p.stdout.close(); p.wait()

def sketch(img):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    g = cv2.medianBlur(g, 5)
    g = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(g)
    bl = cv2.GaussianBlur(255 - g, (0, 0), 7)
    d = cv2.divide(g, 255 - bl, scale=256)
    lut = (np.power(np.arange(256) / 255.0, 2.4) * 255).astype(np.uint8)
    d = cv2.LUT(d, lut)
    a = cv2.cvtColor(255 - d, cv2.COLOR_GRAY2BGR).astype(np.uint16) * 235 // 255   # доля графита
    paper = np.array([229, 239, 244], np.uint16); graph = np.array([58, 50, 44], np.uint16)
    return ((paper * (255 - a) + graph * a) // 255).astype(np.uint8)

def ease(u):
    u = min(1, max(0, u)); return u * u * (3 - 2 * u)

def slider_x(t, T):
    t_in, t_sp, t_out, t_af = T
    if t < t_in: return W
    if t < t_sp: return int(round(W - (W / 2) * ease((t - t_in) / (t_sp - t_in))))
    if t < t_out: return W // 2
    if t < t_af: return int(round(W / 2 * (1 - ease((t - t_out) / (t_af - t_out)))))
    return 0

def load_rgba(name):
    im = cv2.imread(f'{OV}/{name}.png', cv2.IMREAD_UNCHANGED); return im

def blend(frame, ov, x, y, alpha=1.0):
    h, w = ov.shape[:2]
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0 or alpha <= 0: return
    o = ov[y0 - y:y1 - y, x0 - x:x1 - x]
    a = (o[..., 3:4].astype(np.uint16) * int(alpha * 255)) // 255
    roi = frame[y0:y1, x0:x1]
    roi[:] = ((o[..., :3].astype(np.uint16) * a + roi.astype(np.uint16) * (255 - a)) // 255).astype(np.uint8)

def audio(path, ss, dur):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{ss:.3f}', '-t', f'{dur:.3f}', '-i', path, '-ac', '2', '-ar', '48000',
                          '-f', 'f32le', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    n = int(round(dur * 48000)); out = np.zeros((n, 2), np.float32); out[:min(n, len(a))] = a[:n]
    return out

def build(key):
    c = S[key]; n = int(round(c['dur'] * FPS)); T = c['t']
    ovb, ova, hd = load_rgba(c['b']), load_rgba(c['a']), load_rgba('handle')
    after = frames(c['after'], c['start'] + c['off'], n)
    if c['mode'] == 'video': before = frames(c['before'], c['start'], n)
    elif c['mode'] == 'voice': before = (cv2.imread(f"{c['before']}/{min(k, 149):04d}.jpg") for k in range(n))
    else: before = None
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', f'_{key}_v.mp4'], stdin=subprocess.PIPE)
    BY = 150
    for k in range(n):
        t = k / FPS; x = slider_x(t, T)
        fa = next(after)
        fb = next(before) if before is not None else None
        if c['mode'] == 'sketch' and x > 0: fb = sketch(fa)
        fr = fa.copy()
        if x > 0: fr[:, :x] = fb[:, :x]
        if 0 < x < W:
            cv2.line(fr, (x + 3, 0), (x + 3, H), (40, 40, 40), 8)
            cv2.line(fr, (x, 0), (x, H), (234, 245, 253), 7)
            blend(fr, hd, x - hd.shape[1] // 2, H // 2 - hd.shape[0] // 2)
        # подписи: «до» по центру левой части, «после» — правой (не левее 640, чтобы не наехать на кружок врача)
        wl, wr = x, W - x
        if wl > 0:
            al = min(1, max(0, (wl - ovb.shape[1] - 30) / 120)); cx = max(ovb.shape[1] // 2 + 20, wl // 2)
            blend(fr, ovb, cx - ovb.shape[1] // 2, BY, al)
        if wr > 0:
            ar = min(1, max(0, (wr - ova.shape[1] - 30) / 120)); cx = max(x + wr // 2, 640) if x == 0 or wr > W // 2 else x + wr // 2
            cx = min(cx, W - ova.shape[1] // 2 - 20)
            blend(fr, ova, cx - ova.shape[1] // 2, BY, ar)
        enc.stdin.write(fr.tobytes())
    enc.stdin.close(); enc.wait()
    # звук: голос «до» → звук готового ролика, перекрёстно посередине раздела
    d = c['dur']; ab = audio(c['voice'] if c['mode'] == 'voice' else c['before'], c['start'], d)
    aa = audio(c['after'], c['start'] + c['off'], d)
    if c['mode'] != 'sketch':
        rb, ra = np.sqrt(np.mean(ab[:int(4 * 48000)] ** 2)) + 1e-9, np.sqrt(np.mean(aa[:int(4 * 48000)] ** 2)) + 1e-9
        ab *= ra / rb
        mid = (T[1] + T[2]) / 2; tt = np.arange(len(aa)) / 48000
        g = np.clip((tt - (mid - 0.25)) / 0.5, 0, 1)[:, None]
        mix = ab * (1 - g) + aa * g
    else:
        mix = aa
    if 'audio_end' in c:   # картинка держит удар (штамп), а звук обрывается на паузе перед следующим словом
        e = int(c['audio_end'] * 48000); mix[e:] = 0
        fo = int(c.get('fade', 0.25) * 48000); mix[e - fo:e] *= np.linspace(1, 0, fo)[:, None]
    else:
        fo = int(c.get('fade', 0.25) * 48000); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
    fi = int(0.02 * 48000); mix[:fi] *= np.linspace(0, 1, fi)[:, None]
    pk = np.abs(mix).max()
    if pk > 0.89: mix *= 0.89 / pk
    mix.astype(np.float32).tofile(f'_{key}_a.f32')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'_{key}_v.mp4', '-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', f'_{key}_a.f32',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'story_{key}.mp4'], check=True)
    print(key, 'ok', n, 'кадров')

if __name__ == '__main__':
    for k in sys.argv[1:]: build(k)
