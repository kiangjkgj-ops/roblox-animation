#!/bin/bash
# puts the film together in four pieces at once, then joins them under the one soundtrack:  ./assemble.sh WORKDIR
W=$1; read a b c d <<< $(python3 -c "import story as s;print(s.CUTS[19],s.CUTS[38],s.CUTS[57],round(s.D*30)/30)")
i=0; for r in 0,$a $a,$b $b,$c $c,$d; do i=$((i+1)); python3 finish.py --range $r $W/s$i.mp4 > $W/s$i.log 2>&1 & done; wait
for i in 1 2 3 4; do echo "file '$W/s$i.mp4'"; done > $W/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $W/list.txt -i audio/final_audio.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart my_two_fiancees_episode_1.mp4 && echo JOINED
