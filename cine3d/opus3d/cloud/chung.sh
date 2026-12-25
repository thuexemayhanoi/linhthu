# chung.sh — hàm dùng chung cho máy GitHub (may.sh) và phiên làm việc (dong_goi, lay_phim, trang_thai). Nạp bằng: . chung.sh
LT_CLOUD=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); LT_GOC=$(cd "$LT_CLOUD/../../.." && pwd)
LT_REPO=${LT_REPO:-${GITHUB_REPOSITORY:-thuexemayhanoi/linhthu}}
LT_HANG=${LT_HANG:-$LT_GOC/cine3d-queue}          # hàng đợi: <lô>.json + <lô>.bundle.enc
LT_KHOA=${CINE3D_KEY_FILE:-$HOME/.cine3d/run.key}

# Khoá: trên máy GitHub lấy từ biến CINE3D_RUN_KEY (secret), ở phiên làm việc đọc từ file. Không in ra, không đưa vào tham số lệnh.
khoa() { if [ -n "${CINE3D_RUN_KEY:-}" ]; then printf '%s' "$CINE3D_RUN_KEY" | tr -d '\r\n '; elif [ -s "$LT_KHOA" ]; then tr -d '\r\n ' < "$LT_KHOA"; else echo "không thấy khoá (biến CINE3D_RUN_KEY hoặc file $LT_KHOA)" >&2; return 3; fi; }
co_khoa() { local k; k=$(khoa) || return 3; [ ${#k} -ge 16 ] || { echo "khoá quá ngắn (cần từ 16 ký tự)" >&2; return 3; }; }
# AES-256-CBC, PBKDF2 200.000 vòng; đọc stdin, ghi stdout
niem()    { local k; k=$(khoa) || return 3; LT_K=$k openssl enc    -aes-256-cbc -pbkdf2 -iter 200000 -salt -pass env:LT_K; }
mo_niem() { local k; k=$(khoa) || return 3; LT_K=$k openssl enc -d -aes-256-cbc -pbkdf2 -iter 200000 -pass env:LT_K 2>/dev/null; }
# Dấu nội dung có khoá (HMAC, 12 ký tự): người ngoài không đoán ngược được nội dung từ dấu này. Đọc danh sách "sha256  đường dẫn" từ stdin
dau() { local k; k=$(khoa) || return 3; LT_K=$k python3 -c "import hmac,hashlib,os,sys;print(hmac.new(os.environ['LT_K'].encode(),sys.stdin.buffer.read(),hashlib.sha256).hexdigest()[:12])"; }
