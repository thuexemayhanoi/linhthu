"""goi.py <lô> <số phần> 0XX… : gói các khúc hình dọc chưa có vào cine3d-cong-khai/short/ để dựng trên GitHub (linhthu-short.yml)"""
import sys,os,json,shutil,subprocess as sp
from viet import S,R
E=R+'/cine3d/opus3d'; lo,so,*ns=sys.argv[1:]; G=f'{S}/goi/{lo}'; shutil.rmtree(G,ignore_errors=True); os.makedirs(G+'/_va'); K=[]
for n in ns:
    P=json.load(open(f'{S}/plan/{n}.json')); d=f'{G}/_va{n}'; os.makedirs(d)
    for f in ('film.json','lips.json','index.html'): shutil.copy(f'{E}/films/_sh{n}/{f}',d)
    K+=[[n,f'{q:02d}',c['a'],c['b']] for q,c in enumerate(P['clip']) if not os.path.exists(f'{S}/khuc/{n}_{q:02d}.mp4')]
K.sort(key=lambda x:x[2]-x[3]); json.dump(K,open(G+'/_va/khuc.json','w')); open(G+'/_va/size.txt','w').write('1080x1920'); print(len(ns),'phim',len(K),'khúc',sum(x[3]-x[2] for x in K),'khung')
H=R+'/cine3d-cong-khai/short'; os.makedirs(H,exist_ok=True); sp.run(['tar','--owner=0','--group=0','-czf',f'{H}/{lo}.tar.gz','-C',G,'.'],check=True); json.dump({'lo':lo,'so_phan':int(so)},open(f'{H}/{lo}.json','w')); print(os.path.getsize(f'{H}/{lo}.tar.gz')//1000,'KB')
