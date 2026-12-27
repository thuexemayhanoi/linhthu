"""Gom SEO: short/seo/{0XX.json, SEO_55_short.csv, SEO_55_phim_dai.csv}"""
import json,csv,os,re
S='/tmp/claude-0/s/811610144171/scratchpad/short'; KENH='/home/user/linhthu/channels/linh-thu-thuy-mac'
A=[];B=[];loi=[]
for i in range(1,56):
    n=f'{i:03d}'; K=json.load(open(f'{S}/kb/{n}.json')); J=json.load(open(f'{KENH}/seo/dt-{n}/dt-{n}.json'))
    h=[x if x.startswith('#') else '#'+x for x in K['hashtags']]; h=[re.sub(r'\s','',x) for x in h if x.lower()!='#shorts'][:4]+['#Shorts']
    m=f"{K['description'].strip()}\n\nPhim đầy đủ: \"{J['title']}\" trên kênh Chuyện Linh Thú.\n\nLời thoại và nhiều tình tiết trong phim do kênh sáng tác. Hoạt hình 3D dựng bằng máy tính. Giọng đọc được tạo bằng AI.\n\n{' '.join(h)}"
    tags=[]; [tags.append(t) for t in K['tags']+['chuyện linh thú','linh thú'] if t.lower() not in [x.lower() for x in tags]]
    while len(','.join(tags))>480: tags.pop(-3)
    p=f'{S}/plan/{n}.json'; dur=round(json.load(open(p))['dur'],1) if os.path.exists(p) else ''
    f=f"{i:02d} - "+re.sub(r'\s+',' ',re.sub(r'[?*"<>]','',re.sub(r'\s*[:|/\\]\s*',' - ',K['title']))).strip(' .')+'.mp4'
    d=dict(id=f'ST-{n}',phim_dai=f'DT-{n}',file=f,title=K['title'],description=m,tags=tags,hashtags=h,pinned_comment=K['pinned_comment'],moc_chu=K['moc_chu'].replace('|',' '),related_video=J['title'],duration_seconds=dur,language='vi',category=J['category'],playlist=J['playlist'],ai_voice=True,made_for_kids=False)
    json.dump(d,open(f'{S}/seo/{n}.json','w'),ensure_ascii=False,indent=1)
    if len(K['title'])>60 or any('<' in x or '>' in x for x in (K['title'],m)): loi.append(n)
    A.append([i,K['title'],m,', '.join(tags),' '.join(h),K['pinned_comment'],J['title'],f,dur])
    B.append([i,J['title'],J['description'],', '.join(J['tags']),' '.join(J['hashtags']),J['pinned_comment'],J['playlist'],'\n'.join(f"{c['time']} {c['title']}" for c in J['chapters']),round(J['duration_seconds']/60,1),f'{i:02d}.jpg',f'{i:02d}.srt'])
def ghi(f,h,R):
    with open(f'{S}/seo/{f}','w',newline='',encoding='utf-8') as x: w=csv.writer(x); w.writerow(h); w.writerows(R)
ghi('SEO_55_short.csv',['STT','Tiêu đề','Mô tả','Từ khóa','Hashtag','Bình luận ghim','Video liên quan (phim dài)','Tên file','Giây'],A)
ghi('SEO_55_phim_dai.csv',['STT','Tiêu đề','Mô tả','Từ khóa','Hashtag','Bình luận ghim','Danh sách phát','Chương','Phút','Thumbnail','Phụ đề'],B)
t=[a[1].lower() for a in A]; print('lỗi',loi,'trùng tiêu đề',len(t)-len(set(t)),'dài nhất',max(len(a[1]) for a in A)); 
long_={b[1].lower() for b in B}; print('trùng phim dài',[a[1] for a in A if a[1].lower() in long_])
