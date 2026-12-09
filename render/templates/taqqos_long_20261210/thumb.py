import sys; sys.argv=['b','info']
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import build as B
from PIL import Image, ImageDraw
im = B.background(1.0, 'split'); d = ImageDraw.Draw(im)
B.T(d, (B.W//2, 200), 'BUGUN-CHI?', B.font(B.BLK, 250), fill=B.YEL, stroke=12)
B.badge(d, 470, 640, 'NAV', 190, label=False); B.badge(d, B.W-470, 640, 'LOK', 190, label=False)
B.T(d, (B.W//2, 640), 'VS', B.font(B.BLK, 170), fill=B.WH, stroke=9)
B.pill(d, (B.W-470, 900), 'FINALDA 3/3', B.font(B.BLK, 84), bg=(0,0,0), fg=B.YEL, pad=28)
B.pill(d, (470, 900), '28 YIL KUTISH', B.font(B.BLK, 84), bg=(0,0,0), fg=B.WH, pad=28)
im.convert('RGB').resize((1280,720), Image.LANCZOS).save('thumb.jpg', quality=90)
im.convert('RGB').resize((160,90), Image.LANCZOS).resize((480,270)).save('/tmp/thumb160.jpg')
