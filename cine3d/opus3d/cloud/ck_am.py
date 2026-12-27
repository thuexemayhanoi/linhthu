#!/usr/bin/env python3
"""ck_am.py <thư mục phim> — out/mix.wav → out/am.m4a: −14 LUFS, chặn đỉnh, dài đúng bằng hình."""
import json, re, subprocess, sys
F = sys.argv[1]; FPS = 24; n = round(json.load(open(f'{F}/film.json'))['dur'] * FPS); giay = n / FPS; LN = 'loudnorm=I=-14:TP=-2:LRA=11'
def ff(*a): r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-y', *map(str, a)], capture_output=True, text=True); r.returncode and sys.exit(r.stderr[-2000:]); return r.stderr
m = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', ff('-i', f'{F}/out/mix.wav', '-af', LN + ':print_format=json', '-f', 'null', '-'))[0])
AF = f"{LN}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000,alimiter=limit=0.75:level=false:attack=3:release=60,apad,atrim=0:{giay:.6f}"
ff('-i', f'{F}/out/mix.wav', '-af', AF, '-c:a', 'aac', '-b:a', '160k' if giay > 1500 else '192k', f'{F}/out/am.m4a')
e = ff('-i', f'{F}/out/am.m4a', '-af', 'ebur128=peak=true:framelog=quiet', '-f', 'null', '-'); print('LUFS', re.findall(r'I:\s+(-?[\d.]+|-inf) LUFS', e)[-1], 'đỉnh', re.findall(r'Peak:\s+(-?[\d.]+|-inf) dBFS', e)[-1], 'dài', round(giay, 2))
