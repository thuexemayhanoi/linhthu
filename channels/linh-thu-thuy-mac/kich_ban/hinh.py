#!/usr/bin/env python3
"""Đưa linh thú chính lên hình: đo, xin Claude các khối dàn cảnh nhỏ, vá bằng máy. Không đổi lời.
  hinh.py do [DT-001 …]              đo phần thời lượng linh thú chính là chủ thể khung hình và lần xuất hiện đầu
  hinh.py sua DT-001 …|--het [--luong 4]   xin khối dàn cảnh cho phim dưới đích rồi vá, soi, dựng thử
  hinh.py may [DT-001 …]             chỉ áp các luật bằng máy (thẻ tựa có thú, người nói không quay lưng), không gọi API
Khối vá: <<<CHEN n>>> dòng dàn cảnh · <<<SUA a-b>>> thay dòng dàn cảnh · <<<CAT a-b | lt:… | giờ | O.. | số>>> cảnh cắt chỉ có thú, lời dẫn cũ viết [số dòng]."""
import collections, json, math, os, re, subprocess, sys, threading, time, traceback
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.dirname(H) + '/ledger']
import claude, kiem, viet
FILMS, P = viet.FILMS, viet.P; PY = sys.executable
_c = open(f'{FILMS}/_lib/compile.py', encoding='utf-8').read(); SLOT = eval(re.search(r'^SLOT = (\{.*?\n?.*?\})$', _c, re.M | re.S)[1])
# ngoài mã D cùng số với phim: các thân khác của chính con vật ấy
THEM = {'DT-014': ['lua', 'balua'], 'DT-015': ['longvuong'], 'DT-016': ['kinhha'], 'DT-039': ['bachxa'], 'DT-040': ['co']}
BIAN = {'DT-001', 'DT-008', 'DT-010', 'DT-012', 'DT-019', 'DT-022', 'DT-025', 'DT-027', 'DT-028', 'DT-030', 'DT-033', 'DT-045'}   # phim giấu mặt con vật: đích 18 %
def dich(ma): return .18 if ma in BIAN else .25
LOI = re.compile(r'([A-Z][A-Z0-9]*)((?: +[\w+.]+)*) *: *(.+)$')
def vai(t):   # mã vai → mã tài sản
    b = t.split('cast:', 1)[1]; b = re.split(r'(?m)^(?:#|==)', b)[0]; return {p[0]: p[1] for l in b.split('\n') if l.count('|') >= 3 for p in [[x.strip() for x in l.split('|')]]}
def chinh(ma, t): v = vai(t); return [k for k, x in v.items() if x == f'lt:D{ma[-2:]}'] + [k for k in THEM.get(ma, []) if k in v]
def dung(d, ten='film.txt'):   # dựng thử, trả (lỗi, film.json)
    f = f'{d}/{ten}'; w = d
    if ten != 'film.txt': w = f'{d}/_thu'; os.makedirs(w, exist_ok=True); open(f'{w}/film.txt', 'w', encoding='utf-8').write(open(f, encoding='utf-8').read())
    for _ in range(12):   # máy dựng có thể đang được sửa dở: đợi rồi thử lại
        r = subprocess.run([PY, f'{FILMS}/_lib/compile.py', w, '--fake'], capture_output=True, text=True, timeout=300)
        if not r.returncode or not re.search(r'(NameError|SyntaxError|IndentationError|JSONDecodeError|AttributeError|FileNotFoundError)', r.stderr): break
        time.sleep(15)
    return ((r.stderr or r.stdout).strip().split('\n')[-1][-300:], None) if r.returncode else (None, json.load(open(f'{w}/film.json')))
def thu(d, t): w = f'{d}/_thu'; os.makedirs(w, exist_ok=True); open(f'{w}/film.txt', 'w', encoding='utf-8').write(t); return dung(w)
def do(F, ids):
    ids = set(ids); s = [x for x in F['shots'] if set(x['subj']) & ids and not x.get('outro')]; lt = {k for k, c in F['cast'].items() if c.get('lt')}
    return {'phan': round(sum(x['t1'] - x['t0'] for x in s) / F['dur'], 4), 'dau': round(min((x['t0'] for x in s if not x.get('intro')), default=-1), 1), 'lt': round(sum(x['t1'] - x['t0'] for x in F['shots'] if set(x['subj']) & lt) / F['dur'], 4), 'tua': bool(s and s[0].get('intro')), 'phut': round(F['dur'] / 60, 2)}
# ————— diễn lại sân khấu từ chữ —————
def cho(x): return SLOT.get(x) or (tuple(map(float, x.split(','))) if re.fullmatch(r'-?\d*\.?\d+,-?\d*\.?\d+', x) else None)
class San:
    def __init__(s): s.v, s.p, s.fx, s.dau, s.loi = {}, [], None, None, 0
    def doc(s, l):
        l = l.strip()
        if l.startswith('=='): s.v, s.p, s.fx, s.dau, s.loi = {}, [], None, l, 0
        elif l.startswith('@'):
            for part in l[1:].split(';'):
                tk = part.split()
                if not tk: continue
                if tk[0][0] == '-': s.v.pop(tk[0][1:], None); continue
                c = s.v.setdefault(tk[0], {'mod': []}); mod = []
                for x in tk[1:]:
                    if cho(x): c['o'] = x
                    elif x[:2] == '->': c['o'] = x[2:]
                    elif x[0] == '>': c['nhin'] = x
                    elif '=' in x: k = x.split('=')[0]; c[k] = '' if x.endswith('=-') else x
                    else: mod.append(x)
                if mod: e = [x for x in mod if x in kiem.EXPR]; q = [x for x in mod if x not in kiem.EXPR]; c['mod'] = (e or [x for x in c['mod'] if x in kiem.EXPR]) + (q or [x for x in c['mod'] if x not in kiem.EXPR])
                c.setdefault('o', ['C', 'L1', 'R1', 'L2', 'R2', 'BC'][(len(s.v) - 1) % 6])
        elif l.startswith('p '):
            for x in l[2:].split():
                if x[0] == '-': s.p = [y for y in s.p if y.split('@')[0] != x[1:]]
                else: s.p.append(x)
        elif l.startswith('fx') and not l.startswith('fx!'): s.fx = None if l.split()[1:] == ['-'] else l
        elif LOI.match(l) or l.startswith('~'): s.loi += 1
    def lai(s, sau=()):   # các dòng dựng lại đúng cảnh đang dở; vai ở ngoài khung chỉ dựng lại khi còn nói vọng vào
        def can(k):
            for l in sau:
                if l.startswith('=='): return False
                if l.startswith(f'{k.upper()} ') or l.startswith(f'{k.upper()}:'): return True
                if l.startswith('@') and any(p.split()[:1] == [k] for p in l[1:].split(';')): return any(p.split()[:1] == [k] and any(x[:2] == '->' for x in p.split()) for p in l[1:].split(';'))
            return False
        R = [s.dau]; co = [(k, c) for k, c in s.v.items() if abs((cho(c['o']) or (0, 0))[0]) < 5.2 or can(k)]
        if co: R.append('@ ' + ' ; '.join(' '.join([k, c['o'], *c['mod'], *([c['nhin']] if c.get('nhin') else []), *[c[x] for x in ('y', 'on') if c.get(x)]]) for k, c in co))
        R += [f"@ {k} {c['hold']}" for k, c in co if c.get('hold')]
        if s.p: R.append('p ' + ' '.join(s.p))
        if s.fx: R.append(s.fx)
        return R
KHOI = re.compile(r'<<<(CHEN|SUA|XOA|CAT) +(\d+)(?: *- *(\d+))? *(\|[^\n>]*)?>*\n(.*?)\n?>>>', re.S)
def tach(r):
    R = []
    for m in KHOI.finditer(r + '\n>>>'): a = int(m[2]); R.append((m[1], a, int(m[3] or a), (m[4] or '').strip('| '), [re.sub(r'^\d+\t', '', l).strip() for l in m[5].split('\n') if l.strip()]))
    return R
DAN = re.compile(r'(@ |! ?\w|fx!? |sfx |p |~ ?\.?\d)')
def hop(L, k):   # khối có hợp lệ về hình thức không
    q, a, b, dau, moi = k
    if not (1 <= a <= b <= len(L)) or b - a > 24: return False
    cu = [l.strip() for l in L[a - 1:b]]
    if q == 'CAT': return dau.count('|') >= 2 and not any(l.startswith(('==', '#')) or LOI.match(l) and not l.startswith('N') for l in cu) and any(l.startswith('N') for l in cu + ['']) | any(l.startswith('~') for l in moi) and all(DAN.match(l) or re.fullmatch(r'\[\d+\]', l) for l in moi)
    if not all(DAN.match(l) for l in moi): return False
    return q == 'CHEN' or all(DAN.match(l) or not l for l in cu)
def ap(t, ks):   # áp các khối lên bản gốc, từ dưới lên; cảnh cắt xong thì dựng lại sân
    L = t.split('\n'); O = L[:]; ks = sorted(ks, key=lambda k: (-k[1], k[0] == 'CHEN'))
    tren = 10 ** 9
    for q, a, b, dau, moi in ks:
        if q == 'CHEN':
            if a < tren: L[a:a] = moi; tren = a + 1
            continue
        if b >= tren: continue
        tren = a
        if q != 'CAT': L[a - 1:b] = [] if q == 'XOA' else moi; continue
        s = San(); dau_canh = 0
        for i in range(a - 1):
            if O[i].startswith('=='): dau_canh = i
            s.doc(O[i])
        truoc = s.loi == 0
        for l in O[a - 1:b]: s.doc(l)
        con = [l for l in O[a - 1:b] if LOI.match(l.strip())]; so = [i for i in range(a, b + 1) if LOI.match(O[i - 1].strip())]; than = []; da = set()
        for l in moi:
            m = re.fullmatch(r'\[(\d+)\]', l)
            if m:
                i = int(m[1])
                if i in so and i not in da: than.append(O[i - 1]); da.add(i)
            else: than.append(l)
        than += [O[i - 1] for i in so if i not in da]
        khoi = [f'== Bóng linh thú | {dau}', *than]; sau = next((l for l in O[b:] if l.strip()), '')
        if truoc:   # chưa có lời nào trong cảnh: cảnh cắt đứng trước cả cảnh ấy
            L[a - 1:b] = [l for l in O[a - 1:b] if not LOI.match(l.strip()) and not l.startswith(('~', '!'))]; L[dau_canh:dau_canh] = [*khoi, '']; tren = dau_canh + 1
        else: L[a - 1:b] = ['', *khoi, ''] + ([] if sau.startswith(('==', '#')) or not sau else s.lai(O[b:]))
    return '\n'.join(L)
# ————— luật bằng máy —————
def luat(ma, t):
    ids = chinh(ma, t); V = vai(t); L = t.split('\n'); R = []; s = San(); i = next(i for i, l in enumerate(L) if l.startswith('== @intro'))
    j = next((j for j in range(i + 1, len(L)) if L[j].startswith('==') or L[j].startswith('#')), len(L)); thu = next((x for x in ids if V[x][:4] == 'lt:D'), ids[0])
    if not any(re.search(rf'[@;] *{thu}\b', l) for l in L[i + 1:j]): L[i + 1:j] = [f'@ {thu} C nghiem', *[l for l in L[i + 1:j] if not l.startswith('@')]]
    for l in L:   # người nhìn thứ ở hẳn sau lưng mình: xoay nghiêng 3/4 để cận cảnh còn thấy mặt
        q = l.strip(); s.doc(q if not q.startswith('@') else re.sub(r' yaw=\S+', '', q))
        if q.startswith('@'):
            ph = []
            for part in q[1:].split(';'):
                part = part.strip(); k = part.split()[0] if part.split() else ''; part = re.sub(r' yaw=\S+', '', part)
                if k in V and V[k][:2] == 'ng' and k in s.v:
                    c = s.v[k]; g = s.v.get((c.get('nhin') or '>')[1:]); a, b = cho(c['o']), g and cho(g['o'])
                    if a and b and not part.count('->O'):
                        th = math.atan2(b[0] - a[0], b[1] - a[1])
                        if abs(th) > 1.9: part += f' yaw={68 if (th if abs(th) < 3.1 else -a[0] or 1) > 0 else -68}'; c['xoay'] = 1
                        elif c.pop('xoay', 0): part += ' yaw=-'
                    elif c.pop('xoay', 0): part += ' yaw=-'
                ph.append(part)
            R.append('@ ' + ' ; '.join(ph))
        else: R.append(l)
    return '\n'.join(R)
def xa(ma, t):   # thú lảng vảng mà người trong cảnh không hay biết: đẩy từ sát lưng ra rất xa phía sau
    V = vai(t); ids = [k for k in chinh(ma, t) if V[k][:4] == 'lt:D']; L = t.split('\n'); dau = [i for i, l in enumerate(L) if l.startswith('==')] + [len(L)]
    for a, b in zip(dau, dau[1:]):
        if '@intro' in L[a] or re.search(r'lt:K', L[a]): continue
        doan = '\n'.join(L[a:b]); khac = {m for m in re.findall(r'(?:@|;) *([a-z][a-z0-9]*)', doan)} - set(ids)
        for k in ids:
            if not khac or f'>{k}' in doan or re.search(rf'(?m)^! *(?:two|ots|group)\b.*\b{k}\b|^{k.upper()}\b', doan) or re.search(rf'(?:@|;) *{k}\b[^;\n]*(?<!-)>[a-z]', doan): continue
            for i in range(a, b):
                if L[i].startswith('@'): L[i] = '@' + ';'.join(re.sub(r'(?<![\w-])(->)?(?:X|B)(C|L|R)\d?\b', r'\1W\2', p) if p.split()[:1] == [k] else p for p in L[i][1:].split(';'))
    return '\n'.join(L)
# ————— xin khối dàn cảnh —————
HE = open(f'{H}/hinh.md', encoding='utf-8').read() if os.path.exists(f'{H}/hinh.md') else ''
def ban(t, F, ids):   # bản rút gọn có số dòng, giây, dấu ★ chỗ thú đã là chủ thể
    R = []; q = iter(F['lines']); ids = set(ids); body = False
    for n, l in enumerate(t.split('\n'), 1):
        s = l.strip()
        if s == 'cast:': body = True
        if not body or not s or s.startswith(('sfx', 'p ')): continue
        if LOI.match(s) and s != 'cast:' and '|' not in s:
            x = next(q); a, b = x['at'], x['at'] + x['dur']; co = sum(max(0, min(b, h['t1']) - max(a, h['t0'])) for h in F['shots'] if set(h['subj']) & ids); m = LOI.match(s)
            s = f"{'★' if co > .5 * x['dur'] else ''}[{x['dur'] + .55:.0f}s] " + (s if m[1] == 'N' else f"{m[1]}: {m[3][:64]}")
        R.append(f'{n}\t{s}')
    return '\n'.join(R)
def sua(ma, them=''):
    d = f'{FILMS}/{ma.lower()}'; f = f'{d}/film.txt'; goc = open(f, encoding='utf-8').read(); t = luat(ma, goc); e, F = thu(d, t)
    if e: t = goc; e, F = thu(d, t)
    if e: print(ma, 'không dựng được:', e, flush=True); return
    ids = chinh(ma, t); D = do(F, ids); tl = dich(ma); phut = P[ma]['phut']
    print(ma, 'trước:', D, flush=True)
    if D['phan'] >= tl and 0 <= D['dau'] <= 15 and not them: return luu(ma, t, D)
    V = vai(t); mota = '\n'.join(f"- {k} = {V[k]} {kiem.DM.get(V[k][3:], {}).get('ten', '')}: động tác {' '.join(kiem.DM.get(V[k][3:], {}).get('dongtac', [])) or 'như người'}" + (f"; cỡ (rộng, cao, dài) {kiem.DM[V[k][3:]].get('co')} m" if V[k][3:] in kiem.DM else '') for k in ids)
    can = (tl + .07 - D['phan']) * F['dur']; du = max(20, (1.065 - D['phut'] / phut) * phut * 60)
    k = json.load(open(viet.KEHOACH))[ma]
    q = f"""PHIM {ma} · {P[ma]['ten']}
LINH THÚ CHÍNH (chỉ các mã này được tính):
{mota}
Cú đảo của phim (đừng để hình làm lộ trước): {k['dao']}
Bối cảnh phim đang dùng: {', '.join(k['canh'])}

HIỆN GIỜ: thú là chủ thể {D['phan'] * 100:.0f} % phim, xuất hiện lần đầu ở giây {D['dau']:.0f}. ĐÍCH: xuất hiện trước giây 12 của phim (thẻ tựa chiếm 3 giây đầu) và thêm chừng {can:.0f} giây có thú trong khung. Cộng số giây ghi ở đầu mỗi câu để chắc là đủ. Nhịp nghỉ và cảnh thêm vào không được làm phim dài thêm quá {du:.0f} giây (mỗi cảnh cắt tốn chừng 4 giây chuyển cảnh).
{them}
KỊCH BẢN (số dòng, tab, nội dung; dòng tiếng động và đạo cụ đã ẩn; ★ là chỗ thú đã trong khung; [7s] là độ dài câu):
{ban(t, F, ids)}"""
    r = claude.goi('kich-ban-hinh', ma, q, system=[{'type': 'text', 'text': HE, 'cache_control': {'type': 'ephemeral', 'ttl': '1h'}}], max_tokens=16000, effort=os.environ.get('SUC_HINH', 'low'), tran=viet.TRAN)
    open(f'{d}/_hinh.txt', 'w', encoding='utf-8').write(r); return va(ma, t, r)
def va(ma, t, r):
    d = f'{FILMS}/{ma.lower()}'; phut = P[ma]['phut']; L = t.split('\n'); ids = chinh(ma, t); ks = tach(r); tot = [k for k in ks if hop(L, k)]; bo = len(ks) - len(tot)
    def on(ks):
        try: x = viet.chuan(luat(ma, xa(ma, ap(t, ks))))
        except Exception as e: return None, None, repr(e)
        w = f'{d}/_thu'; e, F = thu(d, x)
        if e: return x, None, e
        s = kiem.soi(f'{w}/film.txt', phut); return x, F, s['loi'][0] if s['loi'] else ('dài' if s['lech'] > .08 else None)
    x, F, e = on(tot)
    if e:   # nhặt từng khối, khối nào hỏng thì bỏ
        giu = []
        for k in tot:
            _, F1, e1 = on(giu + [k])
            if not e1: giu.append(k)
            else: bo += 1; print('   bỏ', k[0], k[1], str(e1)[:110], flush=True)
        x, F, e = on(giu); tot = giu
    if e: print(ma, 'HỎNG', e, flush=True); return
    # lời phải y nguyên
    lg = lambda s: [l.strip() for l in s.split('\n') if LOI.match(l.strip()) and '|' not in l]
    if lg(x) != lg(t): print(ma, 'HỎNG: lời bị đổi', flush=True); return
    D = do(F, ids); print(ma, f'sau: {D} · {len(tot)} khối, bỏ {bo}', flush=True); luu(ma, x, D); return D
def luu(ma, x, D=None):
    d = f'{FILMS}/{ma.lower()}'; f = f'{d}/film.txt'; cu = open(f, encoding='utf-8').read()
    if x != cu: open(f'{d}/film.truoc_hinh.txt', 'w', encoding='utf-8').write(cu) if not os.path.exists(f'{d}/film.truoc_hinh.txt') else None; viet.ghi(f, x)
    if D: S = json.load(open(f'{d}/_viet.json')); S['hinh'] = D; viet.ghi(f'{d}/_viet.json', S)
    dung(d); return D
def bang(ds):
    print('phim | phút | lệch | thú chính | mọi linh thú | lần đầu | thẻ tựa'); 
    for m in ds:
        d = f'{FILMS}/{m.lower()}'
        if not os.path.exists(f'{d}/film.txt'): continue
        e, F = dung(d)
        if e: print(m, 'LỖI', e); continue
        D = do(F, chinh(m, open(f'{d}/film.txt', encoding='utf-8').read())); print(f"{m} | {D['phut']:.1f} | {(D['phut'] / P[m]['phut'] - 1) * 100:+.1f}% | {D['phan'] * 100:.0f}% | {D['lt'] * 100:.0f}% | {D['dau']:.0f}s | {'có' if D['tua'] else 'KHÔNG'}{'' if D['phan'] >= dich(m) and 0 <= D['dau'] <= 15 else '  <- dưới đích'}")
if __name__ == '__main__':
    a = sys.argv[1:]; ds = [x for x in a[1:] if x in P] or sorted(P)
    if a[:1] == ['do']: bang(ds)
    elif a[:1] == ['may']:
        for m in ds: t = open(f'{FILMS}/{m.lower()}/film.txt', encoding='utf-8').read(); x = luat(m, xa(m, t)); e, F = thu(f'{FILMS}/{m.lower()}', x); print(m, e or do(F, chinh(m, x))); e or luu(m, x)
    elif a[:1] == ['va']: m = ds[0]; d = f'{FILMS}/{m.lower()}'; va(m, luat(m, open(f'{d}/film.txt', encoding='utf-8').read()), open(f'{d}/_hinh.txt', encoding='utf-8').read())
    elif a[:1] == ['sua']:
        lg = int(a[a.index('--luong') + 1]) if '--luong' in a else 3; hang = collections.deque(m for m in ds if json.load(open(f'{FILMS}/{m.lower()}/_viet.json')).get('xong')) if len(ds) > 0 else []; dung_lai = threading.Event()
        def tho():
            while hang and not dung_lai.is_set():
                m = hang.popleft()
                try: sua(m)
                except claude.HetHanMuc as e: print(m, e, flush=True); dung_lai.set()
                except Exception as e: print(m, 'HỎNG', type(e).__name__, str(e)[:200], flush=True); open(f'{viet.RIENG}/loi.log', 'a').write(f'{time.ctime()} {m}\n{traceback.format_exc()}\n')
        T = [threading.Thread(target=tho) for _ in range(min(lg, len(hang)))]; [(x.start(), time.sleep(8)) for x in T]; [x.join() for x in T]
    else: print(__doc__)
