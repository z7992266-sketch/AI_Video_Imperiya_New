import sys,glob
from PIL import Image
v,n=sys.argv[1],int(sys.argv[2]); L=sorted(glob.glob(f'{sys.argv[3] if len(sys.argv)>3 else "prev"}/{v}_*.jpg'))
w,h=360,640
for k in range(0,len(L),n):
    S=L[k:k+n];im=Image.new('RGB',(w*((len(S)+1)//2 if len(S)>5 else len(S)),h*(2 if len(S)>5 else 1)));c=im.width//w
    for i,f in enumerate(S): im.paste(Image.open(f).resize((w,h)),((i%c)*w,(i//c)*h))
    im.save(f'sh_{v}{k//n}.jpg'); print(S)
