# CHECKPOINT · Chuyện Linh Thú · 55 phim dài 3D đen trắng

Repo này dựng 55 phim dài và 55 short trailer 3D của chúng. 30 short 2D đã đăng trước đây (bộ dựng, rig, storyboard, SEO) còn nguyên ở repo `thuexemayhanoi/video-youtube`.

## Đợt 37 phim (DT-056 … DT-092), chủ kênh giao 27/12/2026
- Đủ 37 kịch bản ở `kich_ban/phim/`, đủ chữ SEO ở `seo/_chu.json` và `seo/_phim_37.json` (tên, từ khóa, số phút thật).
- **Xong 37/37 phim** (DT-056 … DT-092): đã gửi MP4 trong khung chat ngày 28/12/2026, SEO đủ ba file mỗi phim. Lô dựng kế tiếp (nếu cần): p48. Vá tại phiên làm việc: DT-080 (cảnh phun lửa chói), DT-088, 089, 091 (đèn đá sát ống kính ở I17, đã bỏ trong mã). DT-071 … DT-076, DT-080, DT-081, DT-082, DT-085, DT-087 dài 17,6–19,8 phút, hụt mốc 20 phút chủ kênh đặt; chỉ thêm cảnh dựng lại khi chủ kênh muốn. Muốn đổi thứ tự dựng: `gh run cancel <id>` rồi `gh run rerun <id> --failed`, phần tiếng đã xong được giữ lại.
- Phim xếp hàng dựng trên GitHub bằng file lô `cine3d-cong-khai/pNN.json`. Lô mới nhất xem trong thư mục đó. Phim nào chưa có tên trong lô nào là chưa dựng: xem bảng phân cảnh trước, sửa, rồi mới xếp.
- Lấy phim: `cd cine3d/opus3d; . ./env.sh; python3 cloud/ck_lay.py dt-0xx` (cần khoá riêng `~/.cine3d/ck_rieng.pem`, chỉ có trên máy của phiên đang làm). Xem tình trạng: `python3 cloud/ck_lay.py --tt`.
- Mất khoá riêng: tạo cặp mới, thay `cine3d/opus3d/cloud/ck_khoa.pub`, dựng lại các phim chưa lấy về.
- Liêu Trai và Tây Du Ký dài khoảng 20 phút (DT-068 31 phút, DT-069 22 phút), con giáp 11–14 phút, Cõi Âm 12–14 phút.
- Đợt này chưa dùng Claude API; kịch bản và SEO viết trong phiên.

## 37 trailer dọc của đợt 37 phim, chủ kênh giao 28/12/2026
- **Xong 37/37** (ST-056 … ST-092): 1080×1920, 24 fps, 32–35 giây, khoảng −14 LUFS.
- **YouTube (30/12/2026):** đã tải và hẹn giờ cả 37 trailer, 18:30 mỗi ngày từ 31/12/2026 tới 05/02/2027; đủ tiêu đề, mô tả, thẻ, phụ đề, hai playlist. 7 phim dài DT-086 … DT-092 hẹn 21:00 mỗi ngày từ 31/12/2026 tới 06/01/2027, có thêm chương, thumbnail và màn hình kết thúc. DT-056 … DT-085 đã hẹn từ trước, 20/02 tới 21/03/2027. ID từng video: `LICH_YOUTUBE_37_PHIM.csv`.
- **Còn thiếu:** "Video có liên quan" của trailer chỉ gắn được khi phim dài đã công khai; bình luận ghim cũng vậy. Bản nháp trùng của ST-073 (`6mZ2Vzx5CoE`) chờ chủ kênh cho xoá.
- Drive: Linh Thú / **4. Trailer dọc 37 phim mới**, có hai thư mục `Video` (37 MP4, nén dưới 7 MB vì giới hạn của kết nối) và `SEO và phụ đề` (bảng tính, 37 SRT, một zip JSON). Số thứ tự trên Drive = mã phim trừ 55.
- Repo: `seo-short/st-056…092.{json,srt}`; lời đọc và nhãn cảnh ở `seo-short/loi_trailer_056_092.txt`. Không dùng Claude API.
- Làm thêm trailer (trong `cine3d/opus3d/short/`, thư mục làm việc đặt bằng `LT_SHORT`, mặc định `~/.cine3d/trailer`): viết `kb.txt` → `soan.py` (tự chọn cảnh, kiểm lời) → `giong.sh` → `dung.py ke` → `goi.py` (đóng lô, đẩy lên GitHub dựng bằng `linhthu-short.yml`) → `lam.sh <lô>` (tải khúc, ghép) → `xem.sh` (soát) → `seo.py` → `chuan_drive.py`. Lô đã dựng: s1a, s1b.
- Chữ mở đầu che mặt thì thêm mã phim vào `MOC_THAP` trong `ghep.py`.

## Hiện trạng (27/12/2026)
- **Xong 55/55 phim**, tổng khoảng 982 phút. MP4 đã gửi chủ kênh trong khung chat, không nằm trong repo.
- `seo/<mã phim>/`: đủ `.srt`, `.jpg`, `.json` cho cả 55 phim. Kiểm lại bằng `cine3d/opus3d/seo/kiem_seo.py`.
- **Xong 55/55 short trailer** (35–42 giây, 1080×1920). Video, SEO short và SEO phim dài ở Google Drive, thư mục Linh Thú; bản trên Drive nén dưới 7 MB vì kết nối Drive giới hạn cỡ file. SEO và phụ đề short có thêm bản ở `seo-short/`.
- Master Matrix: 55 phim ghi "Đã giao", kèm QA, phút render và chi phí API.
- Claude API đã tiêu 90,63/100 USD (`ledger/`).
- 557/557 tài sản đã QA (`DANH_MUC_TAI_SAN_557.xlsx`).

## Dựng lại hoặc sửa phim
- Short: `cine3d/opus3d/short/` theo thứ tự `viet.py` (lời, gọi Claude API) → `giong.sh` → `dung.py ke` → `goi.py` (dựng trên GitHub) hoặc `dung.py hinh` (tại máy) → `lam.sh` (ghép) → `xem.sh` (soát). Đường dẫn trong script trỏ tới thư mục tạm của phiên cũ, cần sửa khi dùng lại.
- Kịch bản: `kich_ban/kich_ban_55.tar.gz.enc`. Định nghĩa sửa hình từng phim và công cụ vá: `kich_ban/sua_hinh.tar.gz.enc`. Cả hai mở bằng hàm `mo_niem` trong `cine3d/opus3d/cloud/chung.sh`, cần khoá `CINE3D_RUN_KEY`.
- Dựng cả phim trên GitHub: `cine3d/opus3d/cloud/`. Vá vài đoạn: workflow `linhthu-va.yml`, gói đặt ở `cine3d-va/`.
- Công tắc sửa râu, ô, quạt, sách che mặt: cuối `cine3d/opus3d/docs/LINHTHU-DSL.md`.

## Lỗi nhỏ đã biết, chấp nhận để nguyên
- DT-018: bình phong che một phần khung khoảng 10 giây.
- DT-036: đuốc lướt ngang khoảng 1 giây ở giây thứ 5.
- DT-015, DT-027: giấy của cuốn sách phát sáng thoáng qua mặt vài giây.

## Quy tắc
- Kịch bản phim để công khai ở `kich_ban/phim/<mã phim>.txt` (chủ kênh cho phép 27/12/2026). 55 kịch bản cũ còn trong gói mã hoá `kich_ban/kich_ban_55.tar.gz.enc`. Máy dựng theo lô vẫn nhận gói mã hoá (`cine3d/opus3d/cloud/`).
- Mỗi phim xong: ghi Trạng thái, QA, link, phút render, chi phí API vào Master Matrix.
