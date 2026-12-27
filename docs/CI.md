# Dựng phim trên GitHub

Kịch bản được để công khai ở `channels/linh-thu-thuy-mac/kich_ban/phim/` (chủ kênh cho phép 27/12/2026), không đặt trong `cine3d/opus3d/films/` vì `dong_goi.sh` sẽ từ chối. Gói gửi máy dựng, phim và nhật ký chi tiết vẫn chỉ rời máy ở dạng mã hoá (AES-256, khoá `CINE3D_RUN_KEY`). Log công khai chỉ có mã phim, số khung, thời gian và kết quả kiểm.

## Chuẩn bị một lần
1. Khoá nằm ở `~/.cine3d/run.key` của phiên làm việc (đổi chỗ bằng biến `CINE3D_KEY_FILE`). Không in ra, không commit.
2. Chủ repo dán đúng khoá đó vào **Settings → Secrets and variables → Actions → New repository secret**, tên `CINE3D_RUN_KEY`. Phiên làm việc không tự thêm được bước này.

## Chạy một lô
```sh
cd cine3d/opus3d/cloud
./dong_goi.sh lo1 dt-001 dt-002 dt-003     # hoặc: ./dong_goi.sh lo1 tat-ca --thieu
git add cine3d-queue/lo1.json cine3d-queue/lo1.bundle.enc    # rồi commit, push nhánh claude/**
./trang_thai.sh                            # phim nào chờ, đang dựng, xong, hỏng
./lay_phim.sh dt-001                       # tải, kiểm sha256, giải mã vào ~/.cine3d/phim/dt-001
```
- `dong_goi.sh` chạy thử `compile.py --fake` cho từng phim và dừng nếu kịch bản lỗi. Nó gói bộ máy đang có trong thư mục làm việc. Riêng nhạc và tiếng động lấy từ repo, nên phải commit và push trước hoặc cùng lúc.
- Một lần push gồm nhiều lô thì các lô chạy chung. Nên đẩy 1 phim trước, xem được rồi mới đẩy cả loạt.

`~/.cine3d/phim/<mã>/` gồm: `<mã>.mp4` (1080p, dưới 390 MB), `<mã>.srt`, `thumb.jpg`, `khung/` (8 khung hình đẹp cho thumbnail), `bang.jpg` (30 khung rải đều), `qa.json`, `tom_tat.txt`, `chapters.txt`, `kiem.txt`, `log.txt`. Nếu bản nét vượt 390 MB, phim có thêm `<mã>.goc.mp4`: lấy bằng `lay_phim.sh <mã> --goc`, dùng để đăng YouTube.

## Đường dựng từ kịch bản công khai
Dùng cho 37 phim mới (DT-056 trở đi). Khác đường ở trên: không cần secret `CINE3D_RUN_KEY`, không đóng gói bộ máy, máy dựng đọc thẳng `kich_ban/phim/<mã>.txt` trong repo. Đường cũ giữ nguyên.
```sh
# 1. kịch bản đã nằm ở channels/linh-thu-thuy-mac/kich_ban/phim/DT-056.txt và qua kiem.py
echo '{"lo": "p01", "phim": ["DT-056"], "khung_moi_phan": 2500, "song": 6}' > cine3d-cong-khai/p01.json   # commit, push nhánh claude/**
python3 cine3d/opus3d/cloud/ck_lay.py --tt          # phần nào xong, đang chạy, hỏng
python3 cine3d/opus3d/cloud/ck_lay.py dt-056        # tải, mở khoá, nối, kiểm → ~/.cine3d/phim/dt-056
```
- Khoá: mỗi gói có một khoá AES ngẫu nhiên, khoá đó bọc bằng khoá công khai `cloud/ck_khoa.pub`. Khoá riêng nằm ở `~/.cine3d/ck_rieng.pem` của phiên làm việc, không commit, không in ra. Mất khoá riêng thì tạo cặp mới, thay `ck_khoa.pub` rồi dựng lại phim chưa lấy về.
- Phần để trần trong artifact chỉ có gói `dan` (kịch bản đã dàn cảnh, vốn công khai). Tiếng và hình luôn ở dạng khoá.
- Máy dựng nén luôn bản giao (dưới 390 MB cả phim) nên phiên làm việc chỉ nối, không nén lại.
- `khung_moi_phan`: 2.500 cho một phim cần gấp (khoảng 8 máy), 7.000 khi đẩy nhiều phim. Tài khoản chạy tối đa 20 máy cùng lúc.
- Phần đã dựng được dùng lại khi đẩy lại cùng phim với cùng bộ máy, cùng kịch bản. Sửa kịch bản hoặc bộ máy thì dựng lại từ đầu.
- Các file: workflow `linhthu-cong-khai.yml`, `linhthu-cong-khai-phim.yml`; script `cloud/ck.sh` (máy dựng), `ck_am.py`, `ck_nen.py`, `ck_lay.py` (phiên làm việc).

## Các bước của một phim
| Việc | Làm gì | Giới hạn |
|---|---|---|
| tiếng | `compile --fake` → `direct` → `say` → `compile` → `mix`, chia phần | 240 phút |
| dựng 0…N | mỗi phần khoảng 8.000 khung, cắt ở ranh cảnh quay; tự đo rồi chọn cách chia luồng lavapipe, hỏng thì chuyển SwiftShader | 320 phút; tới phút 265 thì cất đoạn đã xong, chạy lại là làm tiếp |
| ghép | nối, chuẩn âm −14 LUFS, nén, kiểm, mã hoá, đưa lên prerelease `lt-<mã>` | 300 phút |

Kết quả kiểm: **ĐẠT**; **CẦN XEM** (đoạn đen trên 3 giây hoặc đứng hình nhiều); **HỎNG** (sai số khung, độ dài, khổ hình, độ to, đỉnh tiếng). Phim HỎNG vẫn tải về xem được, nhưng việc ghép báo đỏ và phim không tính là xong.

Cùng lúc chạy tối đa 6 phim, mỗi phim 4 phần. Tài khoản miễn phí có 20 máy, phần dư tự xếp hàng. Đổi số phim bằng `dong_goi.sh … --song <n>`.

## Khi có phim hỏng
1. `./trang_thai.sh` cho biết hỏng ở bước nào; `./lay_phim.sh <mã> --log` giải mã nhật ký chi tiết của bước đó.
2. Lỗi máy (mạng, hết giờ): vào lần chạy trên GitHub, bấm **Re-run failed jobs**. Phần đã xong không dựng lại.
3. Lỗi kịch bản: sửa `film.txt`, chạy `./dong_goi.sh lo1b <mã>` rồi push. `./dong_goi.sh lo2 tat-ca --thieu` gói mọi phim chưa xong.

Phần đã dựng được nhận ra bằng dấu nội dung (bộ máy + kịch bản + khổ hình). Đổi bộ máy giữa chừng thì dấu đổi, phim đang dở phải dựng lại từ đầu; phim đã xong mà đóng gói lại cũng vậy, trừ khi dùng `--thieu`. Gói trung gian tự xoá khi phim xong, hoặc sau 14 ngày.

## Thử
- Ở máy này: `cine3d/opus3d/cloud/mo_phong.sh <thư mục nháp>` chạy trọn dây chuyền với phim mẫu 22 giây và khoá dùng một lần, thử cả thiếu khoá, sai khoá và chạy lại.
- Trên GitHub, không cần secret: đẩy `cine3d-queue/thu.json` như dưới. Chỉ dựng được phim mẫu `_ci` có sẵn trong repo; khoá của lô này công khai nên không dùng cho phim thật.
```json
{"lo": "thu", "thu": true, "size": "1920x1080", "q": "final", "khung_moi_phan": 200, "phim": [{"id": "_ci", "h": "00000000"}]}
```
  Xem kết quả: `printf khoa-thu-cong-khai-chi-cho-phim-mau > /tmp/khoa_thu; CINE3D_KEY_FILE=/tmp/khoa_thu ./lay_phim.sh _ci`. Log bước dựng in tốc độ thật của máy (ms/khung).

## Workflow
- `linhthu-films.yml` đọc hàng đợi; `linhthu-phim.yml` dựng một phim; mọi bước nằm trong `cine3d/opus3d/cloud/may.sh`.
- `linhthu-smoke.yml`: bảng mẫu tài sản và đo tốc độ dựng. `linhthu-music.yml`: nhạc. `cine3d-opus3d.yml`: bản cũ.

Trong `cine3d/opus3d/cloud/`, các file `bundle.sh fetch.sh runner.sh wait.sh take.sh fit.sh cine3d-films.yml` là dây chuyền cũ (đường dẫn `/home/claude`, nhánh `c3-queue`), không dùng cho 55 phim này.
