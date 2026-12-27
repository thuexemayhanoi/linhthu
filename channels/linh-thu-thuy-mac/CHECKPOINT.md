# CHECKPOINT · Chuyện Linh Thú · 55 phim dài 3D đen trắng

Repo này dựng 55 phim dài và 55 short trailer 3D của chúng. 30 short 2D đã đăng trước đây (bộ dựng, rig, storyboard, SEO) còn nguyên ở repo `thuexemayhanoi/video-youtube`.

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
