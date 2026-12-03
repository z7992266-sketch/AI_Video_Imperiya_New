import subprocess, sys, build as B
B.setup()
W,H,FPS=1920,1080,30
R=[(214.8,232.8),(269.3,287.3),(487.3,523.3)]
nf=int(round(B.TOTAL*FPS))
dec=subprocess.Popen(['ffmpeg','-v','error','-f','concat','-safe','0','-i','cat.txt','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','%dx%d'%(W,H),'-r','30','-i','-','-i','mix1.wav','-map','0:v','-map','1:a',
  '-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','final2.mp4'],stdin=subprocess.PIPE)
fs=W*H*3; n=0
for f in range(nf):
    buf=dec.stdout.read(fs)
    if len(buf)<fs: break
    t=f/FPS
    if any(a<=t<b for a,b in R):
        buf=B.frame(t).tobytes(); n+=1
    enc.stdin.write(buf)
enc.stdin.close(); enc.wait(); print('patched',n,'frames; total',f)
