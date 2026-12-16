#!/bin/bash
# concat parts + audio + New Year tree (110 px, top-right) -> two-pass encode < 95 MB
set -e
printf "file part_0.mp4\nfile part_1.mp4\n" > parts.txt
L=$(ffmpeg -hide_banner -i mix_raw.wav -af loudnorm=I=-14:TP=-1.8:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
g(){ echo "$L" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
AF="loudnorm=I=-14:TP=-1.8:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true"
ffmpeg -y -loglevel error -i mix_raw.wav -af "$AF" -ar 48000 -ac 2 -c:a aac -b:a 128k mix.m4a
FC="[1:v]scale=110:-1,format=rgba[t];[0:v][t]overlay=x=W-w-24:y=24:shortest=1,format=yuv420p[v]"
IN="-f concat -safe 0 -i parts.txt -stream_loop -1 -i ../../assets/newyear/archa_overlay.mov"
ffmpeg -y -loglevel error $IN -filter_complex "$FC" -map "[v]" -c:v libx264 -preset medium -b:v 1340k -maxrate 4500k -bufsize 9000k -pass 1 -f mp4 /dev/null
ffmpeg -y -loglevel error $IN -i mix.m4a -filter_complex "$FC" -map "[v]" -map 2:a -c:v libx264 -preset medium -b:v 1340k -maxrate 4500k -bufsize 9000k -pass 2 -c:a copy -shortest -movflags +faststart final.mp4
ls -la final.mp4; echo DONE
