#!/usr/bin/env python3
"""Chia tạo hình F/G/H cho vai người của 55 phim sao cho không hai vai nào giống nhau (ngưỡng .34 của tools/so_vai.py), rồi ghi cast_registry.json.
  so_dang_ky.py chia    sửa mã hình trong kế hoạch chung (trước khi viết)
  so_dang_ky.py tach    tách các vai quá giống nhau ngay trong film.txt (chỉ đổi dòng vai)
  so_dang_ky.py ghi     đọc film.txt thật, ghi sổ, báo cặp nào còn trùng"""
import itertools, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); KENH = os.path.dirname(H); FILMS = os.path.abspath(f'{KENH}/../../cine3d/opus3d/films'); KEHOACH = f'{FILMS}/_viet/ke_hoach.json'; SO = f'{KENH}/cast_registry.json'
LT = os.path.abspath(f'{FILMS}/../engine/kit/linhthu'); IX = json.load(open(f'{LT}/index.json'))
W = {'mat': .16, 'toc': .2, 'do': .22, 'mu': .16, 'dang': .1, 'rau': .08, 'ao': .08}   # như tools/so_vai.py
AO = {k: float((re.search(r'\bao: *xam\(([\d.]+)\)', open(f'{LT}/{v}').read()) or [0, .3])[1]) for k, v in IX.items() if k[0] == 'F'}
def khac(a, b): return sum(w * (min(1, abs(float(a.get(k) or 0) - float(b.get(k) or 0)) * 2.5) if k == 'ao' else (a.get(k) or '') != (b.get(k) or '')) for k, w in W.items())
def net(f, g, h, co): return {'do': f, 'toc': g, 'mu': g if g not in ('G01', 'G02', 'G03', 'G04') else '', 'mat': h, 'dang': 'be' if co < .8 else 'nho' if co < .9 else 'thap' if co < .97 else 'vua' if co <= 1.03 else 'cao', 'ao': AO[f]}
NU = set('F11 F12 F16 F28 F30 F31 F32 F33'.split()); GIU = set('G04 G06 G10 G15'.split())
def nu(f, h): return h in ('H05', 'H06', 'H07', 'H08') or f in NU
def ung(f, g, h, co):
    g_ = [g] if g in GIU else [g] + [x for x in (('G02', 'G03', 'G09', 'G08', 'G14', 'G11') if nu(f, h) else ('G01', 'G09', 'G08', 'G03', 'G12', *(['G13'] if f in ('F08', 'F24') else []))) if x != g and not (x == 'G14' and co < .8) and not (x == 'G11' and f not in ('F33', 'F11'))]
    h_ = [h] if co < .8 else [h] + [x for x in {'H02': ['H12', 'H10'], 'H03': ['H09', 'H10', 'H12'], 'H04': ['H09', 'H10'], 'H07': ['H10', 'H09'], 'H08': ['H09', 'H10'], 'H06': ['H10'], 'H09': ['H03', 'H12'], 'H10': ['H03', 'H09'], 'H12': ['H03', 'H09'], 'H11': ['H09', 'H10']}.get(h, []) if x != h and not (nu(f, h) and h in ('H09', 'H10', 'H12') and x == 'H03')]
    c_ = [co] if co < .8 else [co] + [x for x in (.94, 1., 1.06) if abs(x - co) > .03]
    f_ = [f] + [x for x in {'F01': ['F04', 'F05'], 'F04': ['F01', 'F05'], 'F05': ['F35', 'F01'], 'F35': ['F05', 'F20'], 'F20': ['F35'], 'F32': ['F01'], 'F29': ['F01'], 'F02': ['F34'], 'F34': ['F02', 'F01'], 'F27': ['F01', 'F05'], 'F28': ['F32', 'F01'], 'F30': ['F32', 'F01'], 'F07': ['F21', 'F13'], 'F09': ['F24'], 'F24': ['F09'], 'F03': ['F04'], 'F19': ['F01', 'F04'], 'F33': ['F20'], 'F06': ['F22', 'F05'], 'F17': ['F05', 'F29'], 'F18': ['F29', 'F05'], 'F26': ['F06'], 'F12': ['F32']}.get(f, [])]
    for i, (a, b, c, d) in sorted((( (a != f) * 3 + (b != g) * 1.2 + (c != h) * 1 + (d != co) * .4), (a, b, c, d)) for a in f_ for b in g_ for c in h_ for d in c_): yield a, b, c, d
def nguoi_phim(m):   # vai người trong film.txt (hoặc đầu phim đã chốt)
    d = f'{FILMS}/{m.lower()}'; t = open(f'{d}/film.txt', encoding='utf-8').read() if os.path.exists(f'{d}/film.txt') else json.load(open(f'{d}/_viet.json')).get('dau', '') if os.path.exists(f'{d}/_viet.json') else ''
    for x in re.finditer(r'(?m)^(\w+) *\| *ng:(F\d\d)/(G\d\d)/(H\d\d) *\|[^|]*\|[^|\n]*(?:\|(.*))?$', t): yield x[1], x[2], x[3], x[4], float((re.search(r'o\.s=([\d.]+)', x[5] or '') or [0, 1])[1])
def chia():
    K = json.load(open(KEHOACH)); R = []; xong = []; doi = 0; xau = []
    for m in sorted(K):
        v = list(nguoi_phim(m))
        if v: xong.append(m); R += [(m, a, net(*b)) for a, *b in v]
    for m in sorted(K):
        if m in xong: continue
        for v in K[m]['vai']:
            x = re.fullmatch(r'(F\d\d)/(G\d\d)/(H\d\d)', v['hinh'])
            if not x: continue
            tot = None
            for u in ung(x[1], x[2], x[3], float(v.get('co') or 1)):
                n = net(*u); k = min((khac(n, r) for _, _, r in R), default=1)
                if tot is None or k > tot[0] + 1e-9: tot = (k, u, n)
                if k >= .34: break
            R.append((m, v['id'], tot[2])); hinh = '/'.join(tot[1][:3]); doi += hinh != v['hinh'] or abs(tot[1][3] - float(v.get('co') or 1)) > .001; v['hinh'], v['co'] = hinh, tot[1][3]
            if tot[0] < .34: xau.append((m, v['id'], round(tot[0], 2)))
    json.dump(K, open(KEHOACH, 'w'), ensure_ascii=False, indent=0); print(len(R), 'vai người, đổi', doi, ', còn gần nhau', len(xau), xau)
def tach():   # vai gần như sinh đôi với vai phim khác (< .2): đổi mã hình ngay trên dòng vai của film.txt; giữ DT-001 và các vai là cùng một người ở hai lốt
    R = []; doi = 0
    for m in sorted(json.load(open(KEHOACH))):
        f = f'{FILMS}/{m.lower()}/film.txt'; t = open(f, encoding='utf-8').read(); v = list(nguoi_phim(m)); ten = {x[1]: (x[2], x[3].strip()) for x in re.finditer(r'(?m)^(\w+) *\| *(?:ng|lt):[^|]+\| *(N\d\d) *\|([^|\n]*)', t)}; moi = []
        for a, *b in v:
            n = net(*b); k = min((khac(n, r) for r in R + moi), default=1); chung = any(o != a and (ten.get(o) == ten.get(a) or ten.get(o, ('', 0))[0] == ten.get(a, ('', 1))[0]) for o in ten)
            if k < .2 and m != 'DT-001' and not chung:
                tot = max(((min(khac(net(*u), r) for r in R + moi), -i, u) for i, u in enumerate(ung(*b))), key=lambda x: (min(x[0], .34), x[1]))
                if tot[0] > k + .05:
                    g, h, c = tot[2][1:]; doi += 1
                    def thay(x):
                        l = re.sub(r'ng:F\d\d/G\d\d/H\d\d', f'ng:{tot[2][0]}/{g}/{h}', x[0])
                        if abs(c - b[3]) > .001: l = re.sub(r'o\.s=[\d.]+', f'o.s={c:g}', l) if 'o.s=' in l else l + (f' o.s={c:g}' if l.count('|') >= 4 else f' | o.s={c:g}')
                        return l
                    t = re.sub(rf'(?m)^{a} *\| *ng:.*$', thay, t, count=1); n = net(*tot[2])
            moi.append(n)
        R += moi; open(f, 'w', encoding='utf-8').write(t)
    print('đổi hình', doi, 'vai')
def ghi():
    R = []; tr = 0
    for m in sorted(os.listdir(FILMS)):
        if not re.fullmatch(r'dt-\d{3}', m) or not os.path.exists(f'{FILMS}/{m}/film.txt'): continue
        for a, *b in nguoi_phim(m.upper()): R.append({'phim': m.upper(), 'vai': a, 'net': net(*b)})
        for x in re.finditer(r'(?m)^(\w+) *\| *lt:([DE]\d\d) *\|', open(f'{FILMS}/{m}/film.txt', encoding='utf-8').read()): R.append({'phim': m.upper(), 'vai': x[1], 'net': {'do': x[2], 'toc': x[2], 'mu': x[2], 'mat': x[2], 'ao': .5}, 'thu': 1})
    for i, x in enumerate(R):
        for y in R[:i]:
            if x.get('thu') or y.get('thu') or x['phim'] == y['phim'] and x['net'] == y['net']: continue
            if khac(x['net'], y['net']) < .34: tr += 1; print(f"TRÙNG {x['phim']}/{x['vai']} ~ {y['phim']}/{y['vai']}: {khac(x['net'], y['net']):.2f}")
    json.dump(R, open(SO, 'w'), ensure_ascii=False, indent=0); print(len(R), 'vai đã ghi ·', tr, 'cặp trùng')
if __name__ == '__main__': {'chia': chia, 'tach': tach}.get((sys.argv[1:] or [''])[0], ghi)()
