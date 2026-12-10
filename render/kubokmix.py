#!/usr/bin/env python3
"""Template "kubokmix" (Taqqos news Short 10.12.2026): pre-rendered silent motion video + music bed (repo files)
+ ElevenLabs voice URL (sped up by `tempo`, starting at `voice_start`), ducked bed, two-pass-free loudnorm -14 LUFS.
Job: {"template":"kubokmix","video":"render/assets/x/vid.mp4","bed":"render/assets/x/bed.wav","voice":"https://...mp3",
      "tempo":1.12,"voice_start":0.0,"thumb_t":1.0}
Usage: python3 render/kubokmix.py job.json out.mp4  -> prints one JSON line {duration,...}"""
import json, os, subprocess, sys, urllib.request
job = json.load(open(sys.argv[1])); out = sys.argv[2]
work = os.environ.get('RENDER_WORK', '/tmp/kubokmix'); os.makedirs(work, exist_ok=True)
v = os.path.join(work, 'voice.mp3')
r = subprocess.run(['curl', '-L', '-sS', '--fail', '--retry', '3', '-o', v, job['voice']])
if r.returncode != 0 or os.path.getsize(v) < 1000:
    with urllib.request.urlopen(job['voice'], timeout=300) as rr, open(v, 'wb') as f: f.write(rr.read())
tempo = float(job.get('tempo', 1.0)); vs = int(float(job.get('voice_start', 0)) * 1000)
fc = ('[1:a]aresample=48000,atempo=%.4f,adelay=%d|%d,apad,asplit=2[va][vk];'
      '[2:a]aresample=48000,volume=0.55[bed];'
      '[bed][vk]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[bd];'
      '[va][bd]amix=inputs=2:normalize=0:duration=shortest,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]') % (tempo, vs, vs)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', job['video'], '-i', v, '-i', job['bed'], '-filter_complex', fc,
                '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest',
                '-movflags', '+faststart', out], check=True)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(job.get('thumb_t', 1.0)), '-i', out, '-frames:v', '1',
                os.path.splitext(out)[0] + '.jpg'], check=True)
d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', out]).decode())
print(json.dumps({'duration': round(d, 2), 'size_mb': round(os.path.getsize(out) / 1e6, 1)}))
