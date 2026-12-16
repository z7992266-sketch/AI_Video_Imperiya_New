import numpy as np,subprocess,sys
SR=48000
CH={'a':[2.612, 4.138, 5.596, 6.85, 8.16, 9.715, 10.6, 11.46, 12.383, 13.319, 14.458, 16.022, 17.389, 19.246, 20.123, 20.979, 22.405, 23.447, 24.514],'b':[1.255, 2.925, 4.719, 6.5, 8.103, 9.739, 10.449, 11.29, 12.35, 13.395, 14.1, 15.254, 16.5, 17.31, 18.319, 19.4, 20.295, 21.338, 22.299, 23.483, 24.5]}
DUR={'a':26.667,'b':25.533}
for x,vf in(('a','voice_a.wav'),('b','voice_b.wav')):
    N=int(DUR[x]*SR);t=np.arange(N)/SR
    v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',vf,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    v=np.pad(v,(0,max(0,N-len(v))))[:N];v=v/np.sqrt(np.mean(v[np.abs(v)>.01]**2))*.16
    bed=sum(np.sin(2*np.pi*f*t+p)*g for f,p,g in((55,0,.5),(82.4,1,.35),(110.3,2,.3),(164.8,.5,.16),(220.5,1.5,.1)))*(.75+.25*np.sin(2*np.pi*t/4))
    b=t%.5;bed+=np.sin(2*np.pi*62*b)*np.exp(-b*16)*.9
    h=(t+.25)%.5;rs=np.random.default_rng(3).normal(size=N);hp=np.diff(rs,prepend=0);bed+=hp*np.exp(-h*90)*.22
    m=v+bed*.016
    for c in CH[x]:
        i=int(c*SR);n=int(.09*SR);q=np.arange(n)/SR;n2=min(n,N-i);m[i:i+n2]+=(np.sin(2*np.pi*(1250-2500*q)*q)*np.exp(-q*55)*.05)[:n2]
    m.astype(np.float32).tofile('t.f32')
    subprocess.run(f"ffmpeg -v error -y -f f32le -ar 48000 -ac 1 -i t.f32 -af 'acompressor=threshold=-18dB:ratio=3:attack=4:release=80,volume=6dB,alimiter=limit=0.8:level=0' pre.wav",shell=True,check=True)
    import json,re
    e=subprocess.run("ffmpeg -i pre.wav -af loudnorm=I=-14:TP=-1.5:LRA=7:print_format=json -f null -",shell=True,capture_output=True,text=True).stderr
    j=json.loads(e[e.rindex('{'):e.rindex('}')+1])
    g=-14-float(j['input_i'])
    subprocess.run(f"ffmpeg -v error -y -i pre.wav -af 'volume={g}dB,aresample=192000,alimiter=limit=0.82:level=0:attack=2:release=40,aresample=48000' -ac 2 mix_{x}.wav",shell=True,check=True)
    print(x,g)
