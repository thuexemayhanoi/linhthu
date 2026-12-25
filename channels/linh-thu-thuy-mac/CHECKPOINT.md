# CHECKPOINT · Chuyện Linh Thú · 55 phim dài 3D đen trắng

Repo này chỉ dựng phim dài. Phần short (bộ dựng 2D, rig, storyboard, SEO của 30 short đã đăng) còn nguyên ở repo `thuexemayhanoi/video-youtube`.

## Hiện trạng (25/12/2026)
- 557/557 tài sản đã QA (`DANH_MUC_TAI_SAN_557.xlsx`, ảnh ở `qa/assets/`, mã ở `cine3d/opus3d/engine/kit/linhthu/`).
- Master Matrix: 55 phim, thời lượng 12–40 phút, tổng 985 phút (`MASTER_MATRIX_55_PHIM.xlsx`).
  - 26 phim 12–15 phút, 20 phim 16–20 phút, 7 phim 21–30 phút, 2 phim 40 phút (DT-039 Bạch Xà, DT-041 Ngưu Ma Vương).
- Nhạc O01–O40 trong `music/audio/`; tiếng động (`sfx/`); 30 giọng (`voices/`), giọng kể là Ngọc Linh (xem `AGENTS.md`).
- Chưa dựng phim nào. Cả 55 phim đang ở trạng thái "Chờ làm".

## Việc tiếp theo
1. Thêm secret `CINE3D_RUN_KEY` cho repo.
2. Dựng phim thử DT-001 Cửu Vĩ Hồ (18 phút): cảnh đinh 30–45 giây để duyệt hình trước, rồi bản đủ.
3. Pilot 5 phim (DT-001, DT-012, DT-027, DT-034, DT-045), rồi 5 lô mỗi lô 10 phim.

## Quy tắc
- Kịch bản phim không commit (repo công khai); gửi cho máy dựng bằng gói mã hoá (`cine3d/opus3d/cloud/`).
- Mỗi phim xong: ghi Trạng thái, QA, link, phút render, chi phí API vào Master Matrix.
