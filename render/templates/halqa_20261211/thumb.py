import os
os.environ['HALQA_MODE'] = 'long'
import build as B
from PIL import Image, ImageDraw
B.setup()
im = B.bg().copy(); d = ImageDraw.Draw(im, 'RGBA')
for (x, y, r, ph, sp) in B.STARS: d.ellipse((x-r, y-r, x+r, y+r), fill=(255, 245, 225, 170))
rl = B.ring_layer(); im.paste(rl, (int(B.CX - rl.size[0]/2), int(B.CY - rl.size[1]/2)), rl)
em = B.emblem(); im.paste(em, (int(B.CX - em.size[0]/2), int(B.CY - em.size[1]/2 + 10)), em)
L1 = B.text_layer([("25", 'x', 340, B.GOLD2, 0, False)], 760)
L2 = B.text_layer([("PAYG'AMBAR", 'x', 116, B.WHITE, 0, False)], 860)
L3 = B.text_layer([("Qur'ondagi ismlari", 'e', 64, B.LAV, 0, False)], 860)
im.paste(L1, (1470 - L1.size[0]//2, 40), L1)
im.paste(L2, (1470 - L2.size[0]//2, 470), L2)
im.paste(L3, (1470 - L3.size[0]//2, 640), L3)
im = im.resize((1280, 720), Image.LANCZOS)
im.save('thumb.jpg', quality=92)
im.resize((160, 90), Image.LANCZOS).resize((480, 270), Image.NEAREST).save('/tmp/claude-0/-home-claude/7a453589-16f5-58fb-ab04-09b2856aa02e/scratchpad/thumb160.png')
