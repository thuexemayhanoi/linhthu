"""doc.py 0XX … : in lời phim (tới 70% thời lượng, tránh lộ kết) để viết trailer. Dấu * là linh thú, ! là câu thoại ngắn hợp trích."""
import sys,json
from viet import phim,KENH,canh_dung
for n in sys.argv[1:]:
    p,F=phim(n); J=json.load(open(f'{KENH}/seo/dt-{n}/dt-{n}.json')); C=F['cast']; H=F['dur']*float(__import__('os').environ.get('TOI','.6'))
    print(f"\n### {n} {J['title']} | kw {J['primary_keyword']} | thumb {J['thumbnail_text']}\n"+' '.join(k+('*' if v['type']=='lt' else '') for k,v in C.items())); sc=-1
    ds=canh_dung(F); hop=lambda l:l['dur']<4 and 3<=len(l['text'].split())<=13 and any(x['t0']<=l['at']+.3 and x['t1']>=l['at']+.5*l['dur'] and sj==[l['who']] for i,x,d,sj in ds)
    for l in F['lines']:
        if l['at']>H: break
        if l['scene']!=sc: sc=l['scene']; print(f"= {F['scenes'][sc]['name']}")
        k=l['who'] in C; print(f"{int(l['id'][1:])}{(' '+l['who']+('!' if hop(l) else '')+':') if k else ''} {l['text']}")
