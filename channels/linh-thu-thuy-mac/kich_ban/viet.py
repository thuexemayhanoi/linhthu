#!/usr/bin/env python3
"""Viết 55 kịch bản film.txt bằng Claude API (mọi lần gọi qua ledger/claude.py, trần riêng của nhóm kich-ban là 70 USD).
  viet.py ke-hoach              kế hoạch chung 55 phim: cốt, mở, kết, vai, bối cảnh không trùng nhau
  viet.py viet DT-001 [DT-…]    viết (tiếp chỗ dở nếu có), soi, sửa ≤ 2 lần
  viet.py soi-lai [DT-001 …]    soi lại film.txt hiện có, không gọi API
  viet.py tat-ca [--luong 4]    viết mọi phim còn thiếu, chạy song song
  viet.py tinh-trang            bảng tình trạng và chi phí
Kịch bản và trạng thái nằm trong cine3d/opus3d/films/ (git bỏ qua). Không in lời phim ra màn hình."""
import json, math, os, re, sys, threading, time, traceback, collections, subprocess
H = os.path.dirname(os.path.abspath(__file__)); KENH = os.path.dirname(H); OP = os.path.abspath(f'{KENH}/../../cine3d/opus3d'); FILMS = f'{OP}/films'; RIENG = f'{FILMS}/_viet'
sys.path[:0] = [H, f'{KENH}/ledger']; import claude, kiem
DM = kiem.DM; TRAN = ('', 88); TU_PHUT = 160; SUC = dict(dan=os.environ.get('SUC_DAN', 'low'), viet=os.environ.get('SUC_VIET', 'low'), sua=os.environ.get('SUC_SUA', 'low')); KEHOACH = f'{RIENG}/ke_hoach.json'; os.makedirs(RIENG, exist_ok=True)
def ma_tran():
    import openpyxl
    w = openpyxl.load_workbook(f'{KENH}/MASTER_MATRIX_55_PHIM.xlsx', data_only=True, read_only=True); P = {}; N = {}
    for r in w['Nguồn tra cứu'].iter_rows(values_only=True):
        if r[1] and r[4] and r[1] != 'Mã nguồn': N[r[1]] = f'{r[2]} ({r[3]}). {r[4]}'
    for r in w['Master Matrix'].iter_rows(values_only=True):
        if str(r[1]).startswith('DT-'): P[r[1]] = dict(zip('ma mua ten phut lo tt thu hinhthuc mo huong dinh nguon'.split(), r[1:13]))
    return P, N
P, NGUON = ma_tran()
so = lambda ma: int(ma[3:])
def phim_cua(x):   # "DT-001, DT-041–044" → {1, 41, 42, 43, 44}
    s = set()
    for a, b in re.findall(r'(\d{3})(?:–(\d{3}))?', x or ''): s |= set(range(int(a), int(b or a) + 1))
    return s
def kho():
    G = lambda ch, f=lambda k, v: f"{k} {v['ten']}": '; '.join(f(k, v) for k, v in DM.items() if k[0] == ch)
    def nhom(ch): 
        g = collections.OrderedDict(); [g.setdefault(v.get('nhom', ''), []).append((k, v)) for k, v in DM.items() if k[0] == ch]; return g
    co = lambda v: f" ({v['co'][1]:.1f}m)" if v.get('co') and v['co'][1] < 30 else ''
    L = '\n'.join(f"- {g}: " + '; '.join(f"{k} {v['ten']}{co(v)}{'' if k in kiem.CAM else '*'}" for k, v in x) for g, x in nhom('L').items())
    O = '\n'.join(f"- {g}: " + '; '.join(f"{k} {v['ten']}" for k, v in x) for g, x in nhom('O').items())
    PP = '\n'.join(f"- {g}: " + '; '.join(f"{k} {v['ten']}" for k, v in x) for g, x in nhom('P').items())
    return f"""**Giọng** (mã, kiểu): {G('N')}
**Trang phục F**: {G('F')}
**Tóc mũ G**: {G('G')}
**Mặt H**: {G('H')}
**Địa hình I**: {G('I')}
**Kiến trúc J**: {G('J')}
**Nội thất K**: {G('K')}
**Hiệu ứng M**: {G('M')}
**Đạo cụ L** (cao bao nhiêu mét khi cỡ 1; món có dấu * chỉ đặt xuống được, không dùng với `hold=`):
{L}
**Nhạc O**:
{O}
**Tiếng động P**:
{PP}"""
def dong_tac(ma): v = DM[ma]; return ' '.join(v.get('dongtac', [])) + (f" (riêng của nó: {' '.join(v['rieng'])})" if v.get('rieng') else '') + (' (dùng được cả động tác người)' if v.get('nguoi') else '')
def tai_san(ma, them=()):   # tài sản riêng của phim
    n = so(ma); D = f'D{n:02d}'; t = [f"- {D} {DM[D]['ten']}: {DM[D].get('ta', '')} Động tác: {dong_tac(D)}." + (f" Cao chừng {DM[D]['co'][1]:.1f} m ở cỡ gốc." if DM[D].get('co') else '')]
    es = [k for k, v in DM.items() if k[0] == 'E' and n in phim_cua(v.get('phim'))] + [k for k in them if k[0] in 'DE' and k in DM and k != D]
    for k in dict.fromkeys(es): t.append(f"- {k} {DM[k]['ten']}: động tác {dong_tac(k)}.")
    r = [f"{k} {v['ten']}" for k, v in DM.items() if k[0] in 'FHGIJKLM' and n in phim_cua(v.get('phim'))]
    return '\n'.join(t) + (f"\n- Dựng riêng cho phim này, nên dùng: {'; '.join(r)}." if r else '')
def the_phim(ma, them=()):
    p = P[ma]; return f"""PHIM {ma}: {p['ten']} · {p['phut']} phút · {p['mua']}
Linh thú: {p['thu']}
Hình thức: {p['hinhthuc']}
Ý mở đầu của ma trận: {p['mo']}
Hướng kịch bản: {p['huong']}
Cảnh đinh (bắt buộc có, chăm nhất): {p['dinh']}
NGUỒN ({p['nguon']}): {NGUON.get(p['nguon'], '')}
TẠO HÌNH VÀ TÀI SẢN:
{tai_san(ma, them)}"""
def he_thong(kem_ke_hoach=True):
    s = open(f'{H}/he_thong.md', encoding='utf-8').read().replace('ĐỘNG_TÁC_NGƯỜI', ' '.join(sorted(kiem.POSE - {'run'}))).replace('{tu_phut}', str(TU_PHUT)).replace('{kho}', kho())
    if kem_ke_hoach and os.path.exists(KEHOACH):
        K = json.load(open(KEHOACH)); s += '\n\n# 7. CÁC PHIM KHÁC CỦA KÊNH (đừng lặp cách mở, kiểu kết, lời khép của phim nào khác)\n' + '\n'.join(f"- {m} {P[m]['ten']}: mở: {k['mo']} · kết: {k['ket']} · khép: {k['khep']}" for m, k in sorted(K.items()))
    return [{'type': 'text', 'text': s, 'cache_control': {'type': 'ephemeral', 'ttl': '1h'}}]
def goi(step, ma, prompt, max_tokens=26000, effort='high', system=None): return claude.goi(f'kich-ban-{step}', ma, prompt, system=system or he_thong(), max_tokens=max_tokens, effort=effort, tran=TRAN)
def ghi(f, x): t = f'{f}.tmp{threading.get_ident()}'; open(t, 'w', encoding='utf-8').write(x if isinstance(x, str) else json.dumps(x, ensure_ascii=False, indent=0)); os.replace(t, f)
def rac(s): m = re.search(r'```(?:\w*)\n(.*?)```', s, re.S); return (m[1] if m else s).strip('\n')
# ————— kế hoạch 55 phim —————
YC_KH = """Bạn đang lên kế hoạch cho cả mùa 55 phim của kênh "Chuyện Linh Thú" trước khi viết từng phim. Việc cần làm: mỗi phim một cốt riêng, và 55 phim đứng cạnh nhau không phim nào giống phim nào về cách mở, cách kể, cú đảo, kiểu kết, dàn vai, tổ hợp bối cảnh.

Với mỗi phim viết một đối tượng JSON:
{"ma":"DT-001","kieu":"kiểu cấu trúc, ví dụ: truy tìm một đêm / phiên xử / hai tuyến gặp nhau / kể ngược từ hậu quả / hồ sơ ba lời khai / chuyến đi ba chặng / đếm ngược / người kể giấu một điều …","mo":"việc bất thường và người đang có việc gấp ở mười lăm giây đầu (tối đa 25 từ)","cot":"cốt truyện 70–120 từ: ai, muốn gì, mất gì nếu thua, trở ngại, vì sao phải gặp linh thú, hai đến ba cú đảo có gài trước, lựa chọn cuối và cái giá","dao":"cú đảo lớn nhất, một câu","ket":"kiểu kết và hình cuối (tối đa 22 từ)","khep":"cách khép kênh riêng của phim (tối đa 14 từ, tả cách, không viết sẵn lời)","vai":[{"id":"mã ngắn không dấu","ten":"tên hoặc cách gọi","la":"là ai, tính nết, muốn gì (≤ 14 từ)","hinh":"F../G../H.. hoặc mã D../E..","co":1.0,"giong":"N..","noi":"cách nói riêng: độ dài câu, xưng hô, tật nói (≤ 14 từ)"}],"canh":["mã bối cảnh sẽ dùng, 3–7 tổ hợp như I01+J09 hoặc K03"],"tach":"chỗ và cách nói rõ điều sách ghi với điều kênh kể (≤ 18 từ)"}

Luật:
- Bám hướng và cảnh đinh của ma trận. Phim chuyển thể theo đúng tích, thêm góc nhìn riêng.
- Số vai có lời: phim 12–14 phút 3–4 vai; 15–20 phút 3–5; 21–40 phút 5–8 (chuyển thể có thể nhiều hơn). Linh thú có thể không nói; nếu nói thì có lý do. Nên có những phim linh thú tuyệt đối câm.
- Mỗi vai người: trang phục F, tóc mũ G, mặt H hợp tuổi, giới, nghề (H01–H02–H03–H04 nam theo tuổi, H05–H06–H07–H08 nữ theo tuổi, H09 gầy khắc khổ, H10 tròn phúc hậu, H11 nhà sư, H12 dữ). Trong cả 55 phim không hai vai người trùng cả bộ ba F/G/H; vai chính các phim khác nhau ít nhất hai trong ba mã. Trải đều các mã, đừng dồn vào vài mã quen. "co": cỡ người, trẻ con .62–.78, thiếu niên .85, người lớn .92–1.08.
- Giọng hợp tuổi, giới, tính; trong một phim không hai vai chung giọng (trừ một người hoá hình). Trải đủ dải N02–N30; N20–N24, N26 cho linh thú và thần; N27–N30 chỉ cho bốn thầy trò Tây Du. N01 là người kể, N25 không dùng.
- Tên người đặt mới, ngắn, dễ nghe, không lặp giữa các phim. Không dùng lại mô típ "hoá ra người ấy đã chết từ lâu" quá hai lần trong 55 phim; tương tự với "con vật thật ra tốt bụng" (tối đa chừng một phần ba số phim, và mỗi lần một cách khác).
- Đa dạng kiểu kết: mất mát chấp nhận được, thắng mà trả giá, thua mà hiểu ra, mở có chủ ý, trớ trêu, ấm, lạnh sống lưng, vòng tròn. Kiểu mở cũng thế: tiếng động, vật sai chỗ, câu nói dang dở, việc làm lạ, con số không khớp, luật cấm bị phạm…
- Phim đen trắng: không tình tiết nào phải nhìn màu. Không máu me. Không giống phim, game, hoạt hình đã có.
- Điều nói là "sách ghi" chỉ lấy từ NGUỒN và phần tả linh thú dưới đây; còn lại là kênh kể.
- Bối cảnh: I.. (một địa hình) cộng tối đa hai J.., hoặc một K.. đứng riêng.

Chỉ trả về một mảng JSON hợp lệ, không chú thích."""
def ke_hoach():
    K = json.load(open(KEHOACH)) if os.path.exists(KEHOACH) else {}; ds = sorted(P); lo = [ds[i:i + 14] for i in range(0, 55, 14)]
    sysk = [{'type': 'text', 'text': 'Bạn là trưởng biên kịch của kênh YouTube Việt Nam "Chuyện Linh Thú", phim hoạt hình 3D đen trắng dài 12–40 phút.\n\n' + YC_KH + '\n\nKHO TÀI SẢN\n' + kho() + '\n\nMA TRẬN 55 PHIM\n\n' + '\n\n'.join(the_phim(m) for m in ds), 'cache_control': {'type': 'ephemeral', 'ttl': '1h'}}]
    for i, l in enumerate(lo):
        thieu = [m for m in l if m not in K]
        if not thieu: continue
        cu = 'Đã lên kế hoạch các phim sau, đừng lặp:\n' + json.dumps([{k: v for k, v in x.items() if k in ('ma', 'kieu', 'mo', 'dao', 'ket', 'khep', 'canh')} | {'vai': [f"{v['ten']} {v['hinh']} {v['giong']}" for v in x['vai']]} for x in K.values()], ensure_ascii=False) + '\n\n' if K else ''
        r = goi('ke-hoach', f'lo-{i + 1}', cu + f"Viết kế hoạch cho {len(thieu)} phim: {', '.join(thieu)}.", max_tokens=64000, system=sysk); s = rac(r); A = json.loads(s[s.index('['):s.rindex(']') + 1])
        for x in A: K[x['ma']] = x
        ghi(KEHOACH, K); print('kế hoạch', len(K), 'phim')
# ————— viết một phim —————
def duong(ma): d = f'{FILMS}/{ma.lower()}'; os.makedirs(d, exist_ok=True); return d
def khoi(s, ten): m = re.search(rf'<<<{ten}>>>\n?(.*?)(?=\n<<<[A-Z_]+>>>|\Z)', s, re.S); return m[1].strip('\n') if m else ''
def sach(s): return '\n'.join(l.rstrip() for l in rac(s).split('\n') if not re.match(r'\s*(```|<<<|>>>)', l)).strip('\n') + '\n'
def chuan(t):   # sửa lặt vặt không cần hỏi máy: thiếu lt: ở bối cảnh, cầm món không cầm được
    t = re.sub(r'(?m)^(==[^|\n]*\| *)(?=[IK]\d\d)', r'\1lt:', t); t = re.sub(r'(?m)^(==[^|\n]*\| *lt:)([^|\n]*)', lambda m: m[1] + m[2].replace('lt:', ''), t)
    return re.sub(r' ?hold=(L\d{2,3})\b(?!\+)', lambda m: m[0] if m[1] in kiem.CAM or m[1] not in DM else '', t)
def danh_so(t): return '\n'.join(f'{i}\t{l}' for i, l in enumerate(t.split('\n'), 1))
def va(t, r):   # áp các khối sửa <<<SUA a-b … >>> / <<<CHEN n … >>>, từ dưới lên
    L = t.split('\n'); V = []
    for m in re.finditer(r'<<<(SUA|CHEN|XOA) +(\d+)(?: *- *(\d+))?[^\n]*\n(.*?)\n?>>>', r + '\n', re.S): a = int(m[2]); V.append((a, int(m[3] or a), m[1], [l for l in m[4].split('\n')] if m[4].strip() else []))
    V.sort(key=lambda v: (-v[0], v[2] == 'CHEN')); tren = 10 ** 9; dem = 0
    for a, b, k, moi in V:
        moi = [re.sub(r'^\d+\t', '', l) for l in moi]
        if k == 'CHEN':
            if a < tren: L[a:a] = moi; dem += 1; tren = a + 1
        elif b < tren and a <= b <= len(L): L[a - 1:b] = [] if k == 'XOA' else moi; tren = a; dem += 1
    return '\n'.join(L), dem
def soi_that(d, ma):   # máy dựng thật, khi đã hiểu lt:
    if os.path.exists(f'{FILMS}/_lib/linhthu_catalog.json'):
        r = subprocess.run([sys.executable, f'{FILMS}/_lib/compile.py', d, '--fake'], capture_output=True, text=True, timeout=300)
        if r.returncode: return [(int(m[1]) if (m := re.search(r'film\.txt:(\d+):', r.stdout + r.stderr)) else 0, (r.stderr or r.stdout).strip().split('\n')[-1][-300:])], None
        return [], None   # film.json có thể đã nới nhịp nghỉ tới 96 % đích, nên độ dài vẫn lấy theo kiem.uoc
    return [], None
def viet(ma, bien_tap=True):
    d = duong(ma); f = f'{d}/film.txt'; tt = f'{d}/_viet.json'; S = json.load(open(tt)) if os.path.exists(tt) else {}; p = P[ma]; phut = p['phut']; luu = lambda **k: (S.update(k), ghi(tt, S))
    if S.get('xong'): return S
    k = json.load(open(KEHOACH))[ma]; them = [x for v in k['vai'] for x in re.findall(r'\b[DE]\d\d', v['hinh'])]; the = the_phim(ma, them); nph = max(1, math.ceil(phut / 10.5)); tu = round(phut * TU_PHUT); phut = int(phut)
    if 'dau' not in S:
        q = f"""{the}

KẾ HOẠCH ĐÃ DUYỆT CỦA PHIM NÀY (được sửa cho hay hơn, giữ cú đảo chính, bối cảnh, vai và mã hình; đổi giọng nếu hợp hơn):
{json.dumps(k, ensure_ascii=False, indent=1)}

VIỆC BÂY GIỜ: làm dàn ý chi tiết, chưa viết lời. Phim dài {phut} phút, chừng {tu} từ lời, sẽ được viết trong {nph} lần gọi, mỗi lần một PHẦN chừng {tu // nph} từ.
Dàn ý cô đọng, cả thảy không quá {500 + 45 * phut} từ: mỗi cảnh hai đến năm dòng, chỉ ghi điều người viết cần, không diễn giải lại. Nghĩ gọn, đừng thử nhiều phương án. Tự hỏi nhanh: mười lăm giây đầu có giữ được người đang lướt điện thoại không? Chỗ nào người xem đoán trước được thì đổi. Cú đảo có được gài công bằng không? Bỏ cảnh nào thì chuyện vẫn chạy?

Trả về đúng ba khối:
<<<DAU>>>
(đầu phim theo DSL: title … narrator, cast:, các dòng vai. title là tên phim chia hai dòng bằng |, mỗi dòng ≤ 24 ký tự, được rút gọn cho gọn tựa. Khai đủ mọi vai kể cả vai hoá hình.)
<<<DAN_Y>>>
Câu hỏi lớn · Cái giá · Đồng hồ đếm · Luật của thế giới (≤ 3 dòng)
Chi tiết gài → chỗ trả (3–5 mục, ghi cảnh gài và cảnh trả)
Nhịp nói của từng vai: độ dài câu, xưng hô, tiểu từ hay dùng, điều luôn né, một câu mẫu
Rồi từng PHẦN 1..{nph}, từng cảnh: số cảnh, tên, dòng đầu cảnh DSL, ai có mặt, ai muốn gì ở ai, trở ngại, cái thay đổi ở cuối cảnh, việc nhìn thấy trên hình, số từ dự kiến. Tổng số từ các cảnh phải bằng số từ của phần. Mỗi cảnh 150–450 từ.
Chỗ nói rõ sách ghi gì, kênh kể gì: cảnh nào, nói ý gì.
<<<KHEP>>>
(ý của hình cuối và lời khép kênh)"""
        r = goi('dan-y', ma, q, max_tokens=20000, effort=SUC['dan']); dau = sach(khoi(r, 'DAU')); dan = khoi(r, 'DAN_Y') + '\n\nKHÉP:\n' + khoi(r, 'KHEP')
        if 'cast:' not in dau or len(dan) < 800: raise RuntimeError('dàn ý thiếu khối')
        dau = re.sub(r'(?m)^phut:.*$', f'phut: {phut}', re.sub(r'(?m)^slug:.*$', f'slug: {ma.lower()}', re.sub(r'(?m)^ma:.*$', f'ma: {ma}', dau))); luu(dau=dau, dan=dan, phan=[])
    while len(S['phan']) < nph:
        i = len(S['phan']) + 1; truoc = '\n'.join(S['phan']); da = len(re.findall(r'\S+', ' '.join(re.findall(r'(?m)^[A-Z][A-Z0-9]*(?: +[\w+.]+)* *: *(.+)$', truoc)))); can = round((tu - da) / (nph - i + 1))
        if truoc: ghi(f'{d}/_nhap.txt', S['dau'] + '\n' + truoc); r0 = kiem.soi(f'{d}/_nhap.txt', phut); da_phut = r0['phut'] - .15; can = round(max(400, (phut - .1 - da_phut) / (nph - i + 1) * r0['tu'] / da_phut))   # theo nhịp thật của các phần đã viết
        q = f"""{the}

ĐẦU PHIM (đã chốt, không viết lại):
{S['dau']}
DÀN Ý:
{S['dan']}

{'ĐÃ VIẾT CÁC PHẦN TRƯỚC (nối liền mạch, không lặp ý, không chép lại):' + chr(10) + truoc if truoc else ''}

VIỆC BÂY GIỜ: viết PHẦN {i}/{nph} bằng DSL, đủ và hay, chừng {can} từ lời (tính cả N: và thoại, không tính dòng lệnh; được lệch 5 %). {'Bắt đầu bằng ## chương đầu tiên rồi == @intro, sau đó vào thẳng cảnh mở.' if i == 1 else 'Bắt đầu bằng cảnh kế tiếp.'} {'Phần cuối: trả hết các chi tiết đã gài, lựa chọn cuối, hình cuối, một hai dòng N khép kênh.' if i == nph else 'Dừng ở cuối phần, đúng một chỗ khiến người xem không tắt được; chưa kết phim, chưa chào.'}
Dàn ý đã kỹ, viết thẳng ra bản cuối, không nháp trước trong đầu. Thoại có mưu, không trao đổi thông tin; để vài câu trả lời lệch câu hỏi; hai vai không đổi miệng cho nhau được.
Chỉ trả về các dòng DSL của phần này, không lời bình, không khối mã."""
        r = sach(goi('viet', ma, q, max_tokens=26000, effort=SUC['viet'])); r = chuan(r[re.search(r'(?m)^(#|==)', r).start():]); luu(phan=S['phan'] + [r])
    if not os.path.exists(f): ghi(f, chuan(S['dau'].rstrip() + '\n\n' + '\n'.join(S['phan'])))
    while True:
        t = open(f, encoding='utf-8').read(); r = kiem.soi(f, phut); that, dai = ([], None) if r['loi'] else soi_that(d, ma); r['loi'] += that
        if dai: r['giay'] = dai; r['phut'] = dai / 60; r['lech'] = dai / 60 / phut - 1
        lan = S.get('sua', 0); hong = bool(r['loi']) or abs(r['lech']) > .08; print(ma, f'lần {lan}:', kiem.tomtat(r), flush=True); luu(soi={x: r[x] for x in ('phut', 'lech', 'canh', 'cau', 'tu', 'dan')} | {'loi': r['loi'][:60]})
        if not hong and (lan >= 1 or not bien_tap): luu(xong=1); return S
        if lan >= 2: return S
        ds = '\n'.join(f'- dòng {n}: {m}' if n else f'- cả phim: {m}' for n, m in r['loi'][:80]) or '(không có lỗi máy)'; lt = r['lech']
        dodai = f"Phim đang dài {r['phut']:.1f} phút, cần {phut} phút." + (f" THIẾU chừng {round((phut - r['phut']) * TU_PHUT)} từ lời: chèn thêm tình tiết, trở ngại và lượt đối đáp thật (một đến ba chỗ, mỗi chỗ có việc xảy ra), không kéo dài câu cũ." if lt < -.03 else f" THỪA chừng {round((r['phut'] - phut) * TU_PHUT)} từ lời: cắt chỗ lặp, chỗ kể lại, lời dẫn tả điều hình đã cho thấy." if lt > .03 else ' Giữ độ dài này.')
        bt = """2. Rồi đọc cả phim như một biên tập khó tính đọc bản thảo của người khác, sửa những chỗ yếu nhất (năm đến mười hai khối đáng nhất, mỗi khối ngắn; chỗ đã hay thì để yên):
   - mười lăm giây đầu đã đủ lạ và gấp chưa; có câu nào giảng giải làm nguội;
   - chỗ lý lẽ hổng, chi tiết gài mà không trả, hoặc trả mà chưa gài, vai biết điều họ chưa thể biết, mâu thuẫn giờ giấc, đồ vật, tên gọi;
   - câu thoại chỉ để báo tin, câu nói thẳng cảm xúc, hai vai nói giống nhau, câu triết lý treo cuối cảnh, so sánh "như" dày, văn dịch, từ sáo;
   - lời dẫn tả lại hình; câu "sách chép" vượt quá NGUỒN;
   - cú đảo chưa đủ rõ để người chỉ nghe cũng hiểu, hoặc bị nói trắng quá sớm; cái kết chưa đắt, lời khép còn khuôn.
""" if bien_tap and not S.get('bt') else ''
        q = f"""{the}

BẢN THẢO (có số dòng ở đầu, ngăn bằng tab):
{danh_so(t)}

VIỆC BÂY GIỜ: sửa bản thảo bằng các khối vá, không chép lại phần không đổi.
1. Sửa hết lỗi máy báo:
{ds}
{dodai}
{bt}
Mỗi khối theo đúng một trong ba dạng, số dòng theo bản thảo trên, các khối không chồng nhau; nội dung là dòng DSL sạch, không có số dòng:
<<<SUA 120-124
dòng mới
dòng mới
>>>
<<<CHEN 130
dòng chèn ngay sau dòng 130
>>>
<<<XOA 140-141
>>>
Chỉ trả về các khối, không lời bình. Sửa xong mọi vai vẫn phải có mặt trên sân trước khi nói."""
        r2 = goi('sua', ma, q, max_tokens=26000, effort=SUC['sua']); t2, dem = va(t, r2); t2 = chuan(t2); ghi(f'{d}/film.v{lan}.txt', t); ghi(f, t2); luu(sua=lan + 1, bt=1, va=S.get('va', []) + [dem])
def tinh_trang():
    n = 0
    for m in sorted(P):
        f = f'{FILMS}/{m.lower()}/_viet.json'
        if os.path.exists(f): S = json.load(open(f)); o = S.get('soi', {}); n += bool(S.get('xong')); print(m, 'XONG' if S.get('xong') else 'dở', P[m]['phut'], 'phút', {k: round(v, 3) if isinstance(v, float) else v for k, v in o.items() if k != 'loi'}, 'lỗi', len(o.get('loi', [])), 'sửa', S.get('sua', 0))
    print(n, 'phim xong · kịch bản đã tiêu', round(claude.tieu_theo('kich-ban'), 2), 'USD')
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['ke-hoach']: ke_hoach()
    elif a[:1] == ['tinh-trang']: tinh_trang()
    elif a[:1] == ['soi-lai']:   # soi lại bản hiện có (sau khi sửa tay hoặc máy dựng đổi), không gọi API
        for m in a[1:] or sorted(P):
            d = f'{FILMS}/{m.lower()}'
            if not os.path.exists(f'{d}/film.txt'): continue
            r = kiem.soi(f'{d}/film.txt', P[m]['phut']); r['loi'] += [] if r['loi'] else soi_that(d, m)[0]; ok = not r['loi'] and abs(r['lech']) <= .08; S = json.load(open(f'{d}/_viet.json')); S.update(xong=int(ok), soi={x: r[x] for x in ('phut', 'lech', 'canh', 'cau', 'tu', 'dan')} | {'loi': r['loi'][:60]}); ghi(f'{d}/_viet.json', S); print(m, 'ĐẠT' if ok else 'CHƯA', kiem.tomtat(r), r['loi'][:4])
    elif a[:1] in (['viet'], ['tat-ca']):
        ds = a[1:] if a[0] == 'viet' else sorted(P); lg = int(ds[ds.index('--luong') + 1]) if '--luong' in ds else 4; ds = [m for m in (ds or sorted(P)) if m in P] or sorted(P); hang = collections.deque(ds); dung = threading.Event()
        def tho():
            while hang and not dung.is_set():
                m = hang.popleft()
                try: viet(m)
                except claude.HetHanMuc as e: print(m, e, flush=True); dung.set()
                except Exception as e: print(m, 'HỎNG', type(e).__name__, str(e)[:200], flush=True); open(f'{RIENG}/loi.log', 'a').write(f'{time.ctime()} {m}\n{traceback.format_exc()}\n')
        T = [threading.Thread(target=tho) for _ in range(min(4, lg, len(ds)))]; [(t.start(), time.sleep(12)) for t in T]; [t.join() for t in T]; tinh_trang()
    else: print(__doc__)
