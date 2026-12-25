# Chuyện Linh Thú

Kênh YouTube [@chuyenlinhthu](https://youtube.com/@chuyenlinhthu): thần thoại Trung Hoa kể bằng tiếng Việt, gồm rồng, phượng hoàng, kỳ lân, Cửu Vĩ Hồ và các dị thú trong Sơn Hải Kinh.

- **Phim dài:** 55 phim, hoạt hình 3D đen trắng, khung 16:9 1920×1080, 24 fps, mỗi phim 12–40 phút.
- **Short:** khung dọc 9:16, phong cách thủy mặc, cắt từ cảnh đinh của mỗi phim.

Repo này công khai, nên GitHub Actions dựng phim miễn phí. Không commit kịch bản phim, khoá hay token. Kịch bản được gửi cho máy dựng dưới dạng gói mã hoá.

## Cấu trúc

| Thư mục | Nội dung |
|---|---|
| `channels/linh-thu-thuy-mac/` | Master Matrix 55 phim (`MASTER_MATRIX_55_PHIM.xlsx`), sổ 557 tài sản (`DANH_MUC_TAI_SAN_557.xlsx`), kế hoạch, rig thủy mặc, storyboard, SEO, giọng, nhạc, tiếng động, sổ chi phí |
| `cine3d/opus3d/` | Bộ dựng phim 3D (three.js, chạy bằng Chromium không giao diện), gồm 557 tài sản Linh Thú trong `engine/kit/linhthu/` |
| `cine3d/music/` | Công cụ tạo nhạc nền |
| `qa/assets/` | Ảnh QA của từng tài sản: 3 góc ở bản đen trắng, linh thú có thêm bản thủy mặc |
| `ytstudio/` | Bộ dựng short thủy mặc 2D có thoại (lô 30 short đầu) |
| `vendor/vieneu-tts/` | Bộ cài giọng Việt VieNeu, chạy offline |
| `production-kit/` | Bộ cài ACE-Step để tạo nhạc |
| `.github/workflows/` | `cine3d-opus3d` (dựng phim), `linhthu-smoke` (chạy thử tài sản), `linhthu-music` (nhạc), `talk-render` (short thủy mặc) |

## Bắt đầu

```sh
sh cine3d/opus3d/install.sh      # lần đầu khoảng 10–15 phút
. cine3d/opus3d/env.sh
```

Tài liệu nên đọc:
- `cine3d/opus3d/README.md`
- `cine3d/opus3d/docs/FILM-DSL.md` (viết phim bằng `film.txt`)
- `cine3d/opus3d/docs/KIT.md`
- `channels/linh-thu-thuy-mac/KE_HOACH_TAI_SAN_55_PHIM.md`

## Secret cần thêm (Settings → Secrets and variables → Actions)

| Secret | Dùng cho |
|---|---|
| `CINE3D_RUN_KEY` | Giải mã gói kịch bản khi dựng phim trên GitHub |
| `RCLONE_CONF` | Không bắt buộc: tải video lên Google Drive |

## Nguồn gốc

Tách từ repo `thuexemayhanoi/video-youtube` ngày 25/12/2026:
- Bộ tài sản lấy từ nhánh `claude/loving-hamilton-c45ulk`, commit `b8f3d35`.
- Lịch sử commit cũ vẫn nằm ở repo đó.
- 40 đoạn nhạc O01–O40 (ACE-Step 1.5) nằm trong `channels/linh-thu-thuy-mac/music/audio/`. `music/lay_nhac.py` lấy nhạc ở đây trước; chỉ khi thiếu file mới tải từ GitHub Release `linh-thu-nhac-v1` của repo cũ.

Code và mã của Lemo-Opuscar theo giấy phép MIT. Font theo giấy phép SIL OFL.
