set -e
cd "$(dirname "$0")"
printf "file 'p1.mp4'\nfile 'p2.mp4'\n" > out/list.txt
ffmpeg -y -v error -f concat -safe 0 -i out/list.txt -c copy out/video.mp4
# mix narration + very soft ambient, then 2-pass loudnorm to -14 LUFS / -1 dBTP
ffmpeg -y -v error -i narr.wav -i amb.wav -filter_complex "[0][1]amix=inputs=2:duration=first:normalize=0,aformat=channel_layouts=stereo" out/mix.wav
J=$(ffmpeg -hide_banner -i out/mix.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
MI=$(echo "$J" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['input_i'],d['input_tp'],d['input_lra'],d['input_thresh'],d['target_offset'])")
set -- $MI
ffmpeg -y -v error -i out/mix.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$1:measured_TP=$2:measured_LRA=$3:measured_thresh=$4:offset=$5:linear=true,aresample=48000" -c:a aac -b:a 160k out/audio.m4a
ffmpeg -y -v error -i out/video.mp4 -i out/audio.m4a -map 0:v -map 1:a -c:v libx264 -preset medium -crf 23 -maxrate 1450k -bufsize 2900k -pix_fmt yuv420p -c:a copy -movflags +faststart -shortest out/final.mp4
ls -la out/final.mp4
