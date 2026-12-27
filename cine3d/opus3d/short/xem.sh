#!/bin/bash
# xem.sh : liệt kê short đã ghép mà chưa lên Drive + bảng ảnh soát soi/r_*.jpg (mỗi ảnh 4 phim)
S=/tmp/claude-0/s/811610144171/scratchpad; cd $S/short; rm -f $S/soi/r_*.jpg; D=(); for f in ra/*.ok; do n=$(basename $f .ok); [ -f da_len/$n ] || D+=($n); done; D=("${D[@]:0:12}")
for n in "${D[@]}"; do [ -f $S/soi/r$n.jpg ] && [ $S/soi/r$n.jpg -nt nhe/$n.mp4 ] || ffmpeg -v error -y -i nhe/$n.mp4 -vf "fps=1/3.3,scale=150:-1,tile=12x1" -frames:v 1 $S/soi/r$n.jpg
 echo "$n|$(sha256sum nhe/$n.mp4 | cut -c1-64)|$(stat -c %s nhe/$n.mp4)|$(ffprobe -v error -show_entries format=duration -of csv=p=0 nhe/$n.mp4)|$(ffmpeg -hide_banner -i nhe/$n.mp4 -af ebur128=peak=true -vn -f null - 2>&1 | grep -E '^\s+(I:|Peak:)' | tr -s ' ' | tr '\n' ' ')|$(python3 -c "import json;print(json.load(open('seo/$n.json'))['file'])")"; done
for ((i=0;i<${#D[@]};i+=4)); do A=("${D[@]:i:4}"); a=(); for n in "${A[@]}"; do a+=(-i $S/soi/r$n.jpg); done; if [ ${#A[@]} = 1 ]; then cp $S/soi/r${A[0]}.jpg $S/soi/r_$i.jpg; else ffmpeg -v error -y "${a[@]}" -filter_complex vstack=inputs=${#A[@]} $S/soi/r_$i.jpg; fi; done; ls $S/soi/r_*.jpg
