"""Thumbnail 1280×720 cho 55 phim → seo/dt-0XX/dt-0XX.jpg
  python thumbnail.py                       # mọi phim chưa hoàn tất, ảnh tạm: chụp linh thú theo thumb_tam.json
  python thumbnail.py 1 12                  # vài phim
  python thumbnail.py 1 --anh khung.png     # ảnh chụp từ phim thật (thêm --trai / --phai để chọn bên đặt chữ)
Chữ lấy từ trường thumbnail_text của JSON. Góc dưới phải để trống cho nhãn thời lượng của YouTube.
Ảnh tạm cần Chrome của xưởng: chạy `. cine3d/opus3d/env.sh` trước. Ảnh chụp để ở CACHE, không đưa vào repo."""
import json, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps
from du_lieu import FONT, SEO, ma
DAY = os.path.dirname(os.path.abspath(__file__)); CACHE = os.environ.get('THUMB_CACHE') or os.path.expanduser('~/.cache/linhthu-thumb')
W, H, DO, GIAY, MUC = 1280, 720, (178, 58, 43), (238, 232, 218), (12, 12, 14)
NHAN = (1080, 610)   # từ đây tới góc dưới phải: chừa cho nhãn thời lượng

# ---------- chụp linh thú ----------
def chup(ds):
    if not ds: return
    f = f'{CACHE}/viec.json'; json.dump(ds, open(f, 'w')); r = subprocess.run(['nice', 'node', f'{DAY}/anh_tam.mjs', CACHE, f], capture_output=True, text=True)
    if r.returncode or 'LỖI' in r.stdout: raise SystemExit('chụp linh thú hỏng:\n' + r.stdout[-800:] + r.stderr[-800:])
def ten_anh(c, k=''): return f"{c['id']}_{c['act']}_{c['az']}_{c['t']}{k}"
def mat_na(ten):
    """mặt nạ, bỏ các mảnh vụn (hạt mưa, bụi) rời khỏi thân"""
    m = Image.open(f'{CACHE}/{ten}_m.png').convert('L'); s = np.array(m.resize((400, 225), Image.BOX)) > 40; n = np.zeros(s.shape, int); to = [0]
    for y, x in zip(*np.nonzero(s)):
        if n[y, x]: continue
        k = len(to); to.append(0); q = [(y, x)]; n[y, x] = k
        while q:
            a, b = q.pop(); to[k] += 1
            for i, j in ((a+1, b), (a-1, b), (a, b+1), (a, b-1), (a+1, b+1), (a-1, b-1), (a+1, b-1), (a-1, b+1)):
                if 0 <= i < 225 and 0 <= j < 400 and s[i, j] and not n[i, j]: n[i, j] = k; q.append((i, j))
    giu = np.isin(n, [k for k in range(1, len(to)) if to[k] > max(to) * .012]); g = Image.fromarray((giu * 255).astype('uint8')).filter(ImageFilter.MaxFilter(5)).resize(m.size, Image.NEAREST)
    return ImageChops.darker(m, g)
def nguon(C):
    os.makedirs(CACHE, exist_ok=True); co = lambda t: os.path.exists(f'{CACHE}/{t}_m.png'); v = lambda c: dict({'act': c['act']} if c['act'] else {}, az=c['az'], el=.02, t=c['t'])
    chup([dict(id=c['id'], ten=ten_anh(c), v=v(c)) for c in C if not co(ten_anh(c))]); ds = []
    for c in C:
        if c['lay'] >= 1 or co(ten_anh(c, f"_k{c['lay']}")): continue
        m = mat_na(ten_anh(c)); x0, y0, x1, y1 = m.getbbox(); h = (y1 - y0) * c['lay']; a = np.array(m)[y0:int(y0 + h * .8)].sum(0); cx = c.get('x', float((a * np.arange(1600)).sum() / a.sum()) / 1600); w = min(1, h * 1.04 / 900)
        ds.append(dict(id=c['id'], ten=ten_anh(c, f"_k{c['lay']}"), v=dict(v(c), cat=[cx - w / 2, (y0 - h * .035) / 900, w])))
    chup(ds)
def cat_thu(c):
    """linh thú đen trắng, tương phản mạnh, nền trong"""
    t = ten_anh(c, '' if c['lay'] >= 1 else f"_k{c['lay']}"); m = mat_na(t); g = Image.open(f'{CACHE}/{t}.jpg').convert('L'); b = m.getbbox(); m, g = m.crop(b), g.crop(b)
    x = np.array(g).astype(float); v = x[np.array(m) > 200]; lo, hi = np.percentile(v, (3, 97)); x = np.clip((x - lo) / max(20, hi - lo), 0, 1)
    x = x ** c.get('gam', {'dem': .8, 'giay': 1.15, 'do': .95}[c['nen']]); x = x * x * (3 - 2 * x) * .55 + x * .45; x = {'dem': .16, 'giay': .03, 'do': .05}[c['nen']] + x * {'dem': .84, 'giay': .93, 'do': .95}[c['nen']]
    g = Image.fromarray((x * 255).astype('uint8')).filter(ImageFilter.UnsharpMask(3, 90, 2)); o = Image.merge('RGBA', (g, g, g, m))
    return ImageOps.mirror(o) if c['lat'] else o

# ---------- nền mực ----------
def nui(rd, day, cao, tho):
    x = np.arange(W); y = np.zeros(W)
    for o in range(1, 8): f = tho * 2 ** o; k = [rd.uniform(-1, 1) for _ in range(int(f) + 3)]; y += np.interp(x / W * f, range(len(k)), k) / 1.75 ** o
    return day - (y - y.min()) / np.ptp(y) * cao
def nen(kieu, rd, dia):
    goc, sam = {'dem': ((30, 30, 33), (4, 4, 6)), 'giay': (GIAY, (196, 188, 172)), 'do': (DO, (112, 30, 22))}[kieu]
    yy, xx = np.mgrid[0:H, 0:W]; cx, cy, r = dia; d = np.clip(np.hypot(xx - cx, (yy - cy) * 1.15) / 900, 0, 1)[..., None]; a = np.array(goc) * (1 - d) + np.array(sam) * d
    im = Image.fromarray(a.astype('uint8'))
    if kieu != 'do':
        t = Image.new('L', (W * 2, H * 2)); ImageDraw.Draw(t).ellipse([2 * (cx - r), 2 * (cy - r), 2 * (cx + r), 2 * (cy + r)], fill=255); t = t.resize((W, H), Image.LANCZOS)
        v = nui(rd, 40, 80, 2); vet = np.random.default_rng(7).normal(0, 1, (H // 6, W // 24)); vet = np.array(Image.fromarray((vet * 40 + 128).clip(0, 255).astype('uint8')).resize((W, H), Image.BICUBIC)) / 255
        t = Image.fromarray((np.array(t) * (.86 + .28 * vet).clip(0, 1)).astype('uint8')); im.paste(Image.new('RGB', (W, H), DO), (0, 0), t)
    for i, (day, cao, tho) in enumerate([(560, 190, 1.5), (640, 150, 2.5), (720, 110, 4)]):
        y = nui(rd, day, cao, tho); s = np.clip((yy - y[None]) / 3, 0, 1) * (1 - np.clip((yy - y[None]) / (260 - 40 * i), 0, 1) * .75); mau = {'dem': (74, 74, 80), 'giay': (60, 58, 56), 'do': (52, 10, 8)}[kieu]; im.paste(Image.new('RGB', (W, H), mau), (0, 0), Image.fromarray((s * {'dem': 90, 'giay': 95, 'do': 150}[kieu]).astype('uint8')))
    return im
def hat(im, s=5): a = np.array(im).astype(float); return Image.fromarray((a + np.random.default_rng(3).normal(0, s, a.shape[:2])[..., None]).clip(0, 255).astype('uint8'))

# ---------- chữ ----------
def phong(c): return ImageFont.truetype(f'{FONT}/BeVietnamPro-ExtraBold.ttf', c)
def chia(chu, n):
    """chia từ thành n dòng đều nhau nhất"""
    t = chu.split(); from_ = [[' '.join(t)]] if n == 1 else [[' '.join(t[:i])] + r for i in range(1, len(t) - n + 2) for r in ([chia(' '.join(t[i:]), n - 1)] if len(t) - i >= n - 1 else [])]
    return min(from_, key=lambda d: max(phong(100).getlength(x) for x in d))
def ve_chu(im, chu, o, trai=True, nen_='dem', duoi=False):
    """khối chữ lớn nhất vừa ô o = (x0, y0, x1, y1); dòng cuối nằm trong dải mực đỏ"""
    chu = ' '.join(chu.upper().split()); bw, bh = o[2] - o[0], o[3] - o[1]; tot = None
    for n in range(1, min(4, len(chu.split())) + 1):
        d = chia(chu, n); c = min(int(100 * (bw - 44) / max(phong(100).getlength(x) for x in d)), int(bh / (n * 1.2 + .12)), 210)
        if not tot or c > tot[0] * 1.06: tot = (c, d)
    c, d = tot; f = phong(c); cd = int(c * 1.2); cao = cd * len(d); y = o[3] - cao if duoi else o[1] + (bh - cao) // 2; sang = nen_ != 'giay'; k = Image.new('RGBA', (W, H)); g = ImageDraw.Draw(k); hop = []
    for i, x in enumerate(d):
        w = f.getlength(x); x0 = o[0] + 22 if trai else o[2] - 22 - w; cuoi = i == len(d) - 1
        # đường gốc chữ: chừa chỗ cho dấu chồng (Ấ, Ổ…) ở trên và dấu nặng ở dưới
        goc = y + int(c * 1.0)
        if cuoi:
            rd = random.Random(chu); a, b = x0 - 22, x0 + w + 22; t0, t1 = goc - c * .98 , goc + c * .24; p = [(a + rd.uniform(-7, 5), t0 + 4), (b + rd.uniform(-3, 10), t0 - 5), (b + rd.uniform(-8, 12), (t0 + t1) / 2), (b + rd.uniform(-4, 8), t1), (a + rd.uniform(-6, 4), t1 + 5), (a + rd.uniform(-12, 2), (t0 + t1) / 2)]
            g.polygon(p, fill=(MUC if nen_ == 'do' else DO) + (255,)); g.text((x0, goc), x, font=f, fill=(255, 255, 255, 255), anchor='ls')
        else: g.text((x0, goc), x, font=f, fill=(255, 255, 255, 255) if sang else MUC + (255,), anchor='ls', stroke_width=max(5, c // 16), stroke_fill=MUC + (255,) if sang else GIAY + (255,))
        hop.append((x0, goc - c, x0 + w, goc + c * .24)); y += cd
    bong = Image.new('RGBA', (W, H), MUC + (0,) if sang else GIAY + (0,)); bong.putalpha(k.getchannel('A').filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * .7))); im = im.convert('RGBA'); im.alpha_composite(bong); im.alpha_composite(k)
    if any(b[2] > NHAN[0] and b[3] > NHAN[1] for b in hop): raise ValueError('chữ lấn vùng nhãn thời lượng')
    return im.convert('RGB'), c

# ---------- ghép ----------
def tam(k, c, chu):
    rd = random.Random(k); np.random.seed(int(k[3:])); thu = cat_thu(c); w, h = thu.size; phai = not c['lat']   # thú gốc nhìn sang trái: đứng bên phải, mặt hướng về chữ
    if c['kieu'] == 'ben':
        s = min(H * (.95 if c['lay'] >= 1 else 1.0) / h, W * .66 / w); s *= c.get('to', 1); tw, th = int(w * s), int(h * s); x = W - tw - int(W * .02) if phai else int(W * .02)
        if tw < W * .5: x = int(W * (.735 if phai else .265) - tw / 2)
        m = c.get('mep', 640); ra = min(max(0, m - x), tw * .3) if phai else -min(max(0, x + tw - m), tw * .3); x += int(ra)   # đẩy thú ra mép ngoài để chữ không đè mặt
        y = H - th + (0 if c['lay'] < 1 else -int(H * .02)); o = (24, 40, 660, 680) if phai else (640, 30, 1262, 600)
    else:
        s = min(W * .98 / w, H * .80 / h) * c.get('to', 1); tw, th = int(w * s), int(h * s); x = W - tw - 14 if phai else 14
        if tw > W * .85: x = (W - tw) // 2
        y = 16 if c['lay'] >= 1 else H - th; o = (24, 400, 1050, 700) if c['lay'] >= 1 else (24, 24, 640, 400)
    x += c.get('dx', 0); y += c.get('dy', 0); o = tuple(c.get('o', o)); im = nen(c['nen'], rd, (x + tw * .5, min(330, y + th * .45), c.get('dia', 275)))
    thu = thu.resize((tw, th), Image.LANCZOS); lop = Image.new('RGBA', (W, H)); lop.paste(thu, (x, y)); m = lop.getchannel('A'); vien = m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1.2))
    im.paste(Image.new('RGB', (W, H), MUC), (0, 0), m.filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(v * .55))); im.paste(Image.new('RGB', (W, H), MUC), (0, 0), vien); im.paste(lop.convert('RGB'), (0, 0), m)
    if c['kieu'] == 'ngang' and c['lay'] >= 1 and c['nen'] != 'giay':
        a = np.zeros((H, W)); a[:] = (np.clip((np.arange(H) - 330) / 330, 0, 1) * 190)[:, None]; im.paste(Image.new('RGB', (W, H), MUC), (0, 0), Image.fromarray(a.astype('uint8')))
    im, co = ve_chu(hat(im), chu, o, True, c['nen'], c['kieu'] == 'ngang' and c['lay'] >= 1); return im, f"{c['kieu']}-{c['nen']}-{'phai' if phai else 'trai'}", co
def phim(anh, chu, ben=None):
    im = ImageOps.fit(Image.open(anh).convert('RGB'), (W, H), Image.LANCZOS, centering=(.5, .42)); g = np.array(im.convert('L')).astype(float); lo, hi = np.percentile(g, (1, 99)); a = np.clip((np.array(im) - lo) / max(40, hi - lo), 0, 1) ** .92; im = Image.fromarray((a * 255).astype('uint8')).filter(ImageFilter.UnsharpMask(3, 70, 3))
    if not ben: e = np.abs(np.diff(g, axis=1)); ben = 'trai' if e[:, :W // 2].mean() <= e[:, W // 2:].mean() else 'phai'   # đặt chữ bên ít chi tiết hơn
    t = np.clip(1 - np.arange(W) / (W * .62), 0, 1); t = t if ben == 'trai' else t[::-1]; im.paste(Image.new('RGB', (W, H), MUC), (0, 0), Image.fromarray(np.tile((t ** .8 * 215).astype('uint8'), (H, 1))))
    im, co = ve_chu(hat(im, 3), chu, (24, 40, 640, 680) if ben == 'trai' else (640, 30, 1262, 600), True, 'dem'); return im, f'phim-{ben}', co
def luu(k, im, bo, nguon_):
    f = f'{SEO}/{k}/{k}.jpg'
    for q in (92, 86, 80, 70):
        im.save(f, quality=q, optimize=True, progressive=True, subsampling=0)
        if os.path.getsize(f) < 1_900_000: break
    j = f'{SEO}/{k}/{k}.json'; d = json.load(open(j)); d['thumb_nguon'] = nguon_; d['thumb_bo_cuc'] = bo; json.dump(d, open(j, 'w'), ensure_ascii=False, indent=1); return f
def lam_phim(k, anh, ben=None):
    d = json.load(open(f'{SEO}/{k}/{k}.json')); im, bo, co = phim(anh, d['thumbnail_text'], ben); return luu(k, im, bo, 'phim')
if __name__ == '__main__':
    a = sys.argv[1:]; anh = a[a.index('--anh') + 1] if '--anh' in a else None; ben = 'trai' if '--trai' in a else 'phai' if '--phai' in a else None; ids = [ma(int(x.lower().replace('dt-', ''))) for x in a if x.lower().replace('dt-', '').isdigit()]
    if anh:
        if len(ids) != 1: raise SystemExit('--anh cần đúng một mã phim')
        print(lam_phim(ids[0], anh, ben)); sys.exit()
    T = json.load(open(f'{DAY}/thumb_tam.json')); ids = ids or list(T); D = {k: json.load(open(f'{SEO}/{k}/{k}.json')) for k in ids}; ids = [k for k in ids if D[k].get('thumb_nguon') != 'phim']; nguon([T[k] for k in ids])
    for k in ids:
        c, d = T[k], D[k]; chu = d['thumbnail_text_options'][c['chu']]
        if d['thumbnail_text'] != chu: d['thumbnail_text'] = chu; json.dump(d, open(f'{SEO}/{k}/{k}.json', 'w'), ensure_ascii=False, indent=1)
        im, bo, co = tam(k, c, chu); f = luu(k, im, bo, 'tam'); print(k, bo, f'chữ {co}px', chu, os.path.getsize(f) // 1024, 'KB', flush=True)
