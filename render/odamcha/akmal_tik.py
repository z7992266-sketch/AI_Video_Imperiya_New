"""AKMAL standing (full body, 3/4 front) — reusable host sprite for Taqqos "Iqtisod: nega?" (25 Dec 2026).
Same character as akmal_tirbandlik.py: young man, dark bomber jacket with ribbed collar/cuffs, grey t-shirt,
wristwatch on the left wrist, no moustache, light stubble, soft pastel graphic-novel look with ink outlines.

akmal_sprite(mood, talk, arm, blink) -> cached RGBA sprite (1x, 1080p units). Feet anchor = (AX, AY).
  mood: 'n' neutral smile, 'shock' (big eyes, O mouth, brows up, sweat), 'happy', 'think', 'worry'
  talk: 0..1 mouth opening (quantised to 4 steps)
  arm:  'down', 'point' (viewer-right arm out to the side), 'shrug' (both palms up), 'watch' (looks at wrist), 'wave'
place_akmal(img, x, y, scale, mood, talk, arm, blink, flip)
"""
import math
from PIL import Image, ImageDraw

INK = (58, 63, 92)
JACKET, JACKET_D, JACKET_L = (62, 70, 96), (46, 52, 74), (84, 94, 124)
TEE, TEE_D = (168, 172, 186), (140, 144, 160)
JEANS, JEANS_D = (96, 116, 158), (76, 92, 130)
SKIN, SKIN_D, SKIN_S = (238, 200, 172), (220, 178, 150), (226, 190, 164)
HAIR, HAIR_L = (46, 38, 44), (82, 68, 74)
SHOE = (236, 236, 232)
SS = 2                         # supersampling
SW, SH = 820, 1080             # sprite size (1x)
AX, AY = 360, 1060             # feet anchor inside the sprite


class K:
    def __init__(self, d):
        self.d = d
        self.lw = 5 * SS

    def P(self, *v):
        return [x * SS for x in v]

    def poly(self, pts, fill, w=None):
        self.d.polygon([(x * SS, y * SS) for x, y in pts], fill=fill, outline=INK, width=int(w or self.lw))

    def ell(self, x0, y0, x1, y1, fill, w=None):
        self.d.ellipse(self.P(x0, y0, x1, y1), fill=fill, outline=INK if (w is None or w > 0) else None,
                       width=int(self.lw if w is None else max(1, w)))

    def rr(self, x0, y0, x1, y1, r, fill, w=None):
        self.d.rounded_rectangle(self.P(x0, y0, x1, y1), radius=r * SS, fill=fill, outline=INK, width=int(self.lw if w is None else w))

    def ln(self, pts, w, col=INK):
        self.d.line([(x * SS, y * SS) for x, y in pts], fill=col, width=int(w * SS), joint="curve")

    def limb(self, pts, w, col):
        """Thick outlined limb through points with round joints."""
        self.ln(pts, w + 10, INK)
        for x, y in pts:
            r = (w + 10) / 2
            self.d.ellipse(self.P(x - r, y - r, x + r, y + r), fill=INK)
        self.ln(pts, w, col)
        for x, y in pts:
            r = w / 2
            self.d.ellipse(self.P(x - r, y - r, x + r, y + r), fill=col)

    def arc(self, box, a0, a1, w, col=INK):
        self.d.arc(self.P(*box), a0, a1, fill=col, width=int(w * SS))


def hand(k, x, y, r=26, watch=False, ang=0.0):
    k.ell(x - r, y - r * 0.9, x + r, y + r * 0.9, SKIN)
    k.ln([(x - r * 0.3, y - r * 0.2), (x + r * 0.5, y - r * 0.35)], 3, SKIN_D)
    if watch:
        wx, wy = x - math.cos(ang) * r * 1.25, y - math.sin(ang) * r * 1.25
        k.rr(wx - 16, wy - 16, wx + 16, wy + 16, 6, (40, 44, 56), 4 * SS)
        k.ell(wx - 10, wy - 10, wx + 10, wy + 10, (205, 225, 245), 2 * SS)


def draw(k, mood, talk, arm, blink):
    cx = AX
    # ---------------- legs + shoes
    for dx in (-52, 52):
        k.poly([(cx + dx - 44, 640), (cx + dx + 44, 640), (cx + dx + 38, 1020), (cx + dx - 38, 1020)], JEANS)
        k.ln([(cx + dx + (14 if dx < 0 else -14), 660), (cx + dx + (10 if dx < 0 else -10), 1010)], 3, JEANS_D)
        k.rr(cx + dx - 52, 1004, cx + dx + 50, 1058, 22, SHOE)
        k.ln([(cx + dx - 46, 1040), (cx + dx + 44, 1040)], 3, (190, 190, 186))
    # ---------------- arms behind the torso (far parts)
    L_sh, R_sh = (cx - 138, 330), (cx + 138, 330)          # viewer-left / viewer-right shoulders
    if arm == 'shrug':
        larm = [L_sh, (cx - 200, 470), (cx - 250, 420)]
        rarm = [R_sh, (cx + 200, 470), (cx + 250, 420)]
    elif arm == 'point':
        larm = [L_sh, (cx - 168, 480), (cx - 150, 610)]
        rarm = [R_sh, (cx + 250, 300), (cx + 380, 250)]
    elif arm == 'watch':
        larm = [L_sh, (cx - 168, 480), (cx - 150, 610)]
        rarm = [R_sh, (cx + 170, 500), (cx + 40, 430)]
    elif arm == 'wave':
        larm = [L_sh, (cx - 168, 480), (cx - 150, 610)]
        rarm = [R_sh, (cx + 230, 250), (cx + 250, 120)]
    else:
        larm = [L_sh, (cx - 172, 480), (cx - 158, 615)]
        rarm = [R_sh, (cx + 172, 480), (cx + 158, 615)]
    # ---------------- torso: jacket
    k.poly([(cx - 150, 320), (cx + 150, 320), (cx + 170, 560), (cx + 160, 668), (cx - 160, 668), (cx - 170, 560)], JACKET)
    k.ell(cx - 176, 300, cx - 96, 400, JACKET, 0)   # rounded shoulders
    k.ell(cx + 96, 300, cx + 176, 400, JACKET, 0)
    k.arc((cx - 176, 300, cx - 96, 400), 180, 270, 5)
    k.arc((cx + 96, 300, cx + 176, 400), 270, 360, 5)
    # ribbed waistband
    k.rr(cx - 164, 630, cx + 164, 676, 12, JACKET_D)
    for i in range(-150, 160, 22):
        k.ln([(cx + i, 636), (cx + i, 670)], 2, (36, 42, 60))
    # open front: t-shirt
    k.poly([(cx - 60, 318), (cx + 60, 318), (cx + 46, 632), (cx - 46, 632)], TEE)
    k.ln([(cx - 34, 420), (cx + 28, 470)], 3, TEE_D)
    # jacket fronts + zip edges
    k.poly([(cx - 150, 320), (cx - 60, 318), (cx - 44, 632), (cx - 160, 640)], JACKET)
    k.poly([(cx + 150, 320), (cx + 60, 318), (cx + 44, 632), (cx + 160, 640)], JACKET)
    k.ln([(cx - 52, 330), (cx - 40, 628)], 4, (34, 40, 58))
    k.ln([(cx + 52, 330), (cx + 40, 628)], 4, (34, 40, 58))
    k.ln([(cx - 118, 400), (cx - 126, 600)], 6, JACKET_D)
    k.ln([(cx + 118, 400), (cx + 126, 600)], 6, JACKET_D)
    k.rr(cx + 76, 470, cx + 128, 484, 4, JACKET_D, 3 * SS)   # sleeve pocket hint
    # ribbed collar
    for side in (-1, 1):
        x0 = cx + side * 66
        k.poly([(x0 - 34, 300), (x0 + 34, 300), (x0 + side * 30, 344), (x0 - side * 10, 350)], JACKET_D)
        for j in range(3):
            k.ln([(x0 - 22 + j * 20, 304), (x0 - 16 + j * 20 + side * 6, 340)], 2, (36, 42, 60))
    # ---------------- arms (sleeves) + hands, drawn over torso edges
    k.limb(larm, 70, JACKET)
    k.limb(rarm, 70, JACKET)
    for a_, wt in ((larm, False), (rarm, True)):
        (x1, y1), (x2, y2) = a_[-2], a_[-1]
        ang = math.atan2(y2 - y1, x2 - x1)
        cxx, cyy = x2 - math.cos(ang) * 6, y2 - math.sin(ang) * 6
        k.ell(cxx - 34, cyy - 26, cxx + 34, cyy + 26, JACKET_D)   # ribbed cuff
        hx, hy = x2 + math.cos(ang) * 30, y2 + math.sin(ang) * 30
        hand(k, hx, hy, 27, watch=wt, ang=ang)
        if arm == 'point' and wt:
            k.limb([(hx + 14, hy - 8), (hx + 52, hy - 22)], 12, SKIN)
    # ---------------- neck + head
    hx, hy = cx + 4, 170
    k.rr(hx - 40, hy + 80, hx + 40, 318, 14, SKIN_D)
    k.ell(hx - 98, hy - 120, hx + 98, hy + 96, SKIN)                                    # cranium
    k.poly([(hx - 94, hy + 4), (hx + 94, hy + 4), (hx + 80, hy + 90), (hx + 30, hy + 134), (hx - 30, hy + 134), (hx - 80, hy + 90)], SKIN)
    k.d.rectangle(k.P(hx - 88, hy - 20, hx + 88, hy + 24), fill=SKIN)                     # hide seam
    k.ln([(hx - 97, hy - 6), (hx - 94, hy + 18)], 5)
    k.ln([(hx + 97, hy - 6), (hx + 94, hy + 18)], 5)
    for s in (-1, 1):                                                                       # ears
        k.ell(hx + s * 112 - 18, hy - 22, hx + s * 112 + 18, hy + 38, SKIN_D)
    # stubble
    k.d.polygon([(x * SS, y * SS) for x, y in [(hx - 74, hy + 88), (hx - 30, hy + 128), (hx + 30, hy + 128), (hx + 74, hy + 88),
                                                (hx + 46, hy + 108), (hx - 46, hy + 108)]], fill=SKIN_S)
    # hair: volume on top, short sides
    k.poly([(hx - 104, hy - 6), (hx - 110, hy - 70), (hx - 80, hy - 128), (hx - 20, hy - 160), (hx + 50, hy - 156), (hx + 98, hy - 118),
            (hx + 108, hy - 44), (hx + 98, hy - 4), (hx + 84, hy - 60), (hx + 30, hy - 84), (hx - 10, hy - 72), (hx - 50, hy - 90),
            (hx - 86, hy - 56)], HAIR)
    for x0, x1 in ((-40, -66), (0, -18), (40, 28)):
        k.ln([(hx + x0, hy - 124), (hx + x1, hy - 80)], 4, HAIR_L)
    # ---------------- face by mood
    ey = hy + 4
    brow = {'shock': -16, 'worry': -8, 'think': -4, 'happy': -2}.get(mood, 0)
    for i, ex in enumerate((hx - 40, hx + 40)):
        if mood == 'happy' or (blink and mood != 'shock'):
            k.arc((ex - 20, ey - 8, ex + 20, ey + 16), 200 if mood == 'happy' else 0, 340 if mood == 'happy' else 180, 5)
        else:
            r = 22 if mood == 'shock' else 17
            k.ell(ex - r, ey - r, ex + r, ey + r, (255, 255, 255), 3 * SS)
            pr = 7 if mood == 'shock' else 8
            px = ex + (6 if mood == 'think' else 0)
            py = ey + (-4 if mood == 'think' else 2)
            k.ell(px - pr, py - pr, px + pr, py + pr, (40, 34, 40), 0)
            k.ell(px - 2, py - 5, px + 2, py - 1, (255, 255, 255), 0)
        # eyebrows
        tilt = (6 if i == 0 else -6) if mood == 'worry' else ((-6 if i == 0 else 6) if mood == 'think' and i == 1 else 0)
        by = ey - 34 + brow
        if mood == 'think' and i == 1:
            by -= 8
        k.ln([(ex - 22, by + tilt), (ex + 22, by - tilt - 3)], 9, HAIR)
    # nose
    k.ln([(hx + 2, ey + 14), (hx - 8, ey + 48), (hx + 8, ey + 52)], 4)
    # mouth
    my = hy + 86
    t = round(talk * 4) / 4
    if mood == 'shock':
        h = 26 + 14 * t
        k.ell(hx - 20, my - 10, hx + 20, my - 10 + h, (150, 56, 60), 3 * SS)
        k.ell(hx - 12, my - 4 + h * 0.45, hx + 12, my - 10 + h - 3, (230, 120, 120), 0)
    elif t > 0.05:
        h = 8 + 22 * t
        w = 30 if mood == 'happy' else 26
        k.d.chord(k.P(hx - w, my - 10 - h * 0.3, hx + w, my - 10 + h), 0, 180, fill=(150, 56, 60), outline=INK, width=3 * SS)
        k.d.rectangle(k.P(hx - w + 8, my - 9, hx + w - 8, my - 4), fill=(250, 250, 250))
    elif mood == 'worry':
        k.arc((hx - 22, my - 2, hx + 22, my + 22), 200, 340, 5)
    elif mood == 'think':
        k.ln([(hx - 16, my), (hx + 20, my - 6)], 5)
    else:
        k.arc((hx - 26, my - 22, hx + 26, my + 6), 20, 160, 5)
    if mood == 'shock':   # sweat drop
        sx, sy = hx + 118, hy - 70
        k.d.polygon([(sx * SS, (sy - 26) * SS), ((sx - 13) * SS, sy * SS), ((sx + 13) * SS, sy * SS)], fill=(150, 210, 250))
        k.ell(sx - 13, sy - 12, sx + 13, sy + 14, (150, 210, 250), 3 * SS)
    if mood in ('n', 'happy') and t < 0.05:
        k.ell(hx - 76, ey + 38, hx - 46, ey + 54, (246, 176, 160), 0)   # cheeks
        k.ell(hx + 46, ey + 38, hx + 76, ey + 54, (246, 176, 160), 0)


_cache = {}


def akmal_sprite(mood='n', talk=0.0, arm='down', blink=False):
    key = (mood, round(talk * 4) / 4, arm, bool(blink))
    if key in _cache:
        return _cache[key]
    im = Image.new('RGBA', (SW * SS, SH * SS), (0, 0, 0, 0))
    draw(K(ImageDraw.Draw(im)), mood, key[1], arm, key[3])
    im = im.resize((SW, SH), Image.LANCZOS)
    _cache[key] = im
    return im


_scaled = {}


def place_akmal(img, x, y, scale=1.0, mood='n', talk=0.0, arm='down', blink=False, flip=False):
    """Paste Akmal with feet at (x, y)."""
    key = (mood, round(talk * 4) / 4, arm, bool(blink), round(scale, 2), flip)
    spr = _scaled.get(key)
    if spr is None:
        spr = akmal_sprite(mood, talk, arm, blink)
        if flip:
            spr = spr.transpose(Image.FLIP_LEFT_RIGHT)
        if abs(scale - 1) > 1e-3:
            spr = spr.resize((max(1, int(SW * scale)), max(1, int(SH * scale))), Image.BILINEAR)
        if len(_scaled) > 400:
            _scaled.clear()
        _scaled[key] = spr
    ax = (SW - AX) * scale if flip else AX * scale
    img.alpha_composite(spr, (int(x - ax), int(y - AY * scale))) if (x - ax >= 0 and y - AY * scale >= 0 and
                                                                     x - ax + spr.width <= img.width and y - AY * scale + spr.height <= img.height) \
        else _paste_clip(img, spr, int(x - ax), int(y - AY * scale))


def _paste_clip(img, spr, ox, oy):
    x0, y0 = max(0, ox), max(0, oy)
    x1, y1 = min(img.width, ox + spr.width), min(img.height, oy + spr.height)
    if x1 <= x0 or y1 <= y0:
        return
    img.alpha_composite(spr.crop((x0 - ox, y0 - oy, x1 - ox, y1 - oy)), (x0, y0))


if __name__ == '__main__':
    import sys
    out = Image.new('RGBA', (SW * 6, SH), (230, 234, 244, 255))
    for i, (m, a, t) in enumerate([('n', 'down', 0), ('n', 'point', 0.75), ('shock', 'shrug', 0.5), ('happy', 'wave', 0), ('think', 'watch', 0), ('worry', 'down', 0.5)]):
        place_akmal(out, SW * i + AX, AY, 1.0, m, t, a)
    out.convert('RGB').save(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/w/akmal_sheet.jpg', quality=88)
