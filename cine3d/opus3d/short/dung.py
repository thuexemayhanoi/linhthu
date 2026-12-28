"""dung.py ke 0XX… : lịch dựng → plan/0XX.json + films/_sh0XX (film.json tắt chữ, lips.json)
dung.py hinh 0XX : dựng các khúc tại máy này (thử)   ·   dung.py ghep 0XX… : ghép hình, lời, nhạc, chữ → ra/0XX.mp4"""
import sys,os,json,shutil,subprocess as sp,collections,re,glob
import numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from viet import S,R,KENH; X=S; K=R+'/cine3d/opus3d'; TR=R+'/cine3d/opus3d/films/_tr'; SR=48000; FPS=24
from viet import phim,canh_dung
FONT=K+'/assets/fonts'; run=lambda *a,**k: sp.run(list(map(str,a)),check=True,**k)
for d in ('plan','khuc','ra','srt','nhe','seo','soi'): os.makedirs(f'{X}/{d}',exist_ok=True)
def doc(f,sr=SR,**k):
    t=[]; 
    if 'ss' in k: t=['-ss',k['ss'],'-t',k['t']]
    return np.frombuffer(sp.run(list(map(str,['ffmpeg','-v','error',*t,'-i',f,'-vn','-ac','2','-ar',sr,'-f','f32le','-'])),capture_output=True,check=True).stdout,'f4').reshape(-1,2).copy()
def mp4(n): return os.path.expanduser(f'~/.cine3d/phim/dt-{n}/dt-{n}.mp4')
def ke(n,them=0):   # them: giãn thêm mỗi nhịp khi trailer ngắn hơn 32 giây
    kb=json.load(open(f'{X}/kb/{n}.json')); p,F=phim(n); LL={l['id']:l for l in F['lines']}; V=f'{TR}{n}/voice'; parts=json.load(open(V+'/parts.json')); dung_={c for d in kb['doan'] for c in d['canh']}; t=.25; seg=[]; clip=[]; j=0; N=len(kb['doan'])
    for i,d in enumerate(kb['doan']):
        t0=0 if i==0 else t
        if d.get('loi'):
            w=f'{V}/l{j:03d}.wav'; dur=float(sp.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',w],capture_output=True,text=True).stdout); gap=(.55 if i==N-2 else .3)+them
            s=dict(k='loi',at=t,dur=dur,wav=w,text=d['loi'],j=j); j+=1; t1=t+dur+gap
            if i==N-1: t1=t+dur+2.1
        else:
            l=LL[d['thoai']]; s=dict(k='thoai',at=t+.12,dur=l['dur'],film=l['at'],text=l['text'],chunks=l.get('chunks')); t1=t+.12+l['dur']+.4+them
        t1=round(t1*FPS)/FPS; can=round((t1-t0)*FPS); s['t0']=t0; s['t1']=t1; seg.append(s)
        if s['k']=='thoai': a=round((l['at']-.12)*FPS); clip.append(dict(seg=i,a=a,b=a+can,can=can))
        else:
            W=[]
            for c in d['canh']:
                x=F['shots'][c]; a,b=round(x['t0']*FPS)+2,round(x['t1']*FPS)-2; W.append([a,b])
            if sum(b-a for a,b in W)<can:   # thiếu hình: mượn cảnh chưa dùng gần nhất trong cùng bối cảnh, không lấy đoạn kết phim
                g=d['canh'][-1]; sc=F['shots'][g]['scene']; mo=[q for q,x,_,_ in canh_dung(F) if q not in dung_ and not x.get('intro') and x['t1']<max(F['shots'][g]['t1']+15,F['dur']*.8)]
                for q in sorted(mo,key=lambda q:(F['shots'][q]['scene']!=sc,abs(q-g))):
                    if sum(b-a for a,b in W)>=can: break
                    x=F['shots'][q]; dung_.add(q); W.append([round(x['t0']*FPS)+2,round(x['t1']*FPS)-2])
            while len(W)>1 and can/len(W)<22: W.pop(min(range(len(W)),key=lambda q:W[q][1]-W[q][0]))
            tot=sum(b-a for a,b in W); L=[min(b-a,max(20,round(can*(b-a)/tot))) for a,b in W]; du=can-sum(L)
            for q in sorted(range(len(W)),key=lambda q:-(W[q][1]-W[q][0])):   # chia nốt phần thừa/thiếu
                m=max(20-L[q],min(du,W[q][1]-W[q][0]-L[q])); L[q]+=m; du-=m
            for q,(a,b) in enumerate(W):
                c_=L[q]+(du if q==len(W)-1 and du>0 else 0); clip.append(dict(seg=i,a=a,b=a+L[q],can=c_))   # can>khung dựng: làm chậm nhẹ
        t=t1
    if t<32 and not them: return ke(n,(32.2-t)/(N-1))
    tong=sum(c['can'] for c in clip); assert tong==round(t*FPS),(tong,t*FPS)
    ch=max(c['can']/(c['b']-c['a']) for c in clip); P=dict(n=n,dur=tong/FPS,seg=seg,clip=clip,mood=collections.Counter(s.get('mood') for s in F['scenes']).most_common(9)); json.dump(P,open(f'{X}/plan/{n}.json','w'),ensure_ascii=False,indent=1)
    D=f'{K}/films/_sh{n}'; os.makedirs(D,exist_ok=True); F['khongchu']=1; json.dump(F,open(D+'/film.json','w'),ensure_ascii=False); shutil.copy(R+'/cine3d/opus3d/films/_ci2/index.html',D)
    if not os.path.lexists(D+'/_kit'): os.symlink('../..',D+'/_kit')
    lips={l['id']:[0] for l in F['lines']}
    for s in seg:
        if s['k']=='thoai':
            l=next(l for l in F['lines'] if l['at']==s['film']); w=doc(mp4(n),24000,ss=l['at'],t=l['dur']).mean(1); hop=1000; k=len(w)//hop; r=np.sqrt((w[:k*hop].reshape(k,hop)**2).mean(1)); lo=np.percentile(r,8); r=np.clip((r-lo)/(np.percentile(r,95)-lo+1e-9),0,1); lips[l['id']]=[round(float(v),2) for v in np.convolve(r,[.2,.6,.2],'same')]
    json.dump(lips,open(D+'/lips.json','w'),separators=(',',':')); print(n,f'{P["dur"]:.1f}s · {len(clip)} khúc · {sum(c["b"]-c["a"] for c in clip)} khung · chậm nhất {ch:.2f}',flush=True)
def ten(n,q): return f'{X}/khuc/{n}_{q:02d}.mp4'
def dem(f): return int(''.join(c for c in sp.run(['ffprobe','-v','error','-select_streams','v','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',f],capture_output=True,text=True).stdout if c.isdigit()) or 0)
def hinh(n):
    P=json.load(open(f'{X}/plan/{n}.json')); LIB=os.path.expanduser('~/lemo-opuscar')
    def lam(z):
        q,c=z; o=ten(n,q)
        if os.path.exists(o) and dem(o)==c['b']-c['a']: return
        r=sp.run(['node',LIB+'/core/render/video.mjs',f'{K}/films/_sh{n}','--fps','24','--workers','1','--size','1080x1920','--q',f"q=final&from={c['a']/24:.9f}&to={c['b']/24:.9f}",'--out',o],cwd=LIB,capture_output=True,text=True); print('✓' if r.returncode==0 else '✗ '+r.stderr[-200:],n,q,flush=True)
    with ThreadPoolExecutor(int(os.environ.get('SONG','3'))) as e: list(e.map(lam,enumerate(P['clip'])))
if __name__=='__main__':
    v=sys.argv[1]
    if v=='ghep': import ghep as g; f=g.ghep
    else: f=dict(ke=ke,hinh=hinh)[v]
    for n in sys.argv[2:]: f(n)
