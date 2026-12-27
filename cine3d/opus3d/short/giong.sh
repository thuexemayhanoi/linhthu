#!/bin/bash
# giong.sh 0XX … : đọc lời trailer → $S/short/giong/0XX/voice/lNNN.wav
S=/tmp/claude-0/s/811610144171/scratchpad; K=/home/user/linhthu/cine3d/opus3d; . $K/env.sh >/dev/null 2>&1
export VTTS=/home/user/linhthu/vendor/vieneu-tts/scripts LINHTHU=/home/user/linhthu/channels/linh-thu-thuy-mac KIT=$K LUONG=${LUONG:-2}
for n in "$@"; do P=$K/films/_tr$n; mkdir -p $P; t0=$(date +%s); [ -f $P/xong ] && continue
 python3 - $n $P <<'P'
import json,sys
n,p=sys.argv[1:]; K=json.load(open(f'/tmp/claude-0/s/811610144171/scratchpad/short/kb/{n}.json')); L=[d['loi'].replace(':',',') if False else d['loi'] for d in K['doan'] if d.get('loi')]
open(p+'/film.txt','w').write(f"title: Trailer\nslug: tr{n}\nma: TR-{n}\nmindur: 0\ndai: 0.1-3\nlook: silver-bw\nnguoi: 0\nthoai: 0\nnarrator: N01\nseed: {int(n)}\ncast:\ncao | lt:D01 | N18 | cáo |\n// lời trailer\n== @intro | lt:I03+J05 | night | O01\n@ cao C\n# Trailer\n## Trailer\n== Đền | lt:I03+J05 | night | O12\n@ cao C\n"+''.join(f'N: {x}\n' for x in L))
P
 cp $K/films/_ci2/index.html $P/; [ -e $P/_kit ] || ln -s ../.. $P/_kit
 (cd $P && python3 ../_lib/compile.py . --fake && python3 ../_lib/direct.py && ~/.vieneu-tts/venv/bin/python -I -W ignore ../_lib/say.py && touch xong) > $S/short/giong_$n.log 2>&1; echo "$n mã $? $(( $(date +%s)-t0 ))s $(ls $P/voice/l*.wav 2>/dev/null | wc -l) câu"; done
