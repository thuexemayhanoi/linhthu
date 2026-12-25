#!/bin/bash
# dong_goi.sh — gói một lô phim thành cine3d-queue/<lô>.json (chỉ có mã phim) + cine3d-queue/<lô>.bundle.enc (kịch bản + bộ máy + giọng, mã hoá)
#   dong_goi.sh <lô> <mã phim…>             ví dụ: dong_goi.sh lo1 dt-001 dt-002
#   dong_goi.sh <lô> tat-ca [--thieu]       mọi films/dt-*; --thieu: bỏ các phim đã có bản dựng xong
# Tuỳ chọn: --lam-lai (dựng lại cả phim đã xong) --song 6 (số phim cùng lúc) --khung 8000 (khung mỗi phần) --size 1920x1080 --q final
# Khoá: file $CINE3D_KEY_FILE, mặc định ~/.cine3d/run.key. Xong thì commit + push hai file đó lên nhánh claude/** để chạy.
set -euo pipefail; . "$(dirname "$0")/chung.sh"
K3=$LT_GOC/cine3d/opus3d; PHIM=${LT_PHIM:-$K3/films}; LO=${1:-}; [ $# -gt 0 ] && shift
[[ $LO =~ ^[A-Za-z0-9_-]+$ ]] || { sed -n 2,7p "$0"; exit 2; }
IDS=(); THIEU=0; LAI=false; SONG=6; KHUNG=8000; SIZE=1920x1080; Q=final
while [ $# -gt 0 ]; do case $1 in
  --thieu) THIEU=1;; --lam-lai) LAI=true;; --song) SONG=$2; shift;; --khung) KHUNG=$2; shift;; --size) SIZE=$2; shift;; --q) Q=$2; shift;;
  tat-ca) for d in "$PHIM"/dt-*/film.txt; do [ -f "$d" ] && IDS+=("$(basename "$(dirname "$d")")"); done;;
  --*) echo "tuỳ chọn lạ: $1"; exit 2;; *) IDS+=("$1");; esac; shift; done
co_khoa || exit 3
if [ $THIEU = 1 ]; then XONG=$("$LT_CLOUD/trang_thai.sh" --xong) || { echo "không đọc được danh sách phim đã xong"; exit 1; }; CON=(); for i in ${IDS[@]+"${IDS[@]}"}; do grep -qx "$i" <<< "$XONG" || CON+=("$i"); done; IDS=(${CON[@]+"${CON[@]}"}); fi
[ ${#IDS[@]} -gt 0 ] || { echo "không có phim nào để gói"; exit 1; }; [ ${#IDS[@]} -le 256 ] || { echo "một lô tối đa 256 phim"; exit 1; }
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; G=$T/goi; mkdir -p "$G/cine3d/opus3d/films"
# 1. Bộ máy: lấy đúng bản đang có trong thư mục làm việc (kể cả chưa commit). Tệp to (nhạc, tiếng động) lấy từ repo nên phải commit trước.
cd "$LT_GOC"
git ls-files -co --exclude-standard -- cine3d/opus3d/engine cine3d/opus3d/tools cine3d/opus3d/films/_lib cine3d/opus3d/assets/manifest.json vendor/vieneu-tts channels/linh-thu-thuy-mac/voices channels/linh-thu-thuy-mac/music channels/linh-thu-thuy-mac/sfx | sort -u > "$T/ds"
while IFS= read -r f; do [ -f "$f" ] || continue; case $f in *__pycache__*|*.pyc) continue;; esac
  if [ "$(stat -c %s "$f")" -le 600000 ] && [[ $f != *.ogg && $f != *.mp3 && $f != *.wav ]]; then mkdir -p "$G/$(dirname "$f")"; cp "$f" "$G/$f"
  elif [ -n "$(git status --porcelain -- "$f")" ]; then echo "CẢNH BÁO: $f chưa commit và quá lớn để gói; máy dựng sẽ dùng bản trên repo"; fi; done < "$T/ds"
# 2. Phim: kiểm kịch bản bằng compile --fake trên bản sao, chỉ gói file nguồn
LOI=0
for i in "${IDS[@]}"; do S=$PHIM/$i; D=$G/cine3d/opus3d/films/$i
  [[ $i =~ ^[a-z0-9_-]+$ ]] || { echo "mã phim sai: $i"; exit 2; }; [ -f "$S/film.txt" ] || { echo "✗ $i: thiếu film.txt"; LOI=1; continue; }
  if [ "$i" != _ci ] && git -C "$LT_GOC" ls-files --error-unmatch "$S/film.txt" >/dev/null 2>&1; then echo "✗ $i: film.txt đang nằm trong git, repo này công khai → git rm --cached trước đã"; LOI=1; continue; fi
  mkdir -p "$D"; for f in "$S"/*; do n=$(basename "$f"); case $n in _*|film.v*.txt|voice|renders|out|stills|film.json|segs.json|direct.json|lips.json|lines*.json|subtitles_vi.srt|chapters.txt|*.wav|*.mp4|*.log) ;; *) cp -r "$f" "$D/$n";; esac; done
  [ -f "$D/index.html" ] || cp "$K3/films/_ci/index.html" "$D/"; ln -s ../.. "$D/_kit"
  mkdir -p "$T/thu/cine3d"; [ -d "$T/thu/cine3d/opus3d" ] || { cp -r "$G/cine3d/opus3d" "$T/thu/cine3d/"; ln -s "$LT_GOC/channels" "$T/thu/channels"; ln -s "$LT_GOC/vendor" "$T/thu/vendor"; }; [ -d "$T/thu/cine3d/opus3d/films/$i" ] || cp -r "$D" "$T/thu/cine3d/opus3d/films/"
  if (cd "$T/thu/cine3d/opus3d" && python3 films/_lib/compile.py "films/$i" --fake) > "$T/$i.log" 2>&1; then echo "✓ $(tail -1 "$T/$i.log")"; else echo "✗ $i: kịch bản lỗi"; tail -3 "$T/$i.log"; LOI=1; fi; done
[ $LOI = 0 ] || { echo "chưa gói: sửa các phim ✗ rồi chạy lại"; exit 1; }
# 3. Dấu từng phim = bộ máy + nguồn phim đó + cách dựng: phần nào đã dựng với cùng dấu thì máy dùng lại, không dựng lại
cd "$G"; bo_may() { find . -type f ! -path './cine3d/opus3d/films/*' ! -path './cine3d/opus3d/tools/*' -print0; find ./cine3d/opus3d/films/_lib -type f -print0; }
bo_may | sort -z | xargs -0 sha256sum > "$T/may.sum"; PH=()
for i in "${IDS[@]}"; do PH+=("$i=$({ cat "$T/may.sum"; echo "$SIZE $Q"; find "./cine3d/opus3d/films/$i" -type f -print0 | sort -z | xargs -0 sha256sum; } | dau)"); done
# 4. Mã hoá, mở lại thử, ghi hàng đợi
mkdir -p "$LT_HANG"; O=$LT_HANG/$LO.bundle.enc; tar --sort=name --owner=0 --group=0 --mtime=@0 -czf - -C "$G" . | niem > "$O.tam"
[ "$(mo_niem < "$O.tam" | tar -tzf - | grep -c '/film.txt$')" = "$(printf '%s\n' "${IDS[@]}" | sort -u | wc -l)" ] || { rm -f "$O.tam"; echo "gói mở lại không đúng"; exit 1; }
[ "$(stat -c %s "$O.tam")" -lt 95000000 ] || { rm -f "$O.tam"; echo "gói quá 95 MB, GitHub không nhận; chia lô nhỏ hơn"; exit 1; }
mv "$O.tam" "$O"
python3 - "$LT_HANG/$LO.json" "$LO" "$SONG" "$KHUNG" "$SIZE" "$Q" "$LAI" "${PH[@]}" <<'P'
import json, sys, time
f, lo, song, khung, size, q, lai, *ph = sys.argv[1:]
json.dump({'lo': lo, 'goi': lo + '.bundle.enc', 'luc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'song': int(song), 'khung_moi_phan': int(khung), 'size': size, 'q': q, 'lam_lai': lai == 'true',
           'phim': [dict(zip(('id', 'h'), p.split('='))) for p in ph]}, open(f, 'w'), indent=1)
P
echo "→ $LT_HANG/$LO.json · ${#IDS[@]} phim · gói $(du -h "$O" | cut -f1)"
echo "Chạy: git add cine3d-queue/$LO.json cine3d-queue/$LO.bundle.enc && git commit && git push (nhánh claude/**)"
