"""chuan_drive.py <thư mục> : chép bản nhẹ, phụ đề, SEO của trailer đã ghép xong sang thư mục gửi Drive; in tên và mã băm của file chưa in lần trước"""
import json,glob,os,shutil,hashlib,sys
from viet import S as X
D=sys.argv[1]; os.makedirs(D,exist_ok=True); da=set(open(D+'/da_in.txt').read().split()) if os.path.exists(D+'/da_in.txt') else set()
for f in sorted(glob.glob(X+'/ra/*.ok')):
    n=os.path.basename(f)[:3]
    if n in da: continue
    J=json.load(open(f'{X}/seo/st-{n}.json')); shutil.copy(f'{X}/nhe/{n}.mp4',f'{D}/{n}.mp4'); shutil.copy(f'{X}/srt/{n}.srt',f'{D}/{n}.srt'); shutil.copy(f'{X}/seo/st-{n}.json',f'{D}/{n}.json')
    print(n,os.path.getsize(f'{D}/{n}.mp4')//1000,J['file']); [print('  ',e,hashlib.sha256(open(f'{D}/{n}.{e}','rb').read()).hexdigest()) for e in ('mp4','srt','json')]; da.add(n)
open(D+'/da_in.txt','w').write(' '.join(sorted(da)))
