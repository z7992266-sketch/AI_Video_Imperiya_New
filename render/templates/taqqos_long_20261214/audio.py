import numpy as np, subprocess, wave, json, sys, os
sys.argv=['x','info']
SR=48000
D=os.path.dirname(os.path.abspath(__file__))
CH=[float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','a/c%d.mp3'%i],capture_output=True,text=True).stdout) for i in range(1,7)]
GAP=0.6; TAIL=8.0
parts=[]
for i in range(1,7):
    raw=subprocess.run(['ffmpeg','-loglevel','error','-i','a/c%d.mp3'%i,'-f','s16le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
    x=np.frombuffer(raw,np.int16).astype(np.float32)/32768
    n=int(round(CH[i-1]*SR)); x=np.pad(x,(0,max(0,n-len(x))))[:n]
    parts.append(x); parts.append(np.zeros(int(GAP*SR) if i<6 else int(TAIL*SR),np.float32))
v=np.concatenate(parts); N=len(v)
# own ambient pad: warm minor chords, slow changes (no whoosh)
chords=[[146.83,174.61,220.0],[130.81,164.81,196.0],[116.54,146.83,174.61],[130.81,155.56,196.0]]
m=np.zeros(N,np.float32); seg=6.0
for k in range(int(N/SR/seg)+1):
    a=int(k*seg*SR); b=min(N,int((k+1)*seg*SR)+SR)
    if a>=N: break
    tt=np.arange(b-a)/SR; env=np.minimum(1,tt/1.2)*np.minimum(1,np.maximum(0,(b-a)/SR-tt)/1.2)
    for f in chords[k%4]:
        m[a:b]+=(np.sin(2*np.pi*f*tt)+0.25*np.sin(2*np.pi*2*f*tt+1)+0.1*np.sin(2*np.pi*3*f*tt))*env*0.045
# soft pulse 92 bpm
beat=60/92
for k in range(int(N/SR/beat)):
    a=int(k*beat*SR); L=int(0.1*SR)
    if a+L>N: break
    tt=np.arange(L)/SR; m[a:a+L]+=np.sin(2*np.pi*65*tt)*np.exp(-tt*38)*0.10
# soft tick on each score update
sys.path.insert(0,D)
import importlib.util
tl=json.load(open('timeline.json'))
ticks=[float(x) for x in open('ticks.txt').read().split()] if os.path.exists('ticks.txt') else []
for t0 in ticks:
    a=int(t0*SR); L=int(0.06*SR); tt=np.arange(L)/SR
    if a+L<N: m[a:a+L]+=np.sin(2*np.pi*1800*tt)*np.exp(-tt*90)*0.5
envv=np.convolve(np.abs(v),np.ones(4800)/4800,'same'); duck=np.where(envv>0.01,0.33,1.0)
duck=np.convolve(duck,np.ones(9600)/9600,'same')
mix=v+m*0.24*duck
mix[-int(2.5*SR):]*=np.linspace(1,0,int(2.5*SR))
with wave.open('mix_raw.wav','w') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix,-1,1)*32767).astype(np.int16).tobytes())
print('dur',N/SR)
