import json, numpy as np, subprocess
SR = 48000
v = np.fromfile('voice.f32', np.float32)
j = json.load(open('timeline.json'))
dur = j['dur']; n = int(dur * SR)
out = np.zeros(n, np.float32); out[:len(v)] = v[:n]
t = np.arange(n) / SR
# soft pad bed (generated, copyright-free): Am - F - C - G, 4 s each
chords = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 261.63, 329.63], [196.0, 246.94, 293.66]]
bed = np.zeros(n, np.float32)
seg = 4.0
for k in range(int(dur / seg) + 1):
    a, b = int(k * seg * SR), min(n, int((k + 1) * seg * SR + SR * 0.5))
    if a >= n: break
    tt = np.arange(b - a) / SR
    env = np.minimum(1, tt / 0.8) * np.minimum(1, np.maximum(0, (b - a) / SR - tt) / 0.8)
    for f in chords[k % 4]:
        bed[a:b] += (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * f * 2 * tt)) * env * 0.5
bed *= 0.012
# duck under voice
envv = np.convolve(np.abs(out), np.ones(4800) / 4800, mode='same')
duck = 1 - 0.55 * np.clip(envv / 0.03, 0, 1)
out += bed * duck
def add(at, sig, g):
    a = int(at * SR)
    if a < 0 or a >= n: return
    b = min(n, a + len(sig)); out[a:b] += sig[:b - a] * g
def pop():
    tt = np.arange(int(0.07 * SR)) / SR
    return np.sin(2 * np.pi * (900 - 4000 * tt) * tt) * np.exp(-tt * 60)
def thump():
    tt = np.arange(int(0.25 * SR)) / SR
    rng = np.random.default_rng(1)
    return np.sin(2 * np.pi * (110 - 120 * tt) * tt) * np.exp(-tt * 18) + 0.15 * rng.standard_normal(len(tt)) * np.exp(-tt * 70)
P, T = pop(), thump()
for s in j['shots']:
    if s['kind'] != 'dlg' and not s.get('lt0') and s['t0'] > 0.1:
        add(s['t0'], P, 0.12)
    a = s['a']
    if s.get('lt0'): continue
    st = None
    if s['kind'] == 'hook_station': st = a.get('st', 1.5)
    elif s['kind'] in ('counter', 'queue', 'phone', 'check', 'bars', 'cost', 'underground') and a.get('stamp'):
        st = a.get('st', {'counter': 1.6, 'queue': 1.2, 'phone': 0.8}.get(s['kind'], 2.0))
    elif s['kind'] == 'priority': st = a.get('st', 2.6)
    elif s['kind'] == 'spark': st = 2.4
    elif s['kind'] == 'month': st = 4.6
    elif s['kind'] == 'chapter': st = 0.0
    if st is not None: add(s['t0'] + st, T, 0.35)
out.astype(np.float32).tofile('mix.f32')
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "mix.f32",
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "audio.m4a"], check=True)
print('ok')
