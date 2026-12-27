# Hàng đợi dựng phim từ kịch bản công khai

Mỗi lô là một file `<lô>.json`, chỉ có mã phim và cách dựng:

```json
{"lo": "p01", "phim": ["DT-056"], "khung_moi_phan": 2500, "song": 6}
```

Kịch bản lấy từ `channels/linh-thu-thuy-mac/kich_ban/phim/<mã phim>.txt`. Đẩy lên nhánh `claude/**` là chạy. Hướng dẫn: `docs/CI.md`, mục "Đường dựng từ kịch bản công khai".
