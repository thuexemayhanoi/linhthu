#!/bin/bash
# lam.sh <run…> : tải khúc, phim nào đủ khúc thì ghép; lặp tới khi đủ 55 hoặc hết 100 phút
S=/tmp/claude-0/s/811610144171/scratchpad; X=$S/short; cd $X; H=$((SECONDS+6000))
while [ $SECONDS -lt $H ]; do
 for r in $(cat runs.txt); do ./lay.sh $r 2>/dev/null | grep ✓; done
 for i in $(seq -f %03g 1 55); do [ -f ra/$i.ok ] || [ ! -f plan/$i.json ] && continue
  python3 -c "
import json,os,sys;P=json.load(open('plan/$i.json'));sys.exit(any(not os.path.exists(f'khuc/$i'+f'_{q:02d}.mp4') for q in range(len(P['clip']))))" || continue
  $S/v/bin/python dung.py ghep $i 2>&1 | tail -2; [ -s nhe/$i.mp4 ] && [ -f srt/$i.srt ] && touch ra/$i.ok; done
 [ $(ls ra/*.ok 2>/dev/null | wc -l) = 55 ] && break; sleep 25; done; echo "xong $(ls ra/*.ok | wc -l)"
