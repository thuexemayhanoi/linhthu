#!/bin/bash
# ck_short.sh — dựng các khúc hình dọc của trailer trên máy GitHub, đường công khai (không cần secret).
#   ke-hoach   đọc cine3d-cong-khai/short/<lô>.json vừa đẩy → output lo, so, phan
#   dung       dựng phần $PHAN/$SO_PHAN của gói cine3d-cong-khai/short/<lô>.tar.gz → gói ck-short-<lô>-<phần> (khoá bằng ck_khoa.pub)
export ID=_short; . <(sed '$d' "$(dirname "$0")/ck.sh"); LO=${LO:-}
case ${1:-} in
 ke-hoach) f=$(git diff --name-only --diff-filter=AM HEAD~1 HEAD -- 'cine3d-cong-khai/short/*.json' | head -1); [ -n "$f" ] || loi "không có lô mới"
  python3 - "$f" >> "$GITHUB_OUTPUT" <<'P'
import json, re, sys
d = json.load(open(sys.argv[1])); assert re.fullmatch(r'[a-z0-9-]+', d['lo']); n = int(d['so_phan']); assert 1 <= n <= 40
print('lo=' + d['lo']); print(f'so={n}'); print('phan=' + json.dumps(list(range(n))))
P
 ;;
 dung) [[ $LO =~ ^[a-z0-9-]+$ ]] || exit 2; tar -xzf "$LT_GOC/cine3d-cong-khai/short/$LO.tar.gz" -C "$K/films"; for d in "$K"/films/_va0*; do [ -e "$d/_kit" ] || ln -s ../.. "$d/_kit"; cp -n "$K/films/_ci/index.html" "$d/" || true; done
  mem; v=$(ls /usr/share/vulkan/icd.d/lvp_icd*.json 2>/dev/null | head -1); [ -z "$v" ] || export LEMO_ANGLE=vulkan VK_ICD_FILENAMES=$v GALLIVM_PERF=no_aos_sampling LP_PERF=no_rast_linear LP_NUM_THREADS=1
  export SONG; r=0; python3 "$LT_CLOUD/va_khuc.py" "$K/films" "$TAM/khuc" "$PHAN/$SO_PHAN" > "$TAM/va.txt" 2>> "$L" || r=1; say "$(tail -1 "$TAM/va.txt")"
  tar -cf - -C "$TAM/khuc" . | bo_goi "$RA/hinh"; [ $r = 0 ] || loi "còn khúc hỏng (đã cất các khúc xong)";;
 *) sed -n 2,4p "$0"; exit 2;;
esac
