"""Kiểm cả bộ SEO: python kiem_seo.py [mã phim…] [--het]   (--het: bắt buộc đủ 55 phim đã hoàn tất). Thoát 1 nếu có lỗi."""
import json, os, re, sys, unicodedata
from PIL import Image
from du_lieu import SEO, TEN_CAM, ma, phim
from hoan_tat import CO_DONG, TOC, doc
from tao_json import CHUONG
CAN = dict(id=str, film=str, channel=str, owner=str, status=str, title=str, title_alternatives=list, description=str, primary_keyword=str, secondary_keywords=list, long_tail_keywords=list, tags=list, hashtags=list, thumbnail_text=str, category=dict, language=str, target_minutes=(int, float), playlist=str, end_screen=list, pinned_comment=str, chapters=list, sources=list, files=dict)
gon = lambda s: re.sub(r'\W+', ' ', unicodedata.normalize('NFC', s).lower()).strip()
def dai_tag(T): return sum(len(t) + (2 if ' ' in t else 0) for t in T) + len(T) - 1   # YouTube tính thêm ngoặc kép cho tag có dấu cách
def srt(f, dai):
    E, W_ = [], []; t = open(f, encoding='utf-8').read(); C = doc(t); truoc = 0
    if not C: return ['SRT rỗng'], []
    so = [int(x) for x in re.findall(r'(?m)^(\d+)\n\d\d:', t)]
    if so != list(range(1, len(C) + 1)): E.append('SRT đánh số sai')
    for k in t.strip().split('\n\n'):
        d = k.split('\n')[2:]
        if not 1 <= len(d) <= 2 or max(map(len, d), default=99) > CO_DONG: E.append(f'SRT dòng dài hoặc quá 2 dòng: {d[:1]}')
    nhanh = 0
    for a, b, x in C:
        if a < truoc - .0005: E.append(f'SRT chồng giờ ở {a:.2f}s')
        if b <= a: E.append(f'SRT giờ ngược ở {a:.2f}s')
        if dai and b > dai + .05: E.append(f'SRT quá độ dài phim: {b:.2f}s')
        if re.search(r'[\[\]{}<>]', x): E.append(f'SRT còn chỉ dẫn diễn: {x[:30]}')
        nhanh += b > a and len(x) / (b - a) > TOC + .1; truoc = b
    if nhanh: W_.append(f'{nhanh}/{len(C)} câu >{TOC} kt/s')
    return E, W_
def mot(k, F):
    p = f'{SEO}/{k}/{k}'; E, W_ = [], []
    if not os.path.exists(p + '.json'): return None, ['thiếu JSON'], []
    d = json.load(open(p + '.json')); E += [f'thiếu/sai kiểu {x}' for x, t in CAN.items() if not isinstance(d.get(x), t)]
    if E: return d, E, W_
    kw, t, m = d['primary_keyword'], d['title'], d['description']
    if d['id'].lower() != k: E.append('id lệch thư mục')
    if len(t) > 100: E.append('tiêu đề >100')
    elif len(t) > 70: W_.append(f'tiêu đề {len(t)} ký tự')
    if gon(kw) not in gon(t) and not set(gon(kw).split()) <= set(gon(t).split()): E.append('tiêu đề thiếu từ khóa chính')
    elif gon(t).find(gon(kw)) > 25: W_.append('từ khóa chính đứng xa đầu tiêu đề')
    if len(d['title_alternatives']) != 2 or any(len(x) > 100 for x in d['title_alternatives']): E.append('cần 2 tiêu đề dự phòng ≤100')
    if len(m) > 5000: E.append('mô tả >5000')
    if gon(kw) not in gon(' '.join(m.split('\n')[:2])): E.append('2 dòng đầu mô tả thiếu từ khóa chính')
    if 'Giọng đọc được tạo bằng AI' not in m: E.append('mô tả thiếu dòng báo giọng AI')
    if 'Phần kênh sáng tác:' not in m: E.append('mô tả không tách phần sáng tác')
    if dai_tag(d['tags']) > 500: E.append(f"tags {dai_tag(d['tags'])}>500")
    if len({gon(x) for x in d['tags']}) != len(d['tags']): E.append('tags lặp')
    if not 3 <= len(d['hashtags']) <= 5 or any(not re.fullmatch(r'#\w+', h) or h not in m for h in d['hashtags']): E.append('hashtag sai')
    if not 2 <= len(d['thumbnail_text'].split()) <= 5: E.append('chữ thumbnail phải 2–5 từ')
    if d['target_minutes'] != F['phut'] or d['playlist'] != F['mua']: E.append('phút hoặc mùa lệch Matrix')
    if any(e['id'].lower() == k or not re.fullmatch(r'DT-0[0-5]\d', e['id']) for e in d['end_screen']) or not d['end_screen']: E.append('màn hình kết sai')
    if d.get('ai_voice') is not True: E.append('thiếu ai_voice')
    het = json.dumps(d, ensure_ascii=False).lower(); E += ['LỘ tên giọng máy'] * any(x in het for x in TEN_CAM)
    if os.path.exists(p + '.jpg'):
        im = Image.open(p + '.jpg'); 
        if im.format != 'JPEG' or im.size != (1280, 720): E.append(f'ảnh {im.format} {im.size}')
        if os.path.getsize(p + '.jpg') >= 2_000_000: E.append('ảnh ≥2 MB')
    else: E.append('thiếu JPG')
    if d.get('thumb_nguon') not in ('tam', 'phim'): E.append('thumb_nguon sai')
    co, xong = os.path.exists(p + '.srt'), d['status'] == 'hoan-tat'
    if xong:
        if not co: E.append('hoàn tất mà thiếu SRT')
        if d.get('thumb_nguon') != 'phim': E.append('hoàn tất mà ảnh còn tạm')
        c = [x['start'] for x in d['chapters']]; D = d.get('duration_seconds') or 0
        if len(c) < 3 or c[0] != 0 or any(b - a < 10 for a, b in zip(c, c[1:] + [D])): E.append('chương sai luật YouTube')
        if any(f"{x['time']} {x['title']}" not in m for x in d['chapters']) or CHUONG in m: E.append('mô tả chưa có chương thật')
    elif co: E.append('có SRT khi phim chưa hoàn tất')
    elif CHUONG not in m or d['chapters']: E.append('chương có trước khi phim xong')
    if co: e, w = srt(p + '.srt', d.get('duration_seconds')); E += e[:4]; W_ += w
    return d, E, W_
def main(a):
    F = phim(); ids = [int(x.lower().replace('dt-', '')) for x in a if not x.startswith('--')] or list(F); R = {i: mot(ma(i), F[i]) for i in F}; trung = {}
    for t, lay in (('từ khóa chính', lambda d: [d['primary_keyword']]), ('tiêu đề', lambda d: [d['title']]), ('chữ thumbnail', lambda d: [d['thumbnail_text']]), ('mở đầu mô tả', lambda d: [d['description'].split('\n')[0]])):
        for i, (d, e, _) in R.items():
            if not d or any('thiếu/sai kiểu' in x for x in e): continue
            for x in lay(d): trung.setdefault((t, gon(x)), []).append(i)
    for (t, x), n in trung.items():
        if len(n) > 1: [R[i][1].append(f'{t} trùng {[ma(j) for j in n if j != i]}') for i in n]
    khoa = {gon(d['primary_keyword']): i for i, (d, _, _) in R.items() if d and 'primary_keyword' in d}
    for i, (d, e, _) in R.items():
        for s in (d or {}).get('secondary_keywords', []):
            if khoa.get(gon(s), i) != i: e.append(f'từ khóa phụ «{s}» là từ khóa chính của {ma(khoa[gon(s)])}')
    if '--het' in a: [R[i][1].append('chưa hoàn tất') for i in ids if R[i][0] and R[i][0].get('status') != 'hoan-tat']
    print('mã      TĐ  mô tả tags ảnh   KB  SRT chương trạng thái  kết quả'); hong = 0
    for i in ids:
        d, e, w = R[i]; k = ma(i); p = f'{SEO}/{k}/{k}'; d = d or {}; hong += bool(e)
        print(f"{k} {len(d.get('title', '')):4d} {len(d.get('description', '')):6d} {dai_tag(d['tags']) if d.get('tags') else 0:4d} {d.get('thumb_nguon') or '-':4s} {os.path.getsize(p + '.jpg') // 1024 if os.path.exists(p + '.jpg') else 0:4d}  {'có ' if os.path.exists(p + '.srt') else '-  '} {len(d.get('chapters', [])):4d}   {d.get('status', '-'):10s} {'LỖI: ' + '; '.join(e) if e else 'ĐẠT'}{'  (' + '; '.join(w) + ')' if w else ''}")
    D = [R[i][0] or {} for i in ids]; print(f"\n{len(ids)} phim: {len(ids) - hong} đạt, {hong} lỗi · ảnh tạm {sum(d.get('thumb_nguon') == 'tam' for d in D)}, ảnh từ phim {sum(d.get('thumb_nguon') == 'phim' for d in D)} · hoàn tất {sum(d.get('status') == 'hoan-tat' for d in D)}"); return hong
if __name__ == '__main__': sys.exit(1 if main(sys.argv[1:]) else 0)
