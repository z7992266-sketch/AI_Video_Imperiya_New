import sys; sys.path.insert(0,'/home/claude/rw/render/odamcha')
import long_yoqilgi_20261223 as M
from PIL import Image, ImageDraw
img = M.sunburst(0.2, (255, 214, 10), (255, 180, 0))
d = ImageDraw.Draw(img, 'RGBA')
M.taxi(d, 1600, 1040, 2.0, 0, 0.3, shock=1.0)
M.place_char(img, 'D', 1000, 1260, 0.6, 1.0, False, 'up', scale=1.2, flip=False)
M.place_char(img, 'O', 430, 1260, 1.0, 0, False, 'shock', scale=1.55)
M.paste_c(img, M.tsp("METAN YOPIQ?!", 210, (255, 255, 255), (10, 10, 15), sw=16), 1000, 150)
M.paste_c(img, M.tsp("BENZIN: 8 L → 10 L", 120, (255, 230, 0), (10, 10, 15), sw=12), 1150, 340) if False else None
M.paste_c(img, M.tsp("8 L yoki 10 L?", 150, (255, 230, 0), (10, 10, 15), sw=14), 1180, 370)
M.stamp(img, "+2 LITR!", 1560, 620, 1.0, 0.0, 140)
img = img.convert('RGB').resize((1280, 720), Image.LANCZOS)
img.save('thumb.jpg', quality=90)
img.resize((160, 90), Image.LANCZOS).resize((480, 270)).save('thumb_small.jpg')
