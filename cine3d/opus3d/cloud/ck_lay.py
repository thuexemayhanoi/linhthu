#!/usr/bin/env python3
"""ck_lay.py <mã phim…> — chạy ở phiên làm việc: tải các gói của đường dựng công khai, mở bằng khoá riêng, nối hình với tiếng (không nén lại), kiểm.
Ra ~/.cine3d/phim/<mã>/: <mã>.mp4, <mã>.srt, thumb.jpg, khung/, bang.jpg, qa.json, tom_tat.txt, chapters.txt, film.json, bao_cao.json, kiem.txt
  ck_lay.py --tt [mã…]   xem phần nào xong, đang chạy, hỏng        --tu <thư mục>  lấy gói từ thư mục có sẵn (thử tại máy)
Khoá riêng: ~/.cine3d/ck_rieng.pem (đổi chỗ bằng CK_RIENG). Thư mục ra nằm ngoài repo."""
import io, json, os, re, shutil, subprocess, sys, tarfile, zipfile
REPO = os.environ.get('LT_REPO', 'thuexemayhanoi/linhthu'); NHA = os.path.expanduser('~/.cine3d'); KHOA = os.environ.get('CK_RIENG', f'{NHA}/ck_rieng.pem'); FPS = 24; os.umask(0o77)
def gh(*a, tho=False):
    for lan in range(4):
        r = subprocess.run(['gh', 'api', *a], capture_output=True)
        if r.returncode == 0: return r.stdout if tho else json.loads(r.stdout or b'null')
    sys.exit(f"gh api {a[0]}: {r.stderr.decode()[:300]}")
def goi(ma):   # {tên: id} của các gói còn hạn, bản mới nhất
    ra = {}
    for p in range(1, 12):
        A = gh(f'repos/{REPO}/actions/artifacts?per_page=100&page={p}')['artifacts']
        for a in A:
            if a['name'].startswith(f'ck-{ma}-') and not a['expired'] and a['name'] not in ra: ra[a['name']] = (a['id'], a['created_at'])
        if len(A) < 100: break
    return ra
def mo(z, dich):   # zip (k.enc + d.enc) → bung tar vào thư mục dich
    k = subprocess.run(['openssl', 'pkeyutl', '-decrypt', '-inkey', KHOA, '-pkeyopt', 'rsa_padding_mode:oaep', '-pkeyopt', 'rsa_oaep_md:sha256'], input=z.read('k.enc'), capture_output=True, check=True).stdout.decode()
    os.makedirs(dich, exist_ok=True); p = subprocess.Popen(['openssl', 'enc', '-d', '-aes-256-cbc', '-pbkdf2', '-iter', '10000', '-pass', 'env:LT_K'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, env={**os.environ, 'LT_K': k}); t = subprocess.Popen(['tar', '-xf', '-', '-C', dich], stdin=p.stdout); p.stdout.close()
    with z.open('d.enc') as f: shutil.copyfileobj(f, p.stdin, 1 << 20)
    p.stdin.close(); t.wait(); p.wait()
    if t.returncode or p.returncode: sys.exit('không mở được gói: khoá riêng không khớp hoặc gói hỏng')
def ff(*a, bao=False):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-y', *(['-v', 'error'] if not bao else []), *map(str, a)], capture_output=True, text=True); r.returncode and sys.exit(r.stderr[-2500:]); return r.stderr
probe = lambda f, *a: subprocess.run(['ffprobe', '-v', 'error', *a, '-of', 'csv=p=0', f], capture_output=True, text=True, check=True).stdout.strip()

def lay(ma, tu=''):
    A = {n[:-4]: (f'{tu}/{n}', '') for n in os.listdir(tu) if n.startswith(f'ck-{ma}-')} if tu else goi(ma)
    dan = sorted((v[1], n) for n, v in A.items() if n.endswith('-dan'))
    if not dan: print(f'✗ {ma}: chưa có phần tiếng'); return 1
    h = dan[-1][1].split('-')[-2]; P = {}
    for n in A:
        m = re.fullmatch(rf'ck-{ma}-{h}-(\d+x\d+)-p(\d+)v(\d+)', n); m and P.setdefault((m[1], int(m[3])), {}).setdefault(int(m[2]), n)
    du = [(k, v) for k, v in P.items() if len(v) == k[1]]
    if not du and '--ep' in sys.argv: du = sorted(P.items(), key=lambda q: -len(q[1]))[:1]   # thử nối dù thiếu gói: đủ đoạn là được
    if not du or f'ck-{ma}-{h}-tieng' not in A: print(f'✗ {ma}: ' + (', '.join(f'có {len(v)}/{k[1]} phần hình' for k, v in P.items()) or 'chưa có phần hình')); return 1
    T = f'{NHA}/ck/{ma}'; shutil.rmtree(T, ignore_errors=True); os.makedirs(T); O = f'{NHA}/phim/{ma}'
    def zip_(n):
        if tu: return zipfile.ZipFile(A[n][0])
        f = f'{T}/tai.zip'; open(f, 'wb').write(gh(f'repos/{REPO}/actions/artifacts/{A[n][0]}/zip', tho=True)); return zipfile.ZipFile(f)
    with tarfile.open(fileobj=io.BytesIO(zip_(f'ck-{ma}-{h}-dan').read('dan.tar.gz'))) as t: t.extractall(T, filter='data')
    mo(zip_(f'ck-{ma}-{h}-tieng'), T)
    for n in du[0][1].values(): mo(zip_(n), f'{T}/renders')
    J = json.load(open(f'{T}/renders/doan.json')); thieu = [j['id'] for j in J['jobs'] if not os.path.exists(f"{T}/renders/giao/{j['id']}.mp4")]
    if thieu: print(f'✗ {ma}: thiếu đoạn', *thieu); return 1
    can = sum(j['n'] for j in J['jobs']); giay = can / FPS; W, H = J['size'].split('x'); FILM = json.load(open(f'{T}/film.json')); shutil.rmtree(O, ignore_errors=True); os.makedirs(f'{O}/khung'); V = f'{O}/{ma}.mp4'
    open(f'{T}/noi.txt', 'w').write(''.join(f"file '{T}/renders/giao/{j['id']}.mp4'\nduration {j['n'] / FPS:.9f}\n" for j in J['jobs']))
    ff('-f', 'concat', '-safe', 0, '-i', f'{T}/noi.txt', '-i', f'{T}/out/am.m4a', '-map', '0:v', '-map', '1:a', '-c', 'copy', '-video_track_timescale', 24000, '-movflags', '+faststart', V)
    n = int(re.sub(r'\D', '', probe(V, '-select_streams', 'v:0', '-count_packets', '-show_entries', 'stream=nb_read_packets'))); d = {k: float(probe(V, '-select_streams', k, '-show_entries', 'stream=duration').split(',')[0]) for k in ('v:0', 'a:0')}
    e = ff('-i', V, '-map', '0:a', '-af', 'ebur128=peak=true:framelog=quiet', '-f', 'null', '-', bao=True); lufs = float(re.findall(r'I:\s+(-?[\d.]+|-inf) LUFS', e)[-1]); tp = float(re.findall(r'Peak:\s+(-?[\d.]+|-inf) dBFS', e)[-1])
    e = ff('-i', V, '-an', '-vf', 'scale=320:-2:flags=fast_bilinear,blackdetect=d=1.2:pix_th=0.06,freezedetect=n=0.0003:d=5', '-f', 'null', '-', bao=True); den = [[float(a), float(b)] for a, b in re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', e)]
    dung = [[float(a), float(b)] for a, b in zip(re.findall(r'freeze_start: ([\d.]+)', e), re.findall(r'freeze_duration: ([\d.]+)', e))]; giai = int(re.findall(r'frame=\s*(\d+)', e)[-1]) if 'frame=' in e else n
    Q = {'ma': ma, 'dau': h, 'khung_can': can, 'phut': round(giay / 60, 2), 'khung': n, 'giai_ma': giai, 'giay_hinh': d['v:0'], 'giay_tieng': d['a:0'], 'lufs': lufs, 'dinh_dbtp': tp, 'mb': round(os.path.getsize(V) / 1e6, 1), 'co': probe(V, '-select_streams', 'v:0', '-show_entries', 'stream=width,height'), 'den': den, 'dung_hinh': dung}
    Q['hong'] = [t for t, c in (('số khung', n != can or giai != can), ('lỗi giải mã', 'error' in e.lower() and 'Error' in e), ('độ dài hình', abs(d['v:0'] - giay) > .1), ('độ dài tiếng', abs(d['a:0'] - giay) > .3), ('khổ hình', Q['co'] != f'{W},{H}'), ('độ to', not -15.5 <= lufs <= -12.5), ('đỉnh tiếng', tp > -.5), ('quá 390 MB', Q['mb'] > 392)) if c]
    Q['can_xem'] = [t for t, c in (('đoạn đen', any(b - a > 3 for a, b in den)), ('đứng hình', sum(x for _, x in dung) > max(20, giay * .03))) if c]; Q['ket_qua'] = 'HỎNG' if Q['hong'] else 'CẦN XEM' if Q['can_xem'] else 'ĐẠT'; json.dump(Q, open(f'{O}/qa.json', 'w'), ensure_ascii=False, indent=1)
    S = [s for s in FILM['shots'] if not s.get('intro')] or FILM['shots']
    for i in range(8): s = S[round(i * (len(S) - 1) / 7)]; ff('-ss', f"{(s['t0'] + s['t1']) / 2:.3f}", '-i', V, '-frames:v', 1, '-q:v', 2, f'{O}/khung/{i + 1}.jpg')
    for i in range(30): ff('-ss', f'{giay * (i + .5) / 30:.2f}', '-i', V, '-frames:v', 1, '-vf', 'scale=426:-2', f'{T}/b{i:02d}.jpg')
    ff('-i', f'{T}/b%02d.jpg', '-vf', 'tile=6x5', '-frames:v', 1, '-q:v', 3, f'{O}/bang.jpg')
    for a, b in (('subtitles_vi.srt', f'{ma}.srt'), ('chapters.txt',) * 2, ('film.json',) * 2, ('film.txt',) * 2, ('segs.json',) * 2, ('voice/bao_cao.json', 'bao_cao.json'), ('renders/anh/thumb.jpg', 'thumb.jpg'), ('renders/anh/kiem.txt', 'kiem.txt')):
        if os.path.exists(f'{T}/{a}'): shutil.copy(f'{T}/{a}', f'{O}/{b}')
    t = f"{Q['ket_qua']} · {Q['phut']} phút · {n}/{can} khung · {W}x{H} · {lufs} LUFS · đỉnh {tp} dB · đen {len(den)} · đứng hình {len(dung)} · {Q['mb']:.0f} MB" + (' · lỗi: ' + ', '.join(Q['hong']) if Q['hong'] else '') + (' · xem lại: ' + ', '.join(Q['can_xem']) if Q['can_xem'] else '')
    open(f'{O}/tom_tat.txt', 'w').write(t + '\n'); print(f'✓ {ma} → {O} · {t}'); return 0

def tt(ma):
    for r in gh(f'repos/{REPO}/actions/workflows/linhthu-cong-khai.yml/runs?per_page=40')['workflow_runs']:
        J = [j for p in range(1, 6) for j in gh(f"repos/{REPO}/actions/runs/{r['id']}/jobs?per_page=100&page={p}")['jobs']] if r['status'] != 'completed' or r['conclusion'] != 'success' or r is None else []
        print(f"— lần {r['id']} · {r['created_at'][5:16]} · {r['status']} {r['conclusion'] or ''}"); B = {}
        for j in J:
            a, _, b = j['name'].partition(' / '); B.setdefault(a, []).append((b or a, j['conclusion'] or j['status']))
        for a, v in B.items():
            if a == 'ke-hoach' or ma and a not in ma: continue
            t = next((x for n, x in v if n == 'tiếng'), '-'); d = [x for n, x in v if n.startswith('dựng')]; print(f"  {a}: tiếng {t} · hình {sum(x == 'success' for x in d)}/{len(d)} xong, {sum(x == 'in_progress' for x in d)} đang chạy, {sum(x == 'failure' for x in d)} hỏng")

if __name__ == '__main__':
    a = sys.argv[1:]; tu = a.pop(a.index('--tu') + 1) if '--tu' in a else ''; ids = [x.lower() for x in a if not x.startswith('--')]
    if '--tt' in a: tt(ids)
    elif not ids: sys.exit(__doc__)
    else: sys.exit(max(lay(i, tu) for i in ids))
