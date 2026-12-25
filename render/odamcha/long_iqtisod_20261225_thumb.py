"""Thumbnail 1280x720 for long_iqtisod_20261225: shocked Akmal + one big number + 3 words."""
import sys, math
sys.path.insert(0, '/home/claude/rw/render/odamcha')
import long_iqtisod_20261225 as M
from PIL import Image, ImageDraw

out = sys.argv[1] if len(sys.argv) > 1 else 'thumb.jpg'
img = M.sunburst(0.15, (255, 214, 60), (255, 186, 20))
d = ImageDraw.Draw(img, 'RGBA')
for i in range(4):
    M.gold_bar(d, 1560 + (i % 2) * 20, 1040 - i * 54, 1.8)
d.polygon([(1700, 300), (1800, 300), (1800, 560), (1870, 560), (1750, 700), (1630, 560), (1700, 560)], fill=M.RED, outline=M.INK, width=8)
M.A.place_akmal(img, 420, 1740, 1.55, 'shock', 0.75, 'shrug')
M.paste_c(img, M.tsp("−71%", 330, M.RED, (255, 255, 255), M.ANTON, sw=22), 1230, 460)
M.paste_c(img, M.tsp("OLTIN", 170, (255, 255, 255), (20, 16, 30), M.ANTON, sw=16), 1230, 170)
M.paste_c(img, M.tsp("PUL QAYERDAN?", 140, (255, 255, 255), (20, 16, 30), M.ANTON, sw=14), 1230, 790)
img = img.convert('RGB').resize((1280, 720), Image.LANCZOS)
img.save(out, quality=90)
img.resize((160, 90), Image.LANCZOS).resize((480, 270)).save(out.replace('.jpg', '_small.jpg'))
