#!/bin/bash
# trang_thai.sh — phim nào đang chờ, đang dựng, xong, hỏng (đọc cine3d-queue/, prerelease lt-* và các lần chạy trên GitHub)
#   trang_thai.sh            bảng đầy đủ
#   trang_thai.sh --xong     chỉ in mã các phim đã xong      trang_thai.sh --thieu    mã các phim trong hàng đợi chưa xong
set -euo pipefail; . "$(dirname "$0")/chung.sh"; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
gh api --paginate "repos/$LT_REPO/releases?per_page=100" --jq '.[]|select((.draft|not) and (.tag_name|startswith("lt-")) and .tag_name!="lt-nhat-ky")|{id:.tag_name[3:],luc:.published_at,body}' > "$T/r" || { echo "không đọc được danh sách bản dựng" >&2; exit 1; }
: > "$T/j"; [ "${1:-}" = "--xong" ] || for r in $(gh api "repos/$LT_REPO/actions/workflows/linhthu-films.yml/runs?per_page=15" --jq '.workflow_runs|reverse|.[].id' 2>/dev/null || true); do [[ $r =~ ^[0-9]+$ ]] || continue
  gh api --paginate "repos/$LT_REPO/actions/runs/$r/jobs?per_page=100&filter=latest" --jq ".jobs[]|{r:$r,name,status,conclusion}" >> "$T/j" 2>/dev/null || true; done
python3 - "$T" "$LT_HANG" "${1:-}" <<'P'
import glob, json, os, re, sys
T, Q, che = sys.argv[1:]; doc = lambda f: [json.loads(x) for x in open(f) if x.strip()]
R = {x['id']: x for x in doc(f'{T}/r')}; hang = {}
for f in sorted(glob.glob(f'{Q}/*.json'), key=lambda f: json.load(open(f)).get('luc', '')):
    d = json.load(open(f))
    for p in d['phim']: hang[p['id']] = (d['lo'], p['h'], d.get('thu'))
def xong(i): b = R.get(i, {}).get('body') or ''; return i in R and 'HỎNG' not in b and (i not in hang or hang[i][2] or f'dấu {hang[i][1]}' in b)
if che == '--xong': print('\n'.join(sorted(i for i in R if 'HỎNG' not in (R[i]['body'] or '')))); sys.exit()
if che == '--thieu': print('\n'.join(sorted(i for i in hang if not xong(i) and not hang[i][2]))); sys.exit()
V = {}   # việc mới nhất của từng phim: "dt-001 / dung 2/4"
for j in doc(f'{T}/j'):
    m = re.match(r'([a-z0-9_-]+) / (.+)', j['name'])
    if m: V.setdefault(m[1], {}).setdefault(j['r'], []).append((m[2], j['status'], j['conclusion']))
dem = {}
for i in sorted(set(hang) | set(R) | set(V)):
    b = [x for x in (R.get(i, {}).get('body') or '').split('\n') if ' phút · ' in x]; J = V.get(i, {}); r = max(J) if J else 0; J = J.get(r, [])
    hong = [n for n, _, c in J if c in ('failure', 'timed_out', 'cancelled')]; chay = [n for n, s, _ in J if s == 'in_progress']; cho = [n for n, s, _ in J if s in ('queued', 'waiting', 'pending')]
    if (chay or cho): t, g = 'đang dựng' if chay else 'chờ máy', f"chạy {len(chay)}, chờ {len(cho)}, xong {sum(c == 'success' for *_, c in J)}" + (f", hỏng {len(hong)}" if hong else '')
    elif xong(i): t, g = 'xong', b[0] if b else ''
    elif hong: t, g = 'hỏng', f"{', '.join(hong[:4])} (lần chạy {r})"
    elif i in R: t, g = ('hỏng' if b and 'HỎNG' in b[0] else 'có bản cũ'), b[0] if b else ''
    else: t, g = 'trong hàng', 'chưa chạy'
    dem[t] = dem.get(t, 0) + 1; print(f"{i:<10} {hang.get(i, ('-',))[0]:<10} {t:<11} {g}")
print(' · '.join(f'{k}: {v}' for k, v in dem.items()) or 'chưa có phim nào')
P
