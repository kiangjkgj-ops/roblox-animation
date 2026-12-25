#!/bin/bash
cd "$(dirname "$0")"; F=Christmas_Film_Will_Voice.mp4
python3 retime.py draw > draw.log 2>&1 || { tail -5 draw.log; exit 1; }
ffmpeg -v error -y -i silent.mp4 -i audio/final_audio.wav -c:v copy -c:a aac -b:a 256k -movflags +faststart $F
ffprobe -v error -show_entries stream=width,height,duration,nb_frames -of compact $F; ls -la $F
ffmpeg -v error -y -i $F -vf "fps=48/98.3,scale=200:-1,tile=12x4" -frames:v 1 -q:v 3 prev/final.jpg &
ffmpeg -hide_banner -nostats -i $F -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|LRA:|Peak:" | tail -3 &
ffmpeg -hide_banner -nostats -i $F -vf "scale=270:-1,blackdetect=d=0.05,freezedetect=n=0.0005:d=0.4" -an -f null - 2>&1 | grep -E "black_start|freeze_start"; wait; echo ALLDONE
