#!/usr/bin/env python3
"""Template "migrantnews" - vertical news-card Reel (1080x1920, 30 fps, H.264 + AAC).

Usage: python3 render/migrantnews.py job.json out.mp4   (writes out.jpg cover too, prints JSON info)
Job fields:
  voice: {src (https or repo path), tempo (atempo, e.g. 1.12)}
  words: [{"text","start","end"}]  (voice-file seconds, ElevenLabs alignment)
  cards: [{"from_word": idx, "kind": hook|number|cta, ...}]  see build_cards()
  header, date, handle
Env MN_PREVIEW="0,1.5,3" -> writes $RENDER_WORK/prev_<t>.jpg only (no voice needed).
"""
import json, math, os, subprocess, sys, urllib.request
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
F_BLACK = os.path.join(HERE, 'fonts', 'InterDisplay-Black.otf')
F_XB = os.path.join(HERE, 'fonts', 'InterDisplay-ExtraBold.otf')
F_BOLD = os.path.join(HERE, 'fonts', 'Inter-Bold.otf')
_fc = {}


def font(path, size):
    k = (path, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]


YEL = (255, 214, 10)
WHITE = (255, 255, 255)
RED = (255, 72, 72)
GREEN = (52, 211, 120)
GRAY = (170, 178, 196)
BLUE = (70, 140, 255)


def ease_out(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def back_out(x):
    x = max(0.0, min(1.0, x))
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


# ---------------------------------------------------------------- background
def make_bg():
    y = np.linspace(0, 1, H)[:, None]
    x = np.linspace(0, 1, W)[None, :]
    top = np.array([12, 18, 38]); bot = np.array([5, 7, 16])
    g = top[None, None, :] * (1 - y[..., None]) + bot[None, None, :] * y[..., None]
    g = np.broadcast_to(g, (H, W, 3)).copy()
    # soft vignette glow in the middle
    d = np.sqrt((x - 0.5) ** 2 + ((y - 0.45) * 0.8) ** 2)
    glow = np.clip(1 - d * 1.6, 0, 1)[..., None] * np.array([20, 40, 90])[None, None, :]
    g = np.clip(g + glow, 0, 255).astype(np.uint8)
    img = Image.fromarray(g)
    dr = ImageDraw.Draw(img)
    for gx in range(0, W, 90):
        dr.line([(gx, 0), (gx, H)], fill=(22, 30, 56), width=1)
    for gy in range(0, H, 90):
        dr.line([(0, gy), (W, gy)], fill=(22, 30, 56), width=1)
    return img


rng = np.random.default_rng(7)
PARTS = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(2, 5), rng.uniform(10, 40)) for _ in range(46)]


def draw_particles(dr, t):
    for px, py, r, sp in PARTS:
        y = (py - sp * t) % H
        x = px + 12 * math.sin(t * 0.8 + px)
        dr.ellipse([x - r, y - r, x + r, y + r], fill=(60, 90, 160))


# ---------------------------------------------------------------- text helpers
def text_c(dr, cx, y, s, f, fill, stroke=8, sfill=(0, 0, 0)):
    w = dr.textlength(s, font=f)
    dr.text((cx - w / 2, y), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)
    return w


def rich_c(dr, cx, y, parts, f, stroke=8):
    """parts = [(text, color)] drawn centred on one line"""
    tot = sum(dr.textlength(p, font=f) for p, _ in parts)
    x = cx - tot / 2
    for p, c in parts:
        dr.text((x, y), p, font=f, fill=c, stroke_width=stroke, stroke_fill=(0, 0, 0))
        x += dr.textlength(p, font=f)


def fit_font(dr, s, path, size, maxw):
    while size > 30 and dr.textlength(s, font=font(path, size)) > maxw:
        size -= 2
    return font(path, size)


# ---------------------------------------------------------------- icons (drawn on own layer, centred at cx,cy, scale s)
def icon(layer, kind, cx, cy, s, t):
    d = ImageDraw.Draw(layer)
    def R(x0, y0, x1, y1):
        return [cx + x0 * s, cy + y0 * s, cx + x1 * s, cy + y1 * s]
    lw = max(4, int(10 * s))
    if kind == 'people_down':
        for i, ox in enumerate((-110, 0, 110)):
            c = (230, 236, 250) if i == 1 else (150, 165, 200)
            d.ellipse(R(ox - 34, -110, ox + 34, -42), fill=c)
            d.rounded_rectangle(R(ox - 58, -30, ox + 58, 90), radius=int(40 * s), fill=c)
        # red down arrow
        a = 18 * math.sin(t * 6)
        d.rectangle(R(150, -60 + a, 190, 40 + a), fill=RED)
        d.polygon([(cx + 120 * s, cy + (40 + a) * s), (cx + 220 * s, cy + (40 + a) * s), (cx + 170 * s, cy + (110 + a) * s)], fill=RED)
    elif kind == 'money_up':
        d.rounded_rectangle(R(-150, -70, 110, 80), radius=int(18 * s), fill=(34, 160, 92), outline=(180, 255, 210), width=lw)
        d.ellipse(R(-60, -35, 20, 45), outline=(200, 255, 220), width=lw)
        d.text((cx - 32 * s, cy - 36 * s), '$', font=font(F_BLACK, int(70 * s)), fill=(220, 255, 230))
        a = -14 * abs(math.sin(t * 5))
        d.rectangle(R(140, -20 + a, 180, 90 + a), fill=GREEN)
        d.polygon([(cx + 110 * s, cy + (-20 + a) * s), (cx + 210 * s, cy + (-20 + a) * s), (cx + 160 * s, cy + (-95 + a) * s)], fill=GREEN)
    elif kind == 'passport':
        d.rounded_rectangle(R(-100, -135, 100, 135), radius=int(20 * s), fill=(28, 78, 160), outline=(150, 190, 255), width=lw)
        d.ellipse(R(-48, -70, 48, 26), outline=(255, 214, 10), width=lw)
        d.line(R(-48, -22, 48, -22), fill=(255, 214, 10), width=max(3, lw // 2))
        d.line(R(0, -70, 0, 26), fill=(255, 214, 10), width=max(3, lw // 2))
        d.rounded_rectangle(R(-60, 60, 60, 80), radius=int(8 * s), fill=(150, 190, 255))
    elif kind == 'patent':
        d.rounded_rectangle(R(-170, -110, 170, 110), radius=int(22 * s), fill=(240, 244, 252), outline=(255, 214, 10), width=lw)
        d.rounded_rectangle(R(-140, -80, -40, 30), radius=int(10 * s), fill=(180, 192, 220))
        d.ellipse(R(-115, -70, -65, -20), fill=(120, 135, 170))
        for i, yy in enumerate((-70, -35, 0)):
            d.rounded_rectangle(R(-20, yy, 140 - i * 30, yy + 16), radius=int(6 * s), fill=(150, 160, 190))
        d.text((cx - 140 * s, cy + 45 * s), 'PATENT', font=font(F_BLACK, int(44 * s)), fill=(28, 60, 140))
        # stamp
        rot = 1 + 0.06 * math.sin(t * 4)
        d.ellipse(R(80, 20, 80 + 80 * rot, 20 + 80 * rot), outline=RED, width=lw)
    elif kind == 'network':
        n = 15
        for i in range(n):
            ang = 2 * math.pi * i / n + t * 0.4
            x, y = cx + 175 * s * math.cos(ang), cy + 140 * s * math.sin(ang)
            d.line([(cx, cy), (x, y)], fill=(70, 110, 190), width=max(2, lw // 3))
        for i in range(n):
            ang = 2 * math.pi * i / n + t * 0.4
            x, y = cx + 175 * s * math.cos(ang), cy + 140 * s * math.sin(ang)
            r = 17 * s
            d.rounded_rectangle([x - r, y - r, x + r, y + r], radius=int(5 * s), fill=(120, 170, 255))
            d.rectangle([x - r * 0.5, y - r * 0.4, x + r * 0.5, y + r * 0.55], fill=(30, 60, 130))
        d.ellipse(R(-62, -62, 62, 62), fill=(255, 214, 10))
        d.ellipse(R(-24, -42, 24, 6), fill=(30, 30, 40))
        d.pieslice(R(-42, 8, 42, 80), 180, 360, fill=(30, 30, 40))
    elif kind == 'bed':
        d.rounded_rectangle(R(-190, -40, 190, 50), radius=int(14 * s), fill=(90, 120, 200))
        d.rounded_rectangle(R(-190, -130, -150, 110), radius=int(10 * s), fill=(200, 210, 235))
        d.rounded_rectangle(R(150, -60, 190, 110), radius=int(10 * s), fill=(200, 210, 235))
        d.rounded_rectangle(R(-140, -90, -40, -38), radius=int(20 * s), fill=(245, 247, 252))
        d.rounded_rectangle(R(-30, -70, 150, -36), radius=int(14 * s), fill=(140, 170, 240))
        zz = (t * 1.5) % 1
        d.text((cx + 70 * s, cy - (110 + 30 * zz) * s), 'z', font=font(F_BLACK, int(60 * s)), fill=(255, 214, 10))
        d.text((cx + 120 * s, cy - (150 + 30 * zz) * s), 'Z', font=font(F_BLACK, int(46 * s)), fill=(255, 214, 10))
    elif kind == 'share':
        d.rounded_rectangle(R(-120, -150, 120, 150), radius=int(34 * s), fill=(30, 40, 70), outline=(120, 170, 255), width=lw)
        a = 10 * math.sin(t * 6)
        d.polygon([(cx + (-70 + a) * s, cy + 60 * s), (cx + (80 + a) * s, cy - 10 * s), (cx + (-70 + a) * s, cy - 80 * s), (cx + (-40 + a) * s, cy - 10 * s)], fill=YEL)


# ---------------------------------------------------------------- frame composer
def card_at(cards, t):
    cur = cards[0]
    for c in cards:
        if t >= c['t0']:
            cur = c
    return cur


def fmt_num(v, c):
    if c.get('fmt') == 'thou':
        return f"{int(round(v)):,}".replace(',', ' ')
    if c.get('fmt') == 'pct1':
        return ('%.1f' % v).replace('.', ',')
    return str(int(round(v)))


def draw_frame(bg, job, cards, caps, t, with_caps=True):
    img = bg.copy()
    dr = ImageDraw.Draw(img)
    draw_particles(dr, t)
    c = card_at(cards, t)
    lt = t - c['t0']
    # header pill (y 236..300)
    hf = font(F_BOLD, 38)
    pill = job.get('header', "MIGRANTLAR | SO'NGGI YANGILIKLAR")
    pw = dr.textlength(pill, font=hf)
    blink = 0.5 + 0.5 * math.sin(t * 6)
    dr.rounded_rectangle([W / 2 - pw / 2 - 52, 232, W / 2 + pw / 2 + 28, 300], radius=34, fill=(200, 30, 45))
    dr.ellipse([W / 2 - pw / 2 - 36, 254, W / 2 - pw / 2 - 12, 278], fill=(255, int(255 * blink), int(255 * blink)))
    dr.text((W / 2 - pw / 2, 244), pill, font=hf, fill=WHITE)
    dr.text((W / 2 - dr.textlength(job.get('date', ''), font=font(F_BOLD, 32)) / 2, 312), job.get('date', ''), font=font(F_BOLD, 32), fill=GRAY)

    pop = back_out(lt / 0.32) if lt < 0.32 else 1.0
    zoom = 1 + 0.03 * min(1, lt / 4)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    k = c['kind']
    if k == 'hook':
        f = font(F_BLACK, 104)
        rich_c(ld, W / 2, 380, [("321 ming o'zbek", WHITE)], f, 9)
        rich_c(ld, W / 2, 498, [("kamaydi —", WHITE)], f, 9)
        f2 = fit_font(ld, "pul esa KO'PAYDI!", F_BLACK, 112, 900)
        sc = 1 + 0.05 * math.sin(t * 7)
        rich_c(ld, W / 2, 616, [("pul esa ", YEL), ("KO'PAYDI!", YEL)], f2, 10)
        # stakes row
        icon(layer, 'people_down', 300, 900, 0.95, t)
        nf = font(F_BLACK, 84)
        text_c(ld, 300, 1030, "−321 000", nf, RED, 8)
        if t >= c['money_t']:
            p = back_out((t - c['money_t']) / 0.3)
            icon(layer, 'money_up', 790, 900, 0.95 * min(1.0, p), t)
            if p > 0.5:
                text_c(ld, 790, 1030, "PUL ↑", nf, GREEN, 8)
        if t >= c['q_t']:
            q = back_out((t - c['q_t']) / 0.3)
            text_c(ld, W / 2, 1140, "QANDAY QILIB?", font(F_BLACK, int(80 * min(1.0, q))), YEL, 8) if q > 0.3 else None
    elif k == 'number':
        icon(layer, c['icon'], W / 2, 600, 1.15 * pop, t)
        prog = ease_out(lt / 0.8)
        s = c.get('prefix', '') + (fmt_num(c['value'] * prog, c) if 'value' in c else '') + c.get('suffix', '')
        if 'text' in c:
            s = c['text']
        nf = fit_font(ld, s, F_BLACK, 190, 900)
        text_c(ld, W / 2, 800, s, nf, c.get('color', YEL), 12)
        lf = font(F_XB, 60)
        for i, line in enumerate(c['label']):
            lf2 = fit_font(ld, line, F_XB, 60, 900)
            text_c(ld, W / 2, 1030 + i * 74, line, lf2, WHITE, 7)
        if 'chip' in c and t >= c['chip_t']:
            p = back_out((t - c['chip_t']) / 0.3)
            cf = font(F_BLACK, int(64 * max(0.2, p)))
            cw = ld.textlength(c['chip'], font=cf)
            y0 = 1030 + len(c['label']) * 74 + 12
            ld.rounded_rectangle([W / 2 - cw / 2 - 28, y0, W / 2 + cw / 2 + 28, y0 + 92 * max(0.2, p)], radius=24, fill=c.get('chip_color', RED))
            ld.text((W / 2 - cw / 2, y0 + 8), c['chip'], font=cf, fill=WHITE)
    elif k == 'cta':
        icon(layer, 'share', W / 2, 620, 1.1 * pop, t)
        f = fit_font(ld, c['line1'], F_BLACK, 92, 920)
        text_c(ld, W / 2, 850, c['line1'], f, WHITE, 9)
        f2 = fit_font(ld, c['line2'], F_BLACK, 84, 920)
        sc = 0.5 + 0.5 * math.sin(t * 8)
        text_c(ld, W / 2, 970, c['line2'], f2, YEL, 9)
        hf2 = font(F_BOLD, 44)
        text_c(ld, W / 2, 1110, job.get('handle', ''), hf2, GRAY, 0)
    # zoom whole content layer slightly
    if zoom != 1:
        nw, nh = int(W * zoom), int(H * zoom)
        layer = layer.resize((nw, nh), Image.BILINEAR).crop(((nw - W) // 2, (nh - H) // 2, (nw - W) // 2 + W, (nh - H) // 2 + H))
    img.paste(layer, (0, 0), layer)
    dr = ImageDraw.Draw(img)
    # source line
    sf = font(F_BOLD, 34)
    text_c(dr, W / 2, 1488, c.get('source', ''), sf, GRAY, 0)
    # captions
    if with_caps:
        draw_caps(dr, caps, t)
    # flash at card start
    if 0 <= lt < 0.12 and c['t0'] > 0:
        a = int(70 * (1 - lt / 0.12))
        ov = Image.new('RGB', (W, H), (255, 255, 255))
        img = Image.blend(img, ov, a / 255)
    return img


def build_caps(words):
    chunks, cur = [], []
    for w in words:
        if w['text'] in ('—', '-', '–'):
            if cur:
                chunks.append(cur); cur = []
            continue
        cur.append(w)
        if len(cur) >= 3 or w['text'][-1] in '.,?!:':
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    out = []
    for i, ch in enumerate(chunks):
        t1 = chunks[i + 1][0]['t0'] if i + 1 < len(chunks) else ch[-1]['t1'] + 0.5
        out.append({'t0': ch[0]['t0'], 't1': t1, 'words': ch})
    return out


def draw_caps(dr, caps, t):
    cur = None
    for c in caps:
        if c['t0'] <= t < c['t1']:
            cur = c
    if not cur:
        return
    f = font(F_BLACK, 70)
    toks = [w['text'].rstrip('.,?!:').strip() for w in cur['words']]
    s = ' '.join(toks)
    while dr.textlength(s, font=f) > 920 and f.size > 40:
        f = font(F_BLACK, f.size - 4)
    sp = dr.textlength(' ', font=f)
    tot = dr.textlength(s, font=f)
    x = W / 2 - tot / 2
    y = 1330
    for w, tok in zip(cur['words'], toks):
        act = w['t0'] <= t < w['t1'] + 0.08
        dr.text((x, y), tok, font=f, fill=YEL if act else WHITE, stroke_width=8, stroke_fill=(0, 0, 0))
        x += dr.textlength(tok, font=f) + sp


# ---------------------------------------------------------------- main
def fetch(src, dst):
    if src.startswith('http'):
        req = urllib.request.Request(src, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=120) as r, open(dst, 'wb') as f:
            f.write(r.read())
    else:
        p = src if os.path.isabs(src) else os.path.join(os.path.dirname(HERE), src)
        if not os.path.exists(p):
            p = src
        with open(p, 'rb') as a, open(dst, 'wb') as b:
            b.write(a.read())


def main():
    job = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    work = os.environ.get('RENDER_WORK', '/tmp/mn_work')
    os.makedirs(work, exist_ok=True)
    tempo = float(job['voice'].get('tempo', 1.0))
    words = [{'text': w['text'], 't0': w['start'] / tempo, 't1': w['end'] / tempo} for w in job['words']]
    cards = []
    for c in job['cards']:
        c = dict(c)
        for kk in ('color', 'chip_color'):
            if isinstance(c.get(kk), list):
                c[kk] = tuple(c[kk])
        c['t0'] = 0.0 if c['from_word'] == 0 else words[c['from_word']]['t0']
        for key in ('money', 'q', 'chip'):
            if key + '_word' in c:
                c[key + '_t'] = words[c[key + '_word']]['t0']
        cards.append(c)
    caps = build_caps(words)
    dur = words[-1]['t1'] + float(job.get('tail', 0.5))
    bg = make_bg()
    prev = os.environ.get('MN_PREVIEW')
    if prev:
        for ts in prev.split(','):
            draw_frame(bg, job, cards, caps, float(ts)).save(os.path.join(work, 'prev_%s.jpg' % ts), quality=88)
        return
    # audio
    vraw = os.path.join(work, 'voice_src.mp3')
    fetch(job['voice']['src'], vraw)
    va = os.path.join(work, 'voice.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', vraw, '-af',
                    'atempo=%.4f,apad=pad_dur=1,loudnorm=I=-14:TP=-1.5:LRA=11' % tempo,
                    '-ar', '48000', '-ac', '2', '-t', '%.3f' % dur, va], check=True)
    # video
    vid = os.path.join(work, 'video.mp4')
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H),
                          '-r', str(FPS), '-i', '-', '-i', va, '-map', '0:v', '-map', '1:a',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
                          '-profile:v', 'high', '-movflags', '+faststart',
                          '-c:a', 'aac', '-b:a', '192k', '-shortest', out], stdin=subprocess.PIPE)
    n = int(math.ceil(dur * FPS))
    for i in range(n):
        fr = draw_frame(bg, job, cards, caps, i / FPS)
        p.stdin.write(fr.tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise SystemExit('ffmpeg failed')
    cover_t = float(job.get('cover_t', 5.8))
    draw_frame(bg, job, cards, caps, cover_t, with_caps=False).save(os.path.splitext(out)[0] + '.jpg', quality=92)
    print(json.dumps({'duration': round(dur, 2), 'frames': n}))


if __name__ == '__main__':
    main()
