#!/bin/bash
# lam.sh <lô…> : tải khúc hình của các lô, phim nào đủ khúc thì ghép; lặp tới khi mọi phim trong plan/ xong hoặc hết 9 phút (gọi lại để làm tiếp)
cd "$(dirname "$0")"; X=${LT_SHORT:-$HOME/.cine3d/trailer}; H=$((SECONDS+${PHUT:-9}*60)); T=$(ls $X/plan/*.json | wc -l)
while [ $SECONDS -lt $H ]; do python3 lay_ck.py "$@" 2>/dev/null | grep ✓
 for p in $X/plan/*.json; do i=$(basename $p .json); [ -f $X/ra/$i.ok ] && continue
  python3 -c "
import json,os,sys;P=json.load(open('$p'));sys.exit(any(not os.path.exists(f'$X/khuc/$i'+f'_{q:02d}.mp4') for q in range(len(P['clip']))))" || continue
  python3 dung.py ghep $i 2>&1 | tail -2; [ -s $X/nhe/$i.mp4 ] && [ -f $X/srt/$i.srt ] && touch $X/ra/$i.ok; [ $SECONDS -lt $H ] || break; done
 n=$(ls $X/ra/*.ok 2>/dev/null | wc -l); [ $n = $T ] && break; sleep 20; done; echo "xong $(ls $X/ra/*.ok 2>/dev/null | wc -l)/$T"
