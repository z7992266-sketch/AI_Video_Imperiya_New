import numpy as np, subprocess, wave
SR=48000
CH=[30.119,45.166,87.327,72.281,64.444,45.714]; GAP=0.7; TAIL=6.0
parts=[]
for i in range(1,7):
    raw=subprocess.run(['ffmpeg','-loglevel','error','-i','a/c%d.mp3'%i,'-f','s16le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
    x=np.frombuffer(raw,np.int16).astype(np.float32)/32768
    n=int(round(CH[i-1]*SR)); x=np.pad(x,(0,max(0,n-len(x))))[:n]
    parts.append(x)
    parts.append(np.zeros(int(GAP*SR) if i<6 else int(TAIL*SR),np.float32))
v=np.concatenate(parts); N=len(v); t=np.arange(N)/SR
# soft ambient pad (own synthesis): slow chord changes, low volume, ducked under voice
chords=[[220,277.18,329.63],[196,246.94,293.66],[174.61,220,261.63],[196,246.94,329.63]]
m=np.zeros(N,np.float32); seg=8.0
for k in range(int(N/SR/seg)+1):
    a=int(k*seg*SR); b=min(N,int((k+1)*seg*SR)+SR)
    if a>=N: break
    tt=np.arange(b-a)/SR; env=np.minimum(1,tt/1.5)*np.minimum(1,np.maximum(0,(b-a)/SR-tt)/1.5)
    for f in chords[k%4]:
        m[a:b]+=(np.sin(2*np.pi*f*tt)+0.3*np.sin(2*np.pi*2*f*tt+1))*env*0.05
# soft pulse (no whoosh): gentle low tick every beat at 100 bpm
beat=60/100
for k in range(int(N/SR/beat)):
    a=int(k*beat*SR); L=int(0.12*SR)
    if a+L>N: break
    tt=np.arange(L)/SR; m[a:a+L]+=np.sin(2*np.pi*70*tt)*np.exp(-tt*35)*0.12
# duck under voice
envv=np.convolve(np.abs(v),np.ones(4800)/4800,'same'); duck=np.where(envv>0.01,0.35,1.0)
duck=np.convolve(duck,np.ones(9600)/9600,'same')
mix=v+m*0.22*duck
# fade music out at end
mix[-int(2*SR):]*=np.linspace(1,0,int(2*SR))
with wave.open('mix_raw.wav','w') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix,-1,1)*32767).astype(np.int16).tobytes())
print('dur',N/SR)
