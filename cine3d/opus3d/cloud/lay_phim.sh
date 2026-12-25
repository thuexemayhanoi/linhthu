#!/bin/bash
# lay_phim.sh <mã phim…> [--goc] [--log] [--ra <thư mục>] [--tu <thư mục>] — tải bản dựng đã mã hoá, kiểm sha256, giải mã
#   Kết quả ở <thư mục ra>/<mã phim>/: <mã>.mp4 (< 390 MB, gửi được trong chat), <mã>.srt, thumb.jpg, khung/, bang.jpg, qa.json, chapters.txt
#   --goc: tải thêm bản nét <mã>.goc.mp4 (nếu phim có) · --log: tải nhật ký lỗi mới nhất của phim thay cho phim · --tu: lấy từ thư mục có sẵn (mô phỏng)
#   Thư mục ra mặc định ~/.cine3d/phim, nằm ngoài repo. Khoá: $CINE3D_KEY_FILE, mặc định ~/.cine3d/run.key
set -euo pipefail; umask 077; . "$(dirname "$0")/chung.sh"; IDS=(); GOC=0; LOG=0; RA=${LT_RA:-$HOME/.cine3d/phim}; TU=""
while [ $# -gt 0 ]; do case $1 in --goc) GOC=1;; --log) LOG=1;; --ra) RA=$2; shift;; --tu) TU=$2; shift;; --*) echo "tuỳ chọn lạ: $1"; exit 2;; *) IDS+=("$1");; esac; shift; done
[ ${#IDS[@]} -gt 0 ] || { sed -n 2,6p "$0"; exit 2; }; co_khoa || exit 3; mkdir -p "$RA"; RA=$(cd "$RA" && pwd)
case $RA/ in "$LT_GOC"/*) echo "thư mục ra không được nằm trong repo công khai"; exit 2;; esac
api() { gh api "repos/$LT_REPO/$1" "${@:2}" 2>/dev/null; }
tai() {   # tai <tag> <tên file> <ra>: đường tải công khai trước (nối tiếp được), rồi tới API
  if [ -n "$TU" ]; then cp "$TU/$1/$2" "$3"; return; fi
  curl -fsSL --retry 5 --retry-delay 5 -C - -o "$3" "https://github.com/$LT_REPO/releases/download/$1/$2" && return 0; rm -f "$3"
  local a; a=$(api "releases/tags/$1" --jq ".assets[]|select(.name==\"$2\")|.id") && [ -n "$a" ] && api "releases/assets/$a" -H "Accept: application/octet-stream" > "$3"; }
KQ=0
for i in "${IDS[@]}"; do [[ $i =~ ^[a-z0-9_-]+$ ]] || { echo "mã phim sai: $i"; exit 2; }; T=$(mktemp -d "$RA/.tai.XXXXXX")
  if [ $LOG = 1 ]; then n=$(api "releases/tags/lt-nhat-ky" --jq "[.assets[]|select(.name|startswith(\"$i.\"))]|sort_by(.created_at)|last|.name // empty" || true)
    [ -n "$n" ] && tai lt-nhat-ky "$n" "$T/l" && mkdir -p "$RA/$i/log" && mo_niem < "$T/l" | tar -xzf - -C "$RA/$i/log" && echo "✓ $i: nhật ký ở $RA/$i/log" || { echo "✗ $i: không có nhật ký hoặc không mở được"; KQ=1; }; rm -rf "$T"; continue; fi
  if ! tai "lt-$i" "$i.sha256" "$T/$i.sha256"; then echo "✗ $i: chưa có bản dựng (xem trang_thai.sh)"; KQ=1; rm -rf "$T"; continue; fi
  F=("$i.goi.enc"); if [ $GOC = 1 ]; then if grep -q "$i.goc.enc" "$T/$i.sha256"; then F+=("$i.goc.enc"); else echo "$i: bản chat cũng là bản nét, không có bản riêng"; fi; fi; OK=1
  for f in "${F[@]}"; do tai "lt-$i" "$f" "$T/$f" && (cd "$T" && grep " $f\$" "$i.sha256" | sha256sum -c --status) || { echo "✗ $i: $f tải lỗi hoặc sai sha256"; OK=0; break; }; done
  if [ $OK = 1 ]; then rm -rf "${RA:?}/$i"; mkdir -p "$RA/$i"; mo_niem < "$T/$i.goi.enc" | tar -xf - -C "$RA/$i" || { echo "✗ $i: khoá không mở được gói"; OK=0; }
    [ $OK = 1 ] && [ -f "$T/$i.goc.enc" ] && { mo_niem < "$T/$i.goc.enc" > "$RA/$i/$i.goc.mp4" || OK=0; }; fi
  rm -rf "$T"; if [ $OK = 1 ]; then echo "✓ $i → $RA/$i · $(cat "$RA/$i/tom_tat.txt")"; else KQ=1; fi; done
exit $KQ
