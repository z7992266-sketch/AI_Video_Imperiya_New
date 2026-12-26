"""Thumbnail 1280x720 for long_qozogiston_20261226: shocked Akmal + big gold Kazakhstan vs small blue Uzbekistan
silhouettes + "×6" stamp + 3 huge words. Drawn in code (Natural Earth shapes, public domain)."""
import sys
sys.path.insert(0, '/home/claude/rw/render/odamcha')
import long_qozogiston_20261226 as R
from PIL import Image, ImageDraw

out = sys.argv[1] if len(sys.argv) > 1 else 'thumb.jpg'
M = R.M
img = M.sunburst(0.15, (90, 170, 230), (60, 140, 210))
kz = R.silhouette('KAZ', 40, R.KZC)
uz = R.silhouette('UZB', 40, (30, 130, 210), outline=(255, 255, 255))
img.alpha_composite(kz, (1920 - kz.width - 40, 250))
img.alpha_composite(uz, (1020, 470))
M.A.place_akmal(img, 380, 1760, 1.6, 'shock', 0.75, 'shrug')
d = ImageDraw.Draw(img, 'RGBA')
M.paste_c(img, M.tsp("6 BARAVAR KATTA", 150, R.KZC, (20, 16, 30), M.ANTON, sw=16), 1240, 140)
M.paste_c(img, M.tsp("ODAMI KAM?!", 210, (255, 255, 255), (20, 16, 30), M.ANTON, sw=20), 1260, 890)
R.stamp(img, "×6", 1640, 560, 1.0, 0.0, 200)
img = img.convert('RGB').resize((1280, 720), Image.LANCZOS)
img.save(out, quality=90)
img.resize((160, 90), Image.LANCZOS).resize((480, 270)).save(out.replace('.jpg', '_small.jpg'))
