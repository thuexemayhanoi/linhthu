#!/usr/bin/env python3
"""hoan_tat.py <thư mục phim> <thư mục giao> <mã phim> — các đoạn hình + out/mix.flac → MP4 −14 LUFS, SRT, ảnh, bảng ảnh, qa.json. Chỉ cần ffmpeg.
<mã>.mp4: bản gửi trong chat, luôn dưới 390 MB. <mã>.goc.mp4: bản nét hơn để đăng YouTube, chỉ có khi bản nét vượt 390 MB.
stdout chỉ có số liệu (log công khai)."""
import json, os, re, shutil, subprocess, sys
F, O, ID = sys.argv[1:4]; FPS = 24; CHAT = float(os.environ.get('LT_CHAT_MB', 390)) * 1e6; GOC = 1850e6   # GitHub nhận tối đa 2 GB một file
R = f'{F}/renders'; P = json.load(open(f'{R}/doan.json')); FILM = json.load(open(f'{F}/film.json')); can = sum(j['n'] for j in P['jobs']); giay = can / FPS
W, H = map(int, P['size'].split('x'))
def ff(*a, bao=False):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-y', *(['-v', 'error'] if not bao else []), *map(str, a)], capture_output=True, text=True)
    if r.returncode: sys.stderr.write(r.stderr[-3000:]); sys.exit(1)
    return r.stderr
probe = lambda f, *a: subprocess.run(['ffprobe', '-v', 'error', *a, '-of', 'csv=p=0', f], capture_output=True, text=True, check=True).stdout.strip()
def in_(s): print(s, flush=True)

# ——— tiếng: đo rồi chuẩn âm về −14 LUFS (hai lượt) ———
am = f'{F}/out/mix.flac'; LN = 'loudnorm=I=-14:TP=-2:LRA=11'
m = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', ff('-i', am, '-af', LN + ':print_format=json', '-f', 'null', '-', bao=True))[0])
AF = f"{LN}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000,apad,atrim=0:{giay:.6f}"
KT = 160 if giay > 1500 else 192; tieng = f'{F}/out/am.m4a'; ff('-i', am, '-af', AF, '-c:a', 'aac', '-b:a', f'{KT}k', tieng)

# ——— hình ———
ds = f'{R}/noi.txt'; open(ds, 'w').write(''.join(f"file '{os.path.abspath(R)}/doan/{j['id']}.mp4'\n" for j in P['jobs']))
HINH = ['-f', 'concat', '-safe', '0', '-i', ds]; NHIP = f'setpts=N/({FPS}*TB)'
X = ['-pix_fmt', 'yuv420p', '-g', 48, '-aq-mode', 3, '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-r', FPS]
AX = ['-c:a', 'copy', '-movflags', '+faststart']; tran = min(12000, int(GOC * 8 / giay / 1000 - KT) * 95 // 100); goc, chat = f'{O}/{ID}.goc.mp4', f'{O}/{ID}.mp4'
ff(*HINH, '-i', tieng, '-map', '0:v', '-map', '1:a', '-vf', NHIP, '-c:v', 'libx264', '-preset', 'fast', '-tune', 'animation', '-crf', 19, '-maxrate', f'{tran}k', '-bufsize', f'{2 * tran}k', *X, *AX, goc)
cao = os.path.getsize(goc); in_(f'bản nét: {cao / 1e6:.0f} MB')
if cao <= CHAT: os.rename(goc, chat)
else:   # hai lượt theo độ dài; bitrate thấp thì khử hạt phim nhẹ cho đỡ vỡ khối
    muc = int(CHAT * .975 * 8 / giay / 1000 - KT)
    for lan in range(3):
        loc = NHIP + (',hqdn3d=1.5:1.5:5:5' if muc < 4000 else ''); C = ['-vf', loc, '-c:v', 'libx264', '-preset', 'medium', '-tune', 'animation', '-b:v', f'{muc}k', '-maxrate', f'{muc * 3}k', '-bufsize', f'{muc * 6}k', *X, '-passlogfile', f'{R}/luot']
        ff(*HINH, '-an', *C, '-pass', 1, '-f', 'null', '-'); ff(*HINH, '-i', tieng, '-map', '0:v', '-map', '1:a', *C, '-pass', 2, *AX, chat); n = os.path.getsize(chat)
        if n <= CHAT: break
        muc = int(muc * CHAT / n * .97)
    else: sys.exit('không nén được bản chat dưới mức cho phép')
    in_(f'bản chat: {n / 1e6:.0f} MB, {muc} kbit/s')

# ——— kiểm ———
def kiem(f):
    n = int(re.sub(r'\D', '', probe(f, '-select_streams', 'v:0', '-count_packets', '-show_entries', 'stream=nb_read_packets'))); d = {k: float(probe(f, '-select_streams', k, '-show_entries', 'stream=duration').split(',')[0]) for k in ('v:0', 'a:0')}
    e = ff('-i', f, '-map', '0:a', '-af', 'ebur128=peak=true:framelog=quiet', '-f', 'null', '-', bao=True); i = float(re.findall(r'I:\s+(-?[\d.]+|-inf) LUFS', e)[-1]); tp = float(re.findall(r'Peak:\s+(-?[\d.]+|-inf) dBFS', e)[-1])
    return {'khung': n, 'giay_hinh': round(d['v:0'], 3), 'giay_tieng': round(d['a:0'], 3), 'lufs': i, 'dinh_dbtp': tp, 'co': probe(f, '-select_streams', 'v:0', '-show_entries', 'stream=width,height'), 'mb': round(os.path.getsize(f) / 1e6, 1)}
hong = lambda k: [t for t, c in (('số khung', k['khung'] != can), ('độ dài hình', abs(k['giay_hinh'] - giay) > .1), ('độ dài tiếng', abs(k['giay_tieng'] - giay) > .3), ('khổ hình', k['co'] != f'{W},{H}'), ('độ to', not -15.5 <= k['lufs'] <= -12.5), ('đỉnh tiếng', k['dinh_dbtp'] > -.5)) if c]
QA = {'ma': ID, 'khung_can': can, 'phut': round(giay / 60, 2), 'chat': kiem(chat)}
if os.path.exists(goc): QA['goc'] = kiem(goc)
e = ff('-i', chat, '-an', '-vf', 'scale=320:-2,blackdetect=d=1.2:pix_th=0.06,freezedetect=n=0.0003:d=5', '-f', 'null', '-', bao=True)
QA['den'] = [[float(a), float(b)] for a, b in re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', e)]
QA['dung_hinh'] = [[float(a), float(b)] for a, b in zip(re.findall(r'freeze_start: ([\d.]+)', e), re.findall(r'freeze_duration: ([\d.]+)', e))]
QA['hong'] = hong(QA['chat']) + [x + ' (bản nét)' for x in hong(QA['goc'])] if 'goc' in QA else hong(QA['chat'])
QA['can_xem'] = [t for t, c in (('đoạn đen', any(b - a > 3 for a, b in QA['den'])), ('đứng hình', sum(d for _, d in QA['dung_hinh']) > max(20, giay * .03))) if c]
QA['ket_qua'] = 'HỎNG' if QA['hong'] else 'CẦN XEM' if QA['can_xem'] else 'ĐẠT'
json.dump(QA, open(f'{O}/qa.json', 'w'), ensure_ascii=False, indent=1)

# ——— ảnh, phụ đề ———
os.makedirs(f'{O}/khung', exist_ok=True); net = goc if os.path.exists(goc) else chat
S = [s for s in FILM['shots'] if not s.get('intro')] or FILM['shots']
for i in range(8): s = S[round(i * (len(S) - 1) / 7)]; ff('-ss', f"{(s['t0'] + s['t1']) / 2:.3f}", '-i', net, '-frames:v', 1, '-q:v', 2, f'{O}/khung/{i + 1}.jpg')
if os.path.exists(f'{R}/anh/thumb.jpg'): shutil.copy(f'{R}/anh/thumb.jpg', O)
else: ff('-ss', min(1.6, giay / 2), '-i', net, '-frames:v', 1, '-vf', 'scale=1280:720', '-q:v', 2, f'{O}/thumb.jpg')
ff('-i', chat, '-an', '-vf', f'fps={30 / giay:.8f},scale=426:240,tile=6x5', '-frames:v', 1, '-q:v', 3, f'{O}/bang.jpg')
for a, b in (('subtitles_vi.srt', f'{ID}.srt'), ('chapters.txt',) * 2, ('film.json',) * 2, ('renders/anh/kiem.txt', 'kiem.txt'), ('doc_giong.json',) * 2):
    if os.path.exists(f'{F}/{a}'): shutil.copy(f'{F}/{a}', f'{O}/{b}')
k = QA['chat']; t = f"{QA['ket_qua']} · {QA['phut']} phút · {k['khung']}/{can} khung · {k['co'].replace(',', 'x')} · {k['lufs']} LUFS · đỉnh {k['dinh_dbtp']} dB · đen {len(QA['den'])} · đứng hình {len(QA['dung_hinh'])} · chat {k['mb']:.0f} MB" + (f" · bản nét {QA['goc']['mb']:.0f} MB" if 'goc' in QA else '') + (' · lỗi: ' + ', '.join(QA['hong']) if QA['hong'] else '') + (' · xem lại: ' + ', '.join(QA['can_xem']) if QA['can_xem'] else '')
open(f'{O}/tom_tat.txt', 'w').write(t + '\n'); in_(t)
