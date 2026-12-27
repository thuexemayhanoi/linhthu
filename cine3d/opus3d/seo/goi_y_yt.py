"""Lấy gợi ý tìm kiếm thật của YouTube (vi-VN) cho 55 từ khóa → seo/goi_y_youtube.json. Chỉ là danh sách cụm từ, không có số lượt tìm."""
import json, time, urllib.parse, urllib.request
from du_lieu import SU_THAT, SEO, ma
o = {}
for i, (k, _) in SU_THAT.items():
    L = []
    for q in dict.fromkeys([k, ' '.join(k.split()[:3])]):
        u = 'https://suggestqueries.google.com/complete/search?' + urllib.parse.urlencode(dict(client='firefox', ds='yt', hl='vi', gl='vn', oe='utf-8', q=q))
        try: L += json.loads(urllib.request.urlopen(u, timeout=15).read().decode())[1]
        except Exception as e: print(i, e)
        time.sleep(.4)
    o[ma(i)] = {'tu_khoa': k, 'goi_y': list(dict.fromkeys(L))}
json.dump({'ngay': time.strftime('%Y-%m-%d'), 'nguon': 'YouTube autocomplete, vi-VN', 'phim': o}, open(f'{SEO}/goi_y_youtube.json', 'w'), ensure_ascii=False, indent=1)
