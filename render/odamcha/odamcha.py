"""Taqqos "odamcha" — code-drawn flat-cartoon mascot (PIL, drawn at 2x then downscaled).

Round head, blue winter beanie with white pompom, big expressive eyes with eyebrows,
red sweater, dark legs, rigged limbs.  Usage:

    from odamcha import draw_odamcha, draw_taxi, draw_face_big
    spr = draw_odamcha(scale=1.0, pose={...})   # RGBA, anchor = feet centre at (w/2, h-10*scale)

pose keys (all optional):
  arm_l, arm_r   : arm angle in degrees (0 = straight down, +90 = pointing outward/sideways, 160 = up)
  elbow_l/elbow_r: forearm bend in degrees
  leg_l, leg_r   : leg angle (0 = down, + = forward swing)
  bob            : body vertical offset (px, 1x)
  tilt           : head tilt degrees
  eyes           : 'normal' | 'wide' | 'closed' | 'happy'
  look           : (dx, dy) pupil offset -1..1
  brows          : 'normal' | 'up' | 'worried' | 'angry'
  mouth          : 'smile' | 'o' | 'flat' | 'grin' | 'shiver'
  sweat          : 0..1 (sweat drop visible / progress)
  breath         : 0..1 puff phase (None = no puff)
  shake          : horizontal shiver offset px
"""
import math
from PIL import Image, ImageDraw

SKIN = (255, 214, 170)
SKIN_D = (236, 180, 135)
BEANIE = (37, 99, 235)
BEANIE_D = (29, 78, 196)
WHITE = (255, 255, 255)
RED = (220, 38, 38)
RED_D = (175, 25, 25)
LEG = (40, 44, 62)
SHOE = (25, 25, 32)
INK = (25, 22, 30)
CHEEK = (255, 150, 140)

SS = 2  # supersample


def _thick_line(d, p0, p1, w, fill):
    d.line([p0, p1], fill=fill, width=int(w))
    r = w / 2
    for p in (p0, p1):
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=fill)


def _limb(d, base, ang, length, bend, w, fill, end_fill=None, end_r=0, down=True):
    """Two-segment limb.  ang measured from straight down, positive rotates outward (sign given by caller)."""
    a = math.radians(ang)
    mid = (base[0] + math.sin(a) * length / 2, base[1] + math.cos(a) * length / 2)
    a2 = math.radians(ang + bend)
    end = (mid[0] + math.sin(a2) * length / 2, mid[1] + math.cos(a2) * length / 2)
    _thick_line(d, base, mid, w, fill)
    _thick_line(d, mid, end, w, fill)
    if end_fill and end_r:
        d.ellipse([end[0] - end_r, end[1] - end_r, end[0] + end_r, end[1] + end_r], fill=end_fill)
    return end


def draw_head(d, cx, cy, s, pose):
    """Draw head with beanie centred at (cx, cy); s = scale in canvas px per unit."""
    eyes = pose.get('eyes', 'normal')
    brows = pose.get('brows', 'normal')
    mouth = pose.get('mouth', 'smile')
    lx, ly = pose.get('look', (0, 0))
    R = 70 * s
    # ears
    for sx in (-1, 1):
        d.ellipse([cx + sx * R - 12 * s, cy - 2 * s, cx + sx * R + 12 * s, cy + 26 * s], fill=SKIN_D)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=SKIN)
    # beanie dome
    d.chord([cx - R - 4 * s, cy - R - 26 * s, cx + R + 4 * s, cy + R * 0.55], 180, 360, fill=BEANIE)
    d.rounded_rectangle([cx - R - 8 * s, cy - 30 * s, cx + R + 8 * s, cy - 6 * s], radius=10 * s, fill=WHITE)
    # knit ribs
    for i in range(-3, 4):
        x = cx + i * 18 * s
        d.line([(x, cy - 30 * s), (x, cy - 6 * s)], fill=(225, 230, 240), width=max(1, int(3 * s)))
    # pompom
    pr = 22 * s
    py = cy - R - 30 * s
    d.ellipse([cx - pr, py - pr, cx + pr, py + pr], fill=WHITE)
    d.ellipse([cx - pr * 0.5, py - pr * 0.7, cx + pr * 0.2, py - pr * 0.1], fill=(240, 244, 252))
    # eyes
    ey = cy + 20 * s
    for sx in (-1, 1):
        ex = cx + sx * 27 * s
        if eyes == 'closed':
            d.arc([ex - 14 * s, ey - 8 * s, ex + 14 * s, ey + 12 * s], 200, 340, fill=INK, width=int(5 * s))
            continue
        if eyes == 'happy':
            d.arc([ex - 14 * s, ey - 2 * s, ex + 14 * s, ey + 20 * s], 200, 340, fill=INK, width=int(5 * s))
            continue
        ew, eh = (19, 24) if eyes == 'wide' else (16, 20)
        d.ellipse([ex - ew * s, ey - eh * s, ex + ew * s, ey + eh * s], fill=WHITE, outline=INK, width=int(3 * s))
        pr2 = (8 if eyes == 'wide' else 9) * s
        px, py2 = ex + lx * 6 * s, ey + 3 * s + ly * 6 * s
        d.ellipse([px - pr2, py2 - pr2, px + pr2, py2 + pr2], fill=INK)
        d.ellipse([px - pr2 * 0.2, py2 - pr2 * 0.8, px + pr2 * 0.4, py2 - pr2 * 0.2], fill=WHITE)
    # brows (sit just under the beanie band)
    by = cy + 0 * s - (5 * s if brows == 'up' else 0) - (2 * s if eyes == 'wide' else 0)
    for sx in (-1, 1):
        bx = cx + sx * 27 * s
        if brows == 'worried':
            p0, p1 = (bx - sx * 14 * s, by - 2 * s), (bx + sx * 14 * s, by + 6 * s)
            p0, p1 = (bx - 14 * s, by + (6 if sx > 0 else -2) * s), (bx + 14 * s, by + (-2 if sx > 0 else 6) * s)
        elif brows == 'angry':
            p0, p1 = (bx - 14 * s, by + (-2 if sx > 0 else 6) * s), (bx + 14 * s, by + (6 if sx > 0 else -2) * s)
        else:
            p0, p1 = (bx - 13 * s, by + 1 * s), (bx + 13 * s, by - 1 * s)
        _thick_line(d, p0, p1, 6 * s, INK)
    # cheeks
    for sx in (-1, 1):
        chx = cx + sx * 46 * s
        d.ellipse([chx - 10 * s, cy + 32 * s, chx + 10 * s, cy + 42 * s], fill=CHEEK)
    # mouth
    my = cy + 46 * s
    if mouth == 'o':
        d.ellipse([cx - 11 * s, my - 6 * s, cx + 11 * s, my + 20 * s], fill=(120, 30, 40), outline=INK, width=int(3 * s))
    elif mouth == 'flat':
        _thick_line(d, (cx - 12 * s, my + 4 * s), (cx + 12 * s, my + 4 * s), 5 * s, INK)
    elif mouth == 'grin':
        d.chord([cx - 22 * s, my - 10 * s, cx + 22 * s, my + 20 * s], 0, 180, fill=(120, 30, 40), outline=INK, width=int(3 * s))
        d.rectangle([cx - 14 * s, my + 4 * s, cx + 14 * s, my + 9 * s], fill=WHITE)
    elif mouth == 'shiver':
        pts = [(cx - 16 * s + i * 8 * s, my + 4 * s + (4 * s if i % 2 else -2 * s)) for i in range(5)]
        d.line(pts, fill=INK, width=int(4 * s))
    else:
        d.arc([cx - 18 * s, my - 12 * s, cx + 18 * s, my + 12 * s], 20, 160, fill=INK, width=int(5 * s))


def draw_sweat(d, x, y, s, k):
    """Sweat drop sliding down, k 0..1."""
    if k <= 0:
        return
    yy = y + k * 22 * s
    r = 9 * s
    d.polygon([(x, yy - 18 * s), (x - r, yy), (x + r, yy)], fill=(120, 200, 255))
    d.ellipse([x - r, yy - r, x + r, yy + r], fill=(120, 200, 255))
    d.ellipse([x - r * 0.4, yy - r * 0.6, x, yy - r * 0.1], fill=WHITE)


def draw_breath(d, x, y, s, k):
    """Breath puff k 0..1 (grows and fades out by alpha = drawn lighter)."""
    if k is None or k <= 0 or k >= 1:
        return
    for i, (dx, dy, rr) in enumerate([(0, 0, 10), (16, -6, 14), (36, -14, 18)]):
        kk = max(0.0, min(1.0, k * 1.6 - i * 0.25))
        if kk <= 0:
            continue
        r = rr * s * (0.5 + kk)
        cx_, cy_ = x + (dx + 30 * k) * s, y + dy * s
        shade = int(235 + 20 * kk)
        shade = min(255, shade)
        d.ellipse([cx_ - r, cy_ - r, cx_ + r, cy_ + r], fill=(shade, shade, 255, int(230 * (1 - k))))


def draw_odamcha(scale=1.0, pose=None, facing=1):
    """Full-body odamcha sprite. Returns RGBA image, size (320*scale, 520*scale); feet at bottom-centre."""
    pose = pose or {}
    s = SS * scale
    W, H = int(320 * s), int(520 * s)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, 'RGBA')
    cx = W / 2 + pose.get('shake', 0) * s
    bob = pose.get('bob', 0) * s
    hip_y = H - 140 * s + bob
    # legs
    for sx, key in ((-1, 'leg_l'), (1, 'leg_r')):
        ang = pose.get(key, 0)
        base = (cx + sx * 24 * s, hip_y)
        end = _limb(d, base, ang * facing, 120 * s, -ang * 0.4 * facing, 30 * s, LEG)
        d.ellipse([end[0] - 24 * s + 8 * s * facing, end[1] - 10 * s, end[0] + 24 * s + 8 * s * facing, end[1] + 14 * s], fill=SHOE)
    # body (sweater)
    top = hip_y - 150 * s
    d.rounded_rectangle([cx - 72 * s, top, cx + 72 * s, hip_y + 12 * s], radius=46 * s, fill=RED)
    d.rounded_rectangle([cx - 72 * s, hip_y - 8 * s, cx + 72 * s, hip_y + 12 * s], radius=10 * s, fill=RED_D)
    # sweater pattern stripe
    d.rectangle([cx - 66 * s, top + 52 * s, cx + 66 * s, top + 64 * s], fill=(250, 210, 210))
    for i in range(-5, 6):
        x = cx + i * 12 * s
        d.polygon([(x - 5 * s, top + 52 * s), (x + 5 * s, top + 52 * s), (x, top + 64 * s)], fill=RED)
    # arms
    for sx, key, ek in ((-1, 'arm_l', 'elbow_l'), (1, 'arm_r', 'elbow_r')):
        ang = pose.get(key, 12)
        bend = pose.get(ek, 0)
        base = (cx + sx * 62 * s, top + 30 * s)
        _limb(d, base, sx * ang, 128 * s, sx * bend, 30 * s, RED, SKIN, 19 * s)
    # neck + head
    hx, hy = cx, top - 58 * s
    tilt = pose.get('tilt', 0)
    if tilt:
        head = Image.new('RGBA', (int(240 * s), int(280 * s)), (0, 0, 0, 0))
        hd = ImageDraw.Draw(head, 'RGBA')
        draw_head(hd, 120 * s, 160 * s, s, pose)
        head = head.rotate(tilt, resample=Image.BICUBIC, center=(120 * s, 180 * s))
        img.alpha_composite(head, (int(hx - 120 * s), int(hy - 160 * s)))
    else:
        draw_head(d, hx, hy, s, pose)
    draw_sweat(d, hx + 62 * s, hy - 30 * s, s, pose.get('sweat', 0))
    draw_breath(d, hx + 40 * s * facing, hy + 52 * s, s, pose.get('breath'))
    out = img.resize((W // SS, H // SS), Image.LANCZOS)
    if facing < 0:
        out = out.transpose(Image.FLIP_LEFT_RIGHT)
    return out


def draw_face_big(scale=1.0, pose=None):
    """Head only (for punch-ins). Size 340*scale square-ish."""
    pose = pose or {}
    s = SS * scale
    W, H = int(340 * s), int(420 * s)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, 'RGBA')
    # shoulders
    d.rounded_rectangle([W / 2 - 150 * s, H - 70 * s, W / 2 + 150 * s, H + 80 * s], radius=60 * s, fill=RED)
    draw_head(d, W / 2, H / 2 + 30 * s, s * 1.75, pose)
    draw_sweat(d, W / 2 + 115 * s, H / 2 - 50 * s, s * 1.6, pose.get('sweat', 0))
    out = img.resize((W // SS, H // SS), Image.LANCZOS)
    return out


def draw_taxi(scale=1.0, wheel_rot=0.0, driver_pose=None, body=(250, 204, 21), sign=True, label='TAXI'):
    """Side-view yellow taxi facing right, checker stripe, spinning wheels, odamcha driver in window.
    Size 600x300 * scale. Returns RGBA."""
    from PIL import ImageFont
    s = SS * scale
    W, H = int(600 * s), int(300 * s)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, 'RGBA')
    by = H - 70 * s  # wheel centre line
    # cabin
    cab = [(150 * s, by - 105 * s), (210 * s, by - 185 * s), (390 * s, by - 185 * s), (460 * s, by - 105 * s)]
    d.polygon(cab, fill=body)
    # windows
    d.polygon([(178 * s, by - 108 * s), (222 * s, by - 170 * s), (300 * s, by - 170 * s), (300 * s, by - 108 * s)], fill=(170, 215, 245))
    d.polygon([(312 * s, by - 108 * s), (312 * s, by - 170 * s), (385 * s, by - 170 * s), (432 * s, by - 108 * s)], fill=(170, 215, 245))
    # driver in front window
    if driver_pose is not None:
        head = Image.new('RGBA', (int(200 * s), int(200 * s)), (0, 0, 0, 0))
        hd = ImageDraw.Draw(head, 'RGBA')
        draw_head(hd, 100 * s, 110 * s, s * 0.5, driver_pose)
        mask = Image.new('L', (W, H), 0)
        ImageDraw.Draw(mask).polygon([(312 * s, by - 108 * s), (312 * s, by - 170 * s), (385 * s, by - 170 * s), (432 * s, by - 108 * s)], fill=255)
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        layer.alpha_composite(head, (int(360 * s - 100 * s), int(by - 146 * s - 110 * s)))
        layer.putalpha(Image.composite(layer.getchannel('A'), Image.new('L', (W, H), 0), mask))
        img.alpha_composite(layer)
        d = ImageDraw.Draw(img, 'RGBA')
    # body
    d.rounded_rectangle([40 * s, by - 112 * s, 565 * s, by - 10 * s], radius=34 * s, fill=body)
    d.rounded_rectangle([40 * s, by - 40 * s, 565 * s, by - 10 * s], radius=14 * s, fill=(225, 175, 10))
    # checker stripe
    sq = 14 * s
    y0 = by - 82 * s
    for i in range(int((520 * s) // sq)):
        for j in range(2):
            if (i + j) % 2 == 0:
                x = 45 * s + i * sq
                d.rectangle([x, y0 + j * sq, x + sq, y0 + (j + 1) * sq], fill=INK)
    # lights
    d.rounded_rectangle([540 * s, by - 100 * s, 566 * s, by - 80 * s], radius=6 * s, fill=(255, 250, 220))
    d.rounded_rectangle([38 * s, by - 100 * s, 56 * s, by - 80 * s], radius=5 * s, fill=(240, 60, 60))
    # door line + handle
    d.line([(305 * s, by - 108 * s), (305 * s, by - 30 * s)], fill=(200, 150, 0), width=int(3 * s))
    d.rounded_rectangle([320 * s, by - 100 * s, 345 * s, by - 93 * s], radius=3 * s, fill=(120, 90, 0))
    # roof sign
    if sign:
        d.rounded_rectangle([250 * s, by - 222 * s, 350 * s, by - 186 * s], radius=8 * s, fill=(255, 240, 160), outline=INK, width=int(3 * s))
        try:
            f = ImageFont.truetype(_font('black'), int(26 * s))
            d.text((300 * s, by - 204 * s), label, font=f, fill=INK, anchor='mm')
        except Exception:
            pass
    # wheels
    for wx in (150 * s, 460 * s):
        r = 46 * s
        d.ellipse([wx - r, by - r, wx + r, by + r], fill=SHOE)
        d.ellipse([wx - r * 0.55, by - r * 0.55, wx + r * 0.55, by + r * 0.55], fill=(190, 195, 205))
        for k in range(5):
            a = wheel_rot + k * 2 * math.pi / 5
            d.line([(wx, by), (wx + math.cos(a) * r * 0.5, by + math.sin(a) * r * 0.5)], fill=(90, 95, 110), width=int(5 * s))
        d.ellipse([wx - 7 * s, by - 7 * s, wx + 7 * s, by + 7 * s], fill=(90, 95, 110))
    return img.resize((W // SS, H // SS), Image.LANCZOS)


def _font(kind='black'):
    import os
    base = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'fonts')
    return os.path.join(base, 'InterDisplay-Black.otf' if kind == 'black' else 'Inter-Bold.otf')


if __name__ == '__main__':
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else 'odamcha_preview.png'
    bg = Image.new('RGBA', (1500, 700), (200, 225, 245, 255))
    poses = [
        {},
        {'arm_l': 160, 'arm_r': 160, 'eyes': 'wide', 'brows': 'up', 'mouth': 'o', 'sweat': 0.5},
        {'arm_l': 35, 'arm_r': 35, 'elbow_l': 110, 'elbow_r': 110, 'mouth': 'shiver', 'brows': 'worried', 'breath': 0.5, 'eyes': 'closed'},
        {'leg_l': 25, 'leg_r': -25, 'arm_l': -20, 'arm_r': 25},
    ]
    for i, p in enumerate(poses):
        spr = draw_odamcha(1.0, p)
        bg.alpha_composite(spr, (20 + i * 330, 160))
    taxi = draw_taxi(0.8, 0.3, {'eyes': 'normal'})
    bg.alpha_composite(taxi, (1000, 420)) if False else None
    bg.convert('RGB').save(out)
    t = Image.new('RGBA', (700, 640), (200, 225, 245, 255))
    t.alpha_composite(draw_taxi(1.0, 0.3, {'mouth': 'grin'}), (40, 20))
    t.alpha_composite(draw_face_big(0.8, {'eyes': 'wide', 'mouth': 'o', 'brows': 'up', 'sweat': 0.6}), (200, 330))
    t.convert('RGB').save(out.replace('.png', '_taxi.png'))
