"""goi.py <lô> <số phần> 0XX… : đóng gói mã hoá các khúc hình dọc để dựng trên GitHub"""
import sys,os,json,shutil,subprocess as sp
S='/tmp/claude-0/s/811610144171/scratchpad'; X=S+'/short'; R='/home/user/linhthu'; E='cine3d/opus3d'; lo,so,*ns=sys.argv[1:]; G=f'{X}/goi/{lo}'; shutil.rmtree(G,ignore_errors=True); F=f'{G}/{E}/films'; os.makedirs(F+'/_lib'); os.makedirs(F+'/_va')
for f in ('film.js','linhthu.js'): shutil.copy(f'{S}/dung1b/{E}/films/_lib/{f}',F+'/_lib/')
K=[]
for n in ns:
    P=json.load(open(f'{X}/plan/{n}.json')); d=f'{F}/_va{n}'; os.makedirs(d)
    for f in ('film.json','lips.json','index.html'): shutil.copy(f'{S}/dung1b/{E}/films/_sh{n}/{f}',d)
    os.symlink('../..',d+'/_kit'); K+=[[n,f'{q:02d}',c['a'],c['b']] for q,c in enumerate(P['clip']) if not os.path.exists(f'{X}/khuc/{n}_{q:02d}.mp4')]
K.sort(key=lambda x:x[2]-x[3]); json.dump(K,open(F+'/_va/khuc.json','w')); open(F+'/_va/size.txt','w').write('1080x1920'); open(F+'/_va/film.txt','w').write('short\n'); print(len(ns),'phim',len(K),'khúc',sum(x[3]-x[2] for x in K),'khung')
H=R+'/cine3d-va'; sp.run(['bash','-c',f'set -o pipefail; . {R}/{E}/cloud/chung.sh; tar --owner=0 --group=0 -czf - -C "{G}" . | niem > "{H}/{lo}.bundle.enc"; ls -la "{H}/{lo}.bundle.enc"'],check=True); json.dump({'lo':lo,'so_phan':int(so)},open(f'{H}/{lo}.json','w'))
