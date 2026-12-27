"""Phim đã dựng xong → ba file giao hàng: phụ đề, thumbnail từ khung phim, JSON có chương và thời lượng thật.
  python hoan_tat.py dt-001 <thư mục phim đã xong> [--anh khung.jpg] [--trai|--phai]
Thư mục (đúng như cloud/lay_phim.sh tải về) cần: <mã>.mp4, <mã>.srt hoặc subtitles_vi.srt, film.json hoặc chapters.txt, thumb.jpg (hoặc --anh).
Kiểm hết rồi mới ghi; thiếu gì thì dừng và báo, không tự chế phụ đề. Không chép kịch bản hay MP4 vào repo."""
import glob, json, os, re, subprocess, sys
from du_lieu import SEO, TEN_CAM, ma
CO_DONG, TOC, KHE = 42, 20, .04      # ký tự mỗi dòng, ký tự mỗi giây, khe giữa hai câu (giây)

# ---------- phụ đề ----------
def giay(t): h, m, s = t.strip().replace(',', '.').split(':'); return int(h) * 3600 + int(m) * 60 + float(s)
def moc(s): n = round(s * 1000); return f'{n // 3600000:02d}:{n // 60000 % 60:02d}:{n // 1000 % 60:02d},{n % 1000:03d}'
def doc(t):
    R = []
    for k in re.split(r'\n\s*\n', t.replace('\r', '').lstrip('\ufeff').strip()):
        d = k.split('\n'); i = next((i for i, x in enumerate(d) if '-->' in x), None)
        if i is None: continue
        a, b = d[i].split('-->'); R.append([giay(a), giay(b.split()[0]), ' '.join(d[i + 1:])])
    return R
def sach(x):
    """bỏ chỉ dẫn diễn [cười], (thở dài), {…}, <i>, nhãn ♪"""
    x = re.sub(r'\[[^\]]*\]|\{[^}]*\}|<[^>]*>|\((?:cười|khóc|thở|thì thầm|hét|im lặng|nhỏ|to|run|ho|nấc|gằn)[^)]*\)|[♪#*_]', ' ', x); return re.sub(r'\s+([,.!?…;:])', r'\1', re.sub(r'\s+', ' ', x)).strip(' -–—') if re.search(r'\w', re.sub(r'\[[^\]]*\]', '', x)) else ''
def dong(x):
    """1–2 dòng ≤ 42 ký tự, cắt cân và ưu tiên sau dấu câu; None nếu không vừa"""
    if len(x) <= CO_DONG: return [x]
    t = x.split(); U = []
    for i in range(1, len(t)):
        a, b = ' '.join(t[:i]), ' '.join(t[i:])
        if max(len(a), len(b)) <= CO_DONG: U.append((abs(len(a) - len(b)) - (12 if a[-1] in ',.!?…;:' else 0), a, b))
    return list(min(U)[1:]) if U else None
def tach(x):
    """câu quá hai dòng → nhiều phụ đề, ưu tiên cắt ở dấu câu gần giữa"""
    if dong(x): return [x]
    t = x.split()
    if len(t) < 2: raise SystemExit(f'từ quá dài cho một dòng phụ đề: {x[:60]}')
    def diem(i): a = ' '.join(t[:i]); return abs(len(a) - len(x) / 2) - (len(x) * .3 if a[-1] in '.!?…' else len(x) * .2 if a[-1] in ',;:' else 0)
    i = min(range(1, len(t)), key=diem); return tach(' '.join(t[:i])) + tach(' '.join(t[i:]))
def phu_de(C, dai):
    R = []
    for a, b, x in sorted(C, key=lambda c: c[0]):
        x = sach(x)
        if not x: continue
        if a >= dai: raise SystemExit(f'phụ đề bắt đầu sau khi phim hết: {moc(a)} (phim {dai:.1f}s)')
        p = tach(x); n = sum(map(len, p)); b = max(b, a + .2); t = a
        for y in p: e = t + (b - a) * len(y) / n; R.append([t, e, y]); t = e
    i = 0
    while i < len(R) - 1:       # hai mẩu ngắn, nói liền nhau thì gộp
        (a, b, x), (c, d, y) = R[i], R[i + 1]; g = f'{x} {y}'
        if min(b - a, d - c) < .8 and c - b < .3 and dong(g) and len(g) / max(d - a, .1) <= TOC and x[-1] not in '.!?…': R[i] = [a, d, g]; del R[i + 1]
        else: i += 1
    for i, c in enumerate(R):   # không chồng; câu nhanh thì mượn khoảng lặng phía sau, rồi phía trước
        sau = R[i + 1][0] - KHE if i + 1 < len(R) else dai; truoc = R[i - 1][1] + KHE if i else 0; c[0] = max(c[0], truoc); can = max(1.0, len(c[2]) / (TOC - .5)); c[1] = min(max(c[1], c[0] + can), sau, dai)
        if c[1] - c[0] < can: c[0] = max(truoc, c[0] - .35, c[1] - can)
    hong = [f'{moc(a)} «{x[:40]}»' for a, b, x in R if b - a < .25]
    if hong: raise SystemExit('phụ đề bị ép dưới 0,25 giây, xem lại giờ gốc: ' + '; '.join(hong[:5]))
    return R
def viet_srt(R): return ''.join(f'{i}\n{moc(a)} --> {moc(b)}\n' + '\n'.join(dong(x)) + '\n\n' for i, (a, b, x) in enumerate(R, 1))

# ---------- chương ----------
def moc_chuong(s, dai): s = int(s); return f'{s // 3600}:{s // 60 % 60:02d}:{s % 60:02d}' if dai >= 3600 else f'{s // 60}:{s % 60:02d}'
def loc_chuong(U, dai):
    R = []
    for t, n in sorted(U):
        n = re.sub(r'\s+', ' ', re.sub(r'^\s*(?:chương|cảnh|hồi)?\s*\d+\s*[.:·\-–—]\s*', '', str(n), flags=re.I)).strip()
        if not n or t >= dai: continue
        if R and int(t) - R[-1][0] < 10: continue
        R.append([0 if not R else int(t), (n[0].upper() + n[1:])[:70]])
    while len(R) > 1 and dai - R[-1][0] < 10: R.pop()
    return R
def chuong(D, dai):
    f = f'{D}/film.json'; U = []
    if os.path.exists(f):
        F = json.load(open(f)); U = [(c['t0'], c.get('ten') or c.get('name')) for c in F.get('chapters', [])]
        if len(loc_chuong(U, dai)) < 3: U = [(s['t0'], 'Mở đầu' if s.get('intro') else s['name']) for s in F.get('scenes', []) if s.get('intro') or s.get('name')]
    elif os.path.exists(f'{D}/chapters.txt'):
        for l in open(f'{D}/chapters.txt'):
            if l.strip(): t, n = l.strip().split(' ', 1); p = [int(x) for x in t.split(':')]; U.append((sum(x * 60 ** i for i, x in enumerate(p[::-1])), n))
    R = loc_chuong(U, dai)
    if len(R) < 3: raise SystemExit(f'chỉ có {len(R)} chương ≥ 10 giây, YouTube cần ít nhất 3: thêm `chapters` cho film.json')
    return R
def mo_ta_moi(cu, khoi):
    k = re.sub(r'(?ms)^Chương:\n.*?(?=\n\n)', lambda _: 'Chương:\n' + khoi, cu, count=1)
    if khoi not in k: raise SystemExit('mô tả không có mục "Chương:" để điền')
    return k

def lam(k, D, anh=None, ben=None):
    import thumbnail
    J = f'{SEO}/{k}/{k}.json'; d = json.load(open(J)); mp4 = next((f for f in (f'{D}/{k}.mp4', *sorted(glob.glob(f'{D}/*.mp4'))) if os.path.exists(f)), None); srt = next((f for f in (f'{D}/{k}.srt', f'{D}/subtitles_vi.srt') if os.path.exists(f)), None); anh = anh or f'{D}/thumb.jpg'
    for t, f in (('MP4', mp4), ('phụ đề', srt), ('ảnh thumbnail', anh if os.path.exists(anh) else None)):
        if not f: raise SystemExit(f'{k}: thiếu {t} trong {D}')
    dai = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp4])); R = phu_de(doc(open(srt, encoding='utf-8').read()), dai)
    if not R: raise SystemExit(f'{k}: phụ đề rỗng')
    C = chuong(D, dai); d['description'] = mo_ta_moi(d['description'], '\n'.join(f'{moc_chuong(t, dai)} {n}' for t, n in C)); d['chapters'] = [dict(start=t, time=moc_chuong(t, dai), title=n) for t, n in C]; d['duration_seconds'] = round(dai, 2); d['status'] = 'hoan-tat'
    het = (viet_srt(R) + d['description']).lower(); lo = [x for x in TEN_CAM if x in het]
    if lo: raise SystemExit(f'{k}: lộ tên giọng máy trong phụ đề hoặc chương')
    if len(d['description']) > 5000: raise SystemExit(f"{k}: mô tả {len(d['description'])} ký tự, quá 5000")
    open(f'{SEO}/{k}/{k}.srt', 'w', encoding='utf-8').write(viet_srt(R)); json.dump(d, open(J, 'w'), ensure_ascii=False, indent=1); thumbnail.lam_phim(k, anh, ben)
    nhanh = [len(x) / (b - a) for a, b, x in R if len(x) / (b - a) > TOC + .05]; lech = '' if abs(dai / 60 - d['target_minutes']) <= d['target_minutes'] * .2 else f" · dài {dai / 60:.1f} phút, kế hoạch {d['target_minutes']}"
    print(f'{k}: {len(R)} phụ đề, {len(nhanh)} câu trên {TOC} ký tự/giây' + (f' (nhanh nhất {max(nhanh):.1f})' if nhanh else '') + f' · {len(C)} chương · {dai:.1f}s{lech} · thumbnail từ phim')
if __name__ == '__main__':
    a = sys.argv[1:]; anh = a[a.index('--anh') + 1] if '--anh' in a else None
    if len(a) < 2: raise SystemExit(__doc__)
    lam(ma(int(a[0].lower().replace('dt-', ''))), a[1], anh, 'trai' if '--trai' in a else 'phai' if '--phai' in a else None)
