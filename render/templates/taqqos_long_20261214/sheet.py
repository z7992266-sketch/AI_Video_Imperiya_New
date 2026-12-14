import sys,glob
from PIL import Image
fs=sys.argv[2:]; out=sys.argv[1]
ims=[Image.open(f).resize((960,540)) for f in fs]
cols=2; rows=(len(ims)+1)//2
S=Image.new('RGB',(960*cols,540*rows))
for i,im in enumerate(ims): S.paste(im,((i%cols)*960,(i//cols)*540))
S.save(out,quality=80)
