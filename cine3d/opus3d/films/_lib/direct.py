#!/usr/bin/env python3
"""Đạo diễn thoại: film.json (bản --fake) + segs.json → direct.json — mỗi câu một chỉ đạo: nhịp, cao độ, độ to, khoảng chờ trước câu, tiếng cười/thở, số lần đọc, kiểu giọng, biến giọng.
python3 ../_lib/direct.py   (chạy trong thư mục phim có `thoai: 2` ở đầu film.txt). Quy tắc: docs/DIALOGUE.md, giọng N01–N30: docs/LINHTHU-DSL.md"""
import json, os, re, hashlib
H = lambda s: int(hashlib.md5(s.encode()).hexdigest()[:6], 16)
#        nhịp  cao   to    chờ   muốn bản đọc (hi: lên xuống mạnh, lo: trầm phẳng, mid)
E = {'vui': (1.02, .3, .5, -.08, 'hi'), 'cuoi': (1.03, .5, 1, -.12, 'hi'), 'hien': (.95, 0, -.8, .02, 'mid'), 'buon': (.86, -.6, -2.6, .4, 'lo'), 'khoc': (.88, .2, -1.4, .35, 'hi'),
     'gian': (1.07, .5, 3, -.2, 'hi'), 'so': (1.1, .9, -.6, -.15, 'hi'), 'ngac': (1.04, .8, 1.6, -.2, 'hi'), 'ranh': (.95, -.2, -.4, .16, 'hi'), 'to': (1.0, .3, 0, -.02, 'hi'),
     'nghi': (.88, -.3, -1.8, .4, 'mid'), 'lo': (1.03, .2, -1, 0, 'mid'), 'ngu': (.84, -.6, -3, .3, 'lo'), 'doc': (1.0, -.4, 1.5, .1, 'hi'), 'nghiem': (.92, -.5, 1.2, .15, 'lo'),
     'thuong': (.87, -.2, -2.6, .25, 'mid'), 'gam': (.95, -1, 3, 0, 'lo'), 'dau': (.95, .5, .5, 0, 'hi')}
NAR = {'cang': (1.0, .6), 'buon': (.88, -1.6), 'bian': (.9, -1), 'diu': (.92, -.6), 'vui': (.98, 0), 'hai': (.98, 0), 'sang': (.95, 0), 'hung': (.96, .8)}
for _a, _b in dict(quevui='vui', queem='diu', hainghich='hai', danbau='buon', tranmac='cang', cungdinh='hung', huyenbi='bian', thantien='sang', auvui='vui', aubuon='buon', nhacbatu='diu', nhacnhat='diu', trunghoa='diu', nhachylap='diu').items(): NAR[_a] = NAR[_b]   # nhạc gói 138
OLD = {'ong', 'ba', 'but', 'thay', 'su', 'vua', 'quan', 'quan2', 'chua', 'tba', 'tvua'}; GIA = {'N04', 'N15'}   # giọng già hay hắng giọng
# kiểu giọng của riêng câu (docs/LINHTHU-DSL.md): nhân nhịp, cộng độ to, cộng khoảng chờ. Phần xử lý tiếng: voices/dung_giong.py › KIEU
KIEU = {'be': (.97, -3.5, 0), 'thitham': (.94, -4.5, .1), 'het': (1.05, 4, -.08), 'vong': (.92, 1, .1), 'run': (.96, -1, .05), 'nghen': (.9, -1.5, .25)}
# cảm xúc chỉnh thêm chất tiếng, chỉ cho giọng N02–N30
CHINH = {'khoc': {'run': .12, 'rungcao': .12}, 'so': {'run': .08, 'rungcao': .12}, 'buon': {'eq2': 'treble=g=-1.5:f=5000'}, 'thuong': {'eq2': 'bass=g=1.5:f=200,treble=g=-1.5:f=5500'}, 'gian': {'eq2': 'equalizer=f=2800:t=q:w=1:g=2'}, 'ngu': {'eq2': 'treble=g=-3:f=4000'}}
# người kể N01: chỉ dịch nhẹ theo cảnh (nhịp, độ to, màu tiếng), không méo, không đổi cao độ
AM, NIN, THOANG = 'bass=g=1.2:f=210,treble=g=-1:f=6500', 'treble=g=-2.2:f=5200,bass=g=.6:f=180', 'treble=g=1:f=7000'
KE = {'bi-an': (.96, -1.3, NIN), 'buon': (.955, -1.2, AM), 'hung-trang': (1.02, .8, None), 'hanh-trinh': (1.0, 0, None), 'cung-dinh': (.985, .3, None), 'giao-tranh': (1.035, 1, None), 'huyen-ao': (.965, -.7, THOANG), 'lang-que': (1.0, 0, AM), 'ket-phim': (.95, -.6, AM)}
KE.update(cang=KE['giao-tranh'], bian=KE['bi-an'], diu=KE['lang-que'], vui=KE['hanh-trinh'], hai=KE['hanh-trinh'], sang=KE['huyen-ao'], hung=KE['hung-trang'])
CAU_MA = [(8, 'bi-an'), (14, 'hung-trang'), (19, 'buon'), (23, 'hanh-trinh'), (27, 'cung-dinh'), (31, 'giao-tranh'), (34, 'huyen-ao'), (37, 'lang-que'), (40, 'ket-phim')]
LA_N, LA_O = re.compile(r'N\d\d$'), re.compile(r'O\d\d$')
def khi(mood):   # mã nhạc O01–O40 → không khí
    return next((k for n, k in CAU_MA if int(mood[1:]) <= n), 'hanh-trinh') if LA_O.match(mood or '') else mood
def kenh():
    """thư mục channels/linh-thu-thuy-mac: biến LINHTHU, rồi dò ngược từ đây, rồi chỗ checkout của GitHub Actions"""
    d = os.path.dirname(os.path.abspath(__file__)); G = [os.environ.get('LINHTHU')]
    while True:
        G.append(d + '/channels/linh-thu-thuy-mac'); p = os.path.dirname(d)
        if p == d: break
        d = p
    G += [os.environ.get('GITHUB_WORKSPACE', '') + '/channels/linh-thu-thuy-mac']
    return next((g for g in G if g and os.path.isdir(g + '/voices')), None)
def main():
    F = json.load(open('film.json')); L = F['lines']; S = json.load(open('segs.json'))['segments'] if os.path.exists('segs.json') else []; out = {}; used = {}; anger = {}; tu = sum(len(l['text'].split()) for l in L); TK = int(os.environ.get('SAY_TAKES') or (3 if tu < 3000 else 2))   # phim dài: đọc 2 lần thay vì 3
    for i, l in enumerate(L):
        who, t, x = l['who'], l['text'], l.get('expr') or 'hien'; sg = S[i] if i < len(S) else {}; p = L[i - 1] if i and L[i - 1]['scene'] == l['scene'] else None; n = len(t.split()); mods = l.get('mods') or []; kieu = l.get('kieu') or sg.get('kieu') or next((m for m in mods if m in KIEU), None); mood = F['scenes'][l['scene']].get('mood')
        if who == 'N':
            ma = sg.get('voice', ''); gap = .5 if p and p['who'] != 'N' else .34
            if p and p.get('expr') in ('buon', 'khoc', 'thuong'): gap += .5            # để câu buồn kịp lắng
            if not LA_N.match(ma): s, g = NAR.get(mood) or KE.get(khi(mood), (.95, 0))[:2]; out[l['id']] = {'speed': s, 'pitch': 0, 'gain': g, 'gap': gap, 'want': 'mid', 'takes': 1}; continue
            s, g, q = KE.get(khi(mood), (1.0, 0, None)); gan = {z.get('expr') for z in L[max(0, i - 2):i + 3] if z['who'] != 'N' and z['scene'] == l['scene']}   # nét mặt của câu thoại sát bên
            if gan & {'so', 'gam', 'doc'}: s, g, q = s * .985, g - .6, NIN
            elif gan & {'thuong', 'buon', 'khoc'}: s, g, q = s * .98, g - .5, AM
            if kieu in ('be', 'thitham'): s, g, q = s * .97, g - 2, NIN                # người kể chỉ hạ giọng, không thì thầm thật
            elif kieu == 'het': g += 1.2
            out[l['id']] = {'speed': round(min(1.05, max(.93, s)), 3), 'pitch': 0, 'gain': round(g, 1), 'gap': round(gap, 2), 'want': 'mid', 'takes': 1, 'ke': 1, **({'eq': q} if q else {})}; continue
        c = F['cast'][who]; v = {**(c.get('over') or {}).get('v', {}), **(sg.get('v') or {})}; s, pi, g, gap, want = E.get(x, E['hien']); base = .2 if p and p['who'] == who else .3; ma = sg.get('voice') or c.get('voice') or ''; laN = bool(LA_N.match(ma))
        if p and p['who'] not in ('N', who):
            if p['text'].rstrip().endswith('?') and x not in ('buon', 'nghi', 'khoc'): gap -= .08     # trả lời câu hỏi thì vào nhanh
            if n <= 3 and x not in ('buon', 'nghi', 'khoc', 'thuong'): gap -= .1                       # câu cụt bật ra ngay
            if t.startswith('…'): gap += .45                                                          # ngập ngừng rồi mới nói
            if re.search(r'[—–]$', p['text']): gap = -.3 - base                                       # cướp lời: vào trước khi câu kia dứt
        if x == 'gian': anger[who] = anger.get(who, 0) + 1; g += min(2, .5 * (anger[who] - 1))          # giận tăng dần
        if kieu:
            a, b, w = KIEU[kieu]; s *= a; g += b
            if kieu == 'het': s = min(s, 1.06)                                                     # hét nhanh quá thì mất chữ
            if gap > -.4: gap += w
        if n <= 4: s *= .95                                                                       # câu ngắn đọc chậm hơn một chút cho rõ
        if laN: s /= .95                                                                            # với giọng N, nhịp 1 = nhịp ghi trong sổ (câu thường)
        d = {'speed': round(s * float(v.get('speed', 1)), 3), 'pitch': round(pi, 2), 'tone': float(v.get('tone', 0)), 'gain': round(min(6, max(-8, g)), 1), 'gap': round(base + gap, 2), 'want': want, 'takes': TK if want != 'mid' else 1}
        if kieu: d['kieu'] = kieu
        if q := {k: float(a) for k, a in v.items() if k in ('khan', 'gam', 'run', 'vang') or laN and k == 'tone'}: d['v'] = q
        if laN and x in CHINH: d['chinh'] = CHINH[x]
        k = used.setdefault(who, {}); tag = None                                                  # tiếng ngoài lời: thưa thôi, không lặp ở câu kế
        if x == 'cuoi' and not re.search(r'\b(ha|hi|hê|hà)\b[ ,!]*(ha|hi|hê|hà)', t.lower()) and i - k.get('c', -99) > 8: tag = '[cười]'; k['c'] = i
        elif (x == 'buon' or kieu == 'nghen') and i - k.get('t', -99) > 12: tag = '[thở dài]'; k['t'] = i
        elif x == 'nghi' and (c.get('type') in OLD or ma in GIA) and i - k.get('h', -99) > 20: tag = '[hắng giọng]'; k['h'] = i
        if tag and float(v.get('tag', 1)) and kieu not in ('het', 'thitham'): d['tag'] = tag
        out[l['id']] = d
    json.dump(out, open('direct.json', 'w'), ensure_ascii=False, indent=0)
    print(f"{len(out)} câu · {sum(d['takes'] for d in out.values())} lần đọc · {sum('tag' in d for d in out.values())} tiếng cười/thở · {sum(d['gap'] < 0 for d in out.values())} lần cướp lời · {sum('kieu' in d for d in out.values())} câu có kiểu giọng riêng")
if __name__ == '__main__': main()
