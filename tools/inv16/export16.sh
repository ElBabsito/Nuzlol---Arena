#!/bin/bash
# export jeu : vidéo jusqu'à l'éclair, puis dernière image figée 2,5 s (fin du son) ; VP9 + Opus 1920x1080
enc(){ src="$1"; t=$2; E=$3; D=$(python3 -c "print($E+2.5)"); F=$(python3 -c "print($E+2.2)")
 ffmpeg -v error -y -i "$src" -filter_complex "[0:v]trim=end=$E,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=2.5[v];[0:a]atrim=0:$D,afade=t=out:st=$F:d=0.3[a]" -map "[v]" -map "[a]" -c:v libvpx-vp9 -crf 36 -b:v 0 -deadline good -cpu-used 4 -row-mt 1 -pix_fmt yuv420p -c:a libopus -b:a 96k "/home/claude/out16/inv16-$t.webm"; }
enc "Variante 1 normale 16-9 montage v3.mp4" nor 8.5
enc "Variante 0 mediocre 16-9 montage v3.mp4" med 8.5
enc "Variante 3 epique 16-9 montage v3.mp4" epi 11.541667
enc "Variante 4 legendaire 16-9 montage v3.mp4" leg 11.5
enc "Variante 5 epique legendaire 16-9 montage v3.mp4" epl 14.541667
enc "Variante 6 appat blizzard 16-9 montage v3.mp4" bt4 14.541667
enc "Variante 7 faux legendaire 16-9 montage v3.mp4" btl 11.5
