#!/usr/bin/env python3
"""direct.json + segs.json → voice/lNNN.wav: đọc mỗi câu vài lần, chọn bản hợp cảm xúc, biến giọng theo vai (N01–N30) và theo câu, rồi ghép. Chạy bằng python của vieneu-tts trong thư mục phim.
  VTTS=<vendor/vieneu-tts/scripts> python -I ../_lib/say.py [--uoc]        --uoc: chỉ ước tính thời gian, không đọc
Whisper nghe bản ĐÃ xử lý: chưa rõ thì giảm dần hiệu ứng, vẫn chưa rõ thì đổi lần đọc. Câu xong nằm ở voice/cau/: chạy lại là làm tiếp chỗ dở.
Biến môi trường: LUONG số luồng · SAY_PHUT dừng gọn sau bấy nhiêu phút (mã thoát 75, chạy lại để làm tiếp) · SAY_PHAN=1/4 chỉ làm phần 1 trong 4 (chạy song song nhiều tiến trình, cuối cùng chạy một lần không đặt SAY_PHAN để gom)
Ra: voice/lNNN.wav (+ voice/duoi/lNNN.wav: đuôi vang), parts.json, moi.json (khẩu hình đo trên tiếng chưa vang), takes.json, bao_cao.json"""
import sys, os, glob, json, re, hashlib, shutil, subprocess, time, unicodedata, resource
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from direct import kenh, LA_N
KENH = kenh(); D = json.load(open('direct.json')); S = json.load(open('segs.json'))['segments']; LUONG = int(os.environ.get('LUONG', 0)); BASE = float(os.environ.get('SPEED', .95)); SR = 48000; PB = 6
SO = json.load(open(f'{KENH}/voices/voice_bible.json'))['giong'] if KENH else {}
def split(t):
    p = re.split(r'(?<=[.!?…])\s+', t.strip()); out = []
    for x in p:
        if out and not out[-1].endswith('…') and (min(len(out[-1].split()), len(x.split())) < 3 or len((out[-1] + ' ' + x).split()) <= 9): out[-1] += ' ' + x   # câu cụt đọc liền câu bên cạnh mới tự nhiên
        else: out.append(x)
    return out
thieu = sorted({s['voice'] for s in S if LA_N.match(s['voice']) and s['voice'] not in SO})
if thieu: sys.exit(f'✗ giọng {", ".join(thieu)} không có trong voice_bible.json' + ('' if KENH else ' (không thấy channels/linh-thu-thuy-mac: đặt LINHTHU=<thư mục đó>)'))
if '--uoc' in sys.argv:   # đo trên 4 nhân rảnh: đọc ≈ 1,1 giây máy cho 1 giây tiếng ở 2 luồng; nghe lại ≈ 0,8 giây mỗi đoạn người kể, 6 giây mỗi đoạn của vai (kể cả thử lại); xử lý ≈ 0,15
    P_ = [len(split(s['text'])) for s in S]; tu = sum(len(s['text'].split()) for s in S); T = sum(len(s['text'].split()) / 3.1 * D[f'l{i:03d}']['takes'] for i, s in enumerate(S)); giay = T * 1.1 + sum(p * (.8 if s['voice'] in ('N01', 'Ngọc Linh') else 6) for p, s in zip(P_, S)) + tu / 3.1 * .15
    print(json.dumps({'cau': len(S), 'doan': sum(P_), 'tu': tu, 'tieng_phut': round(tu / 3.1 / 60, 1), 'may_phut_2_luong': round(giay / 60, 1)}, ensure_ascii=False)); sys.exit()
V = os.environ.get('VTTS') or next(iter([p for p in [os.path.join(KENH or '/', '../../vendor/vieneu-tts/scripts')] if os.path.isdir(p)] + sorted(glob.glob('/root/.claude/skills/synced/*/vieneu-tts/scripts'))), ''); V = os.path.dirname(V) if V.endswith('.py') else V; sys.path.insert(0, V)
import numpy as np, soundfile as sf, vieneu_tts as vt, pyworld as pw
if KENH: sys.path.insert(0, f'{KENH}/voices')
import dung_giong as dg
for q in ('takes', 'cau', 'duoi'): os.makedirs(f'voice/{q}', exist_ok=True)
eng = asr = None; T_ = dict(tts=0, asr=0, f0=0, xuly=0); T0 = time.time(); HAN = float(os.environ.get('SAY_PHUT', 0)) * 60; PHAN = [int(x) for x in os.environ['SAY_PHAN'].split('/')] if os.environ.get('SAY_PHAN') else None
class dem:
    def __init__(s, k): s.k = k
    def __enter__(s): s.t = time.time()
    def __exit__(s, *_): T_[s.k] += time.time() - s.t
def ghi(f, x, sub='PCM_16'): t = f'{f}.{os.getpid()}.wav'; sf.write(t, np.clip(x, -.99, .99), SR, subtype=sub); os.replace(t, f)
def may():
    global eng
    if eng is None: eng = vt.Engine(threads=LUONG)
    return eng
hat = lambda s: int(hashlib.sha1(s.encode()).hexdigest()[:7], 16)
def synth(text, voice, seed, T):
    k = hashlib.sha1(f'{text}|{voice}|{seed}|{T}|2'.encode()).hexdigest()[:16]; f = f'voice/takes/{k}.wav'
    if os.path.exists(f): return sf.read(f, dtype='float32')[0]
    e = may(); v = e.resolve(voice); v = v[0] if isinstance(v, tuple) else v
    with dem('tts'): w = np.asarray(e.synth(e.norm(text), v, seed, T, {}), np.float32)
    a = np.where(np.abs(w) > .006 * max(1e-6, np.abs(w).max() / .5))[0]; w = w[max(0, a[0] - 480):a[-1] + 1440] if len(a) else w; ghi(f, w, 'FLOAT'); return w
def feat(w):
    with dem('f0'): x = np.convolve(w, np.ones(6) / 6, 'same')[::6].astype(np.float64); f, _ = pw.harvest(x, SR // 6, f0_floor=65, f0_ceil=520, frame_period=10); v = f[f > 0]   # 8 kHz là đủ đo cao độ
    if len(v) < 8: return 0, 0
    m = np.median(v); st = 12 * np.log2(v / m); return 12 * np.log2(m / 100), float(np.percentile(st, 90) - np.percentile(st, 10))
nk = lambda s: re.sub(r'[^a-z0-9 ]', '', unicodedata.normalize('NFD', s.lower().replace('đ', 'd')).encode('ascii', 'ignore').decode()).split()
def nghe(w):
    """Whisper nghe → chuỗi chữ không dấu"""
    global asr
    if asr is None:
        from faster_whisper import WhisperModel
        m = os.path.join(os.environ.get('VIENEU_TTS_HOME') or os.path.expanduser('~/.vieneu-tts'), 'models'); m = next((p for p in (m + '/whisper-small', m + '/whisper-large-v3-turbo') if os.path.isdir(p)), 'small'); asr = WhisperModel(m, device='cpu', compute_type='int8', cpu_threads=LUONG)   # mô hình do vieneu-tts/install.sh --with-asr tải về
    with dem('asr'): x = np.convolve(w, np.ones(3) / 3, 'same')[::3].astype(np.float32); h = ' '.join(s.text for s in asr.transcribe(x, language='vi', beam_size=1, temperature=0, condition_on_previous_text=False)[0])
    return ''.join(x for x in nk(may().norm(h) if re.search(r'\d', h) else h) if not re.fullmatch(r'h*m+|h{2,}', x))   # bỏ tiếng hắng giọng
def dich(a, b, ma):
    """khoảng cách sửa giữa lời a và bản nghe b, chia lỗi về từng đoạn: ma[i] = đoạn của chữ thứ i trong a"""
    n, m = len(a), len(b); d = np.zeros((n + 1, m + 1), np.int32); d[0] = np.arange(m + 1); B = np.frombuffer(b.encode(), np.uint8); J = np.arange(m + 1)
    for i in range(1, n + 1):
        r = np.empty(m + 1, np.int32); r[0] = i; r[1:] = np.minimum(d[i - 1, 1:] + 1, d[i - 1, :-1] + (B != ord(a[i - 1]))) if m else 0; d[i] = np.minimum.accumulate(r - J) + J
    loi = {}; i, j = n, m
    while i or j:
        k = ma[max(0, i - 1)] if n else 0
        if i and j and d[i, j] == d[i - 1, j - 1] + (a[i - 1] != b[j - 1]): loi[k] = loi.get(k, 0) + (a[i - 1] != b[j - 1]); i -= 1; j -= 1
        elif i and d[i, j] == d[i - 1, j] + 1: loi[k] = loi.get(k, 0) + 1; i -= 1
        else: loi[k] = loi.get(k, 0) + 1; j -= 1
    return loi
def cer(w, text): a = ''.join(nk(text)); return dich(a, nghe(w), [0] * len(a)).get(0, 0) / max(1, len(a))
def cer_lo(X):   # nghe một lượt nhiều đoạn (gộp tới 27 giây, cách nhau 0,9 giây): nhanh gấp bốn nghe lẻ
    out = [1.0] * len(X); G, n = [[]], 0
    for i, (w, t) in enumerate(X):
        if G[-1] and n + len(w) / SR + .9 > 27: G.append([]); n = 0
        G[-1].append(i); n += len(w) / SR + .9
    for g in G:
        if not g: continue
        a = [''.join(nk(X[i][1])) for i in g]; h = nghe(np.concatenate([z for i in g for z in (X[i][0], np.zeros(int(.9 * SR), np.float32))])); L = dich(''.join(a), h, [k for k, s in enumerate(a) for _ in s])
        for k, i in enumerate(g): out[i] = L.get(k, 0) / max(1, len(a[k]))
    return out
def shape(w, speed, pitch, tone):      # giọng nền gọi thẳng tên. pitch: giữ chất giọng; tone: đổi cả chất giọng (thêm vai khi thiếu giọng)
    fl = []
    if abs(speed - 1) > .01 or abs(pitch) > .05: fl.append(f'rubberband=tempo={speed:.4f}:pitch={2 ** (pitch / 12):.5f}:formant=preserved:transients=smooth:window=short')
    if abs(tone) > .05: fl.append(f'rubberband=tempo=1:pitch={2 ** (tone / 12):.5f}:formant=shifted')
    return dg.ff(w, ','.join(fl)) if fl else w
class Doan:
    """một đoạn (một hơi) của câu: các lần đọc, chuỗi xử lý, kết quả nghe"""
    def __init__(s, i, j, x):
        s.d = d = D[f'l{i:03d}']; s.x = x; s.g = SO.get(S[i]['voice']); s.nen = s.g['nen'] if s.g else S[i]['voice']; kieu = d.get('kieu'); s.hat = bool(s.g and s.g.get('hat')); s.kq = None
        s.say = re.sub(r'[—–]\s*$', ',', x).lstrip('… '); t = len(s.say.split()); s.lim = .15 if t > 4 else .3 if t > 2 else .5   # câu 1–2 từ Whisper hay chấm sai
        if kieu == 'het': s.say = re.sub(r'[.,]\s*$', '!', s.say)
        s.goc = (hat(s.say) % 9000) + 13 * j; s.tag = (d['tag'] + ' ' + s.say) if d.get('tag') and j == 0 else s.say
        if d.get('ke'): s.v = {'eq2': d['eq']} if d.get('eq') else {}                     # người kể: chỉ nhịp + màu tiếng rất nhẹ
        elif s.g: s.v = dg.bien(dg.nhe(s.g, s.g.get('muc', 1)), d.get('v'), kieu, d.get('chinh')); s.v['cao'] = s.v.get('cao', 1) * 2 ** (d['pitch'] / 12)
        else: s.v = dg.bien({}, d.get('v'), kieu)
        c, o = s.v.get('cao', 1), s.v.get('ong', 1); s.nhe_ = not any(s.v.get(k) for k in dg.THEM + ('chong',)) and .87 < c < 1.13 and .9 < o < 1.1 and s.v.get('vang', [0, 0])[1] < .12     # biến ít: nghe gộp là đủ tin
        if s.g: s.v['nhip'] = min(1.25, max(.72, s.g.get('toc', 1) * d['speed']))
    def doc(s):
        if s.hat: s.C = [[0, 0, dg.hat(min(9, max(3, .5 * len(s.say.split()))), (196., 262., 330.)[s.goc % 3]), 0]]; return
        s.C = []
        for k in range(s.d['takes']): w = synth(s.tag, s.nen, 4100 + 977 * k + s.goc, .8 if k == 0 else 1.05); s.C.append([*(feat(w) if s.d['takes'] > 1 else (0, 0)), w, k])
        mf = np.mean([c[0] for c in s.C]); md = np.median([c[1] for c in s.C]); s.C.sort(key={'hi': lambda c: min(c[1], 13) + .8 * (c[0] - mf), 'lo': lambda c: -.7 * c[1] - (c[0] - mf), 'mid': lambda c: -abs(c[1] - md)}[s.d['want']], reverse=True)
    def lam(s, c, k=1.0):   # → (tiếng, đuôi, tiếng khô, lệch)
        with dem('xuly'):
            if s.g: return dg.xuly_cau(c[2], dg.nhe(s.v, k))
            w = shape(c[2], BASE * s.d['speed'], s.d['pitch'], s.d.get('tone', 0))
            if s.v: return dg.xuly_cau(w, dg.nhe(s.v, k))
            w = (w / (np.percentile(np.abs(w), 99.5) + 1e-6) * .5).astype(np.float32); return w, None, w, 0.0
    tieng = staticmethod(lambda r: r[0] if r[1] is None else np.concatenate([r[0][:-dg.MEP], r[0][-dg.MEP:] + r[1][:dg.MEP], r[1][dg.MEP:][:SR]]))   # nghe cả đuôi vang, tối đa 1 giây
    def nhan(s, c, e, k, r, goc=None): s.kq = (c, e, k, r, goc)
    def ky(s, e0, r0):   # bản hay nhất nghe gộp chưa rõ → nghe lẻ, giảm hiệu ứng, đổi bản đọc, đọc thêm
        nang = any(s.v.get(k) for k in dg.THEM + ('chong', 'vang', 'eq')) or s.v.get('cao', 1) != 1; C = list(s.C); them = lan = 0; goc = {}; KQ = [] if s.nhe_ else [(s.C[0], e0, 1.0, r0, None)]
        def chot(): m = min(q[1] for q in KQ); s.nhan(*max((q for q in KQ if q[1] <= m + .04), key=lambda q: (q[2], -q[1])))     # không bản nào đạt: gần rõ nhất, ưu tiên bản còn đậm chất giọng
        while True:
            for k, c in [(k, c) for nhom in (((1.0, .6), (.3, 0.0)) if nang else ((1.0,),)) for c in C for k in nhom]:      # giữ chất giọng trước: thử hết các bản đọc ở mức nặng rồi mới giảm sâu
                i = c[3]
                if KQ and k == 1 and c is KQ[0][0]: continue                                 # đã nghe riêng ở vòng đầu
                if k < 1 and i not in goc: goc[i] = cer(c[2], s.say); lan += 1                 # giọng gốc chưa xử lý nghe ra sao
                g_ = goc.get(i); r = s.lam(c, k); e = cer(s.tieng(r), s.say); lan += 1
                KQ.append((c, e, k, r, g_))
                if e <= s.lim + min(.1, .02 * lan): return s.nhan(*KQ[-1])                    # càng thử lâu càng bớt khắt khe: câu ngắn Whisper hay nghe nhầm cả giọng gốc
                if lan >= 8: return chot()
            if them == 3: return chot()
            them += 1; w = synth(s.tag if them < 2 else s.say, s.nen, 9100 + 977 * them + s.goc, .8); c = [*feat(w), w, 9 + them]; s.C.append(c); C = [c]
def khoa(i): s = S[i]; return hashlib.sha1(json.dumps([PB, s['text'], s['voice'], {k: a for k, a in SO.get(s['voice'], {}).items() if k not in ('do', 'gan_nhat', 'mau', 'ten', 'asr', 'do_ro')}, {k: a for k, a in D[f'l{i:03d}'].items() if k not in ('gain', 'gap')}, BASE], ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:18]
def ghep(i, Q):
    lid = f'l{i:03d}'; o = []; pos = 0; marks = []; bao = []
    for j, q in enumerate(Q):
        if j: pos += int({'…': .5, '?': .34, '!': .22}.get(Q[j - 1].x.rstrip()[-1], .32) * SR)
        c, e, k, r, goc = q.kq; w, duoi, kho, lech = r; ket = len(w) - (dg.MEP if duoi is not None else 0); o.append((pos, w, kho)); marks.append([round(pos / SR, 3), round((pos + ket) / SR, 3), q.x])
        if duoi is not None: o.append((pos + ket, duoi, None))
        bao.append([None, q.x, q.d['want'], c[3], round(float(e), 2), round(c[1], 1), round(max(z[1] for z in q.C) - min(z[1] for z in q.C), 1), k, None if goc is None else round(goc, 2), round(lech * 1000)]); het = pos + len(w); pos += ket
    N = max(a + len(w) for a, w, _ in o); z = np.zeros(N, np.float32); m = np.zeros(het, np.float32)
    for a, w, kho in o:
        z[a:a + len(w)] += w
        if kho is not None: m[a:a + len(kho)] += kho[:het - a]
    ghi(f'voice/cau/{K[i]}.wav', z[:het])
    if N > het: ghi(f'voice/cau/{K[i]}.duoi.wav', z[het:])
    hop = SR // 24; n = het // hop; r = np.sqrt((m[:n * hop].reshape(n, hop).astype(float) ** 2).mean(1)); r = np.convolve(np.clip(r / (np.percentile(r, 95) + 1e-9), 0, 1), [.2, .6, .2], 'same') if n > 2 else r
    J = {'marks': marks, 'bao': bao, 'moi': [round(float(x), 2) for x in r]}; t = f'voice/cau/{K[i]}.{os.getpid()}.tmp'; json.dump(J, open(t, 'w'), ensure_ascii=False); os.replace(t, f'voice/cau/{K[i]}.json')
K = [khoa(i) for i in range(len(S))]; xong = lambda i: os.path.exists(f'voice/cau/{K[i]}.json'); can = []; thay = set()
for i in range(len(S)):
    if not xong(i) and K[i] not in thay and (not PHAN or i % PHAN[1] == PHAN[0] - 1): can.append(i); thay.add(K[i])
for i, s in enumerate(S):
    if s['voice'] in ('N01', 'Ngọc Linh') and not D[f'l{i:03d}'].get('ke') and 'tone' in D[f'l{i:03d}']: print(f'cảnh báo l{i:03d}: vai dùng giọng của người kể'); break
print(f'{len(S)} câu · cần đọc {len(can)} · có sẵn {sum(xong(i) for i in range(len(S)))}', file=sys.stderr, flush=True); lam = 0; giay = 0.0; dung = False
while can and not dung:
    lo = []; n = 0
    while can and n < 7: i = can.pop(0); Q = [Doan(i, j, x) for j, x in enumerate(split(S[i]['text']))]; lo.append((i, Q)); n += len(Q)
    A = [q for _, Q in lo for q in Q]; R = []
    for q in A: q.doc(); R.append(q.lam(q.C[0]))
    B = [k for k, q in enumerate(A) if not q.hat]; G_ = [k for k in B if A[k].nhe_]; E_ = dict(zip(G_, cer_lo([(A[k].tieng(R[k]), A[k].say) for k in G_]))); E_.update({k: cer(A[k].tieng(R[k]), A[k].say) for k in B if k not in E_})   # giọng biến nặng phải nghe riêng từng đoạn: nghe gộp thì Whisper dễ dãi quá
    for k, q in enumerate(A):
        if q.hat or E_[k] <= q.lim: q.nhan(q.C[0], E_.get(k, 0), 1.0, R[k])
        else: q.ky(E_[k], R[k])
    for i, Q in lo: ghep(i, Q); lam += 1; giay += sf.info(f'voice/cau/{K[i]}.wav').duration
    t = time.time() - T0; print(f'  {lam}/{lam + len(can)} câu · {t / 60:.1f} phút · còn khoảng {t / lam * len(can) / 60:.0f} phút', file=sys.stderr, flush=True); dung = bool(HAN and t > HAN)
con = sum(not xong(i) for i in range(len(S))); ram = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1048576
BC = {'cau': len(S), 'tu': sum(len(s['text'].split()) for s in S), 'lan_nay': {'cau': lam, 'giay_tieng': round(giay, 1), 'giay_may': round(time.time() - T0, 1), **{k: round(v, 1) for k, v in T_.items()}, 'ram_GB': round(ram, 2), 'luong': LUONG or os.cpu_count()}}
if con: json.dump(BC, open('voice/bao_cao.json', 'w'), ensure_ascii=False); print(f'còn {con} câu, chạy lại để làm tiếp'); sys.stdout.flush(); sys.exit(0 if PHAN and not can else 75)
P = {}; REP = []; M = {}
for f in glob.glob('voice/duoi/*.wav'): os.remove(f)
for i in range(len(S)):
    lid = f'l{i:03d}'; J = json.load(open(f'voice/cau/{K[i]}.json')); P[lid] = J['marks']; M[lid] = J['moi']; REP += [[lid] + b[1:] for b in J['bao']]; shutil.copyfile(f'voice/cau/{K[i]}.wav', f'voice/{lid}.wav')
    if os.path.exists(f'voice/cau/{K[i]}.duoi.wav'): shutil.copyfile(f'voice/cau/{K[i]}.duoi.wav', f'voice/duoi/{lid}.wav')
bad = [r for r in REP if r[4] > .3]; nhe_ = [r for r in REP if r[7] < 1]; BC.update(doan=len(REP), giay_tieng=round(sum(sf.info(f'voice/l{i:03d}.wav').duration for i in range(len(S))), 1), cer_tb=round(float(np.mean([r[4] for r in REP])), 3), nghe_lai=[r[0] for r in bad], giam_hieu_ung=[[r[0], r[7]] for r in nhe_])
for f, o in (('parts', P), ('done', [[s['text'], s['voice']] for s in S]), ('takes', REP), ('moi', M), ('bao_cao', BC)): json.dump(o, open(f'voice/{f}.json', 'w'), ensure_ascii=False)
print({k: round(v) for k, v in T_.items()}); print(f'{len(S)} câu, {len(REP)} đoạn · chọn bản khác lần đọc đầu: {sum(r[3] > 0 for r in REP)} · giảm hiệu ứng: {len(nhe_)} · cần nghe lại: {len(bad)} · RAM {ram:.1f} GB'); [print('  nghe lại', r[0], r[4], r[1]) for r in bad]
