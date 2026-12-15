import numpy as np,json,subprocess,wave
SR=48000
rd=lambda f,af='anull':np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-af',af,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
T=1.1;v=rd('voice_a.wav');n=rd('a2.mp3',f'atempo={T}')
env=lambda a:np.sqrt(np.convolve(a*a,np.ones(480)/480,'same'))
on=np.where(env(n)>.015)[0];s0,s1=max(0,on[0]-480),on[-1]+1200;n=n[s0:s1]
def quiet(a,b):e=env(v);i=int(a*SR);return i+int(np.argmin(e[i:int(b*SR)]))
A,Bb=quiet(13.36,13.50),quiet(15.80,15.95)
old=v[A:Bb];rms=lambda a:np.sqrt(np.mean(a[np.abs(a)>.01]**2));n*=rms(old)/rms(n)
F=240
for a in(n,):a[:F]*=np.linspace(0,1,F);a[-F:]*=np.linspace(1,0,F)
out=np.concatenate([v[:A],n,np.zeros(int(.03*SR),np.float32),v[Bb:]]).astype(np.float32)
d=(len(out)-len(v))/SR;print('A',A/SR,'B',Bb/SR,'new',len(n)/SR,'delta',d)
W=json.load(open('words_a.json'))['words'];i0=[w[0] for w in W].index('Narxi');i1=[w[0] for w in W].index('boshlanadi!')
raw=[('Narxi',0,.4),('Amerikada',.457,1.2),('ikki',1.28,1.52),('ming',1.552,1.68),('dollardan',1.744,2.4),('oshishi',2.44,2.8),('mumkin!',2.84,3.36)]
o=A/SR-s0/SR
W=W[:i0]+[[a,round(max(A/SR,o+b/T),3),round(o+c/T,3)] for a,b,c in raw]+[[a,round(b+d,3),round(c+d,3)] for a,b,c in W[i1+1:]]
out.tofile('t.f32');subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','1','-i','t.f32','voice_a3.wav'],check=True)
json.dump({'words':W,'dur':len(out)/SR,'A':A/SR,'d':d},open('words_a.json','w'),ensure_ascii=False);print(len(out)/SR,W[i0-1:i0+9])
