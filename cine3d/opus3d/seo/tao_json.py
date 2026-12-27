"""Viết SEO cho 55 phim → seo/dt-0XX/dt-0XX.json. Gọi Claude chỉ qua ledger/claude.py.
  python tao_json.py                 mọi phim chưa có JSON (5 phim một lượt, 2 lượt song song)
  python tao_json.py 1 12 27         viết lại các phim này
  python tao_json.py --lap           lắp lại JSON từ seo/_chu.json, không gọi API"""
import json, os, re, sys, threading
from concurrent.futures import ThreadPoolExecutor
from du_lieu import *
sys.path.insert(0, f'{KENH}/ledger')
BUOC, TRAN = 'seo-youtube', 8.0          # trần riêng của việc này, USD
CHU = f'{SEO}/_chu.json'; KH = threading.Lock(); F = phim()
CHUONG = '(Mốc chương được điền khi phim hoàn tất)'
MUC = {'Dị thú Sơn Hải Kinh': '#SonHaiKinh', 'Rồng và thủy quái': '#RongTrungHoa', 'Thần thú và linh vật': '#ThanThu', 'Hung thú và yêu quái': '#YeuQuai', 'Truyện kỳ ảo nguyên bản': '#TruyenKyAo', '12 con giáp': '#12ConGiap', 'Liêu Trai': '#LieuTrai', 'Tây Du Ký': '#TayDuKy', 'Cõi Âm': '#CoiAm'}
HE = """Bạn là biên tập SEO YouTube cho kênh tiếng Việt "Chuyện Linh Thú" của chị Thu Hà: phim hoạt hình 3D đen trắng 12–40 phút kể thần thoại Trung Hoa và truyện kỳ ảo. Giọng văn trầm, bí ẩn, cụ thể, nhiều hình ảnh; câu ngắn, tự nhiên như người Việt viết.

Luật bắt buộc:
- Chi tiết "sách cổ ghi" chỉ lấy trong trường su_that. Không thêm trích dẫn, tên sách, số quyển, năm, số liệu hay lời nhận định nào ngoài đó. su_that rỗng nghĩa là truyện do kênh sáng tác hoàn toàn, nói thẳng như vậy.
- Tách rõ phần sách cổ ghi và phần kênh sáng tác. Với phim "Chuyển thể tích cổ", phần sáng tác là cách dựng, góc nhìn và chi tiết thêm.
- Không tiết lộ kết cục, lời giải bí ẩn, hay thân phận thật của nhân vật. Không nói trước cảnh cuối. mo_dau, huong và canh_dinh chỉ để bạn hiểu phim; phần nào nghe như lời giải thì không được đưa ra.
- Không giật tít sai sự thật: không "thật 100%", "rùng mình", "không thể tin nổi", "sự thật kinh hoàng", không viết hoa cả câu, không dấu chấm than, không emoji.
- Không nói tới lượt xem, thứ hạng, giải thưởng. Không nêu tên giọng đọc. Không nhắc thương hiệu phim, game hay hoạt hình khác.
- Không dùng dấu gạch ngang dài (—) và các chữ sáo như "khám phá", "hành trình", "đắm chìm", "hãy cùng".
- goi_y_youtube là cụm người Việt đang gõ thật trên YouTube. Chỉ dùng cụm đúng nội dung phim; bỏ cụm nói về game, truyện dịch, bài hát, người khác."""
def yeu_cau(ids, sua=''):
    G = json.load(open(f'{SEO}/goi_y_youtube.json'))['phim']
    ds = [{k: F[i][k] for k in ('id', 'mua', 'ten', 'phut', 'linh_thu', 'hinh_thuc', 'mo_dau', 'huong', 'canh_dinh', 'tu_khoa', 'su_that')} | {'goi_y_youtube': G[ma(i)]['goi_y'][:14]} for i in ids]
    muc = '\n'.join(f"{f['id']} | {f['mua']} | {f['ten']} | từ khóa chính: {f['tu_khoa']}" for f in F.values())
    return f"""Danh mục cả 55 phim (để chọn phim liên quan và tránh trùng từ khóa):
{muc}

Viết SEO cho các phim sau:
{json.dumps(ds, ensure_ascii=False, indent=1)}

Trả về DUY NHẤT một mảng JSON, mỗi phần tử có đúng các khóa:
- "id"
- "title": tối đa 70 ký tự, đặt nguyên cụm tu_khoa (viết hoa đúng tên riêng) trong 45 ký tự đầu, gợi tò mò bằng một chi tiết có thật trong phim. Tên quá chung như "Tranh", "Bác" thì kèm chữ "Sơn Hải Kinh" hoặc "dị thú".
- "title_alternatives": 2 tiêu đề khác hẳn góc, mỗi cái tối đa 70 ký tự, vẫn có tên linh thú hoặc ý chính.
- "mo_dau": mảng 2 câu. Câu 1 dưới 140 ký tự, có nguyên cụm tu_khoa, là móc câu. Câu 2 dưới 160 ký tự, nói phim kể gì.
- "tom_tat": 2–4 câu, tình huống mở và câu hỏi của phim, không lộ kết.
- "co_van": 1–3 câu về điều sách cổ hoặc dân gian ghi, chỉ từ su_that. su_that rỗng thì viết một câu nói đây là truyện kênh tự sáng tác, không lấy từ sách cổ nào.
- "hu_cau": 1–2 câu nói phần nào là sáng tác của kênh.
- "secondary_keywords": 4–6 cụm (tên gọi khác, tên Hán Việt, cách viết khác, chủ đề gần) khác tu_khoa và không trùng từ khóa chính của phim nào khác.
- "long_tail_keywords": 4–6 cụm dài như người ta gõ thật ("... là con gì", "... trong sơn hải kinh").
- "tags": 10–15 thẻ chữ thường, tổng cả dấu phẩy dưới 430 ký tự, thẻ đầu là tu_khoa.
- "hashtags": 2 thẻ riêng của phim, dạng #VietLienKhongDau (kênh tự thêm thẻ kênh và thẻ mùa).
- "thumbnail_text": 3 lựa chọn, mỗi cái 2–4 từ, tối đa 18 ký tự kể cả dấu cách, tiếng Việt có dấu, viết thường (máy tự viết hoa), KHÔNG lặp tiêu đề, gợi hình hoặc gợi hỏi, đúng với phim. Ví dụ kiểu tốt: "ai đang khóc?", "đừng thắp đèn".
- "end_screen": 2 id phim liên quan nhất, ưu tiên cùng chủ đề, không phải chính nó.
- "pinned_comment": 1–2 câu của chị Thu Hà (xưng "mình"), một câu hỏi cụ thể mời bình luận, không lộ kết.{sua}"""
def lay(t):
    a = json.loads(t[t.index('['):t.rindex(']') + 1]); return {int(x['id'][3:]): x for x in a}
def loi(i, x):
    E = []; k = F[i]['tu_khoa']; t = json.dumps(x, ensure_ascii=False).lower()
    for c in TEN_CAM + ['—', 'rùng mình', '100%']:
        if c in t: E.append(f'có "{c}"')
    if len(x['title']) > 70: E.append(f"title dài {len(x['title'])}")
    if k not in x['title'].lower()[:len(k) + 45]: E.append(f'title thiếu nguyên cụm "{k}" ở đầu')
    if len(x['title_alternatives']) != 2 or any(len(a) > 70 for a in x['title_alternatives']): E.append('title_alternatives phải đúng 2, mỗi cái ≤70 ký tự')
    if len(x['mo_dau']) != 2 or k not in x['mo_dau'][0].lower() or len(x['mo_dau'][0]) > 150 or len(x['mo_dau'][1]) > 170: E.append('mo_dau sai độ dài hoặc câu 1 thiếu từ khóa')
    if len(', '.join(x['tags'])) > 460: E.append('tags quá dài')
    if any(len(a) > 18 or not 2 <= len(a.split()) <= 5 for a in x['thumbnail_text']): E.append('thumbnail_text phải 2–5 từ, ≤18 ký tự')
    if any(not re.fullmatch(r'#[A-Za-z0-9]+', h) for h in x['hashtags']): E.append('hashtags phải không dấu')
    khac = {f['tu_khoa'] for j, f in F.items() if j != i}
    if khac & {s.lower() for s in x['secondary_keywords']}: E.append(f"secondary_keywords trùng từ khóa chính của phim khác: {khac & {s.lower() for s in x['secondary_keywords']}}")
    if any(int(e[3:]) == i or int(e[3:]) not in F for e in x['end_screen']): E.append('end_screen sai')
    return E
def tieu():
    from claude import tien, SO
    return sum(tien(x) for x in map(json.loads, open(SO)) if x['step'] == BUOC)
def viet(ids):
    from claude import goi
    sua = ''
    for lan in range(3):
        if not ids: return
        if tieu() > TRAN - .6: print('DỪNG: gần trần', TRAN, 'USD'); return
        try: R = lay(goi(BUOC, '+'.join(F[i]['id'] for i in ids), yeu_cau(ids, sua), system=HE, max_tokens=24000, effort='medium'))
        except (ValueError, KeyError, RuntimeError) as e: print('lỗi đọc', ids, repr(e)[:200]); continue
        hong = {}
        with KH:
            C = json.load(open(CHU)) if os.path.exists(CHU) else {}
            for i in ids:
                E = loi(i, R[i]) if i in R else ['thiếu phim']
                if E: hong[i] = E
                if i in R and (not E or lan == 2): C[ma(i)] = R[i]
            json.dump(C, open(CHU, 'w'), ensure_ascii=False, indent=1)
        ids = list(hong); sua = '\n\nLần trước sai các điểm sau, hãy sửa: ' + json.dumps({F[i]['id']: e for i, e in hong.items()}, ensure_ascii=False)
        if hong: print('sửa', hong)
def nguon(i, x):
    """tên nguồn phim nêu: lấy theo kịch bản (doi_chieu.py) nếu có, không thì theo Master Matrix"""
    if 'nguon' in x: return x['nguon']
    return [] if F[i]['nguon'] == 'OR' else [NHAN_NGUON[F[i]['nguon']]]
def mo_ta(i, x, chuong=CHUONG, het=None):
    f = F[i]; co = 'Sách cổ và dân gian ghi gì' if f['su_that'] else 'Nguồn truyện'
    return f"{x['mo_dau'][0]}\n{x['mo_dau'][1]}\n\n{x['tom_tat']}\n\n{co}: {x['co_van']}\n\nPhần kênh sáng tác: {x['hu_cau']}\n\nChương:\n{chuong}\n\nNguồn: {'; '.join(nguon(i, x)) or NHAN_NGUON['OR']}.\nKênh {TEN_KENH}, Thu Hà thực hiện. Hoạt hình 3D dựng bằng máy tính.\nGiọng đọc được tạo bằng AI.\n\n{' '.join(the(i, x))}"
def the(i, x): return list({h.lower(): h for h in x['hashtags'][:2] + [MUC[F[i]['mua']], '#ChuyenLinhThu']}.values())
def lap():
    C = json.load(open(CHU))
    for k, x in C.items():
        i = int(k[3:]); f = F[i]; d = f'{SEO}/{k}'; os.makedirs(d, exist_ok=True); p = f'{d}/{k}.json'; cu = json.load(open(p)) if os.path.exists(p) else {}
        if cu.get('status') == 'hoan-tat': continue      # phim đã xong: không lắp đè chương và thời lượng thật
        T = list(dict.fromkeys([f['tu_khoa']] + [t.lower().strip() for t in x['tags']] + ['chuyện linh thú']))
        while len(', '.join(T)) > 480: T.pop(-2)
        j = dict(id=f['id'], film=f['ten'], channel=TEN_KENH, owner='Thu Hà', status='cho-phim', title=x['title'], title_alternatives=x['title_alternatives'], description=mo_ta(i, x), primary_keyword=f['tu_khoa'], secondary_keywords=x['secondary_keywords'], long_tail_keywords=x['long_tail_keywords'], tags=T, hashtags=the(i, x), thumbnail_text=cu.get('thumbnail_text') or x['thumbnail_text'][0], thumbnail_text_options=x['thumbnail_text'], thumb_nguon=cu.get('thumb_nguon'), thumb_bo_cuc=cu.get('thumb_bo_cuc'),
            category={'id': 1, 'name': 'Phim và hoạt hình'}, language='vi', caption_language='vi', target_minutes=f['phut'], duration_seconds=None, chapters=[], playlist=f['mua'], end_screen=[{'id': e, 'film': F[int(e[3:])]['ten']} for e in x['end_screen'][:2]], pinned_comment=x['pinned_comment'], sources=nguon(i, x), original_story=f['nguon'] == 'OR', ai_voice=True, made_for_kids=False, privacy='private', files={'video': f'{k}.mp4', 'subtitles': f'{k}.srt', 'thumbnail': f'{k}.jpg'})
        json.dump(j, open(p, 'w'), ensure_ascii=False, indent=1)
    print(len(C), 'JSON')
if __name__ == '__main__':
    if '--lap' not in sys.argv:
        ids = [int(a) for a in sys.argv[1:]] or [i for i in F if not (os.path.exists(CHU) and ma(i) in json.load(open(CHU)))]
        with ThreadPoolExecutor(2) as T: list(T.map(viet, [ids[k:k + 5] for k in range(0, len(ids), 5)]))
        print(f'chi phí {BUOC}: {tieu():.3f} USD')
    lap()
