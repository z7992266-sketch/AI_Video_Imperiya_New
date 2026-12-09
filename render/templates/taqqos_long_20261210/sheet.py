import sys,glob
from PIL import Image, ImageDraw
fs=sys.argv[2:]; out=sys.argv[1]
w,h=960,540; cols=2; rows=(len(fs)+1)//2
S=Image.new('RGB',(w*cols,h*rows),(0,0,0))
for i,f in enumerate(fs):
    im=Image.open(f).resize((w,h)); S.paste(im,((i%cols)*w,(i//cols)*h))
    ImageDraw.Draw(S).text(((i%cols)*w+8,(i//cols)*h+8),f.split('/')[-1],fill=(255,0,255))
S.save(out,quality=80)
