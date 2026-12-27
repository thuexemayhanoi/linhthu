#!/bin/bash
# lay.sh <run> : tải các khúc hình dọc đã xong về khuc/
S=/tmp/claude-0/s/811610144171/scratchpad; X=$S/short; R=repos/thuexemayhanoi/linhthu; . /home/user/linhthu/cine3d/opus3d/cloud/chung.sh; mkdir -p $X/lay
for p in 1 2; do gh api "$R/actions/runs/$1/artifacts?per_page=100&page=$p" --jq '.artifacts[]|[.id,.name]|@tsv'; done | while read -r id ten; do [ -e $X/lay/$1.$ten.ok ] && continue
 T=$(mktemp -d $X/lay/t.XXXX); gh api "$R/actions/artifacts/$id/zip" > $T/z.zip && unzip -p $T/z.zip | mo_niem | tar -xf - -C $T && mv $T/0*_*.mp4 $X/khuc/ && touch $X/lay/$1.$ten.ok && echo "✓ $ten"; rm -rf $T; done; ls $X/khuc/*.mp4 | wc -l
