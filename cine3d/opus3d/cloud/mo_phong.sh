#!/bin/bash
# mo_phong.sh <thư mục nháp> [mã phim] — chạy trọn dây chuyền ở máy này đúng như trên GitHub, bằng khoá dùng một lần:
#   gói → mở khoá → tiếng → dựng nhiều phần (960x540 nháp) → ghép → kiểm → mã hoá → lay_phim.sh giải mã. Thử luôn: chạy lại dùng phần cũ, thiếu khoá, sai khoá.
# Cần sẵn: ~/lemo-opuscar, ~/.vieneu-tts, ffmpeg. LT_FLOCK=<file>: khoá file quanh bước dựng hình khi nhiều việc chung máy. KHUNG=200 (khung mỗi phần)
set -euo pipefail; HERE=$(cd "$(dirname "$0")" && pwd); N=${1:?thư mục nháp}; I=${2:-_ci}; mkdir -p "$N"; N=$(cd "$N" && pwd); rm -rf "$N"/{hang,kho,may,ra}; mkdir -p "$N"/{hang,kho,may}
( umask 077; openssl rand -hex 32 > "$N/khoa"; openssl rand -hex 32 > "$N/khoa_sai" ); export CINE3D_KEY_FILE=$N/khoa LT_HANG=$N/hang LT_KHO=$N/kho; unset CINE3D_RUN_KEY GOI || true
buoc() { echo "── $*"; }; KM=${LT_FLOCK:+flock $LT_FLOCK}
may() {   # may <tên máy> <lệnh…>: mỗi bước một máy trắng, khoá qua biến môi trường như secret
  local t=$N/may/$1; shift; mkdir -p "$t"; : > "$t/out"; RUNNER_TEMP=$t GITHUB_OUTPUT=$t/out CINE3D_RUN_KEY=${KHOA_THU-$(cat "$N/khoa")} bash "$HERE/may.sh" "$@"; }
lay() { sed -n "s/^$2=//p" "$N/may/$1/out" | tail -1; }
nhan() { cp "$N/may/$1"/ra/lt-*.enc "$LT_KHO/"; }   # thay cho upload-artifact
buoc "gói lô"; "$HERE/dong_goi.sh" mophong "$I" --size 960x540 --q draft --khung "${KHUNG:-200}"
export LT_JSON=$LT_HANG/mophong.json
buoc "thiếu khoá phải dừng ngay"; if KHOA_THU="" may thieu ke-hoach; then echo "SAI: vẫn chạy"; exit 1; fi
buoc "sai khoá phải dừng ngay"; if KHOA_THU=$(cat "$N/khoa_sai") may sai ke-hoach; then echo "SAI: vẫn chạy"; exit 1; fi
buoc "kế hoạch"; may kh ke-hoach; P=$(lay kh phim)
gt() { python3 -c "import json,sys;print(json.loads(sys.argv[1])[0][sys.argv[2]])" "$P" "$1"; }
export ID=$I; H=$(gt h); GOI=$(gt goi); KHUNG=$(gt khung); SIZE=$(gt size); Q=$(gt q); export H GOI KHUNG SIZE Q DOAN=${DOAN:-5}
mot_phim() {   # $1: tiền tố tên máy
  may "$1t" mo; LT_KIEM_TRUOC=1 may "$1t" tieng; if [ "$(lay "$1t" can_cai)" = true ]; then may "$1t" tieng; nhan "$1t"; fi
  [ "$(lay "$1t" da_co)" = true ] && return 0
  AM=$(lay "$1t" am); SO_PHAN=$(lay "$1t" so_phan); export AM SO_PHAN; local p
  for p in $(seq 0 $((SO_PHAN - 1))); do export PHAN=$p; LT_KIEM_TRUOC=1 may "$1d$p" dung; [ "$(lay "$1d$p" can_cai)" = true ] || continue
    may "$1d$p" mo; LT_DO=${LT_DO:-0} $KM bash -c "$(declare -f may); N='$N' HERE='$HERE' may '$1d$p' dung"; nhan "$1d$p"; rm -rf "$N/may/$1d$p/w"; done
  may "$1g" mo; may "$1g" ghep; }
buoc "chạy lần đầu"; mot_phim a
buoc "chạy lại: phim đã xong phải được bỏ qua"; mot_phim b; [ "$(lay bt da_co)" = true ]
buoc "mất bản dựng và một phần: chỉ làm lại phần đó"; rm -f "$LT_KHO/release-lt-$I.txt" "$LT_KHO"/lt-"$I"-*-p1v*.enc; mot_phim c; [ "$(lay cd0 moi)" = false ]; [ "$(lay cd1 moi)" = true ]
buoc "hết giờ giữa chừng: cất phần dở, lần sau làm tiếp"; rm -f "$LT_KHO/release-lt-$I.txt" "$LT_KHO"/lt-"$I"-*-p0v*.enc; export PHAN=0 LT_SONG=1 LT_PHUT=${LT_PHUT_THU:-.9} LT_DO=0
may e0 mo; $KM bash -c "$(declare -f may); N='$N' HERE='$HERE' may e0 dung"; nhan e0; [ "$(lay e0 do_dang)" = true ]; unset LT_PHUT LT_SONG; export LT_CHAT_MB=6; mot_phim f; [ "$(lay fd0 moi)" = true ]
buoc "lấy phim về"; "$HERE/lay_phim.sh" "$I" --goc --tu "$LT_KHO" --ra "$N/ra"; [ -f "$N/ra/$I/$I.goc.mp4" ]; ls -la "$N/ra/$I"
if CINE3D_KEY_FILE=$N/khoa_sai "$HERE/lay_phim.sh" "$I" --tu "$LT_KHO" --ra "$N/ra_sai" 2>/dev/null; then echo "SAI: khoá sai vẫn mở được"; exit 1; fi
buoc "mô phỏng xong"
