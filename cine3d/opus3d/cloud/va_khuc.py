"""va_khuc.py <thư mục films> <thư mục ra> <phần>/<số phần> : dựng các khúc hình cần vá (films/_va/khuc.json = [[phim, tên khúc, khung đầu, khung cuối], …]).
Cỡ hình lấy từ films/_va/size.txt nếu có (gói short: 1080x1920). Mỗi khúc là một MP4 không tiếng; khúc nào sai số khung thì dựng lại. In trạng thái chung, không in nội dung."""
import json, os, subprocess as sp, sys, time
from concurrent.futures import ThreadPoolExecutor
films, ra, phan = sys.argv[1:4]; i, n = map(int, phan.split('/')); LIB = os.environ['LIB']; T = time.time(); han = 60 * float(os.environ.get('LT_PHUT', '265'))
J = json.load(open(f'{films}/_va/khuc.json'))[i::n]; CO = open(f'{films}/_va/size.txt').read().strip() if os.path.exists(f'{films}/_va/size.txt') else os.environ.get('SIZE', '1920x1080'); os.makedirs(ra, exist_ok=True); lp = dict(os.environ)
sw = {k: v for k, v in lp.items() if k not in ('VK_ICD_FILENAMES', 'GALLIVM_PERF', 'LP_PERF', 'LP_NUM_THREADS')} | {'LEMO_ANGLE': 'swiftshader'}
def dem(f): return int(''.join(c for c in sp.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout if c.isdigit()) or 0)
def lam(j):
    p, t, a, b = j; o = f'{ra}/{p}_{t}.mp4'
    for luot in range(3):
        if time.time() - T > han: return False
        r = sp.run(['node', f'{LIB}/core/render/video.mjs', f'{films}/_va{p}', '--fps', '24', '--workers', '1', '--size', CO, '--q', f'q=final&from={a/24:.9f}&to={b/24:.9f}', '--out', o], cwd=LIB, capture_output=True, text=True, env=sw if luot == 2 else lp)
        print(p, t, r.stderr[-600:] if r.returncode else 'được', file=sys.stderr, flush=True)
        if r.returncode == 0 and dem(o) == b - a: return True
    if os.path.exists(o): os.remove(o)
    return False
with ThreadPoolExecutor(int(os.environ.get('SONG', '4'))) as e: K = list(e.map(lam, J))
print(f'{sum(K)}/{len(J)} khúc, {sum(j[3]-j[2] for j in J)} khung, {(time.time()-T)/60:.0f} phút'); sys.exit(0 if all(K) else 1)
