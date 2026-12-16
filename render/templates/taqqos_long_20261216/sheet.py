import sys,glob
from PIL import Image
fs=sorted(glob.glob('prev/p_*.jpg')); per=12
for s in range(0,len(fs),per):
    c=fs[s:s+per]; S=Image.new('RGB',(3*640,((len(c)+2)//3)*360))
    for i,f in enumerate(c): S.paste(Image.open(f).resize((640,360),Image.LANCZOS),((i%3)*640,(i//3)*360))
    S.save('/home/claude/w/sh_%d.jpg'%(s//per),quality=82)
