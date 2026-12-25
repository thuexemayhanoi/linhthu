#!/usr/bin/env python3
"""film.json + voice/ → out/mix.wav (48 kHz stereo) + lips.json + out/mix.json (số đo từng câu). Chạy trong thư mục phim: python ../_lib/mix.py
Nhạc O01–O40 và tiếng động P001–P150 lấy trong channels/linh-thu-thuy-mac (dò tự động, hoặc đặt LINHTHU). --lips: chỉ ghi khẩu hình."""
import json, os, re, sys, subprocess, time, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sfxkit as K; from sfxkit import *; from direct import khi, LA_O
F = json.load(open('film.json')); DUR = F['dur']; N = int(DUR * SR) + SR; f32 = np.float32; K.reseed(F['seed']); rng = K.rng; FPS = 24; T0 = time.time()
MOI = json.load(open('voice/moi.json')) if os.path.exists('voice/moi.json') else {}; LT = any((s.get('lt') for s in F['scenes'])) or any(LA_O.match(s.get('mood') or '') for s in F['scenes'])
def load(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
# Ba đường tiếng (giọng, nhạc, còn lại) đủ cho phim 40 phút trong khoảng 3 GB. Nền và tiếng động nhường lời ngay lúc đặt vào nên không cần đường riêng.
class Duong:
    def __init__(s, b, g=1.0, nhuong=0.0): s.b, s.g, s.nhuong = b, g, nhuong
g = np.zeros(int(DUR * 100) + 400); gN = g.copy()
def bao(a, n, e): return np.interp((np.arange(n) + a) / (SR / 100), np.arange(len(e)), e).astype(f32)   # hình bao 100 Hz → từng mẫu
def put(D_, x, at, gg=1.0, pan=0.0, them=None):
    if x is None: return
    dst = D_.b; x = np.asarray(x, f32); s = int(at * SR)
    if s < 0: x = x[-s:]; s = 0
    e = min(N, s + len(x))
    if e <= s: return
    x = x[:e - s]; k = gg * D_.g
    if D_.nhuong: k = k * (1 - D_.nhuong * np.minimum(1, bao(s, e - s, g)))
    if them is not None: k = k * (1 - .8 * bao(s, e - s, them))
    if x.ndim == 1: x = x * k; dst[s:e, 0] += x * min(1, 1 - pan); dst[s:e, 1] += x * min(1, 1 + pan)
    else: dst[s:e] += x * (k[:, None] if np.ndim(k) else k)
moi_ = lambda: np.zeros((N, 2), f32)
# ———— bối cảnh: phòng vang + tiếng nền ————
SET4 = dict(coloa='nui', nhasan='rung', bacthang='nui', lut='bien', vongphu='nui', trangda='dem', dongtien='nui', thiendinh='may', tayho='lang', honmang='hang', samac='cat', batu='cho', nhanhat='lang', daoquy='bien', mecung='hang', hylap='nui', phoau='cho', khieuvu='cung', xuongo='nha', bungca='thuycung', gachvang='lang', vuonla='lang', laubang='tuyet')   # bối cảnh mới dùng nền tiếng của bối cảnh gần giống
#        vang giây, trễ giây, mức dB so với giọng, lọc trầm, lọc bổng, [vọng: giây, mức]
PHONG = {'hang': (2.1, .035, -16.5, 160, 3600, [(.19, .3)]), 'dien': (1.6, .035, -17.5, 200, 4200, []), 'chua': (1.5, .03, -17.5, 200, 4000, []), 'nha': (.42, .012, -18, 180, 5000, []), 'ngoai': (.3, .02, -24, 250, 5000, []), 'vuc': (1.5, .05, -18, 250, 3200, [(.31, .4), (.62, .18)]), 'nuoc': (1.2, .015, -17, 100, 1700, []), 'may': (2.6, .05, -18.5, 300, 5200, [])}
K_PH = dict(K03='nha', K06='dien', K07='dien', K09='hang', K10='dien', K11='dien', K12='dien', K13='hang', K02='dien'); I_PH = dict(I04='vuc', I13='nuoc', I14='may', I15='may'); ST_PH = dict(hang='hang', cung='dien', chuatrong='chua', thuycung='nuoc')
def phong(s):
    lt = s.get('lt')
    if not lt: st = s['set'].split()[0]; return ST_PH.get(SET4.get(st, st))
    if lt.get('K'): return K_PH.get(lt['K'], 'nha')
    return 'nuoc' if 'J06' in (lt.get('J') or []) else I_PH.get(lt.get('I'), 'ngoai')
_ir = {}
def vang_phong(w, k):
    if k not in _ir: rt, tre, dB, lo, hi, V = PHONG[k]; m = int(rt * SR); r = np.random.default_rng(5); ir = np.stack([bp(r.standard_normal(m) * np.exp(-6.9 * np.arange(m) / m), lo, hi) for _ in (0, 1)], 1); ir *= 10 ** (dB / 20) / np.sqrt((ir ** 2).sum(0)); o = np.zeros((m + int((tre + 1) * SR), 2)); a = int(tre * SR); o[a:a + m] = ir; [o.__setitem__((slice(a + int(t * SR), a + int(t * SR) + m // 2),), o[a + int(t * SR):a + int(t * SR) + m // 2] + ir[:m // 2] * q) for t, q in V]; _ir[k] = o[:a + m + int(max([t for t, _ in V] or [0]) * SR)]
    return np.stack([fftconvolve(w, _ir[k][:, c]) for c in (0, 1)], 1).astype(f32)
# ———— giọng + khẩu hình ————
lips = {}; room = np.zeros(int(.09 * SR)); room[0] = 1; room[int(.023 * SR)] = .16; room[int(.041 * SR)] = .1; room[int(.067 * SR)] = .05
def xof(who, t): 
    for k in F['tracks'].get(who, []):
        if k['t0'] - .05 <= t < k['t1']: return k['x']
    return 0
def lkf(x):   # độ to của phần có tiếng (gần đúng trọng số K), dBFS
    h = SR // 20; n = max(1, len(x) // h)
    y = x + .55 * hp(x, 1500, 1); r = np.sqrt((np.pad(y, (0, max(0, h - len(y))))[:n * h].reshape(n, h) ** 2).mean(1)); return 20 * np.log10(np.sqrt((r[r > r.max() * .1] ** 2).mean()) + 1e-9)
GIONG = []; DO = {}; duck = np.zeros_like(g); duckN = np.zeros_like(g)
for l in F['lines']:
    lid = l['id']; f = f'voice/{lid}.wav'; nar = l['who'] == 'N'; n = sf.info(f).frames
    if lid in MOI and abs(len(MOI[lid]) - n // (SR // FPS)) <= 1: lips[lid] = MOI[lid]          # đo trên tiếng chưa vang: miệng khép đúng lúc ngừng lời
    else:
        w, sr = sf.read(f); w = w if w.ndim == 1 else w.mean(1); assert sr == SR
        hop = sr // FPS; m = len(w) // hop; r = np.sqrt((w[:m * hop].reshape(m, hop) ** 2).mean(1)); lips[lid] = [round(float(x), 2) for x in np.convolve(np.clip(r / (np.percentile(r, 95) + 1e-9), 0, 1), [.2, .6, .2], 'same')]
    a, b = int(l['at'] * 100), int((l['at'] + n / SR) * 100); q = 1 + float(np.clip((-2 - l.get('gain', 0)) * .045, 0, .22)); duck[max(0, a - 10):b + 35] = np.maximum(duck[max(0, a - 10):b + 35], q)   # câu nói nhỏ thì nhạc nhường sâu hơn
    if nar: duckN[max(0, a - 4):b + 5] = 1
json.dump(lips, open('lips.json', 'w'), separators=(',', ':'))
if '--lips' in sys.argv: sys.exit()
for src, dst, len_, xuong in ((duck, g, .15, .022), (duckN, gN, .3, .1)):
    y = 0.0
    for i, d in enumerate(src): y += (d - y) * (len_ if d > y else xuong); dst[i] = y
voice, music, rest = moi_(), moi_(), moi_(); vo, amb, fx, vg = Duong(voice), Duong(rest, .9, .35), Duong(rest, .8, .58), Duong(rest)
for l in F['lines']:
    lid = l['id']; nar = l['who'] == 'N'; w, _ = sf.read(f'voice/{lid}.wav', dtype='float32'); w = w if w.ndim == 1 else w.mean(1); n = len(w); fd = f'voice/duoi/{lid}.wav'; coduoi = os.path.exists(fd)
    if coduoi: d, _ = sf.read(fd, dtype='float32'); o = np.zeros(n - int(.06 * SR) + len(d), f32); o[:n] = w; o[-len(d):] += d; w = o   # đuôi vang của chính giọng (rồng, tiên, vọng xa)
    w = nen(hp(w, 85 if nar else 65), thr=.3, ratio=3); sc = F['scenes'][l['scene']]; ph = phong(sc); pan = 0 if nar else float(np.clip(xof(l['who'], l['at']) * .05, -.16, .16))
    if not nar and not sc.get('lt'): w = fftconvolve(w, room)[:len(w)]
    if 'gain' not in l: w = norm(w, .8) * (.95 if nar else 1.0)
    else: w = w * 10 ** ((-20 + l['gain'] * .8 - lkf(w[:n])) / 20); a = np.abs(w); w = np.where(a > .6, np.sign(w) * (.6 + .28 * np.tanh((a - .6) / .28)), w)     # cùng độ to nền cho mọi giọng, rồi cộng độ to của chỉ đạo
    put(vo, w, l['at'], 1.0, pan); DO[lid] = [l['who'], n, float(np.abs(w).max())]
    if not nar and ph: put(vg, vang_phong(w[:n], ph) * (.45 if coduoi else 1), l['at'], 1.0, 0, gN)     # người kể không vang; đuôi vang của vai nhường khi người kể nói
# ———— nhạc theo tâm trạng cảnh ————
MD = os.environ.get('MUSIC', '/home/claude/vy_now/cine3d/music/cine3d'); sh = [-2, -1, 0, 1, 2, -3, 3][F['seed'] % 7]; rate = 2 ** (sh / 12)
N4 = os.path.join(HERE, '..', '..', 'assets', 'nhac4')   # 14 bản tự sáng tác (music4.py): ghi thẳng tên bản vào ô tâm trạng
NO = f'{KENH}/music' if KENH else ''; CUE = {c['name']: c for c in json.load(open(f'{NO}/cues.json'))} if KENH else {}
def bed(k):
    x = load(f'{N4}/{k[3:]}.ogg' if k.startswith('n4:') else f'{MD}/{k}.ogg'); L = int(len(x) / rate); i = np.linspace(0, len(x) - 1, L); return np.stack([np.interp(i, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1).astype(f32)
def cue(k):   # O01–O40: file trong repo đã nối vòng sẵn; chỗ hẫng ghi ở cues.json › bo thì cắt bỏ, nối chồng 1,5 giây (như lay_nhac.py)
    x = load(f'{NO}/audio/{k}.ogg'); bo = CUE[k].get('bo')
    if bo: a, b = int(bo[0] * SR), int(bo[1] * SR); h = SR * 3 // 2; u = np.linspace(0, np.pi / 2, h, dtype=f32)[:, None]; x = np.concatenate([x[:a - h], x[a - h:a] * np.cos(u) + x[b:b + h] * np.sin(u), x[b + h:]])
    m = len(x) // 4800; r = np.sqrt((x[:m * 4800].reshape(m, 4800, 2) ** 2).mean((1, 2))); w = np.hanning(61); R = np.sqrt(np.fft.irfft(np.fft.rfft(r ** 2) * np.fft.rfft(np.roll(np.pad(w / w.sum(), (0, m - 61)), -30)), m).clip(1e-12))   # độ to trung bình 6 giây, vòng tròn cho khớp chỗ nối
    t = np.sqrt((r[r > r.max() * .1] ** 2).mean()); k = np.clip((t / R) ** .6, .6, 2.6); return x * (np.interp(np.arange(len(x)) / 4800 - .5, np.arange(m), k, period=m) * 10 ** (NEN_O / 20) / t).astype(f32)[:, None]    # san bớt chỗ quá nhỏ, quá to: nhạc nền đều dưới lời kể
NEN_O = -25.0; MUC_O = {'giao-tranh': 2, 'hung-trang': 1.5, 'cung-dinh': .5, 'bi-an': -1, 'huyen-ao': -.5}   # mức nhạc lúc không lời (dBFS) và cộng trừ theo không khí
MOOD = {'vui': ['lowpoly', 'th:vui'], 'hai': ['claymation', 'th:vui'], 'diu': ['th:diu', 'stylized'], 'buon': ['th:buon'], 'bian': ['th:bian', 'photoreal'], 'cang': ['photoreal'], 'sang': ['lowpoly', 'celshaded'], 'hung': ['celshaded', 'photoreal']}
LV = {'photoreal': .85, 'lowpoly': .72, 'stylized': .8, 'claymation': .66, 'celshaded': .72, 'th:diu': .95, 'th:buon': 1.0, 'th:bian': 1.0, 'th:vui': .8}; TR = {}; cnt = {}
def track(k):
    if k not in TR:
        while len(TR) > 3: TR.pop(next(iter(TR)))                                    # giữ vài bản gần nhất cho đỡ tốn bộ nhớ
        TR[k] = theme(k[3:], F['seed']) if k.startswith('th:') else cue(k) if LA_O.match(k) else norm(bed(k), .5).astype(f32)
    return TR[k]
for f4 in sorted(os.listdir(N4)) if os.path.isdir(N4) else []:
    if f4.endswith('.ogg'): MOOD[f4[:-4]] = ['n4:' + f4[:-4]]; LV['n4:' + f4[:-4]] = .8
for x in sorted({s['mood'] for s in F['scenes']} - set(MOOD)):
    if LA_O.match(x) and x in CUE and os.path.exists(f'{NO}/audio/{x}.ogg'): MOOD[x] = [x]; LV[x] = 10 ** (MUC_O.get(khi(x), 0) / 20)
    elif LA_O.match(x): sys.exit(f'✗ thiếu nhạc {x}: ' + (f'không có {NO}/audio/{x}.ogg' if KENH else 'không thấy channels/linh-thu-thuy-mac, đặt LINHTHU'))
    else: print(f'THIẾU NHẠC {x}: không thấy assets/nhac4/{x}.ogg, dùng tạm nhạc êm')
THAY = dict(vui='O35', hai='O36', diu='O37', buon='O15', bian='O01', cang='O28', sang='O32', hung='O09')   # máy không có bộ nhạc cũ (MUSIC): dùng bản O cùng không khí
for x in {s['mood'] for s in F['scenes']} & set(THAY):
    co = [k for k in MOOD[x] if k.startswith(('th:', 'n4:')) or os.path.exists(f'{MD}/{k}.ogg')]
    if len(co) < len(MOOD[x]): MOOD[x] = co or ([THAY[x]] if CUE else sys.exit(f'✗ thiếu nhạc cho tâm trạng {x}: đặt MUSIC hoặc LINHTHU')); LV.setdefault(THAY[x], 1)
RUN = []   # cảnh liền nhau cùng mã nhạc O: nhạc chạy tiếp, không khởi lại
for s in F['scenes']:
    if RUN and LA_O.match(s['mood']) and RUN[-1][0] == s['mood']: RUN[-1][2] = s['t1']
    else: RUN.append([s['mood'], s['t0'], s['t1']])
for mood, t0, t1 in RUN:
    L = MOOD.get(mood, MOOD['diu']); laO = bool(LA_O.match(L[0])); c = cnt.get(mood, 0 if laO else F['seed']); cnt[mood] = c + 1; k = L[c % len(L)]; tr = track(k); XF = 3.0 if laO else 1.6; n = int((t1 - t0 + XF) * SR); off = int(((c * 23) % 36) * SR) if not k.startswith('th:') else 0; idx = (np.arange(n) + off) % len(tr); env = np.ones(n, f32); fi = min(int(XF * SR), n // 2); u = np.linspace(0, 1, fi, dtype=f32)
    if laO: u = np.sin(u * np.pi / 2)                                                  # hai bản khác nhau: chuyển đều công suất
    else:
        fd = int(.9 * SR)
        for w0 in np.where(np.diff(idx) < 0)[0]: a, b = max(0, w0 - fd), min(n, w0 + fd); env[a:b] = np.minimum(env[a:b], np.abs(np.arange(a, b) - w0) / fd * .85 + .15)
    env[:fi] = np.minimum(env[:fi], u); env[-fi:] = np.minimum(env[-fi:], u[::-1]); at = max(0, t0 - XF / 2)
    for a in range(0, n, 30 * SR): b = min(n, a + 30 * SR); put(Duong(music, .92), tr[idx[a:b]] * (env[a:b] * LV[k] * (1 - .67 * bao(int(at * SR) + a, b - a, g)))[:, None], at + a / SR)
    del idx, env
e = int((DUR - 2.5) * SR); music[e:] *= (np.linspace(1, 0, N - e, dtype=f32) ** .8)[:, None]
# ———— nền theo bối cảnh ————
NIGHT = ('night', 'dusk')
# Linh Thú: nền = vòng lặp tiếng động P.. ở mức dBFS cho trước (I địa hình, J kiến trúc, K nội thất)
NEN_LT = dict(I01=[('P001', -40)], I02=[('P005', -42)], I03=[('P002', -41)], I04=[('P001', -40)], I05=[('P013', -44)], I06=[('P013', -41)], I07=[('P014', -35)], I08=[('P001', -42)], I09=[('P005', -46)], I10=[('P029', -41)], I11=[('P023', -39)], I12=[('P002', -41)], I13=[('P019', -38), ('P018', -46)], I14=[('P002', -46)], I15=[('P143', -48)], J06=[('P019', -42)], J07=[('P084', -46)], J08=[('P084', -42)], J11=[('P012', -45)], K02=[('P021', -42)], K05=[('P021', -50)], K09=[('P142', -47)], K15=[('P012', -44)])
def vong(ma, d, dB, at, pan=0, vao=1.0):   # lặp tiếng nền cho đủ d giây, vào ra êm
    x = mau(ma); n = int(d * SR); y = np.take(x, np.arange(n) % len(x)); f = min(n // 3, int(vao * SR)); y[:f] *= np.linspace(0, 1, f, dtype=f32); y[-f:] *= np.linspace(1, 0, f, dtype=f32); put(amb, y, at, 10 ** (dB / 20) / (np.sqrt((x ** 2).mean()) + 1e-9), pan)
for s in F['scenes']:
    if s.get('lt'):
        lt = s['lt']; t0, d, T = s['t0'], s['t1'] - s['t0'] + 1.0, s['time']; ma = [lt.get('I'), *(lt.get('J') or []), lt.get('K')]
        for k in filter(None, ma):
            for p, dB in NEN_LT.get(k, []): vong(p, d, dB, max(0, t0 - .5))
        if T in NIGHT and lt.get('I') in ('I02', 'I03', 'I04', 'I06', 'I09', 'I12'): vong('P030', d, -44, max(0, t0 - .5), .3)
        if T in NIGHT and lt.get('K') in ('K01', 'K03', 'K04', 'K08', 'K12', 'K14'): vong('P030', d, -52, max(0, t0 - .5), -.4)
        roi = [(p, g_) for k, p, g_ in (('K09', 'P020', .09), ('I05', 'P015', .13), ('I09', 'P061', .1 if T in NIGHT else 0), ('I02', 'P055', .1 if T in ('day', 'dawn') else 0), ('I03', 'P055', .07 if T in ('day', 'dawn') else 0)) if k in ma and g_]   # tiếng lẻ rải thưa
        for p, g_ in roi:
            t = t0 + rng.uniform(.5, 3)
            while t < s['t1'] - 1: put(amb, mau(p), t, g_ * rng.uniform(.7, 1), rng.uniform(-.4, .4)); t += rng.uniform(8, 15)
        continue
    t0, t1 = s['t0'], s['t1']; d = t1 - t0 + .5; tk = s['set'].split(); st = SET4.get(tk[0], tk[0]); T = s['time']; ind = st in ('nha', 'nhagiau', 'cung', 'chuatrong', 'hang', 'phongtay', 'lop', 'bep'); water = st in ('bien', 'thuycung') or 'song' in tk or 'ho' in tk; birds = st in ('lang', 'rung', 'nui', 'ruong', 'dem', 'cho', 'gach', 'kho')
    if not ind and st != 'thuycung':
        w = lp(brown(d), 800) * (.045 if st not in ('nui', 'tuyet', 'cat') else .075); put(amb, w, t0, 1, -.2); put(amb, np.roll(w, 5000), t0, .8, .25)
        if birds and T in ('day', 'dawn'):
            for k in range(int(d / 2.6)): put(amb, chirp(2500 + rng.uniform(0, 1400), rng.uniform(.08, .14), .03), t0 + rng.uniform(0, d - .3), 1, rng.uniform(-.6, .6))
        if T in NIGHT and st not in ('tuyet', 'may', 'bien', 'cat'): put(amb, cricket(d) * .5, t0, 1, .3)
    if ind and T in NIGHT: put(amb, cricket(d) * .22, t0, 1, -.4)
    if st == 'bien': w = lp(brown(d), 500) * .085; k = (1 + np.sin(2 * np.pi * np.arange(len(w)) / SR / 6.5)) * .5; put(amb, w * (.4 + .6 * k), t0, 1, .2)
    elif water: put(amb, bp(brown(d), 200, 1200) * .045, t0, 1, .1)
    if st == 'thuycung': put(amb, lp(brown(d), 220) * .07, t0)
    if st == 'hang': put(amb, lp(brown(d), 180) * .05, t0)
    if st == 'bep' or 'bep' in tk: put(amb, crackle(d) * .7, t0, 1, .3)
    if st == 'cung': put(amb, lp(brown(d), 250) * .025, t0)
    if st == 'cho' or 'cho' in tk[1:]: put(amb, crowd(d) * .8, t0, 1, -.2); put(amb, crowd(d) * .7, t0, 1, .25)
for c in F['crowd']:
    if c['n'] >= 3: d = c['t1'] - c['t0']; g0 = {'ngac': 1.4, 'cuoi': 1.3, 'gian': 1.3, 'so': 1.1}.get(c.get('expr'), .8); put(amb, crowd(d) * g0, c['t0'], 1, -.25); put(amb, crowd(d) * g0 * .8, c['t0'], 1, .25)
# ———— tiếng động theo sự kiện ————
EV = []; ev = lambda t, k, g=1.0, pan=0.0: EV.append((t, k, g, pan)); px = lambda x: float(np.clip(x * .09, -.5, .5))
for i, s in enumerate(F['scenes']):
    if i: ev(s['t0'], 'whoosh', .2 if LT else .5)
ev(.25, 'gong' if F['seed'] % 2 else 'trongmo', .5)
KEU = dict(zip([f'D{i:02d}' for i in range(1, 56)], 'P036 P047 P060 P060 P032 P031 P038 P031 P038 P049 P041 P049 P047 P063 P047 P047 P048 P048 P047 P038 P045 P034 P047 P031 P059 P052 P048 P059 P032 P032 P041 P057 P064 P033 P031 P033 P032 P033 P050 P037 P041 P080 P034 P049 P050 P056 P032 P065 P048 P036 P052 P032 P054 P047 P064'.split()))   # linh thú → tiếng kêu gần nhất
for q in F.get('sfx', []):   # sfx P..*mức trong kịch bản
    p, at, gg = q['id'], q['at'], q.get('gain', .6); r = TIENG.get(p) or sys.exit(f"✗ tiếng động lạ {p}")
    if r.get('vong') and (r['nhom'] == 'Thiên nhiên' or p in ('P142', 'P143', 'P144')): d = max(2.0, min(q.get('dai') or 1e9, F['scenes'][q['scene']]['t1'] + .5 - at)); vong(p, d, -37 + 20 * np.log10(max(gg, .02) / .6), at, 0, .6)     # gió, mưa, nền: kéo tới hết cảnh
    else: ev(at, 'P:' + p, gg)
for cid, tr in F['tracks'].items():
    c = F['cast'][cid]; an = c['animal']; lt = c.get('lt'); big = c['type'] in ('trau', 'bo', 'voi', 'ngua', 'bachma', 'ho', 'sutu', 'gau', 'rong'); lastcry = -99
    for k in tr:
        ps = (k.get('pose') or '').split('+'); d = k['t1'] - k['t0']
        if k.get('mv'):
            run = 'chay' in ps; sp = (.24 if run else .42) if not an else (.18 if run else .34); t = k['t0'] + .1
            if c['type'] not in ('ca', 'ran', 'chim', 'muoi', 'rong', 'hac', 'qua', 'ma') and 'bay' not in ps:
                while t < k['t0'] + k['mv']: ev(t, 'step', (.5 if big else .3) * (1.2 if run else 1), px(k['x'])); t += sp
        if lt and an and KEU.get(lt) and k['t0'] - lastcry > 14 and (k.get('expr') in ('gian', 'gam', 'dau', 'so') or 'gam' in ps) and not any(abs(q['at'] - k['t0']) < 4 and 'P031' <= q['id'] <= 'P065' for q in F.get('sfx', [])): ev(k['t0'] + .2, 'P:' + KEU[lt], .4, px(k['x'])); lastcry = k['t0']
        if an and not lt and k['t0'] - lastcry > 7 and (k.get('expr') in ('gian', 'gam', 'dau', 'so', 'vui', 'cuoi') or k.get('mv') or 'gam' in ps): ev(k['t0'] + .3, 'thu:' + c['type'], .5 if not (k.get('expr') in ('gian', 'gam')) else .8, px(k['x'])); lastcry = k['t0']
        m = {'chop': ('chop', .9), 'cuoc': ('chop', 1.1), 'pound': ('pound', .9), 'cay': None, 'cook': ('bep', 3), 'trongdanh': ('drum', .55), 'danh': ('thwack', .6), 'fight': ('clang', .8), 'strike': ('clang', .9), 'danhtrong': ('drum', .55), 'cheo': ('cheo', 1.5), 'play': ('dan', 4.2), 'sweep': ('quet', 1.0), 'giat': ('splash', 1.4), 'quat': None, 'ngu': None}
        for p in ps:
            if m.get(p):
                n, per = m[p]; t = k['t0'] + .3
                while t < k['t1'] - .3: ev(t, n, .45, px(k['x'])); t += per
        if 'khoc' in ps or k.get('expr') == 'khoc':
            t = k['t0'] + .2; q = 0
            while t < k['t1'] - 1.2 and q < 3: ev(t, 'sob', .5, px(k['x'])); t += 4.5; q += 1
        if 'cuoi' in ps: ev(k['t0'] + .1, 'laughK' if c['type'] in ('be', 'begai', 'tbe', 'tbegai') else 'laughA', .35, px(k['x']))
        if k.get('expr') == 'ngu' and d > 2:
            t = k['t0'] + .8; q = 0
            while t < k['t1'] - 1.4 and q < 4: ev(t, 'snore', .3, px(k['x'])); t += 3.2; q += 1
        if 'nam' in ps and not k.get('expr') == 'ngu' and k['t0'] > F['scenes'][k['scene']]['t0'] + .5: ev(k['t0'] + .05, 'thud', .5, px(k['x']))
        if 'nhay' in ps: ev(k['t0'], 'whoosh', .4)
for f in F['fx']:
    k, a, d = f['k'], f['t0'], f['t1'] - f['t0']
    if k in ('mua', 'bao'):
        put(amb, hp(noise(d + .4), 1500) * .042, a, 1, -.2); put(amb, hp(noise(d + .4), 1700) * .042, a, 1, .2)
        if k == 'bao': put(amb, lp(brown(d + .4), 130) * .12, a)
    if k == 'gio': w = bp(brown(d + .3), 250, 1400) * .12; put(amb, w * (.6 + .4 * np.sin(2 * np.pi * np.arange(len(w)) / SR / 3.1)), a)
    if k in ('bao', 'sam'):
        t = .7
        while t < d: ev(a + t + .15, 'thunder', .75); t += 4.6
    if k in ('lua', 'khoiden'): put(amb, crackle(d) * 1.8, a, 1, .1)
    q = {'haoquang': [(0, 'magic', .7)], 'lunglinh': [(.1, 'chime', .6), (.8, 'chime', .4)], 'bum': [(0, 'boom', .8), (.1, 'magic', .5)], 'nuocban': [(.05, 'bigsplash', .7)], 'vangroi': [(0, 'coins', .7), (.7, 'coins', .6), (1.5, 'coins', .5)], 'bui': [(.05, 'thud', .7)], 'rung': [(0, 'boom', .8), (.8, 'thud', .6)], 'nhac': [(.2, 'dan', .6)], 'than': [(.05, 'tung', .5)], 'hoi': [(.05, 'hoi', .4)], 'tim': [(.1, 'chime', .4)], 'saobang': [(.2, 'chime', .5)], 'sang': [(0, 'magic', .6)]}.get(k, [])
    for dt, n, gg in q: ev(a + dt, n, gg)
S1 = {'whoosh': lambda: whoosh(.6, .45), 'step': lambda: step(.3 + .1 * rng.random()), 'splash': lambda: splash(.6, .45), 'bigsplash': lambda: splash(1.0, 1.1), 'magic': magic, 'chime': lambda: ding(.4), 'thud': lambda: thump(.6, 90), 'boom': lambda: thump(.9, 55), 'thunder': thunder, 'clang': clang, 'dan': dan, 'snore': snore, 'laughK': lambda: laugh(3, True), 'laughA': lambda: laugh(4, False), 'chop': lambda: thump(.5, 140), 'pound': lambda: thump(.75, 70), 'drum': lambda: thump(1.0, 62), 'thwack': lambda: click(1.0, .6), 'sob': sob, 'coins': coins, 'gong': gong, 'trongmo': lambda: np.concatenate([trong(), trong() * .8, trong()]), 'quet': lambda: bp(noise(.45), 1500, 6000) * np.hanning(int(.45 * SR)) * .25, 'cheo': lambda: splash(.35, .6), 'bep': lambda: crackle(2.4), 'tung': lambda: ding(.5), 'hoi': lambda: ding(.35), 'bell': bell}
for t, k, gg, pan in sorted(EV):
    x = beast(k[4:]) if k.startswith('thu:') else mau(k[2:]) * .62 if k.startswith('P:') else S1[k]()
    if k.startswith('thu:') and x is not None: x = norm(x, .5)
    put(fx, x, t, gg, pan)
# ———— canh lời: câu nào nhạc hoặc nền còn sát giọng quá thì hạ thêm đúng đoạn đó ————
CACH = {'nhac': 15.0, 'nen': 13.0}; HA = {}; db = lambda x: 10 * np.log10(x + 1e-12)
def so(l, *Z):   # chênh lệch dB giữa giọng và từng đường, chỉ tính lúc có tiếng nói
    n = DO[l['id']][1]; a = int(l['at'] * SR); b = min(int(DUR * SR), a + n); h = SR // 20; m = max(1, (b - a) // h); p = lambda z: (z[a:a + m * h] ** 2).mean(1).reshape(m, h).mean(1); r = p(voice); c = r > r.max() * .01; gv = db(r[c].mean()); return [gv - db(p(z)[c].mean()) for z in Z]
for ten, dst in (('nhac', music), ('nen', rest)):
    H = np.zeros(len(g))
    for l in F['lines']:
        d = CACH[ten] + (2 if l.get('kieu') in ('thitham', 'be') else 0) - so(l, dst)[0]
        if d > 0: a, b = int(l['at'] * 100), int(l['at'] * 100 + DO[l['id']][1] / SR * 100); H[max(0, a - 5):b + 6] = np.maximum(H[max(0, a - 5):b + 6], min(d, 14))
    if H.any():
        w = np.hanning(41); H = np.maximum(H, np.convolve(np.maximum.reduce([np.roll(H, k) for k in range(-20, 21)]), w / w.sum(), 'same')); HA[ten] = int((H > .5).sum() / 100)
        for a in range(0, N, 20 * SR): b = min(N, a + 20 * SR); dst[a:b] *= (10 ** (-bao(a, b - a, H) / 20))[:, None]
# ———— gộp + đo: từng khúc 20 giây, ghi thẳng ra file ————
os.makedirs('out', exist_ok=True); M = int(DUR * SR); B = 20 * SR; pk = 0.0; W = np.zeros(8)
gop = lambda a, b: np.tanh((voice[a:b] + music[a:b] + rest[a:b]) * .9) / .9
for a in range(0, M, B): pk = max(pk, float(np.abs(gop(a, min(M, a + B))).max()))
kk = min(1, .97 / pk)
with sf.SoundFile('out/mix.wav', 'w', SR, 2, 'PCM_24') as f:
    for a in range(0, M, B):
        b = min(M, a + B); f.write((gop(a, b) * kk).astype(f32)); m = bao(a, b - a, g) > .8; p = [(z[a:b] ** 2).mean(1) for z in (voice, music, rest)]; W += [m.sum(), *(q[m].sum() for q in p), (~m).sum(), *(q[~m].sum() for q in p)]
C = []
for l in F['lines']:
    who, n, dinh = DO[l['id']]; a = int(l["at"] * SR); cn, cr = map(float, so(l, music, rest)); C.append({'id': l['id'], 'who': who, 'kieu': l.get('kieu'), 'to': round(float(lkf(voice[a:min(M, a + n)].mean(1))), 1), 'dinh': round(20 * np.log10(dinh + 1e-9), 1), 'cach_nhac': round(cn, 1), 'cach_nen': round(cr, 1)})
cat = 0
for a in range(0, M, B): cat += int((np.abs(gop(a, min(M, a + B)) * kk) >= .999).sum())
thap = [c['id'] for c in C if c['cach_nhac'] < 9 or c['cach_nen'] < 9]; import resource; ram = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1048576
json.dump({'giay': round(DUR, 1), 'giay_may': round(time.time() - T0, 1), 'ram_GB': round(ram, 2), 'mau_cat_dinh': cat, 'cau': C, 'giong_bi_lan': thap}, open('out/mix.json', 'w'), ensure_ascii=False)
print(f"out/mix.wav {DUR:.1f}s · {len(EV)} tiếng động · khi có lời: giọng {db(W[1] / max(1, W[0])):.1f} dB, nhạc {db(W[2] / max(1, W[0])):.1f}, nền+foley {db(W[3] / max(1, W[0])):.1f} · lúc nghỉ: nhạc {db(W[6] / max(1, W[4])):.1f} · đỉnh cắt {cat} · RAM {ram:.1f} GB · {time.time() - T0:.0f} s máy" + (f" · giọng dễ bị lấn: {' '.join(thap)}" if thap else ''))
