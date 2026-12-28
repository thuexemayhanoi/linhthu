"""lay_ck.py <lô…> : tải các khúc đã dựng xong của lô về khuc/ (mở bằng ~/.cine3d/ck_rieng.pem), bỏ qua phần đã tải"""
import sys,os,io,zipfile,shutil,glob
from viet import S,R
lo=sys.argv[1:]; sys.argv=['ck_lay']; sys.path.insert(0,R+'/cine3d/opus3d/cloud'); import ck_lay as c
os.makedirs(S+'/lay',exist_ok=True); os.makedirs(S+'/khuc',exist_ok=True)
for l in lo:
    p=1
    while True:
        A=c.gh(f'repos/{c.REPO}/actions/artifacts?per_page=100&page={p}')['artifacts']
        for a in A:
            if not a['name'].startswith(f'ck-short-{l}-') or a['expired'] or os.path.exists(f"{S}/lay/{a['id']}"): continue
            T=f"{S}/lay/t{a['id']}"; c.mo(zipfile.ZipFile(io.BytesIO(c.gh(f"repos/{c.REPO}/actions/artifacts/{a['id']}/zip",tho=True))),T); n=0
            for f in glob.glob(T+'/*.mp4'): shutil.move(f,f'{S}/khuc/{os.path.basename(f)}'); n+=1
            shutil.rmtree(T); open(f"{S}/lay/{a['id']}",'w').close(); print('✓',a['name'],n,'khúc',flush=True)
        if len(A)<100 or p>=3: break
        p+=1
print(len(glob.glob(S+'/khuc/*.mp4')),'khúc trong kho')
