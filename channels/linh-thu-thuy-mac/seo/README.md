# SEO 55 phim

Mỗi phim một thư mục `dt-0XX/`: `.json` (tiêu đề, mô tả, từ khóa, hashtag, metadata), `.jpg` (thumbnail 1280×720), `.srt` (chỉ có khi phim đã dựng xong).

Công cụ ở `cine3d/opus3d/seo/`, cần `anthropic openpyxl pillow numpy`:

| Lệnh | Việc |
|---|---|
| `tao_json.py [số phim…]` | Viết chữ bằng Claude API (qua `ledger/claude.py`). `--lap`: lắp lại JSON từ `_chu.json`, không tốn tiền |
| `thumbnail.py [số phim…]` | Thumbnail tạm từ linh thú theo `thumb_tam.json`. Chạy `. cine3d/opus3d/env.sh` trước |
| `thumbnail.py 1 --anh khung.jpg [--trai\|--phai]` | Thumbnail từ khung phim thật, chọn bên đặt chữ |
| `hoan_tat.py dt-001 <thư mục phim>` | Phim xong: ghi SRT, chương, thời lượng, thumbnail; đổi trạng thái sang `hoan-tat` |
| `doi_chieu.py [số phim…]` | So chữ SEO với kịch bản (gọi API), kết quả ghi ngoài repo ở `$DOI_CHIEU`. `--lap`: ghép kết quả vào `_chu.json` rồi lắp lại JSON, không tốn tiền |
| `kiem_seo.py [số phim…] [--het]` | Kiểm cả bộ. `--het`: bắt buộc mọi phim đã hoàn tất |

- `thumb_nguon`: `tam` là ảnh dựng từ tài sản linh thú, `phim` là khung hình của phim.
- Sửa chữ trên thumbnail: đổi `chu` (0–2) trong `thumb_tam.json`, hoặc `thumbnail_text` nếu dùng `--anh`.
- `goi_y_youtube.json`: cụm từ YouTube tự gợi ý ngày 25/12/2026. Không có lượt tìm kiếm.
- `du_lieu.py` giữ từ khóa chính của từng phim và phần được phép ghi là "sách cổ chép".
