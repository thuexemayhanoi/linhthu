# Hướng dẫn cho agent · kênh Chuyện Linh Thú

Đọc file này trước, rồi `README.md` và `channels/linh-thu-thuy-mac/CHECKPOINT.md`.

## Kênh
- Chủ kênh: **Thu Hà** (nữ). Khi phim, mô tả hay phần kết cần nhắc tên người làm kênh thì dùng tên Thu Hà.
- Việc của repo: 55 phim dài trong `channels/linh-thu-thuy-mac/MASTER_MATRIX_55_PHIM.xlsx`, và 55 short trailer 30–50 giây khung dọc 1080×1920, mỗi phim dài một short (chủ kênh yêu cầu 27/12/2026).
- Short không kể hết truyện, không lộ kết, cuối video mời xem phim đầy đủ. Video và SEO lưu ở Google Drive, thư mục **Linh Thú**; SEO có thêm bản trong `channels/linh-thu-thuy-mac/seo-short/`. Công cụ: `cine3d/opus3d/short/`.

## Giọng kể
- Giọng kể chính: **Ngọc Linh** (VieNeu-TTS v3 Turbo, chạy offline, tốc độ 0,93), mã `N01` trong `voices/voice_bible.json`.
- "Ngọc Linh" chỉ là tên giọng máy. **Không viết tên này vào** lời dẫn, lời thoại, phụ đề, thumbnail, tiêu đề, mô tả hay từ khóa. Nó chỉ nằm ở trường chọn giọng (`narrator:`, `voice`). Quy tắc này áp dụng cho mọi tên giọng máy khác.
- Không gán giọng nền Ngọc Linh cho vai nào khác, để người xem không nhầm với người kể.
- Không giới thiệu giọng máy là giọng thật của Thu Hà. Mô tả video ghi rõ giọng đọc tạo bằng AI.

## Claude API
- Dùng để viết kịch bản, lời thoại và SEO. Khoá ở biến môi trường `CLAUDE_API_KEY`; không in ra, không commit.
- Hạn mức 100 USD tính từ 25/12/2026, ghi ở `channels/linh-thu-thuy-mac/ledger/ngan_sach.json`. Chỉ chủ kênh được đổi.
- Mọi lần gọi đi qua `ledger/claude.py` (hàm `goi`): tự ghi sổ và chặn trước khi vượt hạn mức. Xem số dư: `python3 channels/linh-thu-thuy-mac/ledger/claude.py`.
- Tới 80 USD thì báo chủ kênh. Commit `api_usage.jsonl` sau mỗi đợt, vì phiên mới tính số dư từ file này.
- Dòng "KHÔNG gọi Claude API" trong `PROMPT_NICK_KHAC.md` chỉ dành cho đợt làm 557 tài sản, đã xong.

## Giao phim
- Làm liền 55 phim, không chờ duyệt từng phim. MP4 gửi trong khung chat, không đưa vào repo.
- Mỗi phim có ba file trong `channels/linh-thu-thuy-mac/seo/<mã phim>/`:
  - `.srt`: phụ đề khớp lời thoại
  - `.jpg`: thumbnail 1280×720
  - `.json`: tiêu đề, mô tả, từ khóa, hashtag và metadata SEO
- Kịch bản được để công khai trong repo (chủ kênh cho phép 27/12/2026): `channels/linh-thu-thuy-mac/kich_ban/phim/<mã phim>.txt`. Vẫn không commit khoá, token hay MP4.
- Xong phim nào thì ghi Trạng thái, QA, phút render và chi phí API vào Master Matrix.

## Nội dung
- Tách rõ điều sách cổ ghi với phần kênh sáng tác. Không bịa trích dẫn, tên sách hay số liệu.
- Tạo hình riêng của kênh, không chép nhân vật của phim, game hay hoạt hình đã có.
