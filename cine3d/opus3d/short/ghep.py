"""Ghép một short: hình + lời kể + câu thoại gốc + nhạc hai nhịp + tiếng nhấn + chữ in liền → ra/0XX.mp4, srt/0XX.srt"""
import os,json,re,subprocess as sp,sys
import numpy as np
from dung import S,X,TR,KENH,FONT,SR,FPS,doc,mp4,ten,dem,run
AM=[f'O{i:02d}' for i in range(1,9)]; MANH=[f'O{i:02d}' for i in (9,10,11,12,13,14,28,29,30,31)]
db=lambda x:10**(x/20)
# phim 56 trở đi: mỗi bộ có nhóm nhạc riêng (nhịp dẫn, nhịp dồn), xoay theo số phim để hai trailer liền nhau không trùng nhạc
BO=[(56,67,'O01 O03 O05 O08 O18 O19 O16','O42 O29 O12 O23 O10 O28 O11 O13'),(68,77,'O49 O07 O04 O50 O02 O18','O31 O23 O28 O12 O30'),(78,87,'O01 O08 O02 O06 O04','O28 O31 O30 O29 O09 O14 O10'),(88,92,'O45 O46 O48','O47 O29')]
def doi_nhac(n): return next(((A.split()[(n-x)%len(A.split())],B.split()[(n-x)%len(B.split())]) for x,y,A,B in BO if x<=n<=y),None)
def chon(m,ds,mac): return next((k for k,_ in m if k in ds),mac)
def phu(x,at,y,g=1.):
    i=int(at*SR); 
    if i<0: y=y[-i:]; i=0
    e=min(len(x),i+len(y)); 
    if e>i: x[i:e]+=y[:e-i]*g
def rms(y): 
    b=np.sqrt((y**2).mean(1)); b=b[b>.01]; return float(np.sqrt((b**2).mean())) if len(b) else 1e-3
def cum(P):   # cụm chữ 2–5 tiếng, thời điểm theo câu đo được khi thu giọng
    n=P['n']; R=[]; parts=json.load(open(f'{TR}{n}/voice/parts.json'))
    for s in P['seg']:
        if s['k']=='loi': C=parts[f"l{s['j']:03d}"]
        else:
            ck=s.get('chunks') or [[0,s['text']]]; C=[[a*s['dur'],(ck[i+1][0] if i+1<len(ck) else 1)*s['dur'],x] for i,(a,x) in enumerate(ck)]
        for a,b,x in C:
            w=x.split(); G=[[]]
            for q in w:
                G[-1].append(q); con=len(w)-sum(map(len,G))
                if (re.search(r'[,.;:?!…]$',q) and len(G[-1])>=2) or (len(G[-1])>=4 and con!=1): G.append([])
            G=[g for g in G if g]; W=[sum(1+(.9 if re.search(r'[,;:]$',q) else 0) for q in g) for g in G]; t=a; tong=sum(W)
            for g,v in zip(G,W): d=(b-a)*v/tong; R.append([s['at']+t,s['at']+t+d,' '.join(g),s['k']]); t+=d
    for i in range(len(R)-1): R[i][1]=min(R[i+1][0],R[i][1]+.22)
    return R
def ts(t): t=max(0,t); return f'{int(t//3600)}:{int(t//60)%60:02d}:{t%60:05.2f}'
def st(t): return f'{int(t//3600):02d}:{int(t//60)%60:02d}:{int(t%60):02d},{int(round(t*1000))%1000:03d}'
MOC_THAP=set('059 060 064 066 067 068 069 070 071 072 073 074 075 076 078 083 089'.split())   # cảnh mở toàn thân, mặt nằm cao: đặt chữ mở đầu xuống ngang thân
def chu(P,kb,phimten):
    ym=850 if P['n'] in MOC_THAP else 165
    C=cum(P); L=[]; e=P['dur']; cuoi=P['seg'][-1]; ke_=[c for c in C if c[0]>=cuoi['at']]
    bia=next((c[0] for c in ke_ if re.search('phim|đầy đủ',c[2].lower())),cuoi['at']+cuoi['dur']*.4)   # lúc nói "phim đầy đủ" thì hiện bìa cuối
    m=[x.strip().upper() for x in kb['moc_chu'].split('|')][:2]
    cỡ=lambda x,to,rong=940:int(min(to,rong/(max(len(x),1)*.45)))
    L.append(f'Dialogue: 3,{ts(0)},{ts(2.7)},Moc,,0,0,0,,{{\\an8\\pos(540,{ym})\\fs{cỡ(m[0],240)}\\fad(0,180)\\fscx112\\fscy112\\t(0,160,\\fscx100\\fscy100)}}{m[0]}')
    if len(m)>1: L.append(f'Dialogue: 3,{ts(0)},{ts(2.7)},MocDo,,0,0,0,,{{\\an8\\pos(540,{ym+int(cỡ(m[0],240)*1.08)+22})\\fs{cỡ(m[1],240)}\\fad(0,180)}} {m[1]} ')
    L.append(f'Dialogue: 1,{ts(2.8)},{ts(bia)},Hieu,,0,0,0,,{{\\an8\\pos(540,120)\\fad(200,200)}}CHUYỆN LINH THÚ')
    for a,b,x,k in C:
        if a>=bia-.02: break
        if a<bia: L.append(f"Dialogue: 2,{ts(a)},{ts(min(b,bia))},{'Thoai' if k=='thoai' else 'Phu'},,0,0,0,,{{\\an5\\pos(540,1475)\\fs{int(min(116,980/(max(len(x),1)*.375)))}\\fscx92\\fscy92\\t(0,70,\\fscx100\\fscy100)}}{'“'+x+'”' if k=='thoai' and False else x}")
    T=phimten.split(); D=[[]]
    for q in T:
        if D[-1] and len(' '.join(D[-1]+[q]))>15: D.append([])
        D[-1].append(q)
    D=[' '.join(x).upper() for x in D]; f=min(165,min(cỡ(x,165,920) for x in D)); y=700
    L.append(f'Dialogue: 0,{ts(bia)},{ts(e)},Nen,,0,0,0,,{{\\an7\\pos(0,0)\\fad(250,0)\\p1}}m 0 0 l 1080 0 1080 1920 0 1920{{\\p0}}')
    L.append(f'Dialogue: 4,{ts(bia+.1)},{ts(e)},Nho,,0,0,0,,{{\\an5\\pos(540,{y-130})\\fad(200,0)}}XEM PHIM ĐẦY ĐỦ')
    for i,x in enumerate(D): L.append(f'Dialogue: 4,{ts(bia+.1)},{ts(e)},Ten,,0,0,0,,{{\\an5\\pos(540,{y+int(i*f*1.18)})\\fs{f}\\fad(200,0)}}{x}')
    L.append(f'Dialogue: 4,{ts(bia+.25)},{ts(e)},MocDo,,0,0,0,,{{\\an5\\pos(540,{y+int(len(D)*f*1.18)+70})\\fs74\\fad(200,0)}} Kênh Chuyện Linh Thú ')
    B='Be Vietnam Pro ExtraBold'; H=f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Moc,{B},170,&H00FFFFFF,0,&H000B0B0B,&H80000000,0,0,0,0,100,100,0,0,1,9,4,8,40,40,40,1
Style: MocDo,{B},170,&H00FFFFFF,0,&H002A38B5,&H002A38B5,0,0,0,0,100,100,0,0,3,18,0,8,40,40,40,1
Style: Phu,{B},76,&H00FFFFFF,0,&H000B0B0B,&H90000000,0,0,0,0,100,100,0,0,1,9,3,5,60,60,40,1
Style: Thoai,{B},76,&H0078E0FF,0,&H000B0B0B,&H90000000,0,0,0,0,100,100,0,0,1,9,3,5,60,60,40,1
Style: Hieu,{B},42,&H28FFFFFF,0,&H600B0B0B,&H90000000,0,0,0,0,100,100,5,0,1,3,0,8,40,40,40,1
Style: Nho,{B},62,&H00FFFFFF,0,&H000B0B0B,&H90000000,0,0,0,0,100,100,4,0,1,4,0,5,40,40,40,1
Style: Ten,{B},110,&H00FFFFFF,0,&H000B0B0B,&H90000000,0,0,0,0,100,100,0,0,1,7,3,5,40,40,40,1
Style: Nen,Arial,20,&H50000000,0,&H50000000,&H50000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    return H+'\n'.join(L)+'\n',C,bia
def tieng(P,bia):
    N=int(P['dur']*SR); loi=np.zeros((N,2),'f4'); nh=np.zeros((N,2),'f4'); fx=np.zeros((N,2),'f4'); m=P['mood']; duck=np.ones(N,'f4')
    for s in P['seg']:
        i=int(s['at']*SR); e=min(N,int((s['at']+s['dur'])*SR))
        if s['k']=='loi': y=doc(s['wav']); y*=db(-17)/rms(y); phu(loi,s['at'],y); duck[max(0,i-int(.12*SR)):min(N,e+int(.15*SR))]=.36
        else:
            y=doc(mp4(P['n']),ss=s['film']-.12,t=s['dur']+.45); y*=db(-16.5)/rms(y); r=int(.1*SR); y[:r]*=np.linspace(0,1,r)[:,None]; r=int(.3*SR); y[-r:]*=np.linspace(1,0,r)[:,None]; phu(loi,s['at']-.12,y); duck[max(0,i-int(.2*SR)):min(N,e+int(.35*SR))]=.10
    k=int(.18*SR); duck=np.convolve(np.pad(duck,(k,k),'edge'),np.ones(k)/k,'same')[k:-k]
    td=next(i for i,s in enumerate(P['seg']) if s['k']=='thoai'); doi=P['seg'][td]['t1'] if td<len(P['seg'])-1 else P['dur']*.6   # sau câu thoại thì nhạc dồn lên
    def nhac(ma,a,b,vao,rao):
        y=doc(f'{KENH}/music/audio/{ma}.ogg'); y=y*db(-19)/rms(y); L=int((b-a)*SR); 
        d=0 if ma in AM else max(0,int(np.argmax([np.abs(y[i:i+SR*8]).mean() for i in range(0,max(1,len(y)-L-SR),SR)]))*SR)   # nhạc mạnh lấy từ quãng dày nhất
        y=np.tile(y[d:],(1+L//max(1,len(y)-d),1))[:L].copy(); v,r=int(vao*SR),int(rao*SR); y[:v]*=np.linspace(0,1,v)[:,None]; y[-r:]*=np.linspace(1,0,r)[:,None]; phu(nh,a,y)
    a,b=doi_nhac(int(P['n'])) or (chon(m,AM,'O01'),chon(m,MANH,'O12')); nhac(a,0,doi+.25,.05,.7); nhac(b,doi-.05,P['dur'],.08,1.3)
    def nhan(ma,at,g): y=doc(f'{KENH}/sfx/mau/{ma}.mp3'); phu(fx,at,y*db(g)/max(1e-3,np.abs(y).max())); return len(y)/SR
    nhan('P135',0,-7); r=doc(f'{KENH}/sfx/mau/P137.mp3'); rl=len(r)/SR; nhan('P137',doi-min(rl,2.2) if rl<=2.2 else doi-rl,-15); nhan('P135',doi,-6); nhan('P140',bia-.25,-15); nhan('P135',bia,-11)
    if 'O04' in dict(m) or True: nhan('P076',P['seg'][min(2,td)]['at'],-22)
    x=loi+nh*duck[:,None]+fx*.8; r=int(.5*SR); x[-r:]*=np.linspace(1,0,r)[:,None]; return x,a,b
def ghep(n):
    P=json.load(open(f'{X}/plan/{n}.json')); kb=json.load(open(f'{X}/kb/{n}.json')); J=json.load(open(f'{KENH}/seo/dt-{n}/dt-{n}.json')); ten_=re.split(r'[:?,]| và | hiện | bay ',J['title'])[0].strip(); W=f'{X}/tam_{n}'; os.makedirs(W,exist_ok=True)
    ass,C,bia=chu(P,kb,ten_); open(W+'/c.ass','w').write(ass); x,a,b=tieng(P,bia); 
    p=sp.Popen(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-',W+'/a.wav'],stdin=sp.PIPE); p.communicate(x.astype('f4').tobytes())
    I=[];fl=[]
    for q,c in enumerate(P['clip']):
        f=ten(n,q); k=c['b']-c['a']; assert dem(f)==k,(n,q,dem(f),k); I+=['-i',f]; fl.append(f"[{q}:v]setpts={c['can']/k:.6f}*N/(24*TB),fps=24,tpad=stop_mode=clone:stop_duration=1,trim=end_frame={c['can']},setpts=N/(24*TB)[v{q}]")
    q=len(P['clip']); fc=';'.join(fl)+';'+''.join(f'[v{i}]' for i in range(q))+f"concat=n={q}:v=1,ass={W}/c.ass:fontsdir={FONT},format=yuv420p[v];[{q}:a]loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]"
    fc=fc.replace('format=yuv420p[v]','format=yuv420p,split[v][w]').replace('aresample=48000[a]','aresample=48000,asplit[a][e]'); o=f'{X}/ra/{n}.mp4'; h=f'{X}/nhe/{n}.mp4'; kb_=int(6.25e6*8/P['dur']/1000-100); D=['-t',f"{P['dur']:.4f}",'-movflags','+faststart']
    run('ffmpeg','-v','error','-y',*I,'-i',W+'/a.wav','-filter_complex',fc,'-map','[v]','-map','[a]','-r','24','-c:v','libx264','-preset','veryfast','-crf','18','-maxrate','14M','-bufsize','28M','-c:a','aac','-b:a','192k',*D,o,
        '-map','[w]','-map','[e]','-r','24','-c:v','libx265','-preset','fast','-x265-params','log-level=error','-b:v',f'{kb_}k','-maxrate',f'{kb_*3}k','-bufsize',f'{kb_*6}k','-tag:v','hvc1','-c:a','aac','-b:a','96k',*D,h); assert os.path.getsize(h)<6.9e6,(n,os.path.getsize(h))
    open(f'{X}/srt/{n}.srt','w').write('\n'.join(f'{i}\n{st(a)} --> {st(b)}\n{t}\n' for i,(a,b,t,_) in enumerate(C,1)))
    print(n,f"{P['dur']:.1f}s · {os.path.getsize(o)/1e6:.1f} MB · nhạc {a}→{b} · bìa cuối {bia:.1f}s",flush=True)
