import math, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FD = '/home/claude/rw/render/fonts/'
YEL = (255, 213, 79); RED = (235, 45, 45); WHITE = (255, 255, 255); BLK = (0, 0, 0)
GRN = (60, 210, 110); BLUE = (60, 140, 255)
_fc = {}
def F(sz, w='black'):
    k = (sz, w)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FD + ('InterDisplay-Black.otf' if w == 'black' else 'Inter-Bold.otf'), sz)
    return _fc[k]

def ease(x):
    x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def lerp(a, b, t): return a + (b - a) * t

def text(d, xy, s, sz, fill=WHITE, stroke=8, sc=BLK, anchor='mm', w='black', maxw=1000):
    if xy[1] < 560 and anchor == 'mm': maxw = min(maxw, 640)
    f = F(sz, w)
    while f.getlength(s) > maxw and sz > 40:
        sz -= 4; f = F(sz, w)
    d.text(xy, s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sc, anchor=anchor)

def bg(t, tint=(18, 22, 40)):
    img = Image.new('RGB', (W, H), tint)
    a = np.zeros((H, W, 3), np.float32)
    y = np.linspace(0, 1, H)[:, None]
    base = np.array(tint, np.float32)
    a[:] = base * (0.6 + 0.6 * y[..., None])
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    # moving diagonal stripes
    off = (t * 120) % 160
    for i in range(-20, 30):
        x = i * 160 + off
        d.line([(x, 0), (x - 900, H)], fill=tuple(int(c * 1.25) for c in tint), width=3)
    return img

def flash(img, col, alpha):
    if alpha <= 0: return img
    ov = Image.new('RGB', (W, H), col)
    return Image.blend(img, ov, min(0.6, alpha))

def stamp(img, s, t0, t, xy=(540, 900), col=RED, sz=190, ang=-12):
    if t < t0: return
    k = ease((t - t0) / 0.18)
    scale = lerp(2.2, 1.0, k)
    lay = Image.new('RGBA', (1000, 400), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
    dd.rounded_rectangle([60, 60, 940, 340], 40, outline=col + (255,), width=18)
    dd.text((500, 200), s, font=F(sz), fill=col + (255,), anchor='mm', stroke_width=6, stroke_fill=(255, 255, 255, 255))
    lay = lay.rotate(ang, expand=True, resample=Image.BICUBIC)
    lw, lh = lay.size
    lay = lay.resize((max(1, int(lw * scale * 0.8)), max(1, int(lh * scale * 0.8))), Image.BICUBIC)
    img.paste(lay, (int(xy[0] - lay.size[0] / 2), int(xy[1] - lay.size[1] / 2)), lay)

def numfmt(n): return f"{int(round(n)):,}".replace(',', ' ')

def badge(d, n, t0, t, xy=(540, 330)):
    if t < t0: return
    k = ease((t - t0) / 0.25); r = int(70 * k)
    if r < 2: return
    d.ellipse([xy[0] - r, xy[1] - r, xy[0] + r, xy[1] + r], fill=YEL, outline=BLK, width=6)
    text(d, xy, str(n), int(90 * k) + 1, fill=BLK, stroke=0)

def captions(d, words, t):
    # chunks of up to 3 words, break on punctuation
    toks = [w for w in words if w[0] != '—']
    chunks, cur = [], []
    for w in toks:
        cur.append(w)
        if len(cur) == 3 or w[0][-1] in '.!?:,':
            chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    for ch in chunks:
        if ch[0][1] - 0.05 <= t < (ch[-1][2] + 0.25):
            f = F(70, 'bold')
            parts = [w[0].upper() for w in ch]
            widths = [f.getlength(p) for p in parts]; sp = 22
            tot = sum(widths) + sp * (len(parts) - 1)
            scale = 1.0
            if tot > 980: scale = 980 / tot
            fs = int(70 * scale); f = F(fs, 'bold')
            widths = [f.getlength(p) for p in parts]; tot = sum(widths) + sp * (len(parts) - 1)
            x = 540 - tot / 2; y = 1290
            for p, wv, w in zip(parts, widths, ch):
                act = w[1] - 0.05 <= t
                col = YEL if (w[1] - 0.05 <= t < w[2] + 0.05) else (WHITE if act else (200, 200, 200))
                d.text((x, y), p, font=f, fill=col, stroke_width=7, stroke_fill=BLK, anchor='lm')
                x += wv + sp
            break

def render(out, dur, frame_fn, audio, tempo):
    p = subprocess.Popen(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', audio, '-filter_complex', f'[1:a]atempo={tempo},apad,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000[a]', '-map', '0:v', '-map', '[a]',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-t', f'{dur:.3f}', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    n = int(dur * FPS)
    for i in range(n):
        img = frame_fn(i / FPS)
        p.stdin.write(img.tobytes())
    p.stdin.close(); p.wait()
    return p.returncode
