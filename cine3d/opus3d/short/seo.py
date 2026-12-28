"""seo.py : gom SEO các trailer có kb/ → seo/st-0XX.json, seo/SEO_trailer_37.csv. Số thứ tự tính theo dt-056 = 01."""
import json,csv,os,re,glob
from viet import S,KENH
A=[];loi=[]; cu={json.load(open(f))['title'].lower() for f in glob.glob(KENH+'/seo-short/st-0*.json') if int(re.search(r'st-(\d+)',f)[1])<56}
for f in sorted(glob.glob(S+'/kb/*.json')):
    n=os.path.basename(f)[:3]; i=int(n)-55; K=json.load(open(f)); J=json.load(open(f'{KENH}/seo/dt-{n}/dt-{n}.json'))
    h=[x if x.startswith('#') else '#'+x for x in K['hashtags']]; h=[re.sub(r'\s','',x) for x in h if x.lower()!='#shorts'][:4]+['#Shorts']
    m=f"{K['description'].strip()}\n\nPhim đầy đủ: \"{J['title']}\" trên kênh Chuyện Linh Thú.\n\nLời thoại và nhiều tình tiết trong phim do kênh sáng tác. Hoạt hình 3D dựng bằng máy tính. Giọng đọc được tạo bằng AI.\n\n{' '.join(h)}"
    tags=[]; [tags.append(t) for t in K['tags']+['chuyện linh thú','linh thú'] if t.lower() not in [x.lower() for x in tags]]
    while len(','.join(tags))>480: tags.pop(-3)
    p=f'{S}/plan/{n}.json'; dur=round(json.load(open(p))['dur'],1) if os.path.exists(p) else ''
    t=f"{i:02d} - "+re.sub(r'\s+',' ',re.sub(r'[?*"<>,!]','',re.sub(r'\s*[:|/\\]\s*',' - ',K['title']))).strip(' .')+'.mp4'
    d=dict(id=f'ST-{n}',phim_dai=f'DT-{n}',file=t,title=K['title'],description=m,tags=tags,hashtags=h,pinned_comment=K['pinned_comment'],moc_chu=K['moc_chu'].replace('|',' '),related_video=J['title'],duration_seconds=dur,language='vi',category=J['category'],playlist=J['playlist'],ai_voice=True,made_for_kids=False)
    json.dump(d,open(f'{S}/seo/st-{n}.json','w'),ensure_ascii=False,indent=1)
    if len(K['title'])>60 or len(K['title'])<20 or K['title'].lower() in cu or any(c in x for c in '<>—–' for x in (K['title'],m)): loi.append(n)
    A.append([i,K['title'],m,', '.join(tags),' '.join(h),K['pinned_comment'],J['title'],t,dur])
with open(f'{S}/seo/SEO_trailer_37.csv','w',newline='',encoding='utf-8-sig') as x: w=csv.writer(x); w.writerow(['STT','Tiêu đề','Mô tả','Từ khóa','Hashtag','Bình luận ghim','Video liên quan (phim dài)','Tên file','Giây']); w.writerows(A)
t=[a[1].lower() for a in A]; print(len(A),'phim · lỗi',loi,'· trùng tiêu đề',len(t)-len(set(t)),'· dài nhất',max(map(len,t)),'· trùng phim dài',[a[1] for a in A if a[1].lower()==a[6].lower()])
