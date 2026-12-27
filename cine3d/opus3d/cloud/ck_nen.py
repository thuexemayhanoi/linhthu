#!/usr/bin/env python3
"""ck_nen.py <thư mục phim> <MB cả phim> — nén bản giao cho các đoạn có trong renders/doan: hai lượt chung cho cả phần, rồi cắt lại đúng ranh đoạn → renders/giao/<đoạn>.mp4
Mọi phần dùng cùng mức bit và cùng tham số (stitchable) nên phiên làm việc nối thẳng, không nén lại. Bit tính theo độ dài cả phim để tổng luôn dưới mức gửi được trong chat."""
import json, os, subprocess, sys
F, MB = sys.argv[1], float(sys.argv[2]); R = os.path.abspath(f'{F}/renders'); P = json.load(open(f'{R}/doan.json')); FPS = P['fps']; giay = sum(j['n'] for j in P['jobs']) / FPS
co = [j for j in P['jobs'] if os.path.exists(f"{R}/doan/{j['id']}.mp4.ok")]; KT = 160 if giay > 1500 else 192; muc = min(9000, int(MB * 1e6 * .962 * 8 / giay / 1000 - KT))
os.makedirs(f'{R}/giao', exist_ok=True)
if not co: print('phần này không có đoạn nào'); sys.exit(0)   # phim quá ngắn, ít đoạn hơn số phần
def ff(*a): r = subprocess.run(['ffmpeg', '-hide_banner', '-v', 'error', '-y', *map(str, a)], capture_output=True, text=True); r.returncode and sys.exit(r.stderr[-2500:])
open(f'{R}/noi.txt', 'w').write(''.join(f"file '{R}/doan/{j['id']}.mp4'\n" for j in co)); os.makedirs(f'{R}/giao', exist_ok=True); ranh, n = [], 0
for j in co[:-1]: n += j['n']; ranh.append(n)
loc = f'setpts=N/({FPS}*TB)' + (',hqdn3d=1.5:1.5:5:5' if muc < 4000 else ''); KF = ['-force_key_frames', ','.join(f'{(x - .3) / FPS:.5f}' for x in ranh)] if ranh else []
C = ['-f', 'concat', '-safe', 0, '-i', f'{R}/noi.txt', '-an', '-vf', loc, '-r', FPS, '-c:v', 'libx264', '-preset', 'medium', '-tune', 'animation', '-b:v', f'{muc}k', '-maxrate', f'{muc * 3}k', '-bufsize', f'{muc * 6}k', '-pix_fmt', 'yuv420p', '-g', 48, '-aq-mode', 3,
     '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-x264-params', 'stitchable=1', *KF, '-passlogfile', f'{R}/luot']
ff(*C, '-pass', 1, '-f', 'null', '-'); ff(*C, '-pass', 2, f'{R}/phan.mp4')
if ranh: ff('-i', f'{R}/phan.mp4', '-c', 'copy', '-f', 'segment', '-segment_frames', ','.join(map(str, ranh)), '-reset_timestamps', 1, '-segment_format', 'mp4', f'{R}/giao/%04d.mp4')
else: os.rename(f'{R}/phan.mp4', f'{R}/giao/0000.mp4')
for k, j in enumerate(co):
    f = f"{R}/giao/{j['id']}.mp4"; os.rename(f'{R}/giao/{k:04d}.mp4', f)
    m = int(''.join(c for c in subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout if c.isdigit()) or 0)
    if m != j['n']: sys.exit(f"{j['id']}: {m}/{j['n']} khung sau khi nén")
print(f"{len(co)} đoạn, {muc} kbit/s, {sum(os.path.getsize(f'{R}/giao/' + x) for x in os.listdir(f'{R}/giao')) / 1e6:.0f} MB")
