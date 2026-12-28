#!/bin/bash
# xem.sh 0XX… : bảng ảnh soát soi/b_<đầu>.jpg (mỗi dòng một trailer) và số đo từng file
X=${LT_SHORT:-$HOME/.cine3d/trailer}; a=(); for n in "$@"; do ffmpeg -v error -y -i $X/ra/$n.mp4 -vf "fps=1/2.8,scale=126:-1,tile=15x1" -frames:v 1 $X/soi/$n.png; a+=($X/soi/$n.png)
 echo "$n $(ffprobe -v error -select_streams v -show_entries stream=width,height,r_frame_rate:format=duration -of csv=p=0 $X/ra/$n.mp4 | tr '\n' ' ') $(ffmpeg -hide_banner -i $X/ra/$n.mp4 -af ebur128=peak=true -vn -f null - 2>&1 | grep -E '^\s+(I:|Peak:)' | tr -s ' ' | tr '\n' ' ') $(du -m $X/ra/$n.mp4 | cut -f1)MB"; done; convert "${a[@]}" -background black -append $X/soi/b_$1.jpg
