import build as B, math
from PIL import Image, ImageDraw
W,H=1280,720
im=Image.new('RGB',(W,H),B.BG); d=ImageDraw.Draw(im,'RGBA')
# soft pattern + glow
for yy in range(0,H+80,110):
    for xx in range(0,W+80,110):
        cx,cy=xx+(55 if (yy//110)%2 else 0),yy
        pts=[(cx+(24 if k%2==0 else 11)*math.cos(math.pi*k/8),cy+(24 if k%2==0 else 11)*math.sin(math.pi*k/8)) for k in range(16)]
        d.polygon(pts,outline=(230,214,188),width=2)
d.ellipse((760,-120,1460,580),fill=(232,119,46,40))
# ring
cx,cy,r=1010,350,250
d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=(226,208,180),width=44)
d.arc((cx-r,cy-r,cx+r,cy+r),-90,250,fill=B.ORANGE,width=44)
d.text((cx,cy-30),"100",font=B.font('x',190),fill=B.NAVY,anchor='mm')
d.text((cx,cy+105),"MARTA?",font=B.font('x',66),fill=B.ORANGE,anchor='mm')
# left text
d.text((60,150),"Bir kunda",font=B.font('x',92),fill=B.NAVY,anchor='lm')
d.text((60,300),"ISTIG'FOR",font=B.font('x',112),fill=B.ORANGE,anchor='lm')
d.text((640-640+60+260,470),"أَسْتَغْفِرُ اللَّهَ",font=B.font('arb',96),fill=B.NAVY,anchor='mm',direction='rtl',language='ar')
B.rrect(d,(60,580,640,670),45,B.NAVY)
d.text((350,625),"Qur'on va hadis",font=B.font('x',52),fill=(255,255,255),anchor='mm')
im.save('thumb.jpg',quality=92)
im.resize((160,90),Image.LANCZOS).resize((480,270),Image.NEAREST).save('thumb_small.png')
