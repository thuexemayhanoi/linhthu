#!/bin/bash
# may.sh — các bước chạy trên máy GitHub (linhthu-films.yml, linhthu-phim.yml); mo_phong.sh chạy lại đúng các bước này ở phiên làm việc.
#   ke-hoach                 kiểm khoá, đọc hàng đợi vừa đẩy → output phim, song, co
#   mo                       dựng thư mục làm việc $LT_W ngoài checkout: bản sao repo + gói đã giải mã đè lên
#   cai dung|tieng|ghep      cài phần mềm còn thiếu
#   tieng | dung | ghep      ba bước của một phim ($ID, $H, $PHAN, $SO_PHAN, $AM lấy từ biến môi trường)
#   va                       dựng phần $PHAN/$SO_PHAN các khúc hình cần vá (linhthu-va.yml) → gói lt-va-$H-<phần>
#   log                      niêm nhật ký → $LT_RA/log.enc
# Log công khai: chỉ in trạng thái qua say(). Mọi chi tiết khác vào $LT_LOG, rời máy ở dạng mã hoá.
set -Eeuo pipefail; umask 077; . "$(dirname "$0")/chung.sh"
TAM=${RUNNER_TEMP:-/tmp}; W=${LT_W:-$TAM/w}; RA=${LT_RA:-$TAM/ra}; LOGD=${LT_LOG:-$TAM/log}; mkdir -p "$RA" "$LOGD"; L=$LOGD/${1:-x}.log
trap 'echo "[lỗi] dừng ở may.sh dòng $LINENO" >&2' ERR
# Khoá và token chỉ ở trong tiến trình này: phần mềm tải về (npm, pip, trình duyệt) không nhìn thấy
export -n CINE3D_RUN_KEY GH_TOKEN 2>/dev/null || true; gh() { GH_TOKEN=${GH_TOKEN:-} timeout 1500 gh "$@"; }
LIB=${LIB:-$HOME/lemo-opuscar}; export LIB; PYM=${LEMO_PY:-$LIB/.venv/bin/python}; VPY=$HOME/.vieneu-tts/venv/bin/python
ID=${ID:-}; H=${H:-}; SIZE=${SIZE:-1920x1080}; Q=${Q:-final}; KHUNG=${KHUNG:-8000}; DOAN=${DOAN:-20}; T0=$(date +%s)
K=$W/cine3d/opus3d; F=$K/films/$ID; export MUSIC=$W/cine3d/music/cine3d VTTS=$W/vendor/vieneu-tts/scripts KIT=$K LINHTHU=$W/channels/linh-thu-thuy-mac
say() { echo "[$(( $(date +%s) - T0 )) s] $*"; echo "[$(date -u +%H:%M:%S)] $*" >> "$LOGD/trang_thai.txt"; }
loi() { say "LỖI: $1"; echo "::error title=$ID::${1}"; exit 1; }
ra() { [ -n "${GITHUB_OUTPUT:-}" ] && echo "$1=$2" >> "$GITHUB_OUTPUT"; return 0; }
thu3() { local n; for n in 1 2 3; do "$@" && return 0; sleep $((n * 10)); done; return 1; }
[ -z "$ID" ] || [[ $ID =~ ^[a-z0-9_-]+$ ]] || { echo "mã phim sai"; exit 2; }

# ——— kho gói trung gian: artifact của repo (tìm theo tên, kể cả từ lần chạy trước); mô phỏng thì là thư mục $LT_KHO ———
co_goi() {   # in id nếu gói tên $1 đang có
  if [ -n "${LT_KHO:-}" ]; then [ -f "$LT_KHO/$1.enc" ] && echo "$1"; return 0; fi
  thu3 gh api "repos/$LT_REPO/actions/artifacts?name=$1&per_page=100" --jq '[.artifacts[]|select((.expired|not) and .workflow_run.head_repository_id==.workflow_run.repository_id)]|sort_by(.created_at)|last|.id // empty'; }
mo_goi() {   # mo_goi <id> <thư mục>: tải, giải mã, bung thẳng, không để lại bản trung gian
  mkdir -p "$2"; local z=$TAM/tai.zip
  if [ -n "${LT_KHO:-}" ]; then mo_niem < "$LT_KHO/$1.enc" | tar -xf - -C "$2"; return; fi
  tai_zip() { gh api "repos/$LT_REPO/actions/artifacts/$1/zip" > "$2"; }; thu3 tai_zip "$1" "$z" && unzip -p "$z" | mo_niem | tar -xf - -C "$2"; local r=$?; rm -f "$z"; return $r; }
xong_chua() {   # phim này đã có bản phát hành cùng dấu?
  [ "${LAM_LAI:-false}" = true ] && return 1; local b
  if [ -n "${LT_KHO:-}" ]; then b=$(cat "$LT_KHO/release-lt-$ID.txt" 2>/dev/null || true); else b=$(gh api "repos/$LT_REPO/releases/tags/lt-$ID" --jq .body 2>/dev/null || true); fi
  [[ $b == *"dấu $H"* && $b != *HỎNG* ]]; }

ke_hoach() {
  local ds="" f; if [ -n "${LT_JSON:-}" ]; then ds=$LT_JSON; else
    local tu=${BEFORE:-}; [[ $tu =~ ^0*$ ]] && tu=""; [ -n "$tu" ] && { git fetch -q --depth=1 origin "$tu" 2>/dev/null || tu=""; }
    ds=$(git diff --name-only --diff-filter=AMR "${tu:-HEAD~1}" HEAD -- 'cine3d-queue/*.json'); fi
  [ -n "$ds" ] || { say "không có lô mới"; ra phim '[]'; return 0; }
  # Khoá kiểm trước mọi việc khác. Lô thử (thu: true, chỉ phim mẫu _ci có sẵn trong repo) không cần khoá thật.
  local can=0; for f in $ds; do python3 -c "import json,sys;sys.exit(json.load(open(sys.argv[1])).get('thu') is True)" "$f" && can=1; done
  if [ $can = 1 ]; then
    [ -n "${CINE3D_RUN_KEY:-}" ] || { echo "::error title=Thiếu khoá::Repo chưa có secret CINE3D_RUN_KEY. Chủ repo vào Settings → Secrets and variables → Actions → New repository secret, tên CINE3D_RUN_KEY, rồi bấm Re-run jobs."; exit 3; }
    co_khoa || { echo "::error title=Khoá sai::Secret CINE3D_RUN_KEY quá ngắn"; exit 3; }
    for f in $ds; do python3 -c "import json,sys;sys.exit(json.load(open(sys.argv[1])).get('thu') is True)" "$f" || continue
      local g; g=$(python3 -c "import json,re,sys;g=json.load(open(sys.argv[1]))['goi'];assert re.fullmatch(r'[A-Za-z0-9_-]+\.bundle\.enc',g);print(g)" "$f")
      mo_niem < "$LT_HANG/$g" | tar -tzf - > "$TAM/ds_$(basename "$f").txt" 2>/dev/null || { echo "::error title=Khoá không khớp::Secret CINE3D_RUN_KEY không mở được $g: giá trị đang lưu $(dang_khoa); khác với khoá đã dùng để gói lô này."; exit 4; }; done
    say "khoá mở được gói"; fi
  DS=$ds TAM=$TAM python3 - <<'P' > "$TAM/kh.txt" || { echo "::error title=Hàng đợi::file cine3d-queue sai định dạng"; exit 2; }
import json, os, re
phim, song = {}, 6
for f in os.environ['DS'].split():
    d = json.load(open(f)); thu = d.get('thu') is True; song = int(d.get('song', 6)); assert 1 <= song <= 20
    co = set() if thu else set(re.findall(r'films/([a-z0-9_-]+)/film\.txt', open(f"{os.environ['TAM']}/ds_{os.path.basename(f)}.txt").read()))
    for p in d['phim']:
        i = p['id']; assert re.fullmatch(r'[a-z0-9_-]+', i) and re.fullmatch(r'[0-9a-f]{8,64}', p['h']) and re.fullmatch(r'\d{3,4}x\d{3,4}', d.get('size', '1920x1080')) and d.get('q', 'final') in ('final', 'fast', 'draft')
        assert i == '_ci' if thu else i in co, i
        phim[i] = {'id': i, 'h': os.environ.get('GITHUB_SHA', '')[:12] or p['h'] if thu else p['h'], 'goi': '' if thu else d['goi'], 'thu': thu, 'khung': int(d.get('khung_moi_phan', 8000)), 'size': d.get('size', '1920x1080'), 'q': d.get('q', 'final'), 'lam_lai': bool(d.get('lam_lai'))}
assert len(phim) <= 256
print('phim=' + json.dumps(list(phim.values()), separators=(',', ':'))); print(f'song={song}'); print(f'n={len(phim)}')
P
  [ -n "${GITHUB_OUTPUT:-}" ] && cat "$TAM/kh.txt" >> "$GITHUB_OUTPUT"; say "$(grep '^n=' "$TAM/kh.txt" | cut -c3-) phim vào hàng"; }

mo() {   # thư mục làm việc: repo (nhạc, tiếng động, phông) + gói đè lên
  rm -rf "$W"; mkdir -p "$W"; tar -C "$LT_GOC" --exclude=./.git --exclude=./cine3d-queue --exclude=./node_modules --exclude='./cine3d/opus3d/films/dt-*' -cf - . | tar -xf - -C "$W"
  if [ -n "${GOI:-}" ]; then mo_niem < "$LT_HANG/$GOI" | tar -xzf - -C "$W" 2>> "$L" || loi "không mở được gói (khoá hoặc file hỏng)"; fi
  [ -f "$F/film.txt" ] || loi "gói không có phim này"; find "$K/films" -mindepth 1 -maxdepth 1 -name 'dt-*' ! -name "$ID" -exec rm -rf {} +; say "mở gói xong"; }

deb() {   # cài gói Ubuntu. Kho apt của máy GitHub từng treo hơn 20 phút nên: có sẵn .deb trong cache thì cài thẳng, không thì tải có hạn giờ, lượt sau đổi kho
  local D=$HOME/.cache/lt-deb n o="-o Acquire::http::Timeout=20 -o Acquire::Retries=2 -o DPkg::Lock::Timeout=60 -o APT::Keep-Downloaded-Packages=true"; mkdir -p "$D"; sudo rm -f /var/lib/man-db/auto-update
  if ls "$D"/*.deb >/dev/null 2>&1 && sudo timeout -k 10 300 dpkg -i --skip-same-version "$D"/*.deb >> "$L" 2>&1 && dpkg -s "$@" >/dev/null 2>&1; then return 0; fi
  for n in 1 2 3 4; do [ $n = 2 ] && { sudo sed -i 's#azure.archive.ubuntu.com#archive.ubuntu.com#g' /etc/apt/apt-mirrors.txt /etc/apt/sources.list /etc/apt/sources.list.d/* 2>/dev/null || true; }
    sudo timeout -k 10 150 apt-get $o -qq update >> "$L" 2>&1 || true
    if sudo DEBIAN_FRONTEND=noninteractive timeout -k 10 420 apt-get $o -qq install -y --fix-broken --no-install-recommends "$@" >> "$L" 2>&1; then cp /var/cache/apt/archives/*.deb "$D/" 2>/dev/null || true; return 0; fi; say "apt chậm hoặc lỗi, thử lại ($n)"; done; return 1; }

cai() {   # chỉ chạy trên máy GitHub
  umask 022; local vt=$W/vendor/vieneu-tts/scripts
  deb ffmpeg unzip || loi "cài ffmpeg"
  if [ "$1" = dung ]; then deb mesa-vulkan-drivers libvulkan1 fonts-noto-core || say "không cài được lavapipe, sẽ vẽ bằng SwiftShader (chậm)"; fi
  if [ "$1" != ghep ]; then
    [ -f "$LIB/core/render/video.mjs" ] || { rm -rf "$LIB"; thu3 timeout 600 git clone -q --filter=blob:none --no-checkout https://github.com/lemomo-ai/lemo-opuscar.git "$LIB" >> "$L" 2>&1 && (cd "$LIB" && git sparse-checkout set --no-cone '/*' '!/styles/*/demo/' && git checkout -q "$LEMO_REF") >> "$L" 2>&1 || loi "tải Lemo-Opuscar"; }
  fi
  if [ "$1" = tieng ]; then
    "$PYM" -c 'import numpy,scipy,soundfile' 2>/dev/null || { rm -rf "$LIB/.venv"; python3 -m venv "$LIB/.venv" >> "$L" 2>&1 && thu3 timeout 900 "$PYM" -m pip install -q numpy==2.5.1 scipy==1.18.1 soundfile==0.14.0 >> "$L" 2>&1 || loi "cài thư viện âm thanh"; }
    if ! { [ -f "$HOME/.vieneu-tts/models/whisper-small/model.bin" ] && "$VPY" -c 'import faster_whisper,pyworld,soundfile' 2>/dev/null; }; then
      rm -rf "$HOME/.vieneu-tts/venv"; thu3 timeout 1500 sh "$vt/install.sh" --with-asr --asr-model small >> "$L" 2>&1 || loi "cài giọng VieNeu"
      local pip=("$VPY" -m pip install); command -v uv >/dev/null && pip=(uv pip install --python "$VPY")   # venv do uv tạo thì không có pip
      thu3 timeout 900 "${pip[@]}" -q "setuptools<80" pyworld==0.3.5 >> "$L" 2>&1 || loi "cài pyworld"; fi
  fi
  if [ "$1" = dung ]; then
    (cd "$LIB" && { [ -d node_modules/playwright-core ] || thu3 timeout 600 npm ci --omit=dev --silent; } && thu3 timeout 600 node node_modules/playwright-core/cli.js install chromium-headless-shell) >> "$L" 2>&1 || loi "cài trình duyệt dựng hình"
    local sh; sh=$(find "$HOME/.cache/ms-playwright" -type f -name '*headless*shell*' -perm -u+x 2>/dev/null | head -1 || true)   # máy GitHub có sẵn Chrome nên thường đủ thư viện
    if [ -z "$sh" ] || ldd "$sh" | grep -q 'not found'; then (cd "$LIB" && thu3 timeout 900 node node_modules/playwright-core/cli.js install --with-deps chromium-headless-shell) >> "$L" 2>&1 || loi "cài thư viện cho trình duyệt"; fi
    # đoạn trung gian: nén nhanh, chặn trần 14 Mbit/s để phim 40 phút vẫn vừa đĩa máy ghép (bản gốc của thư viện: medium, crf 14)
    sed -i "s/'-preset', 'medium', '-crf', '14'/'-preset', 'veryfast', '-crf', '20', '-maxrate', '14M', '-bufsize', '28M'/" "$LIB/core/render/video.mjs"
    local c=$HOME/.cache/lt-cc0; mkdir -p "$c"; cp -rn "$c/." "$K/assets/" 2>/dev/null || true; thu3 timeout 600 sh "$K/tools/fetch_assets.sh" >> "$L" 2>&1 || loi "tải tài sản CC0"; cp -r "$K"/assets/{hdri,tex,fonts} "$c/"; fi
  say "cài xong ($1)"; }

so_khung() { python3 -c "import json;print(round(json.load(open('$F/film.json'))['dur']*24))"; }
dau_am() { cat "$F/film.json" "$F/lips.json" | sha256sum | cut -c1-8; }

doc_giong() {   # hai tiến trình đọc song song (mỗi tiến trình nửa số nhân), lượt cuối gom và làm nốt câu còn thiếu; nửa nào hỏng thì lượt cuối đọc bù
  local m=${LT_MAY_DOC:-2} i; for i in $(seq 1 "$m"); do SAY_PHAN=$i/$m LUONG=$(( ($(nproc) + m - 1) / m )) "$VPY" -I -W ignore ../_lib/say.py & done; wait; "$VPY" -I -W ignore ../_lib/say.py; }

tieng() {   # đạo diễn → đọc giọng → dàn cảnh thật → trộn; ra hai gói: dan (cho máy dựng hình) và tieng (cho máy ghép)
  if xong_chua; then say "phim này đã xong với đúng kịch bản này, bỏ qua"; ra da_co true; ra can_cai false; ra phan '[0]'; return 0; fi; ra da_co false
  local a; a=$(co_goi "lt-$ID-$H-dan"); local b; b=$(co_goi "lt-$ID-$H-tieng")
  if [ -n "$a" ] && [ -n "$b" ] && mo_goi "$a" "$F" 2>> "$L"; then say "dùng lại phần tiếng đã làm"; ra moi false
  else
    [ "${LT_KIEM_TRUOC:-0}" = 1 ] && { ra can_cai true; return 0; }   # lượt đầu chỉ dò xem có phải cài máy không
    cd "$F"; local d; buoc() { local ten=$1; shift; "$@" >> "$L" 2>&1 || { d=$(grep -o 'film.txt:[0-9]*' "$L" | tail -1 || true); loi "$ten${d:+ ($d)}"; }; say "$ten: xong"; }
    buoc "kịch bản" python3 ../_lib/compile.py . --fake; buoc "đạo diễn thoại" python3 ../_lib/direct.py
    buoc "đọc giọng" doc_giong
    buoc "dàn cảnh" python3 ../_lib/compile.py .; buoc "trộn tiếng" "$PYM" ../_lib/mix.py
    [ -s out/mix.wav ] && [ -s lips.json ] || loi "thiếu out/mix.wav hoặc lips.json"
    cd "$F"; mkdir -p out; ffmpeg -v error -y -i out/mix.wav -c:a flac -sample_fmt s32 -bits_per_raw_sample 24 out/mix.flac >> "$L" 2>&1 || loi "nén tiếng"
    tar -cf - --exclude=./voice --exclude=./out --exclude=./renders --exclude=./_kit . | niem > "$RA/lt-$ID-$H-dan.enc"; tar -cf - out/mix.flac | niem > "$RA/lt-$ID-$H-tieng.enc"; ra moi true; fi
  local n p; n=$(so_khung); p=$(python3 -c "print(min(64,max(1,-(-$n//$KHUNG))))"); say "$n khung ($(python3 -c "print(round($n/1440,1))") phút) → $p phần"
  ra am "$(dau_am)"; ra so_phan "$p"; ra phan "$(python3 -c "print(list(range($p)))")"; ra can_cai false; }

ten_phan() { echo "lt-$ID-$H-$AM-$SIZE-p$1v$SO_PHAN"; }

ve_bang() {   # lavapipe nhanh hơn SwiftShader vài lần; đo trên chính máy và cảnh này rồi chọn cách chia luồng
  export LEMO_ANGLE=vulkan VK_ICD_FILENAMES GALLIVM_PERF=no_aos_sampling LP_PERF=no_rast_linear; VK_ICD_FILENAMES=$(ls /usr/share/vulkan/icd.d/lvp_icd*.json 2>/dev/null | head -1); SONG=${LT_SONG:-$(nproc)}
  [ -n "$VK_ICD_FILENAMES" ] || { mem; say "không có lavapipe, vẽ bằng SwiftShader"; return 0; }
  local c n lp i t ms tot=999999 best="" goc; goc=$(python3 -c "import json;J=json.load(open('$F/renders/doan.json'))['jobs'];print(*[J[(int('$PHAN')+k*max(1,len(J)//4))%len(J)]['t0'] for k in range(4)])")
  for c in "4 1" "4 0" "2 2"; do n=${c% *}; lp=${c#* }; i=0; rm -f "$TAM"/do*.mp4*; t=$(date +%s%N); local tt; for tt in $goc; do [ $i -lt "$n" ] || break
      LP_NUM_THREADS=$lp node "$LIB/core/render/video.mjs" "$F" --fps 24 --workers 1 --size "$SIZE" --q "q=$Q&from=$tt&to=$(python3 -c "print($tt+1.5)")" --out "$TAM/do$i.mp4" > "$TAM/do$i.log" 2>&1 & i=$((i + 1)); done; wait
    cat "$TAM"/do*.log >> "$L"; ms=$(( ($(date +%s%N) - t) / 1000000 / (36 * n) )); [ "$(ls "$TAM"/do*.mp4 2>/dev/null | wc -l)" = "$n" ] || ms=999999
    say "đo $n tiến trình × $lp luồng: $ms ms/khung (gồm mở trình duyệt) · $(cat "$TAM"/do*.log | grep -oi 'llvmpipe\|swiftshader' | head -1)"
    [ $ms -lt $tot ] && { tot=$ms; best=$c; }; done; rm -f "$TAM"/do*
  if [ -z "$best" ]; then mem; say "lavapipe không chạy trên máy này, vẽ bằng SwiftShader"; else SONG=${LT_SONG:-${best% *}}; export LP_NUM_THREADS=${best#* }; say "chọn $SONG tiến trình × $LP_NUM_THREADS luồng"; fi; }
mem() { export LEMO_ANGLE=swiftshader; unset VK_ICD_FILENAMES GALLIVM_PERF LP_PERF LP_NUM_THREADS; SONG=${LT_SONG:-$(nproc)}; }

dung() {
  local t; t=$(ten_phan "$PHAN"); if [ -n "$(co_goi "$t")" ]; then say "phần $((PHAN + 1))/$SO_PHAN đã có, dùng lại"; ra moi false; ra can_cai false; return 0; fi
  [ "${LT_KIEM_TRUOC:-0}" = 1 ] && { ra can_cai true; return 0; }
  local a; a=$(co_goi "lt-$ID-$H-dan"); [ -n "$a" ] || loi "không thấy gói dàn cảnh"; mo_goi "$a" "$F" 2>> "$L" || loi "không mở được gói dàn cảnh"
  [ "$(dau_am)" = "$AM" ] || loi "gói dàn cảnh không khớp với phần tiếng"
  cd "$K"; node tools/chia_doan.mjs plan "$F" --doan "$DOAN" --size "$SIZE" --q "$Q" 2>> "$L" || loi "chia đoạn"
  a=$(co_goi "$t-do"); if [ -n "$a" ]; then mo_goi "$a" "$F/renders" 2>> "$L" && say "dùng lại các đoạn làm dở lần trước" || say "không mở được gói làm dở, dựng từ đầu"; fi
  if [ "${LT_DO:-1}" = 1 ]; then ve_bang; else mem; fi
  local r m han=${LT_PHUT:-265}   # quá giờ: cất các đoạn đã xong (gói …-do), báo đỏ; bấm Re-run failed jobs thì làm tiếp từ đó
  for r in 1 2 3; do [ $r = 3 ] && mem   # lượt cuối đổi trình vẽ, phòng khi lavapipe hỏng ở một cảnh
    m=0; node tools/chia_doan.mjs work "$F" --song "$SONG" --phan "$PHAN/$SO_PHAN" --phut "$(python3 -c "print(max(.05,$han-($(date +%s)-$T0)/60))")" 2>> "$L" || m=$?
    [ $m = 0 ] && break
    if [ $m = 3 ]; then tar -cf - -C "$F/renders" --exclude='*.lock' --exclude='.*' doan.json doan | niem > "$RA/$t-do.enc"; ra moi true; ra ten "$t-do"; ra do_dang true; say "hết giờ, đã cất phần làm dở"; return 0; fi
    [ $r = 3 ] && loi "dựng hình: còn đoạn hỏng sau 3 lượt"; say "còn đoạn hỏng, dựng lại (lượt $((r + 1)))"; done
  node tools/chia_doan.mjs kiem "$F" --phan "$PHAN/$SO_PHAN" 2>> "$L" || loi "thiếu khung"
  if [ "$PHAN" = 0 ]; then   # máy đầu làm thêm ảnh đại diện và bản kiểm khung hình (không chặn phim)
    mkdir -p "$F/renders/anh"; node "$LIB/core/render/still.mjs" "$F" 1.6 --size 1280x720 --q 'q=final&thumb=1' --prefix th_ --out "$F/renders/anh" >> "$L" 2>&1 && mv "$F"/renders/anh/th_*.jpg "$F/renders/anh/thumb.jpg" || say "ảnh đại diện: không làm được, sẽ lấy từ phim"
    timeout 900 node films/_lib/check.mjs "films/$ID" > "$F/renders/anh/kiem.txt" 2>&1 || true; fi
  tar -cf - -C "$F/renders" --exclude='*.lock' --exclude='.*' doan.json doan $([ -d "$F/renders/anh" ] && echo anh) | niem > "$RA/$t.enc"; ra moi true; ra ten "$t"; say "phần $((PHAN + 1))/$SO_PHAN xong, $(du -m "$RA/$t.enc" | cut -f1) MB"; }

ghep() {
  if xong_chua; then say "đã có bản phát hành"; ra moi false; return 0; fi
  local i a; for a in dan tieng; do i=$(co_goi "lt-$ID-$H-$a"); [ -n "$i" ] || loi "không thấy gói $a"; mo_goi "$i" "$F" 2>> "$L" || loi "không mở được gói $a"; done
  [ "$(dau_am)" = "$AM" ] || loi "gói dàn cảnh không khớp với phần tiếng"
  for a in $(seq 0 $((SO_PHAN - 1))); do i=$(co_goi "$(ten_phan "$a")"); [ -n "$i" ] || loi "thiếu phần $((a + 1))/$SO_PHAN"; mo_goi "$i" "$F/renders" 2>> "$L" || loi "không mở được phần $((a + 1))"; done; say "gom đủ $SO_PHAN phần"
  cd "$K"; node tools/chia_doan.mjs kiem "$F" 2>> "$L" || loi "thiếu khung sau khi gom"
  local O=$TAM/giao/$ID; rm -rf "$O"; mkdir -p "$O"; python3 "$LT_CLOUD/hoan_tat.py" "$F" "$O" "$ID" 2>> "$L" || loi "ghép phim"
  rm -rf "$F/renders/doan"; cp "$L" "$O/log.txt"; tar -cf - -C "$O" --exclude='*.goc.mp4' . | niem > "$RA/$ID.goi.enc"; [ -f "$O/$ID.goc.mp4" ] && niem < "$O/$ID.goc.mp4" > "$RA/$ID.goc.enc"
  (cd "$RA" && sha256sum "$ID".*.enc > "$ID.sha256"); { echo "Bản dựng đã mã hoá, chưa đăng ở đâu."; echo "dấu $H"; cat "$O/tom_tat.txt"; } > "$RA/ghi_chu.md"; rm -rf "$O"
  phat_hanh; ra moi true; ! grep -q HỎNG "$RA/ghi_chu.md" || loi "phim hỏng ở bước kiểm (xem qa.json trong gói)"; }

phat_hanh() {
  if [ -n "${LT_KHO:-}" ]; then mkdir -p "$LT_KHO/lt-$ID"; cp "$RA/$ID".*.enc "$RA/$ID.sha256" "$LT_KHO/lt-$ID/"; cp "$RA/ghi_chu.md" "$LT_KHO/release-lt-$ID.txt"; say "phát hành (mô phỏng)"; return 0; fi
  dua() { gh release delete "lt-$ID" -R "$LT_REPO" -y --cleanup-tag >> "$L" 2>&1 || true; sleep 2; gh release create "lt-$ID" -R "$LT_REPO" --target "$GITHUB_SHA" --prerelease --title "$ID (mã hoá)" --notes-file "$RA/ghi_chu.md" "$RA/$ID".*.enc "$RA/$ID.sha256" >> "$L" 2>&1; }
  thu3 dua || loi "đưa bản dựng lên prerelease"; say "đã đưa lên prerelease lt-$ID"
  grep -q HỎNG "$RA/ghi_chu.md" && return 0   # phim hỏng: giữ gói trung gian để ghép lại
  local n i; for n in "lt-$ID-$H-dan" "lt-$ID-$H-tieng" $(for i in $(seq 0 $((SO_PHAN - 1))); do ten_phan "$i"; echo "$(ten_phan "$i")-do"; done); do i=$(co_goi "$n" || true); [ -z "$i" ] || gh api -X DELETE "repos/$LT_REPO/actions/artifacts/$i" >> "$L" 2>&1 || true; done; }   # dọn gói trung gian

va() {   # các khúc vá: cảnh đã dàn sẵn trong gói, không cần tiếng; phiên làm việc tải về rồi ghép vào phim
  mem; local v; v=$(ls /usr/share/vulkan/icd.d/lvp_icd*.json 2>/dev/null | head -1); [ -z "$v" ] || export LEMO_ANGLE=vulkan VK_ICD_FILENAMES=$v GALLIVM_PERF=no_aos_sampling LP_PERF=no_rast_linear LP_NUM_THREADS=1
  export SONG; local r=0; python3 "$LT_CLOUD/va_khuc.py" "$K/films" "$TAM/khuc" "$PHAN/$SO_PHAN" > "$TAM/va.txt" 2>> "$L" || r=1; say "$(tail -1 "$TAM/va.txt")"
  tar -cf - -C "$TAM/khuc" . | niem > "$RA/lt-va-$H-$PHAN.enc"; [ $r = 0 ] || loi "còn khúc hỏng (đã cất các khúc xong)"; }

log() {   # nhật ký chi tiết (có thể chứa lời thoại) → mã hoá, để chung ở prerelease lt-nhat-ky
  [ -d "$LOGD" ] || return 0; co_khoa || return 0; local f="$RA/$ID.${VIEC:-x}.${GITHUB_RUN_ID:-0}-${GITHUB_RUN_ATTEMPT:-1}.log.enc"; tar -czf - -C "$LOGD" . | niem > "$f"
  if [ -n "${LT_KHO:-}" ]; then cp "$f" "$LT_KHO/"; else gh release view lt-nhat-ky -R "$LT_REPO" >/dev/null 2>&1 || gh release create lt-nhat-ky -R "$LT_REPO" --target "$GITHUB_SHA" --prerelease --title "Nhật ký lỗi (mã hoá)" --notes "Nhật ký các bước hỏng, đã mã hoá." >/dev/null 2>&1 || true; thu3 gh release upload lt-nhat-ky "$f" -R "$LT_REPO" --clobber >/dev/null 2>&1 || true; fi; say "đã niêm nhật ký lỗi"; }

case ${1:-} in ke-hoach) ke_hoach;; mo) mo;; cai) cai "$2";; tieng) tieng;; dung) dung;; ghep) ghep;; va) va;; log) log;; *) sed -n 2,9p "$0"; exit 2;; esac
