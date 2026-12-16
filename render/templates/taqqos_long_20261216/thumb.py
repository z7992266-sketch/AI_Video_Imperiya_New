import build as b, numpy as np
from PIL import Image, ImageDraw
a=(b.kb('dam8',.2,0)*.62).astype(np.uint8); b.globe(a,1400,470,500,72,18)
im=Image.fromarray(a).convert('RGBA'); d=ImageDraw.Draw(im)
d.arc((1400-560,470-560,1400+560,470+560),150,262,fill=b.OR+(255,),width=34)
d.polygon([(825,735),(985,735),(900,850)],fill=b.OR+(255,))
b.T(d,(60,300),"BU TO'G'ON",b.font(b.BLK,150),fill=b.WH,anchor='lm',stroke=14)
b.T(d,(60,900),"SEKINLASHTIRADI!",b.fit(d,"SEKINLASHTIRADI!",b.BLK,205,1780),fill=b.YEL,anchor='lm',stroke=18)
b.T(d,(60,510),"YERNI",b.font(b.BLK,270),fill=b.YEL,anchor='lm',stroke=18)
im=im.convert('RGB').resize((1280,720),Image.LANCZOS); im.save('thumb.jpg',quality=90)
s=Image.new('RGB',(1280+340,720)); s.paste(im,(0,0)); s.paste(im.resize((160,90),Image.LANCZOS).resize((320,180)),(1290,20)); s.save('/home/claude/w/th.jpg')
