"""Đối chiếu SEO với kịch bản thật (cine3d/opus3d/films/<mã>/film.txt, không commit) rồi sửa _chu.json và JSON của phim lệch.
  python doi_chieu.py            # phim chưa đối chiếu    python doi_chieu.py 1 12      # làm lại vài phim
  python doi_chieu.py --lap      # áp kết quả đã có, không gọi API      --do: chỉ đếm độ dài lời
Kết quả chi tiết (có thể lộ kết phim) nằm ngoài repo, ở $DOI_CHIEU hoặc ~/.cache/linhthu-doi-chieu. Màn hình chỉ in tên trường."""
import json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
import tao_json as tj
from du_lieu import GOC, NHAN_NGUON, ma
RA = os.environ.get('DOI_CHIEU') or os.path.expanduser('~/.cache/linhthu-doi-chieu'); BUOC, TRAN, TRAN_CHUNG = 'seo-doi-chieu', 4.0, 85.0
TRUONG = ('title', 'title_alternatives', 'mo_dau', 'tom_tat', 'co_van', 'hu_cau', 'pinned_comment', 'secondary_keywords', 'long_tail_keywords', 'tags', 'hashtags', 'thumbnail_text')
KY_THUAT = re.compile(r'^(@|!|~|p |fx |sfx |#(?!#)|\s*$)')
def loi_phim(k):
    """chỉ giữ phần người xem nghe và thấy tên: tiêu đề, chương (kèm số dòng), bối cảnh, lời kể, lời thoại"""
    R, dau = [], True
    for n, l in enumerate(open(f'{GOC}/cine3d/opus3d/films/{k}/film.txt', encoding='utf-8'), 1):
        l = l.rstrip()
        if l.startswith('## '): dau = False; R.append(f'## [dòng {n}] {l[3:]}'); continue
        if dau:
            if l.startswith('title:'): R.append(l)
            elif l.count('|') >= 3: v = l.split('|'); R.append(f'vai: {v[0].strip().upper()} = {v[3].strip()}')
            continue
        if KY_THUAT.match(l): continue
        if l.startswith('== '): R.append('== ' + l[3:].split('|')[0].strip()); continue
        m = re.match(r'^([A-ZĐ0-9_]+)([^:]*): (.*)', l); R.append(f'{m[1]}: {m[3]}' if m else l)
    return '\n'.join(R)
def gon(k):
    """phim dài: giữ trọn phần đầu và phần kết, đoạn giữa chỉ còn tên chương, bối cảnh và lời kể (đỡ tiền)"""
    t = loi_phim(k).split('\n'); tong = sum(map(len, t)); R, n = [], 0
    if tong < 11500: return '\n'.join(t)
    for l in t:
        n += len(l)
        if n < 5500 or n > tong - 3300 or l.startswith(('##', '==', 'N:')): R.append(l)
    return '(Đoạn giữa đã lược lời thoại, chỉ còn lời kể.)\n' + '\n'.join(R)
HE = tj.HE + """

Việc lần này: phim đã có kịch bản. Bạn đối chiếu phần SEO viết trước đó với kịch bản và chỉ sửa chỗ sai. Kịch bản là chuẩn."""
def yeu_cau(i, x, sua=''):
    f = tj.F[i]; hien = {t: x[t] for t in TRUONG if t != 'thumbnail_text'} | {'thumbnail_text': tj_chu(i, x), 'nguon': nguon_hien(i, x)}
    return f"""Phim {f['id']}, từ khóa chính (giữ nguyên): {f['tu_khoa']}
Ghi chú nguồn đã có của kênh: {f['su_that'] or 'truyện nguyên bản của kênh'}

SEO HIỆN TẠI:
{json.dumps(hien, ensure_ascii=False, indent=1)}

KỊCH BẢN (N là lời kể, còn lại là lời thoại; tên gọi thật của vai nằm ở các dòng "vai:"):
<kich_ban>
{gon(ma(i))}
</kich_ban>

Xét từng trường của SEO:
1. Điều SEO nói mà phim không có, sai nhân vật (nghề, giới tính, số người), sai nơi chốn, sai sự việc, sai trình tự.
2. Lộ bước ngoặt hoặc kết: danh tính thật, ai là thủ phạm, bí mật được lật, ai sống ai chết, việc giải quyết ra sao. Chỉ được kể tình huống mở trong khoảng một phần ba đầu phim.
3. Nguồn: co_van chỉ nêu điều sách ghi mà kịch bản cũng nêu hoặc ghi chú nguồn đã có xác nhận; tên sách phải khớp tên kịch bản nêu. Điều phim tự thêm thì để ở hu_cau. hu_cau phải kể đúng những phần hư cấu của phim này (nhân vật, nơi chốn, sự việc mở đầu), không lộ kết.
4. Câu hỏi trong pinned_comment phải khớp tình huống có trong phim, không lộ kết.
Phần nào đúng thì GIỮ NGUYÊN và đừng đưa vào "sua". Tiêu đề, từ khóa và chữ thumbnail chỉ đổi khi sai hoặc lộ. Không chép nguyên câu nào của kịch bản, hãy diễn đạt lại.

Trả về DUY NHẤT một đối tượng JSON:
- "lech": mảng {{"truong", "loai": "sai" | "lo" | "nguon", "ly_do": dưới 12 từ}}, mỗi trường một phần tử, rỗng nếu khớp hết
- "sua": đối tượng chỉ gồm các trường cần đổi, giá trị mới trọn vẹn, cùng kiểu dữ liệu với trường cũ. Ràng buộc: title và mỗi title_alternatives tối đa 70 ký tự, title có nguyên cụm từ khóa chính trong 45 ký tự đầu; mo_dau 2 câu, câu 1 dưới 140 ký tự có nguyên cụm từ khóa chính, câu 2 dưới 160 ký tự; tom_tat 2–4 câu; co_van 1–3 câu; hu_cau 1–2 câu; pinned_comment 1–2 câu, chị Thu Hà xưng "mình"; thumbnail_text là MỘT chuỗi 2–4 từ, tối đa 18 ký tự.
- "nguon": mảng tên nguồn phim dựa vào, viết như người xem tra được (ví dụ "Sơn Hải Kinh, Nam Sơn Kinh"), theo tên kịch bản nêu; truyện nguyên bản thì mảng rỗng
- "chuong_lo": mảng {{"dong": số dòng, "ly_do": dưới 15 từ}} cho tên chương (##) mà chỉ đọc tên thôi đã biết kết hoặc bước ngoặt; tên gợi mở mà không nói rõ thì bỏ qua{sua}"""
def tj_chu(i, x):
    d = json.load(open(f'{tj.SEO}/{ma(i)}/{ma(i)}.json')); return d['thumbnail_text']
def nguon_hien(i, x): return x['nguon'] if 'nguon' in x else [] if tj.F[i]['nguon'] == 'OR' else [NHAN_NGUON[tj.F[i]['nguon']]]
def ghep(i, x, r):
    y = dict(x); cu = tj_chu(i, x)
    r['sua'] = {t: v for t, v in r['sua'].items() if t in TRUONG}
    for t, v in r['sua'].items():
        if t == 'thumbnail_text': y[t] = [v if a == cu else a for a in x[t]] if cu in x[t] else [v] + x[t][1:]
        else:
            if type(v) is not type(x[t]): raise ValueError(f'sai kiểu {t}')
            y[t] = v
    y['nguon'] = [str(n) for n in r['nguon']]; return y
def chep(i, y):
    """cụm ≥ 9 từ trùng nguyên văn lời phim"""
    w = lambda s: re.findall(r'\w+', s.lower()); K = w('\n'.join(l.split(': ', 1)[-1] for l in loi_phim(ma(i)).split('\n') if not l.startswith(('##', '==', 'vai', 'title')))); G = {tuple(K[a:a + 9]) for a in range(len(K) - 8)}; ra = []
    for t in ('title', 'title_alternatives', 'mo_dau', 'tom_tat', 'hu_cau', 'pinned_comment'):
        for s in ([y[t]] if isinstance(y[t], str) else y[t]):
            v = w(s); ra += [t] * any(tuple(v[a:a + 9]) in G for a in range(len(v) - 8))
    return ra
CHI = [int(x) for x in sys.argv[1:] if x.isdigit()]
def mot(i, C):
    from claude import da_tieu, goi
    k = ma(i); sua, r = '', None
    if not CHI and os.path.exists(f'{RA}/{k}.json'): return
    for lan in range(3):
        if da_tieu()[0] > TRAN_CHUNG - .5: print('DỪNG: tổng phiên gần', TRAN_CHUNG, 'USD'); return
        try: t = goi(BUOC, k, yeu_cau(i, C[k], sua), system=HE, max_tokens=9000, effort='low', tran=(BUOC, TRAN)); r = json.loads(t[t.index('{'):t.rindex('}') + 1]); y = ghep(i, C[k], r)
        except (ValueError, KeyError, TypeError, RuntimeError) as e: print(k, 'đọc hỏng', repr(e)[:120]); continue
        E = tj.loi(i, y) + [f'{t} chép nguyên văn kịch bản, hãy diễn đạt lại' for t in chep(i, y)]
        json.dump(r | {'con_loi': E}, open(f'{RA}/{k}.json', 'w'), ensure_ascii=False, indent=1)
        if not E: break
        sua = '\n\nBản sửa trước còn lỗi: ' + '; '.join(E) + '\nBản sửa trước: ' + json.dumps(r['sua'], ensure_ascii=False)
    if r is None or not os.path.exists(f'{RA}/{k}.json'): print(k, 'CHƯA XONG'); return
    print(k, 'đổi:', ', '.join(r['sua']) or 'không', '· còn lỗi: ' + '; '.join(E) if E else '', flush=True)
def ap():
    """ghép kết quả vào _chu.json (bản gốc giữ ở RA/_chu_goc.json) rồi lắp JSON"""
    G = f'{RA}/_chu_goc.json'; C = json.load(open(tj.CHU))
    if not os.path.exists(G): json.dump(C, open(G, 'w'), ensure_ascii=False)
    goc = json.load(open(G)); chu = []
    for i in tj.F:
        k = ma(i); f = f'{RA}/{k}.json'
        if not os.path.exists(f): continue
        r = json.load(open(f)); C[k] = ghep(i, goc[k], r)
        if 'thumbnail_text' in r['sua']:
            p = f'{tj.SEO}/{k}/{k}.json'; d = json.load(open(p)); d['thumbnail_text'] = r['sua']['thumbnail_text']; json.dump(d, open(p, 'w'), ensure_ascii=False, indent=1); chu.append(k)
    json.dump(C, open(tj.CHU, 'w'), ensure_ascii=False, indent=1); tj.lap(); print('cần dựng lại thumbnail:', ' '.join(chu) or 'không')
if __name__ == '__main__':
    os.makedirs(RA, exist_ok=True); a = sys.argv[1:]; C = json.load(open(f'{RA}/_chu_goc.json' if os.path.exists(f'{RA}/_chu_goc.json') else tj.CHU))
    if '--do' in a: L = {ma(i): len(loi_phim(ma(i))) for i in tj.F}; print(sum(L.values()), max(L.values())); print(loi_phim('dt-001')[:900]); sys.exit()
    if '--lap' not in a:
        ids = [int(x) for x in a if x.isdigit()] or sorted((i for i in tj.F if not os.path.exists(f'{RA}/{ma(i)}.json')), key=lambda i: len(gon(ma(i))))
        with ThreadPoolExecutor(2) as P: list(P.map(lambda i: mot(i, C), ids))
    else: ap()
