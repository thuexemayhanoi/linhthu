#!/usr/bin/env python3
"""A12 · Bộ giọng Linh Thú: 38 giọng (N01–N38) từ 25 giọng nền VieNeu chạy offline + xử lý bằng FFmpeg/numpy.
  dung_giong.py mau [N05 …]            dựng mẫu 3 câu → mau/Nxx.mp3 và đo khoảng cách giữa các giọng (voice_bible.json › do)
  dung_giong.py doc N20 "câu thoại" ra.wav   đọc một câu bằng giọng trong sổ (dùng cho phim)
Cần venv của skill vieneu-tts: đặt VTTS=<đường dẫn scripts/vieneu_tts.py>, VPY=<python của venv>. Không gọi API nào."""
import json, os, subprocess, sys, tempfile, glob
import numpy as np, soundfile as sf
D = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(D, 'voice_bible.json'); SR = 48000
VTTS = os.environ.get('VTTS') or next((p for p in [os.path.join(D, '../../../vendor/vieneu-tts/scripts/vieneu_tts.py')] + glob.glob('/root/.claude/plugins/synced/*/vieneu-tts/skills/vieneu-tts/scripts/vieneu_tts.py') if os.path.exists(p)), ''); VTTS = os.path.join(VTTS, 'vieneu_tts.py') if os.path.isdir(VTTS) else VTTS; VPY = os.environ.get('VPY') or os.path.expanduser('~/.vieneu-tts/venv/bin/python')
def ff(x, af):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', af, '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'], input=x.astype('f4').tobytes(), capture_output=True); assert p.returncode == 0, p.stderr.decode(); return np.frombuffer(p.stdout, 'f4').copy()
def env(x, w=960): return np.sqrt(np.convolve(x * x, np.ones(w) / w, 'same') + 1e-9)
def kho(x, v):
    """chuỗi khô (chưa vang): cao (tỉ lệ cao độ), ong (cỡ ống thanh = formant), nhip (tốc độ), khan (rè), gam (gầm AM), run (rung to nhỏ), chong (nhiều tầng), eq
    thêm cho từng câu: rungcao (rung cao độ, nửa cung), tham (thì thầm 0..1), nghen (nghẹn 0..1), het (hét 0..1), eq2"""
    r = np.random.default_rng(7); c, o, nh = v.get('cao', 1), v.get('ong', 1), v.get('nhip', 1)
    if o != 1: x = ff(x, f'rubberband=pitch={o}:formant=shifted')      # đổi cả ống thanh
    if abs(nh - 1) > .004: x = ff(x, f'rubberband=tempo={nh:.4f}:pitch={c / o:.4f}:formant=preserved:transients=smooth:window=short')   # nhịp + cao độ trong một lượt
    elif c / o != 1: x = ff(x, f'rubberband=pitch={c / o:.4f}:formant=preserved')   # rồi đưa cao độ về chỗ muốn
    if v.get('rungcao'): n = len(x); f = 5.4 + np.interp(np.arange(n), np.arange(0, n + SR, SR // 5), r.uniform(-.9, .9, len(np.arange(0, n + SR, SR // 5)))); x = np.interp(np.arange(n) - (2 ** (v['rungcao'] / 12) - 1) / (2 * np.pi * 5.4) * SR * np.sin(2 * np.pi * np.cumsum(f) / SR), np.arange(n), x).astype('f4')
    if v.get('tham'): x = thitham(x, v['tham'])
    if v.get('chong'): y = np.zeros(len(x) + SR // 4, 'f4'); [y.__setitem__(slice(d_, d_ + len(z)), y[d_:d_ + len(z)] + z * g) for p, d, g in v['chong'] for z, d_ in [(ff(x, f'rubberband=pitch={p}'), int(d * SR))]]; x = y
    t = np.arange(len(x)) / SR; e = env(x)
    if v.get('khan'): k = v['khan']; nz = ff(r.standard_normal(len(x)).astype('f4'), 'highpass=f=900,lowpass=f=5200'); x = x * (1 - .35 * k) + nz * e * k * .55; x = x * (1 - k * .3 * (np.sin(2 * np.pi * (27 + 4 * np.sin(t * 9)) * t) > .55))
    if v.get('gam'): k = v['gam']; x = np.tanh(x * (1 + 6 * k)) / (1 + 3 * k) * (1 - k * .55 * (.5 + .5 * np.sin(2 * np.pi * 31 * t + 2 * np.sin(2 * np.pi * 7 * t)))); 
    if v.get('run'): x = x * (1 - v['run'] * .5 * (1 + np.sin(2 * np.pi * 6.2 * t)) * .5)
    if v.get('nghen'):   # tiếng tắt nghẹn: vài chỗ khựng 50 ms, hơi đuối dần về cuối câu
        k = v['nghen']; w = np.ones(len(x)); p = .35
        while p < t[-1] - .2: a = int(p * SR); m = int(r.uniform(.04, .065) * SR); w[a:a + m] -= .85 * k * np.hanning(len(w[a:a + m])); p += r.uniform(.45, .95)
        x = x * w * np.linspace(1, 1 - .35 * k, len(x))
    if v.get('het'): k = v['het']; q = np.percentile(np.abs(x), 99.5) + 1e-9; x = ff((np.tanh(x / q * (1 + 1.6 * k)) * q).astype('f4'), f'equalizer=f=2900:t=q:w=.9:g={5 * k:.1f},bass=g={-3 * k:.1f}:f=180')
    for q in ('eq', 'eq2'):
        if v.get(q): x = ff(x, v[q])
    return x
def thitham(x, k):
    """thì thầm: thay dây thanh bằng hơi (WORLD: giữ phổ, bỏ cao độ), pha k phần hơi với 1−k phần giọng mềm để còn nghe ra dấu thanh"""
    import pyworld as pw
    y = x.astype(np.float64); f, t = pw.dio(y, SR); f = pw.stonemask(y, f, t, SR); sp = pw.cheaptrick(y, f, t, SR); h = pw.synthesize(np.zeros_like(f), sp, np.full_like(sp, 1 - 1e-6), SR)[:len(x)]; h = np.pad(h, (0, len(x) - len(h))); h = ff(h.astype('f4'), 'highpass=f=280,equalizer=f=2600:t=q:w=.8:g=4'); a = lambda z: np.sqrt(np.mean(z[e > e.max() * .1] ** 2) + 1e-12)
    e = env(x); s = ff(x.astype('f4'), 'treble=g=-4:f=3500'); n = min(len(x), len(h), len(s)); e = e[:n]; h, s = h[:n], s[:n]; return np.pad(h / a(h) * k + s / a(s) * (1 - k), (0, len(x) - n)).astype('f4') * a(x[:n])
def tham_vang(x, e0, v):
    """đuôi vang: vang [giây, mức] và vongxa (0..1: vọng lại ba lần như gọi qua thung lũng)"""
    xa = v.get('vongxa'); hut = lambda m: 1 - .72 * np.clip(np.pad(env(x), (0, m))[:len(x) + m] / (e0 * .55 + 1e-9), 0, 1)      # kiểu "vọng": tiếng vang nép xuống lúc đang nói, nổi lên ở chỗ ngắt và cuối câu → vang xa mà vẫn rõ lời
    if xa: s = ff(x.astype('f4'), 'highpass=f=350,lowpass=f=2600'); m = int(1.3 * SR); h = hut(m); y = np.zeros(len(x) + m); [y.__setitem__(slice(int(d * SR), int(d * SR) + len(s)), y[int(d * SR):int(d * SR) + len(s)] + s * xa * g) for d, g in ((.34, .5), (.71, .28), (1.12, .15))]; x = np.concatenate([x, np.zeros(m)]) + y * h
    if v.get('vang'): s, w = v['vang']; m = int(s * SR); ir = np.random.default_rng(7).standard_normal(m) * np.exp(-6.9 * np.arange(m) / m); ir = ff(ir.astype('f4'), 'lowpass=f=4200,highpass=f=180'); from numpy.fft import rfft, irfft; N = 1 << (len(x) + len(ir)).bit_length(); y = irfft(rfft(x, N) * rfft(ir, N), N)[:len(x) + len(ir)]; y *= e0 / (env(y).max() + 1e-9); h = hut(len(ir)) if xa else 1; x = np.concatenate([x, np.zeros(len(ir))]) * (1 - w * .4) + y * w * h
    return x
def chuan(x): x = np.nan_to_num(x); e = env(x); L = np.sqrt(np.mean(x[e > e.max() * .1] ** 2)); x = x * (10 ** (-20 / 20) / L); p = np.abs(x).max(); return (np.tanh(x / p * 1.05) * .89 if p > .89 else x).astype('f4')
def xuly(x, v): x = kho(x, v); return chuan(tham_vang(x, env(x).max(), v))
# ———— dùng cho phim (_lib/say.py): biến giọng theo vai, theo câu ————
KIEU = {'be': {'eq2': 'treble=g=-2:f=5000'}, 'thitham': {'tham': .62}, 'het': {'het': .7, 'cao': 1.05}, 'vong': {'vongxa': .55, 'vang': [2.4, .24]}, 'run': {'rungcao': .55, 'run': .3}, 'nghen': {'nghen': .75, 'rungcao': .22, 'khan': .06}}
THEM = ('khan', 'gam', 'run', 'rungcao', 'nghen', 'tham', 'het', 'vongxa')   # mức 0..1: giảm được khi nghe không rõ
def bien(g, v=None, kieu=None, chinh=None):
    """giọng trong sổ + biến riêng của vai (v.tone, v.khan, v.gam, v.run, v.vang) + kiểu của câu + chỉnh theo cảm xúc → một bộ thông số cho kho()"""
    w = {k: g[k] for k in ('cao', 'ong', 'khan', 'gam', 'run', 'chong', 'eq', 'vang') if g.get(k)}; v = v or {}; T = float(v.get('tone', 0))
    if T: w['cao'] = w.get('cao', 1) * 2 ** (T / 12); w['ong'] = round(w.get('ong', 1) * 2 ** (T / 24), 4)      # cao thấp: ống thanh đổi một nửa cho tự nhiên
    for k in ('khan', 'gam', 'run'):
        if k in v: w[k] = min(1, max(0, float(v[k])))
    if 'vang' in v: w['vang'] = [w.get('vang', [1.4])[0], .35 * min(1, max(0, float(v['vang'])))]
    for q in (KIEU[kieu] if kieu else {}, chinh or {}):
        for k, a in q.items():
            if k == 'cao': w['cao'] = w.get('cao', 1) * a
            elif k == 'vang': b = w.get('vang', [0, 0]); w['vang'] = [max(a[0], b[0]), max(a[1], b[1])]
            elif k == 'eq2': w['eq2'] = ','.join(z for z in (w.get('eq2'), a) if z)
            else: w[k] = min(1, w.get(k, 0) + a)
    return w
def nhe(v, k):
    """giảm độ nặng của chuỗi xử lý còn k (1 → 0) mà vẫn giữ phần lớn chất giọng (cao độ, ống thanh)"""
    if k >= 1: return dict(v)
    w = {a: b for a, b in v.items() if a != 'eq' or k > .2}; g = lambda a: round(1 + (a - 1) * (.6 + .4 * k), 4)
    for a in ('cao', 'ong'):
        if a in w: w[a] = g(w[a])
    for a in THEM:
        if a in w: w[a] = w[a] * (max(k, .4) if a == 'vongxa' else k)      # câu "vọng" lúc nào cũng còn tiếng vọng nhẹ
    if w.get('chong'): w['chong'] = [[p, d, m if i == 0 else m * k] for i, (p, d, m) in enumerate(w['chong'])] if k else None
    if w.get('vang'): w['vang'] = [w['vang'][0] * (.5 + .5 * k), w['vang'][1] * k] if k else None
    return w
def bao(x, n): m = len(x) // 48; e = np.sqrt((x[:m * 48].reshape(m, 48).astype(np.float64) ** 2).mean(1)); return np.interp(np.linspace(0, m - 1, n), np.arange(m), np.convolve(e, np.ones(15) / 15, 'same'))   # hình bao, 1 mẫu/ms
def lech(y, x, nhip=1.0, toi=.25):
    """y (đã xử lý) trễ bao nhiêu giây so với x (câu gốc co giãn theo nhip)"""
    n = int(len(x) / nhip / 48); a, b = bao(x, n), bao(y, max(8, len(y) // 48)); N = 1 << (len(a) + len(b)).bit_length(); c = np.fft.irfft(np.fft.rfft(b - b.mean(), N) * np.conj(np.fft.rfft(a - a.mean(), N)), N); m = int(toi * 1000); k = np.concatenate([np.arange(0, m), np.arange(-m, 0)]); return float(k[np.argmax(c[k])]) / 1000
MEP = int(.06 * SR)
def xuly_cau(x, v):
    """→ (câu, đuôi, câu khô, độ lệch đã bù): câu dài đúng bằng câu gốc / nhịp + 60 ms, khớp thời gian với câu gốc; đuôi vang tách riêng, bắt đầu 60 ms trước khi câu hết (hai mép bù nhau)"""
    nh = v.get('nhip', 1); n = int(len(x) / nh); y = kho(x, v); s = lech(y, x, nh); k = int(s * SR); y = y[k:] if k > 0 else np.concatenate([np.zeros(-k, 'f4'), y]); y = np.pad(y, (0, max(0, n - len(y)))); vg = bool(v.get('vang') or v.get('vongxa')); m = int(.012 * SR)
    if len(y) > n: y = y[:n + m]; y[n:] *= np.linspace(1, 0, len(y) - n)
    y = np.pad(y, (0, n + MEP - len(y))); z = chuan(tham_vang(y, env(y).max(), v)); c = z[:n + MEP].copy(); c[:m // 4] *= np.linspace(0, 1, m // 4)
    if not vg: return c, None, y, s
    u = np.linspace(0, 1, MEP, dtype='f4'); d = z[n:].copy(); d[:MEP] *= u; c[n:] *= 1 - u; f = min(len(d) // 3, SR // 3); d[-f:] *= np.linspace(1, 0, f); return c, d, y, s
def hat(giay=9, goc=220., note=(0, 3, 7, 10, 12, 10, 7, 5, 3, 0), nu=True):
    """giọng hát không lời: nguồn thanh đới + 4 formant chuyển a → u → i, rung giọng"""
    n = int(giay * SR); t = np.arange(n) / SR; seg = giay / len(note); idx = np.minimum((t / seg).astype(int), len(note) - 1); st = np.array(note, float)[idx]; k = int(.09 * SR); st = np.convolve(np.pad(st, k, 'edge'), np.hanning(2 * k + 1) / np.hanning(2 * k + 1).sum(), 'valid')[:n]; f = goc * 2 ** (st / 12) * (1 + .011 * np.sin(2 * np.pi * 5.4 * t) * np.clip((t % seg) * 2, 0, 1)); ph = 2 * np.pi * np.cumsum(f) / SR; V = {'a': (850, 1220, 2810, 3800), 'u': (370, 950, 2670, 3700), 'i': (320, 2700, 3300, 4100)}; w = .5 + .5 * np.sin(2 * np.pi * t / 6.1); u = .5 + .5 * np.sin(2 * np.pi * t / 9.7 + 1); F = [V['a'][q] * w + (V['u'][q] * u + V['i'][q] * (1 - u)) * (1 - w) for q in range(4)]; y = np.zeros(n)
    for h in range(1, 40): fh = f * h; a = sum(g / (1 + ((fh - F[q]) / bw) ** 2) for q, (g, bw) in enumerate([(1, 90), (.5, 110), (.16, 170), (.1, 200)])); y += np.sin(ph * h) * a / h ** .55 * (fh < 9000)
    y += ff(np.random.default_rng(3).standard_normal(n).astype('f4'), 'highpass=f=1500,lowpass=f=7000')[:n] * .03; y *= np.clip(t / .4, 0, 1) * np.clip((giay - t) / 1.2, 0, 1) * (.75 + .25 * np.sin(2 * np.pi * t / (seg * 2))); return y.astype('f4')
def nen(jobs):   # [(id, câu, giọng, tốc độ)] → {id: sóng}
    T = tempfile.mkdtemp(); json.dump([{'id': i, 'text': s, 'voice': v, 'speed': k} for i, s, v, k in jobs], open(f'{T}/l.json', 'w'), ensure_ascii=False); p = subprocess.run([VPY, VTTS, 'lines', f'{T}/l.json', f'{T}/o'], capture_output=True, text=True); out = {i: sf.read(f'{T}/o/{i}.wav', dtype='float32')[0] for i, *_ in jobs if os.path.exists(f'{T}/o/{i}.wav')}
    if len(out) < len(jobs): sys.exit(p.stderr[-800:])
    return out
def dac(x):   # vân giọng: F0 giữa, độ dao động, 13 MFCC trung bình
    h, w = 480, 2048; E = [x[i:i + w] for i in range(0, len(x) - w, h)]; E = [f for f in E if np.sqrt(np.mean(f * f)) > .02]; f0 = []; M = []; mel = lambda f: 2595 * np.log10(1 + f / 700); fb = np.linspace(mel(80), mel(8000), 28); fr = 700 * (10 ** (fb / 2595) - 1); q = np.fft.rfftfreq(w, 1 / SR); bank = np.array([np.clip(np.minimum((q - fr[i]) / (fr[i + 1] - fr[i]), (fr[i + 2] - q) / (fr[i + 2] - fr[i + 1])), 0, None) for i in range(26)]); dct = np.cos(np.pi / 26 * (np.arange(26) + .5)[None] * np.arange(1, 14)[:, None])
    for f in E: s = np.abs(np.fft.rfft(f * np.hanning(w))) ** 2; ac = np.fft.irfft(s); a, b = SR // 600, SR // 55; k = a + int(np.argmax(ac[a:b])); (ac[k] > .35 * ac[0]) and f0.append(SR / k); M.append(dct @ np.log(bank @ s + 1e-9))
    m = np.mean(M, 0); return {'f0': round(float(np.median(f0)) if f0 else 0, 1), 'mfcc': [round(float(z), 2) for z in m]}
def khac(a, b): return float(abs(np.log2(a['f0'] / b['f0'])) * 12 + np.linalg.norm(np.array(a['mfcc']) - np.array(b['mfcc'])) * .55)
def main():
    J = json.load(open(B)); V = J['giong']; c = sys.argv[1]
    if c == 'doc': v = V[sys.argv[2]]; x = hat() if v.get('hat') else nen([('a', sys.argv[3], v['nen'], v.get('toc', 1))])['a']; sf.write(sys.argv[4], xuly(x, v), SR, subtype='PCM_16'); return
    ids = sys.argv[2:] or list(V); X = nen([(f'{i}_{k}', s, V[i]['nen'], V[i].get('toc', 1)) for i in ids if not V[i].get('hat') for k, s in enumerate(V[i]['mau'])])
    for i in ids:
        v = V[i]; y = [xuly(hat(5, g), v) for g in (196., 262., 330.)] if v.get('hat') else [xuly(X[f'{i}_{k}'], v) for k in range(len(v['mau']))]; z = np.concatenate([q for s in y for q in (s, np.zeros(int(.45 * SR), 'f4'))]); v['do'] = dac(z); v['do']['giay'] = round(len(z) / SR, 1); sf.write('/tmp/_g.wav', z, SR); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', '/tmp/_g.wav', '-ac', '1', '-ar', '32000', '-b:a', '56k', f'{D}/mau/{i}.mp3'], check=True)
    K = [i for i in V if 'do' in V[i]]
    for i in K: g, j = min((khac(V[i]['do'], V[j]['do']), j) for j in K if j != i) if len(K) > 1 else (99, ''); V[i]['gan_nhat'] = [j, round(g, 2)]; print(i, V[i]['ten'], 'f0', V[i]['do']['f0'], 'gần nhất', j, round(g, 2))
    json.dump(J, open(B, 'w'), ensure_ascii=False, indent=1)
if __name__ == '__main__': main()
