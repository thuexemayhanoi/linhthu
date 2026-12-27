#!/usr/bin/env python3
"""bang_phan_canh.py <mã phim> [cảnh đầu-cảnh cuối] [--ra thư mục] [--cot 8] — mỗi khung hình của phim một ảnh nhỏ, xếp thành tờ để soát cả phim trước khi gửi máy dựng.
Cần film.json (compile.py --fake là đủ). Mỗi ảnh ghi: giây · số cảnh · người nói. Chạy hai trình duyệt song song."""
import json, os, subprocess, sys, concurrent.futures as cf
from PIL import Image, ImageDraw, ImageFont
a = sys.argv[1:]; opt = lambda k, d: a[a.index(k) + 1] if k in a else d
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = f'{K}/films/{a[0]}'; O = opt('--ra', f'/tmp/bang/{a[0]}'); COT = int(opt('--cot', 8)); LIB = os.environ.get('LIB') or os.path.expanduser('~/lemo-opuscar'); W, H = (288, 162) if COT > 6 else (384, 216)
J = json.load(open(f'{F}/film.json')); C = J['scenes']; S = J['shots']; os.makedirs(O, exist_ok=True)
r = next((x for x in a[1:] if x[0].isdigit() and a[a.index(x) - 1] not in ('--ra', '--cot')), None); lo, hi = (int(x) for x in (r.split('-') if '-' in r else (r, r))) if r else (0, len(C) - 1)
def canh(i):
    c = C[i]; L = [s for s in S if s['scene'] == i]
    if not L: return []
    a0, b0 = L[0]['t0'], L[-1]['t1']; T = [round((s['t0'] + s['t1']) / 2 - a0, 2) for s in L]; pre = f's{i:02d}_'
    p = subprocess.run(['node', f'{LIB}/core/render/still.mjs', F, *map(str, T), '--q', f'q=draft&from={a0}&to={b0}', '--size', f'768x432', '--prefix', pre, '--out', O], cwd=LIB, capture_output=True, text=True, env={**os.environ, 'LEMO_ANGLE': os.environ.get('LEMO_ANGLE', 'swiftshader')})
    if p.returncode: print(f'cảnh {i}: {p.stderr[-400:]}')
    e = [l for l in p.stderr.split('\n') if 'rror' in l or 'warn' in l.lower()][:2]; e and print(f'cảnh {i}:', *e)
    return [(s, f'{O}/{pre}{t}.jpg', i) for s, t in zip(L, T)]
with cf.ThreadPoolExecutor(2) as ex: R = [x for y in ex.map(canh, range(lo, hi + 1)) for x in y]
FT = ImageFont.truetype(next(p for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf') if os.path.exists(p)), 12); D = J['lines']; n = COT * 9
for k in range(0, len(R), n):
    T = R[k:k + n]; B = Image.new('RGB', (COT * W, -(-len(T) // COT) * (H + 18)))
    for q, (s, f, i) in enumerate(T):
        x, y = q % COT * W, q // COT * (H + 18); d = ImageDraw.Draw(B)
        if os.path.exists(f): B.paste(Image.open(f).convert('RGB').resize((W, H)), (x, y))
        l = next((l for l in D if l['at'] < s['t1'] - .05 and l['at'] + l['dur'] > s['t0'] + .05), None); d.text((x + 4, y + H + 1), f"{s['t0']:.0f}s c{i} {s.get('type', s.get('co', ''))} {(l or {}).get('who', '-')}: {((l or {}).get('text') or '')[:24]}", font=FT, fill=(235, 235, 235))
    B.save(f'{O}/to{k // n + 1}.jpg', quality=80); print(f'{O}/to{k // n + 1}.jpg', len(T), 'khung')
