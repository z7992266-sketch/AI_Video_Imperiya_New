import sys
sys.argv=['build.py','x']
src=open('build.py').read().rsplit('main()',1)[0]
g={'__file__':'build.py','__name__':'x'}
exec(compile(src,'build.py','exec'),g)
from PIL import Image, ImageDraw
W,H=1920,1080
im=g['background'](3.0,'x'); d=ImageDraw.Draw(im)
g['flag'](im,'TR',440,640,760,t=0.5); g['flag'](im,'UZ',W-440,640,760,t=0.5)
d=ImageDraw.Draw(im)
T=g['T']; font=g['font']; BLK=g['BLK']
T(d,(W//2,640),'VS',font(BLK,230),fill=g['YEL'],stroke=12)
T(d,(W//2,190),'52 MLN SAYYOH!',font(BLK,215),fill=g['YEL'],stroke=12)

im.convert('RGB').resize((1280,720)).save('thumb.jpg',quality=90)
im.convert('RGB').resize((160,90)).resize((480,270)).save('/tmp/thumb_small.jpg')
