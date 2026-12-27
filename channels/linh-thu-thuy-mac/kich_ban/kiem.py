#!/usr/bin/env python3
"""Soi kịch bản film.txt trước khi đưa máy dựng: python3 kiem.py <film.txt> [phút]
Kiểm: mã tài sản, giọng, nhạc, tiếng động, động tác, góc máy, vai có mặt khi nói, tên giọng máy, câu trỏ nguồn, độ dài (công thức của compile.py --fake), dialogue_check.
from kiem import soi → dict(loi=[(dòng, chữ)], nhac=[…], giay=…, thoai={…})"""
import json, os, re, sys, contextlib, io
from collections import Counter
H = os.path.dirname(os.path.abspath(__file__)); KENH = os.path.dirname(H); OP = os.path.abspath(f'{KENH}/../../cine3d/opus3d'); LIB = f'{OP}/films/_lib'
sys.path.insert(0, LIB); from dialogue_check import check
DM = json.load(open(f'{H}/danh_muc.json')); GIONG = json.load(open(f'{KENH}/voices/voice_bible.json'))['giong']
_kt = f'{LIB}/linhthu_catalog.json'; CT = json.load(open(_kt)) if os.path.exists(_kt) else {}   # sổ tài sản của máy dựng: động tác, thay thế, cầm được hay không
for _k, _v in CT.items():
    if _k in DM and _v.get('act') is not None: DM[_k].update(dongtac=[*_v['act'], *_v.get('thay', {})], rieng=_v.get('rieng', []), nguoi=_v.get('nguoi'), co=[_v['co']['rong'], _v['co']['cao'], _v['co']['dai']])
CAM = {k for k in DM if k[0] == 'L' and (k not in CT or 'can hold' in CT[k]['ghi'])}
_c = open(f'{LIB}/compile.py', encoding='utf-8').read(); POSE = set(re.search(r"POSE = set\('([^']+)'", _c)[1].split()) if "POSE = set('" in _c else set()
EXPR = set('vui cuoi buon khoc gian so ngac hien ranh to nghi lo ngu doc nghiem thuong gam dau'.split()); KIEU = set('be thitham het vong run nghen'.split())
SHOT = set('est full ms mcu cu two group ots low track ins mat thap bam nuoc cau'.split()); TIMES = set('day dawn dusk night storm'.split())
SLOT = set('C L1 R1 L2 R2 L3 R3 L4 R4 OL OR IL IR BC BL1 BR1 BL2 BR2 BL3 BR3 FC FL1 FR1 FL2 FR2 XC XL XR WC WL WR'.split())
TENMAY = sorted({v['nen'] for v in GIONG.values() if v.get('nen')} - {'Adam'}) + ['VieNeu', 'Adam']
SO = r'-?\d*\.?\d+'
CAMXUC_CHUNG = r'(thời gian (?:như )?(?:ngừng|ngưng) (?:trôi|lại)|không ai biết rằng|một cảm giác (?:kỳ lạ|khó tả)|như một lời nhắc nhở|chưa từng có trong lịch sử|hơn bao giờ hết)'
def uoc(text, n, sp=1.): return (max(.9, .75 * (len(text.split()) / 3.35 + .25 + .22 * len(re.findall(r'[,.!?…]', text)))) + (.42 if n else .3) * len(re.findall(r'[.!?…]\s', text))) / sp
def cho(t): return t in SLOT or bool(re.fullmatch(rf'{SO},{SO}', t))
def soi(f, phut=None, rieng=None):
    src = open(f, encoding='utf-8').read().split('\n'); loi, nhac = [], []; E = lambda n, m: loi.append((n, m)); W = lambda n, m: nhac.append((n, m))
    meta, cast, mode, si, san, t, prev, co_loi = {}, {}, 'meta', -1, {}, 0., None, 0; cues = Counter(); canh = []; loinoi = []; dao = set(); nguoi_noi = Counter(); fxmo = 0
    for n, raw in enumerate(src, 1):
        s = raw.strip()
        if not s or s.startswith('//'): continue
        if s == 'cast:': mode = 'cast'; continue
        if s.startswith('# ') or s.startswith('## '): continue
        if s.startswith('=='):
            if si >= 0: t += 0 if intro else 1.2
            mode = 'body'; si += 1; p = [x.strip() for x in s.strip('= ').split('|')]; intro = p[0].startswith('@intro'); san = {}; prev = None; dao = set(); t += 2.8 if intro else 1.; canh.append([n, p, 0, t])
            if si == 0 and not intro: E(n, 'cảnh đầu phải là == @intro | lt:… | giờ | nhạc')
            if len(p) < 4: E(n, 'đầu cảnh thiếu cột, cần: == Tên | lt:… | giờ | O.. | số'); continue
            if not p[1].startswith('lt:'): E(n, f'bối cảnh phải bắt đầu bằng lt: ({p[1]})')
            ks = [k.strip() for k in p[1][3:].split('+') if k.strip()] or ['?']
            for k in ks:
                if k not in DM or k[0] not in 'IJK': E(n, f'mã bối cảnh lạ {k or p[1]}')
            i = [k for k in ks if k[0] == 'I']; kk = [k for k in ks if k[0] == 'K']
            if not ((len(i) == 1 and not kk) or (len(kk) == 1 and len(ks) == 1) or ks[0] in ('J14', 'J16', 'J17', 'J18', 'J20') and len(ks) == 1): E(n, 'bối cảnh phải là một I.. (cộng tối đa hai J..) hoặc đúng một K..')
            if len([k for k in ks if k[0] == 'J']) > 2: E(n, 'tối đa hai J.. trong một cảnh')
            if p[2] not in TIMES: E(n, f'giờ lạ {p[2]}')
            if p[3] not in DM or p[3][0] != 'O': E(n, f'nhạc lạ {p[3]}')
            if len(p) > 4 and p[4] and not p[4].isdigit(): E(n, f'số cảnh phải là số nguyên: {p[4]}')
            continue
        if mode == 'meta':
            if ':' not in s: E(n, f'dòng đầu phim lạ: {s[:40]}'); continue
            k, v = s.split(':', 1); meta[k.strip()] = v.strip(); continue
        if mode == 'cast':
            p = [x.strip() for x in s.split('|')]
            if len(p) < 4: E(n, 'dòng vai cần: mã | lt:/ng: | N.. | tên | tuỳ chọn'); continue
            if not re.fullmatch(r'[a-z][a-z0-9]*', p[0]) or p[0] == 'n' or p[0].upper() in SLOT | {'DAM'}: E(n, f'mã vai không hợp lệ: {p[0]}')
            c = {'loai': p[1][:2], 'giong': p[2], 'v': {}}
            if p[1].startswith('lt:'):
                c['ma'] = p[1][3:]
                if c['ma'] not in DM or c['ma'][0] not in 'DE': E(n, f'mã linh thú lạ {p[1]}'); c['ma'] = 'D01'
            elif re.fullmatch(r'ng:F\d\d/G\d\d/H\d\d', p[1]):
                c['ng'] = p[1][3:].split('/')
                for k in c['ng']:
                    if k not in DM: E(n, f'mã người lạ {k}')
            else: E(n, f'cột hai phải là lt:D.. / lt:E.. hoặc ng:F../G../H.. ({p[1]})')
            if p[2] not in GIONG: E(n, f'giọng lạ {p[2]}')
            if p[2] in ('N01', 'N25'): E(n, f'{p[2]} không dùng cho vai')
            for kv in (p[4].split() if len(p) > 4 else []):
                if '=' not in kv: E(n, f'tuỳ chọn lạ {kv}'); continue
                k, v = kv.split('=', 1)
                try: x = float(v)
                except ValueError: E(n, f'giá trị phải là số: {kv}'); continue
                if k.startswith('v.'):
                    r = {'speed': (.85, 1.15), 'tone': (-3, 3), 'khan': (0, 1), 'gam': (0, 1), 'run': (0, 1), 'vang': (0, 1), 'tag': (0, 1)}.get(k[2:])
                    if not r: E(n, f'nét giọng lạ {k}')
                    elif not r[0] <= x <= r[1]: E(n, f'{kv} ngoài khoảng {r[0]}..{r[1]}')
                    c['v'][k[2:]] = x
                elif k == 'o.s':
                    tren = 2.2 if c.get('ma') and (DM.get(c['ma'], {}).get('co') or [0, 9])[1] < .6 else 1.3   # con vật bé (ếch, chuột) được phóng to cho dễ thấy
                    duoi = .3 if str(c.get('ma', '')).startswith('D') else .6   # con non của linh thú
                    if not duoi <= x <= tren: E(n, f'o.s trong khoảng {duoi}..{tren}')
                elif k in ('o.vi', 'o.vua'):   # chọn một vị trong nhóm: E37 (0-2), E25 (0-9)
                    if not 0 <= x <= 9: E(n, f'{kv} trong khoảng 0..9')
                else: E(n, f'tuỳ chọn lạ {k}')
            if p[0] in cast: E(n, f'vai {p[0]} khai hai lần')
            cast[p[0]] = c; continue
        def tu(tk, cid, line=False):   # từ nét mặt/động tác/kiểu giọng
            c = cast[cid]; dt = DM[c['ma']].get('dongtac', []) if c.get('ma') else None
            for x in tk:
                if line and x in KIEU: continue
                if x in EXPR or x == 'dung': continue
                if dt is not None:
                    if x not in dt and not (DM[c['ma']].get('nguoi') and x in POSE): E(n, f"{cid} ({c['ma']}) không có động tác «{x}»; có: {' '.join(dt)}")
                elif not all(y in POSE for y in x.split('+')): E(n, f'động tác/nét mặt lạ cho người: {x}')
        if s[0] == '@':
            for part in filter(None, (x.strip() for x in s[1:].split(';'))):
                tk = part.split(); cid = tk[0]
                if cid.startswith('-'):
                    if cid[1:] not in san: E(n, f'{cid[1:]} chưa có trên sân mà cho rời')
                    san.pop(cid[1:], None); continue
                if cid not in cast: E(n, f'vai lạ {cid}'); continue
                san.setdefault(cid, None); tm = []; cotm = cid in san and san[cid]
                for x in tk[1:]:
                    if cho(x): san[cid] = x
                    elif x.startswith('->'):
                        if not cho(x[2:]): E(n, f'chỗ đến lạ {x}')
                        else: san[cid] = x[2:]
                    elif x.startswith('>'):
                        if x[1:] not in cast and not cho(x[1:]) and x[1:] not in ('cam', 'troi', 'dat'): E(n, f'nhìn về đâu? {x}')
                    elif x.startswith('hold='):
                        for h in filter(None, x[5:].strip('-').split('+')):
                            if h not in DM or h[0] != 'L': E(n, f'đạo cụ cầm lạ {h}')
                            elif h not in CAM: E(n, f"{h} {DM[h]['ten']} không cầm được, đặt bằng dòng p {h}@…")
                    elif re.fullmatch(rf'(y|yaw|t)={SO}|yaw=-|ts=(-|[a-zA-Z]+:{SO}(,[a-zA-Z]+:{SO})*)', x): pass
                    elif x.startswith('on='):
                        if x != 'on=-' and x[3:] not in cast: E(n, f'on= phải là vai đang có mặt: {x}')
                    else: tm.append(x)
                tu(tm, cid)
            vt = Counter(v for v in san.values() if v)
            for v, k in vt.items():
                if k > 1 and v not in ('OL', 'OR', 'IL', 'IR'): W(n, f'{k} vai cùng đứng ở {v}')
            if len(san) > 6: E(n, f'{len(san)} vai trên sân, tối đa 6')
            continue
        if s[0] == '!':
            tk = s[1:].split()
            if not tk or tk[0] not in SHOT: E(n, f'dòng ! phải mở bằng một cỡ/góc: {" ".join(sorted(SHOT))}')
            for x in tk[1:]:
                if x not in cast and x not in ('push', 'pull', 'pan', 'orbit', 'crane', 'up') and not (s.split()[1] == 'ins' and x in DM and x[0] == 'L'): E(n, f'góc máy lạ {x} (sau cỡ cảnh chỉ là mã vai; riêng ins được ghi mã đạo cụ đã đặt)')
                elif x in cast and x not in san: E(n, f'máy quay {x} nhưng vai chưa có mặt')
            continue
        if s[0] == '~':
            try: x = float(s[1:]); t += x; x <= 4 or E(n, 'khoảng lặng tối đa 4 giây')
            except ValueError: E(n, f'khoảng lặng lạ {s}')
            continue
        if re.match(r'fx\b|fx!', s):
            for x in s[2:].lstrip('!').split():
                if x == '-': continue
                m = re.fullmatch(rf'(M\d\d)(?:@([\w.,-]+))?(?:\*({SO}))?', x)
                if not m or m[1] not in DM: E(n, f'hiệu ứng lạ {x}')
                elif m[2] and m[2] not in cast and m[2] not in dao and not re.fullmatch(rf'{SO},{SO}(,{SO})?', m[2]): E(n, f'hiệu ứng ở đâu? {x} (sau @ là mã vai, mã đạo cụ đã đặt, hoặc x,z)')
            continue
        if s.startswith('sfx '):
            for x in s[4:].split():
                m = re.fullmatch(rf'(P\d\d\d)(?:\*({SO}))?', x)
                if not m or m[1] not in DM: E(n, f'tiếng động lạ {x}')
                elif m[2] and not 0 <= float(m[2]) <= 1.5: E(n, f'mức tiếng 0..1.5: {x}')
            continue
        if s.startswith('p '):
            for x in s[2:].split():
                if x.startswith('-'):
                    if x[1:] not in dao: E(n, f'cất đạo cụ chưa đặt: {x}')
                    continue
                m = re.fullmatch(r'(L\d{2,3})@([\w.,-]+?)(?:\*([\d.]+))?(?:\^([\d.]+))?(?:/(-?\d+))?', x)
                if not m or m[1] not in DM: E(n, f'đạo cụ lạ {x}')
                elif not cho(m[2]): E(n, f'chỗ đặt lạ {x}')
                else: dao.add(m[1])
            continue
        m = re.match(r'([A-Z][A-Z0-9]*)((?: +[\w+.]+)*) *: *(.+)$', s)
        if not m: E(n, f'không hiểu dòng: {s[:60]}'); continue
        who, mods, text = m[1], m[2].split(), m[3].strip(); cid = who.lower()
        if si < 0: E(n, 'lời trước cảnh đầu'); continue
        if canh[-1][1][0].startswith('@intro'): E(n, 'cảnh @intro không có lời')
        if who != 'N':
            if cid not in cast: E(n, f'vai lạ {who}'); continue
            if cid not in san: E(n, f'{who} nói nhưng chưa có mặt trên sân (thêm dòng @ {cid} … trước đó)')
            tu(mods, cid, True); sum(x in KIEU for x in mods) > 1 and E(n, 'mỗi câu chỉ một kiểu giọng')
        elif mods: E(n, 'dòng N: không có từ kèm')
        for a in TENMAY:
            if re.search(rf'(?<!\w){a}(?!\w)', text, re.I): E(n, f'có tên giọng máy «{a}»')
        if re.search(r'[*_`#\[\]{}<>|]|https?:', text): E(n, 'ký tự lạ trong lời')
        if re.search(r'\d', text): E(n, 'viết số bằng chữ, giọng máy đọc chữ số không đều')
        k = len(text.split()); d = uoc(text, who == 'N', cast.get(cid, {}).get('v', {}).get('speed', 1.) if who != 'N' else 1.)
        if who == 'N' and k > 48: E(n, f'lời dẫn {k} từ trong một dòng, tách dòng (tối đa 48)')
        if x_ := re.search(CAMXUC_CHUNG, text.lower()): E(n, f'câu sáo: «{x_[0]}»')
        t += (.3 if prev == who else .45) + d + .12; prev = who; canh[-1][2] += 1; loinoi.append((n, who, text)); nguoi_noi[who] += k
    t += .9 + 6.   # khép cảnh cuối + bảng kết
    for k in ('title', 'slug', 'ma', 'phut', 'look', 'nguoi', 'thoai', 'narrator'):
        if k not in meta: E(1, f'thiếu dòng {k}:')
    if meta.get('narrator') != 'N01': E(1, 'narrator phải là N01')
    if meta.get('thoai') != '2' or meta.get('nguoi') != '2' or meta.get('look') != 'silver-bw': E(1, 'cần look: silver-bw, nguoi: 2, thoai: 2')
    if 'title' in meta and (not 1 <= len(meta['title'].split('|')) <= 3 or max(map(len, meta['title'].split('|'))) > 26): W(1, 'mỗi dòng tựa nên ≤ 26 ký tự')
    for c in cast:
        if not nguoi_noi.get(c.upper()) and not any(re.search(rf'@[^!]*\b{c}\b', l) for l in src): W(0, f'vai {c} khai mà không dùng')
    for n, p, k, _ in canh[1:]:
        if k == 0: W(n, 'cảnh không có lời nào')
    phut = phut or float(meta.get('phut', 0) or 0); tong = sum(nguoi_noi.values()) or 1; dan = nguoi_noi['N'] / tong
    lap = [a for a, b in Counter(x[2] for x in loinoi if len(x[2].split()) > 6).items() if b > 1]
    if lap: E(0, f'{len(lap)} câu dài lặp nguyên văn')
    th = {}
    if not loi and loinoi and any(x[1] != 'N' for x in loinoi):
        b = io.StringIO()
        with contextlib.redirect_stdout(b): th = check(f)
        kt = [l.strip() for l in b.getvalue().split('\n')[2:] if l.strip()]; nn = max(1, phut / 12)
        if th['short'] < .15: E(0, f"câu thoại ≤ 4 từ mới {th['short']:.0%}, cần ≥ 15%")
        if th['cut'] < 3: E(0, f"mới {th['cut']} câu bị cắt ngang (kết thúc bằng « —»), cần ≥ 3")
        if th['sil'] < 4 * nn: E(0, f"mới {th['sil']} khoảng lặng ~, cần ≥ {4 * nn:.0f}")
        if not 5.5 <= th['avg'] <= 10.5: E(0, f"thoại trung bình {th['avg']:.1f} từ/câu, cần 6–10")
        for l in kt:
            m = re.match(r'dòng (\d+): (.*)', l); nang = 'một hơi không nói hết' in l or 'nói thẳng cảm xúc' in l or 'đã biết' in l
            if nang or 'câu mở đầu bằng' in l or 'nói giống nhau' in l or 'nghe đều đều' in l: (E if nang else W)(int(m[1]) if m else 0, m[2] if m else l)
        if th['twin'] > 3 or th['flat'] > 6 * nn: E(0, f"{th['twin']} cặp vai nói giống nhau, {th['flat']} đoạn ba câu dài bằng nhau: viết lại cho mỗi vai một nhịp riêng")
    lech = t / 60 / phut - 1 if phut else 0
    return dict(loi=loi, nhac=nhac, giay=t, phut=t / 60, lech=lech, thoai=th, tu=tong, dan=dan, canh=len(canh), vai=cast, cau=len(loinoi), meta=meta, moc=[(c[0], c[1][0], c[3]) for c in canh])
def tomtat(r): return f"{r['phut']:.1f} phút ({r['lech']:+.1%}) · {r['canh']} cảnh · {r['cau']} câu · {r['tu']} từ · dẫn {r['dan']:.0%} · {len(r['vai'])} vai · {len(r['loi'])} lỗi · {len(r['nhac'])} nhắc"
if __name__ == '__main__':
    r = soi(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else None); print(tomtat(r), r['thoai'])
    for n, m in r['loi']: print(f'  LỖI dòng {n}: {m}')
    for n, m in r['nhac'][:20]: print(f'  nhắc dòng {n}: {m}')
    sys.exit(bool(r['loi']) or abs(r['lech']) > .08)
