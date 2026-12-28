"""viet.py 001 [002 …] : kịch bản trailer dọc 30–50 giây + SEO short cho từng phim → $S/kb/0XX.json"""
import sys,os,json,re,glob
from concurrent.futures import ThreadPoolExecutor
S=os.path.expanduser(os.environ.get('LT_SHORT','~/.cine3d/trailer')); R=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../..'); KENH=R+'/channels/linh-thu-thuy-mac'; sys.path.insert(0,KENH+'/ledger'); import claude
os.makedirs(S+'/kb',exist_ok=True); H=os.path.expanduser('~')
LOAI={'cu':'cận mặt','mcu':'cận vai','ms':'nửa người','full':'toàn thân','low':'máy thấp ngước lên','group':'thú toàn thân','thap':'máy sát đất','track':'máy đi theo','est':'toàn cảnh','cau':'máy từ trên','bam':'bám sau lưng'}
def phim(n):
    for p in (f'{H}/.cine3d/ck/dt-{n}',f'{H}/.cine3d/phim/dt-{n}'):
        if os.path.exists(p+'/film.json'): return p,json.load(open(p+'/film.json'))
def ten(F,k):
    v=F['cast'].get(k); return (v.get('ten') or v.get('name') or k) if isinstance(v,dict) else k
def canh_dung(F):   # cảnh hợp khung dọc: một chủ thể, đủ dài
    R=[]
    for i,x in enumerate(F['shots']):
        d=x['t1']-x['t0']; sj=x.get('subj') or []
        if x.get('outro') or d<1.3 or x['type'] not in LOAI or len(sj)>1: continue
        R.append((i,x,d,sj))
    return R
def bang(F):
    ds=canh_dung(F); L=F['lines']; o=[]; sc=-1; da=set(); D={i:(x,d,sj) for i,x,d,sj in ds}
    for i,x in enumerate(F['shots']):
        if x['scene']!=sc: sc=x['scene']; o.append(f"\n== Cảnh {sc}: {F['scenes'][sc].get('name','')}")
        for l in L:
            if l['id'] not in da and l['at']<x['t1']-.05: da.add(l['id']); o.append(f"  {l['id']} {'KỂ' if l['who'] not in F['cast'] else ten(F,l['who'])}: {l['text']}")
        if i in D: o.append(f"  #{i} {LOAI[x['type']]} {ten(F,D[i][2][0]) if D[i][2] else ''} {D[i][1]:.1f}s")
    return '\n'.join(o)
HE="""Bạn viết trailer dọc 9:16 cho kênh hoạt hình 3D đen trắng "Chuyện Linh Thú" (thần thoại, linh thú, kỳ ảo). Mỗi trailer là YouTube Short 36–46 giây, kéo người xem sang phim dài cùng tên.

CẤU TRÚC (bắt buộc)
- 6 tới 8 đoạn. Mỗi đoạn là một câu người kể đọc ("loi"), hoặc MỘT câu thoại nguyên bản lấy từ phim ("thoai": mã câu). Đúng một đoạn "thoai" trong cả trailer, đặt ở nửa sau, chọn câu nhân vật nói (không phải KỂ) ngắn 4–12 chữ, gây rợn hoặc tò mò, đứng riêng vẫn hiểu.
- Đoạn 1 là móc câu: 6–12 chữ, nói ngay điều lạ nhất, cụ thể, người chưa biết gì vẫn hiểu. Không chào hỏi, không "bạn có biết", không "hãy cùng".
- Các đoạn sau đẩy lên: luật lạ của câu chuyện, người đang gặp nguy, điều sắp mất. Đoạn áp chót là câu hỏi hoặc cảnh ngắt đúng lúc căng nhất.
- Đoạn cuối là lời mời 8–14 chữ, gắn với câu hỏi còn treo, có cụm "phim đầy đủ trên kênh Chuyện Linh Thú".
- Tổng số chữ (tiếng) của các "loi": 95 tới 120. Câu ngắn, nói được thành lời, tiếng Việt tự nhiên, mỗi câu một hình ảnh.
- KHÔNG tiết lộ kết phim, không giải đáp bí ẩn. Không hứa điều phim không có. Chỉ dùng chi tiết có trong phim.
- Nói "sách cổ chép" chỉ khi phần nguồn cho phép. Không bịa trích dẫn hay số liệu.
- Không dùng tên giọng máy. Không dùng dấu gạch ngang dài.

HÌNH
- Mỗi đoạn chọn 1 tới 3 cảnh trong danh sách (#số), đúng nội dung lời đang đọc. Tổng thời lượng cảnh của đoạn phải dài hơn thời gian đọc (ước 3,3 chữ mỗi giây, cộng 0,3 giây).
- Đoạn "thoai": chọn đúng cảnh nhân vật đang nói câu đó nếu cảnh ấy có trong danh sách (cảnh đứng ngay sau dòng câu đó), nếu không thì chọn câu khác.
- Cảnh đầu tiên phải mạnh: linh thú, hoặc gương mặt sợ hãi. Linh thú xuất hiện ít nhất 3 lần. Không dùng một cảnh hai lần. Đừng lấy cảnh lộ kết.

CHỮ VÀ SEO
- "moc_chu": chữ to trên màn hình 2,5 giây đầu, 2 dòng ngăn bằng |, mỗi dòng 1–3 chữ, gây tò mò, đúng nội dung phim, khác chữ thumbnail phim dài.
- "title": tiêu đề short dưới 60 ký tự, có từ khóa chính ở đầu, khác tiêu đề phim dài, không viết hoa cả câu, không hashtag.
- "description": 2 câu, câu đầu có từ khóa chính.
- "tags": 8–12 từ khóa. "hashtags": 3–4 cái không dấu cách, viết hoa đầu từ, không gồm #Shorts.
- "pinned_comment": một câu hỏi khiến người xem trả lời.

Chỉ trả về JSON, không lời dẫn:
{"moc_chu":"…|…","doan":[{"loi":"…","canh":[12]},{"thoai":"l045","canh":[88]}],"title":"…","description":"…","tags":[],"hashtags":[],"pinned_comment":"…"}"""
def soi(K,F):
    E=[]; ok={i for i,*_ in canh_dung(F)}; LL={l['id']:l for l in F['lines']}; D=K['doan']; sh=F['shots']
    if not 6<=len(D)<=8: E.append(f'có {len(D)} đoạn, cần 6–8')
    w=sum(len(d['loi'].split()) for d in D if d.get('loi'))
    if not 90<=w<=125: E.append(f'lời kể {w} chữ, cần 95–120')
    th=[d for d in D if d.get('thoai')]
    if len(th)!=1: E.append('phải có đúng một đoạn thoại')
    for d in th:
        l=LL.get(d['thoai'])
        if not l or l['who'] not in F['cast']: E.append(f"câu {d['thoai']} không phải lời nhân vật"); continue
        c=[i for i in d['canh'] if i in ok and sh[i]['t0']<=l['at']+.3 and sh[i]['t1']>=l['at']+.5*l['dur']]
        if not c: E.append(f"đoạn thoại {d['thoai']}: cảnh chọn không phải lúc câu được nói; đổi cảnh hoặc đổi câu")
        if l['dur']>5: E.append(f"câu {d['thoai']} dài {l['dur']:.1f}s, cần dưới 5s")
    da=[i for d in D for i in d['canh']]
    if len(da)!=len(set(da)): E.append('có cảnh dùng hai lần')
    if set(da)-ok: E.append(f'cảnh không có trong danh sách: {sorted(set(da)-ok)}')
    for j,d in enumerate(D):
        if d.get('loi') and not set(d['canh'])-ok:
            can=len(d['loi'].split())/3.3+.3; co=sum(sh[i]['t1']-sh[i]['t0'] for i in d['canh'])
            if co<can: E.append(f'đoạn {j+1}: cảnh dài {co:.1f}s, cần {can:.1f}s, thêm cảnh')
    if len(K['title'])>60: E.append(f"title {len(K['title'])} ký tự, cần dưới 60")
    if 'chuyện linh thú' not in (D[-1].get('loi') or '').lower(): E.append('đoạn cuối thiếu lời mời xem phim đầy đủ trên kênh Chuyện Linh Thú')
    t=json.dumps(K,ensure_ascii=False)
    if '—' in t or '–' in t: E.append('bỏ dấu gạch ngang dài')
    if re.search('Ngọc Linh|Thiện Minh|Trúc Ly|Quỳnh Anh|Ngọc Huyền',t): E.append('có tên giọng máy')
    return E
def lam(n):
    o=f'{S}/kb/{n}.json'
    if os.path.exists(o): return n,'có sẵn'
    p,F=phim(n); J=json.load(open(f'{KENH}/seo/dt-{n}/dt-{n}.json')); goc=f"""PHIM {n}: {J['film']}
Tiêu đề phim dài: {J['title']}
Từ khóa chính: {J['primary_keyword']} · phụ: {', '.join(J['secondary_keywords'])}
Chữ thumbnail phim dài: {J['thumbnail_text']}
Mô tả phim dài:
{J['description']}

DIỄN BIẾN PHIM (dòng l…: lời; dòng #…: cảnh dùng được, ngay sau lời đang nói)
{bang(F)}"""
    pr=goc
    for lan in range(3):
        t=claude.goi('short',f'DT-{n}',pr,system=HE,max_tokens=12000,effort='medium' if lan==0 else 'low'); K=json.loads(t[t.index('{'):t.rindex('}')+1]); E=soi(K,F)
        if not E: break
        pr=goc+f"\n\nBẢN TRƯỚC:\n{json.dumps(K,ensure_ascii=False)}\n\nSỬA CÁC LỖI NÀY, giữ phần tốt:\n- "+'\n- '.join(E)
    K['loi_con']=E; json.dump(K,open(o,'w'),ensure_ascii=False,indent=1); return n,E or 'đạt'
if __name__=='__main__':
    with ThreadPoolExecutor(int(os.environ.get('SONG','6'))) as e:
        for r in e.map(lam,sys.argv[1:]): print(*r,flush=True)
