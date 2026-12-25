"""Audio mix for long_iqtisod_20261225: voice + soft generated pad bed (ducked) + light whoosh on scene cuts,
pop on B-scenes, soft thump on stamps; loudnorm -14 LUFS, TP -1.5. Run in WORK (voice.f32, timeline.json) -> audio.m4a."""
import json, subprocess
import numpy as np

SR = 48000
v = np.fromfile('voice.f32', np.float32)
j = json.load(open('timeline.json'))
dur = j['dur']; n = int(dur * SR)
out = np.zeros(n, np.float32); out[:min(n, len(v))] = v[:n]
t = np.arange(n) / SR
# warm pad: Dm - Bb - F - C (4 s each), generated, copyright-free
chords = [[146.83, 220.0, 293.66], [116.54, 233.08, 293.66], [174.61, 220.0, 261.63], [130.81, 196.0, 261.63]]
bed = np.zeros(n, np.float32)
seg = 4.0
for k in range(int(dur / seg) + 1):
    a, b = int(k * seg * SR), min(n, int((k + 1) * seg * SR + SR * 0.5))
    if a >= n: break
    tt = np.arange(b - a) / SR
    env = np.minimum(1, tt / 0.8) * np.minimum(1, np.maximum(0, (b - a) / SR - tt) / 0.8)
    for f in chords[k % 4]:
        bed[a:b] += (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * f * 2 * tt)) * env * 0.5
# soft plucked pulse on the beat for energy
for k in range(int(dur / 0.5)):
    a = int(k * 0.5 * SR)
    if a >= n: break
    L = min(n - a, int(0.25 * SR)); tt = np.arange(L) / SR
    f = chords[int(k * 0.5 / seg) % 4][k % 3] * 2
    bed[a:a + L] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * 14) * 0.35
bed *= 0.011
envv = np.convolve(np.abs(out), np.ones(4800) / 4800, mode='same')
duck = 1 - 0.55 * np.clip(envv / 0.03, 0, 1)
out += bed * duck
rng = np.random.default_rng(3)


def add(at, sig, g):
    a = int(at * SR)
    if a < 0 or a >= n: return
    b = min(n, a + len(sig)); out[a:b] += sig[:b - a] * g


def pop():
    tt = np.arange(int(0.07 * SR)) / SR
    return np.sin(2 * np.pi * (900 - 4000 * tt) * tt) * np.exp(-tt * 60)


def thump():
    tt = np.arange(int(0.25 * SR)) / SR
    return np.sin(2 * np.pi * (110 - 120 * tt) * tt) * np.exp(-tt * 18) + 0.12 * rng.standard_normal(len(tt)) * np.exp(-tt * 70)


def whoosh():
    L = int(0.35 * SR)
    noise = rng.standard_normal(L)
    # band-limited sweep: moving-average low-pass with growing window, bell envelope
    sig = np.convolve(noise, np.ones(24) / 24, mode='same') - np.convolve(noise, np.ones(200) / 200, mode='same')
    env = np.sin(np.linspace(0, np.pi, L)) ** 2
    return sig * env


P, T, WH = pop(), thump(), whoosh()
STAMP_DEF = {'counter': 1.6, 'bars': 2.0, 'gold_stacks': 2.8, 'versus': 2.4, 'chain': 3.6, 'scale': 3.5}
for s in j['shots']:
    if s['t0'] < 0.1 or s.get('lt0'):
        if s.get('lt0') and s['kind'] == 'host':
            pass
        continue
    if s.get('flash', True):
        add(s['t0'] - 0.12, WH, 0.10)
    if s['kind'] != 'host':
        add(s['t0'], P, 0.10)
    a = s['a']
    st = None
    if a.get('stamp'):
        st = a.get('st', STAMP_DEF.get(s['kind'], 2.0))
        if s['kind'] == 'scale': st = a.get('drop', 3.0) + 0.5
    elif s['kind'] in ('chapter', 'nega'):
        st = 0.0
    elif s['kind'] == 'gold_stacks':
        st = a.get('st', 2.8)
    if st is not None:
        add(s['t0'] + st, T, 0.30)
out.astype(np.float32).tofile('mix.f32')
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "mix.f32",
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "audio.m4a"], check=True)
print('ok')
