#!/bin/bash
# ck.sh — đường dựng công khai: kịch bản đọc thẳng từ channels/linh-thu-thuy-mac/kich_ban/phim/<MÃ PHIM>.txt, không cần secret nào.
#   ke-hoach          đọc cine3d-cong-khai/<lô>.json vừa đẩy → output phim, song
#   tieng             đọc giọng, trộn tiếng → gói dan (kịch bản đã dàn cảnh, để trần) + gói tieng (khoá)
#   dung              dựng phần $PHAN/$SO_PHAN, nén bản giao → gói hình (khoá)
# Khoá: mỗi gói một khoá AES ngẫu nhiên, khoá đó bọc bằng khoá công khai ck_khoa.pub. Chỉ phiên làm việc giữ khoá riêng (~/.cine3d/ck_rieng.pem) mở được.
# Dùng lại các hàm máy của may.sh (bỏ dòng case cuối), không sửa may.sh.
export LT_W=${LT_W:-${GITHUB_WORKSPACE:-$(cd "$(dirname "$0")/../../.." && pwd)}}
. <(sed '$d' "$(dirname "$0")/may.sh")
MA=$(tr a-z A-Z <<< "$ID"); KB=$W/channels/linh-thu-thuy-mac/kich_ban/phim/$MA.txt; PUB=$LT_CLOUD/ck_khoa.pub; CHAT=${LT_CHAT_MB:-390}

# ——— khoá, gói ———
bo_goi() {   # bo_goi <thư mục ra>: stdin → k.enc + d.enc
  local k; k=$(openssl rand -hex 32); mkdir -p "$1"
  printf %s "$k" | openssl pkeyutl -encrypt -pubin -inkey "$PUB" -pkeyopt rsa_padding_mode:oaep -pkeyopt rsa_oaep_md:sha256 -out "$1/k.enc"
  LT_K=$k openssl enc -aes-256-cbc -pbkdf2 -iter 10000 -salt -pass env:LT_K -out "$1/d.enc"; }
dau_ck() {   # dấu = bộ máy (cây git) + kịch bản + khổ hình; cùng dấu thì dùng lại phần đã dựng
  { cd "$LT_GOC"; for p in cine3d/opus3d/engine cine3d/opus3d/films/_lib cine3d/opus3d/tools/chia_doan.mjs cine3d/opus3d/assets/manifest.json vendor/vieneu-tts channels/linh-thu-thuy-mac/voices channels/linh-thu-thuy-mac/music channels/linh-thu-thuy-mac/sfx; do git rev-parse "HEAD:$p"; done; echo "$2 $3 ck1"; cat "$1"; } | sha256sum | cut -c1-12; }
lay_dan() {   # tải gói dan (để trần) vào $F
  local i z=$TAM/dan.zip; i=$(co_goi "ck-$ID-$H-dan"); [ -n "$i" ] || return 1; tai_dan() { gh api "repos/$LT_REPO/actions/artifacts/$i/zip" > "$z"; }
  thu3 tai_dan && mkdir -p "$F" && unzip -p "$z" dan.tar.gz | tar -xzf - -C "$F" && rm -f "$z"; }

ck_ke_hoach() {
  local tu=${BEFORE:-} ds; [[ $tu =~ ^0*$ ]] && tu=""; [ -n "$tu" ] && { git fetch -q --depth=1 origin "$tu" 2>/dev/null || tu=""; }
  ds=$(git diff --name-only --diff-filter=AMR "${tu:-HEAD~1}" HEAD -- 'cine3d-cong-khai/*.json'); [ -n "$ds" ] || { say "không có lô mới"; ra phim '[]'; ra song 1; return 0; }
  local f i s q k sg; : > "$TAM/ds.txt"
  for f in $ds; do while IFS=$'\t' read -r i s q k sg; do local kb=$LT_GOC/channels/linh-thu-thuy-mac/kich_ban/phim/$(tr a-z A-Z <<< "$i").txt; [ "$i" = _ci ] && kb=$LT_GOC/cine3d/opus3d/films/_ci/film.txt
      [ -f "$kb" ] || { echo "::error title=$i::chưa có kịch bản trong kich_ban/phim"; exit 2; }; printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$i" "$(dau_ck "$kb" "$s" "$q")" "$s" "$q" "$k" "$sg" >> "$TAM/ds.txt"; done < <(python3 - "$f" <<'P'
import json, re, sys
d = json.load(open(sys.argv[1])); s, q, k, n = d.get('size', '1920x1080'), d.get('q', 'final'), int(d.get('khung_moi_phan', 7000)), int(d.get('song', 6))
assert re.fullmatch(r'\d{3,4}x\d{3,4}', s) and q in ('final', 'fast', 'draft') and 200 <= k <= 9000 and 1 <= n <= 20
for i in d['phim']:
    i = i.lower(); assert re.fullmatch(r'dt-\d{3}|_ci', i), i
    print(i, s, q, k, n, sep='\t')
P
); done
  python3 - "$TAM/ds.txt" <<'P' > "$TAM/kh.txt"
import json, sys
R = [l.rstrip('\n').split('\t') for l in open(sys.argv[1])]; P = {r[0]: dict(id=r[0], h=r[1], size=r[2], q=r[3], khung=int(r[4])) for r in R}
print('phim=' + json.dumps(list(P.values()), separators=(',', ':'))); print('song=' + (R[-1][5] if R else '1'))
P
  [ -n "${GITHUB_OUTPUT:-}" ] && cat "$TAM/kh.txt" >> "$GITHUB_OUTPUT"; cat "$TAM/kh.txt"; }

ck_dat() {   # thư mục phim từ kịch bản công khai
  mkdir -p "$F"; [ "$ID" = _ci ] || cp "$KB" "$F/film.txt"; [ -f "$F/index.html" ] || cp "$K/films/_ci/index.html" "$F/"; [ -e "$F/_kit" ] || ln -s ../.. "$F/_kit"; }

chia() { local n p; n=$(so_khung); p=$(python3 -c "print(min(64,max(1,-(-$n//$KHUNG)),max(1,$n//(24*$DOAN))))"); say "$n khung ($(python3 -c "print(round($n/1440,1))") phút) → $p phần"; ra so_phan "$p"; ra phan "$(python3 -c "print(list(range($p)))")"; }

ck_tieng() {
  if [ -n "$(co_goi "ck-$ID-$H-tieng")" ] && lay_dan 2>> "$L"; then say "dùng lại phần tiếng đã làm"; ra moi false; chia; return 0; fi
  ck_dat; cd "$F"; rm -rf voice out; buoc() { local ten=$1; shift; "$@" >> "$L" 2>&1 || { tail -5 "$L"; loi "$ten"; }; say "$ten: xong"; }
  buoc "kịch bản" python3 ../_lib/compile.py . --fake; buoc "đạo diễn thoại" python3 ../_lib/direct.py; buoc "đọc giọng" doc_giong
  buoc "dàn cảnh" python3 ../_lib/compile.py .; buoc "trộn tiếng" "$PYM" ../_lib/mix.py; [ -s out/mix.wav ] && [ -s lips.json ] || loi "thiếu out/mix.wav hoặc lips.json"
  buoc "chuẩn âm" python3 "$LT_CLOUD/ck_am.py" .
  mkdir -p "$RA/dan"; tar -czf "$RA/dan/dan.tar.gz" --exclude=./voice --exclude=./out --exclude=./renders --exclude=./_kit .
  tar -cf - out/am.m4a $(ls voice/bao_cao.json voice/parts.json voice/takes.json 2>/dev/null) | bo_goi "$RA/tieng"; ra moi true; chia; }

ck_dung() {
  local t="ck-$ID-$H-$SIZE-p${PHAN}v$SO_PHAN"; ra ten "$t"; if [ -n "$(co_goi "$t")" ]; then say "phần $((PHAN + 1))/$SO_PHAN đã có, dùng lại"; ra moi false; return 0; fi
  [ "${LT_KIEM_TRUOC:-0}" = 1 ] && { ra can_cai true; return 0; }
  lay_dan 2>> "$L" || loi "không lấy được gói dàn cảnh"; ck_dat; cd "$K"
  # bản trung gian giữ nét (nằm trong máy này thôi), bản giao nén hai lượt ở cuối
  sed -i -E "s/'-preset', '(medium|veryfast)', '-crf', '[0-9]+'(, '-maxrate', '14M', '-bufsize', '28M')?/'-preset', 'veryfast', '-crf', '13'/" "$LIB/core/render/video.mjs"
  node tools/chia_doan.mjs plan "$F" --doan "$DOAN" --size "$SIZE" --q "$Q" 2>> "$L" || loi "chia đoạn"; ve_bang; local r m
  for r in 1 2 3; do [ $r = 3 ] && mem; m=0; node tools/chia_doan.mjs work "$F" --song "$SONG" --phan "$PHAN/$SO_PHAN" 2>> "$L" || m=$?; [ $m = 0 ] && break; tail -c 1500 "$L"; [ $r = 3 ] && loi "dựng hình: còn đoạn hỏng sau 3 lượt"; say "còn đoạn hỏng, dựng lại (lượt $((r + 1)))"; done
  node tools/chia_doan.mjs kiem "$F" --phan "$PHAN/$SO_PHAN" 2>> "$L" || loi "thiếu khung"
  python3 "$LT_CLOUD/ck_nen.py" "$F" "$CHAT" 2>> "$L" || { tail -5 "$L"; loi "nén bản giao"; }
  if [ "$PHAN" = 0 ]; then mkdir -p "$F/renders/anh"; node "$LIB/core/render/still.mjs" "$F" 1.6 --size 1280x720 --q 'q=final&thumb=1' --prefix th_ --out "$F/renders/anh" >> "$L" 2>&1 && mv "$F"/renders/anh/th_*.jpg "$F/renders/anh/thumb.jpg" || say "ảnh đại diện: không làm được"
    timeout 900 node films/_lib/check.mjs "films/$ID" > "$F/renders/anh/kiem.txt" 2>&1 || true; fi
  tar -cf - -C "$F/renders" doan.json giao $([ -d "$F/renders/anh" ] && echo anh) | bo_goi "$RA/hinh"; ra moi true; say "phần $((PHAN + 1))/$SO_PHAN xong, $(du -m "$RA/hinh/d.enc" | cut -f1) MB"; }

case ${1:-} in ke-hoach) ck_ke_hoach;; tieng) ck_tieng;; dung) ck_dung;; *) sed -n 2,8p "$0"; exit 2;; esac
