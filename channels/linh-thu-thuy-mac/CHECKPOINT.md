# CHECKPOINT · Chuyện Linh Thú · 55 phim dài 3D đen trắng

Repo này dựng 55 phim dài và 55 short trailer 3D của chúng. 30 short 2D đã đăng trước đây (bộ dựng, rig, storyboard, SEO) còn nguyên ở repo `thuexemayhanoi/video-youtube`.

## Đợt 37 phim (DT-056 … DT-092), chủ kênh giao 27/12/2026
- Đủ 37 kịch bản ở `kich_ban/phim/`, đủ chữ SEO ở `seo/_chu.json` và `seo/_phim_37.json` (tên, từ khóa, số phút thật).
- Phim 1–21 (DT-056 … DT-076) đã gửi MP4 trong khung chat, SEO đủ ba file. Gửi tiếp theo đúng thứ tự từ phim 22 (DT-077). DT-081, DT-082, DT-088 … DT-092 đã tải về, SEO xong, chờ tới lượt (088, 089, 091 đã vá tại phiên làm việc: bỏ cây đèn đá sát ống kính ở I17). Đang dựng: DT-077, 078, 079, 080, 083, 084, 085, 086, 087 bản thêm cảnh cho đủ 20 phút (lô p39–p47). Lô kế tiếp: p48. DT-071 … DT-076, DT-081, DT-082 dài 17,6–19,7 phút, hụt mốc 20 phút chủ kênh đặt; chỉ thêm cảnh dựng lại khi chủ kênh muốn. Muốn đổi thứ tự dựng: `gh run cancel <id>` rồi `gh run rerun <id> --failed`, phần tiếng đã xong được giữ lại.
- Phim xếp hàng dựng trên GitHub bằng file lô `cine3d-cong-khai/pNN.json`. Lô mới nhất xem trong thư mục đó. Phim nào chưa có tên trong lô nào là chưa dựng: xem bảng phân cảnh trước, sửa, rồi mới xếp.
- Lấy phim: `cd cine3d/opus3d; . ./env.sh; python3 cloud/ck_lay.py dt-0xx` (cần khoá riêng `~/.cine3d/ck_rieng.pem`, chỉ có trên máy của phiên đang làm). Xem tình trạng: `python3 cloud/ck_lay.py --tt`.
- Mất khoá riêng: tạo cặp mới, thay `cine3d/opus3d/cloud/ck_khoa.pub`, dựng lại các phim chưa lấy về.
- Liêu Trai và Tây Du Ký dài khoảng 20 phút (DT-068 31 phút, DT-069 22 phút), con giáp 11–14 phút, Cõi Âm 12–14 phút.
- Đợt này chưa dùng Claude API; kịch bản và SEO viết trong phiên.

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
