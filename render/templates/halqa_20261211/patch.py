import os, subprocess, sys
mode=sys.argv[1]; src=sys.argv[2]; aud=sys.argv[3]; dst=sys.argv[4]; until=float(sys.argv[5])
os.environ['HALQA_MODE']=mode
import build as B
B.setup()
W,H=B.W,B.H
dec=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','%dx%d'%(W,H),'-r','30','-i','-','-i',aud,'-map','0:v','-map','1:a',
 '-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-af','volume=1.8dB','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',dst],stdin=subprocess.PIPE)
fs=W*H*3; f=0; n=0
while True:
    buf=dec.stdout.read(fs)
    if len(buf)<fs: break
    t=f/30
    if t<until: buf=B.frame(t).tobytes(); n+=1
    enc.stdin.write(buf); f+=1
enc.stdin.close(); enc.wait(); print('patched',n,'of',f)
