"""soan.py [0XX …] : đọc lời trailer soạn tay ($LT_SHORT/kb.txt), tự chọn cảnh quanh câu neo, soát → kb/0XX.json
Mẫu một phim:  @056 / moc: A|B / title: / desc: / tags: a, b / hash: A B / pin: / "12,15@meo > lời kể" (neo là số câu trong phim, @ là nhân vật muốn thấy) / "T113" (câu thoại gốc)"""
import sys,json,re
from viet import S,phim,canh_dung,soi,KENH
def doc():
    R={}; c=None
    for l in open(S+'/kb.txt',encoding='utf-8'):
        l=l.strip()
        if not l or l[0]=='#': continue
        if l[0]=='@': c=R.setdefault(l[1:4],dict(doan=[])); c['doan']=[]; continue
        m=re.match(r'(moc|title|desc|tags|hash|pin): *(.*)',l)
        if m: c[m[1]]=m[2]; continue
        m=re.match(r'T(\d+)$',l)
        if m: c['doan'].append(dict(thoai=f'l{int(m[1]):03d}')); continue
        a,t=l.split('>',1); c['doan'].append(dict(loi=t.strip(),neo=a.strip()))
    return R
def chon(n,c):
    p,F=phim(n); LL={l['id']:l for l in F['lines']}; sh=F['shots']; ds={i:(x,d,sj) for i,x,d,sj in canh_dung(F)}; dung=set(); E=[]
    for d in c['doan']:
        if d.get('thoai'):
            l=LL[d['thoai']]; k=[i for i,(x,_,sj) in ds.items() if x['t0']<=l['at']+.3 and x['t1']>=l['at']+.5*l['dur'] and sj==[l['who']]]
            if not k: E.append(f"{d['thoai']} không có cảnh đúng người nói"); d['canh']=[]; continue
            d['canh']=[k[0]]; dung.add(k[0])
    for j,d in enumerate(c['doan']):
        if d.get('thoai'): continue
        neo=[re.match(r'(\d+)(?:@(\w+))?$',q.strip()).groups() for q in d['neo'].split(',')]; can=len(d['loi'].split())/3.1+.6; C=[]
        def tong(): return sum(ds[i][1] for i in C)
        def xep(a,k):
            l=LL[f'l{int(a):03d}']; g=l['at']+l['dur']/2
            def diem(i):
                x,D,sj=ds[i]; xa=0 if x['t0']-.2<=g<=x['t1']+.2 else min(abs(x['t0']-g),abs(x['t1']-g)); lt=sj and F['cast'].get(sj[0],{}).get('type')=='lt'
                return xa+(0 if x['scene']==l['scene'] else 12)+(0 if not k or sj==[k] else 25)-(1.2 if lt else 0)-(.8 if x['type'] in ('cu','mcu','low','thap') else 0)-min(D,3)*.4
            return sorted((i for i in ds if i not in dung),key=diem)
        for a,k in neo:
            q=xep(a,k)
            if q and (not C or tong()<can+1.2): C.append(q[0]); dung.add(q[0])
        v=0
        while tong()<can and len(C)<4:
            a,k=neo[v%len(neo)]; q=xep(a,k); C.append(q[0]); dung.add(q[0]); v+=1
        d['canh']=sorted(C) if j else C
    return F,E
if __name__=='__main__':
    R=doc()
    for n in sys.argv[1:] or sorted(R):
        c=R[n]; F,E=chon(n,c); J=json.load(open(f'{KENH}/seo/dt-{n}/dt-{n}.json'))
        K=dict(moc_chu=c['moc'],doan=[{k:v for k,v in d.items() if k!='neo'} for d in c['doan']],title=c['title'],description=c['desc'],tags=[x.strip() for x in c['tags'].split(',')],hashtags=c['hash'].split(),pinned_comment=c['pin'])
        E+=soi(K,F); w=len(c['title']); 
        if not c['title'].lower().startswith(J['primary_keyword'].lower()[:6]): E.append('title chưa mở bằng từ khóa: '+J['primary_keyword'])
        if J['primary_keyword'].lower() not in c['desc'].lower(): E.append('mô tả thiếu từ khóa '+J['primary_keyword'])
        if c['title'].lower()==J['title'].lower(): E.append('trùng tiêu đề phim dài')
        lt=sum(any((F['shots'][i].get('subj') or [''])[0]==k and v['type']=='lt' for k,v in F['cast'].items()) for d in K['doan'] for i in d['canh'])
        if lt<3: E.append(f'linh thú hiện {lt} lần')
        K['loi_con']=E; json.dump(K,open(f'{S}/kb/{n}.json','w'),ensure_ascii=False,indent=1); print(n,sum(len(d['loi'].split()) for d in K['doan'] if d.get('loi')),'chữ',w,'kt','linh thú',lt,E or 'đạt')
