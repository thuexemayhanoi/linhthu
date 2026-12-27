# Quy ước chung: gọi 557 tài sản Linh Thú trong `film.txt`

Phần mở rộng của `FILM-DSL.md`. Mọi thứ cũ vẫn chạy. Tên và mã tài sản: `channels/linh-thu-thuy-mac/DANH_MUC_TAI_SAN_A_Z.md`; đường dẫn mã nguồn: `engine/kit/linhthu/index.json`. Từ lạ phải báo lỗi kèm số dòng, không bỏ qua im lặng.

## Đầu file
```
title: Dòng 1|Dòng 2
slug: dt-001
ma: DT-001
phut: 18            (thời lượng mục tiêu; phim thật được lệch tối đa ±8 %)
look: silver-bw
nguoi: 2
thoai: 2
narrator: N01
cast:
cao  | lt:D01                 | N18 | Cửu Vĩ Hồ,con cáo   | v.speed=.95
lao  | ng:F02/G04/H07         | N04 | lão tiều,ông lão    | o.s=1 v.tone=-1
```
- `lt:<mã D hoặc E>`: linh thú, nhân vật thần thoại. `ng:<F trang phục>/<G tóc mũ>/<H mặt>`: người.
- Cột giọng: mã `N01`–`N30` trong `voices/voice_bible.json`. N01 chỉ dành cho người kể (`N:`).
- `v.speed` (nhịp), `v.tone` (cao thấp, nửa cung), `v.khan`, `v.gam`, `v.run`, `v.vang` (0..1): biến giọng riêng của vai trong phim này.

## Cảnh
```
== Tên cảnh | lt:I03+J05 | night | O12 | 4
```
- Bối cảnh: `lt:` + một địa hình `I..`, có thể cộng nhiều kiến trúc `J..`; hoặc một nội thất `K..`.
- Nhạc: mã `O01`–`O40` (hoặc tên không khí cũ).

## Trong cảnh
```
@ cao C xoeduoi >lao ; lao L2 so          động tác linh thú: tên trong `anims`/`dongtac` của tài sản, hoặc dung di ngoi nam gam rinh…
CAO gam xoeduoi: lời thoại                 nét mặt + động tác như người
CAO vong: lời thoại                        kiểu giọng của riêng câu: be (nhỏ) thitham (thì thầm) het (hét) vong (vang xa) run (run) nghen (nghẹn)
@ lao hold=L12                             cầm đạo cụ L..
p L07@1.2,-1*1.1^0/30                      đặt đạo cụ L.. (chỗ, cỡ, cao, xoay)
fx M03@cao        fx! M17@cao        fx -  hiệu ứng M.. (kéo dài, một lần, tắt)
sfx P045*.6                                tiếng động P.. tại điểm này, mức 0..1.5
! thap cao                                 góc máy A11: mat thap bam nuoc cau, và các cỡ cảnh cũ
```

## Sản phẩm của `compile.py`
`film.json` giữ cấu trúc cũ, thêm:
- `cast[id].lt = "D01"` hoặc `cast[id].ng = {"F":"F02","G":"G04","H":"H07"}`
- `scenes[i].lt = {"I":"I03","J":["J05"],"K":null}`, `scenes[i].mood = "O12"`
- `sfx = [{"id":"P045","at":giây,"gain":.6,"scene":i}]`
- `lines[i].kieu = "vong"|…|null`, `segs.json` có `"voice":"N18"`, `"kieu"`, `"v":{…}`

## Bổ sung của máy dựng hình (chỉ thêm, không đổi điều trên)
- **Tra tên động tác, cỡ và ghi chú** ở `films/_lib/linhthu_catalog.json` (sinh lại bằng `node films/_lib/catalog.mjs`). Mỗi mã D/E có `act` (mọi động tác dùng được), `rieng` (động tác riêng), `goc` (tư thế mặc định), `thay` (từ chung → động tác thật: `chay ngoi nam ngu boi an cui…`), `co` (cao, rộng, dài theo mét), `ghi` (`indoor`, `needs water`, `can hold`, `pole`, `set down`…).
- `hold=L..` chỉ nhận đạo cụ có ghi chú `can hold` và chỉ cho vai có tay. Đạo cụ khác đặt bằng `p`.
- `fx M16@cao*1.2`: số sau `*` là cỡ hiệu ứng.
- `@ ho ts=vuong:.25`: đặt thông số tạo hình riêng của con thú (chữ trên trán hổ, `mao`/`sung` của gà…). Giữ tới khi đổi, qua cả các cảnh sau; đổi giữa cảnh thì chuyển dần 1,4 giây; `ts=-` để bỏ. Tên thông số xem trong tệp của con thú (`p.vuong`, `p.mao`…).
- Khoảng cách `L`/`R` tự giãn theo cỡ con vật; muốn gần hơn thì ghi toạ độ như phim cũ.
- Địa hình `I` là nền chính, `J` đứng phía sau sân khấu. Chỉ ghi `J` thì dùng khu đất riêng của kiến trúc đó. `K` là phòng kín, không cộng với I/J.
- Bầu sáng lấy theo tài sản, cột thời gian (`day dawn dusk night storm`) đổi sáng tối. `storm` không tự có mưa: thêm `fx M02` và `fx M03`.
- Hiệu ứng theo chỗ: `M05 M06 M09 M12 M16 M17 M19 M20 M42` nhận `@vai`, `@đạo cụ` hoặc `@x,z`. Hiệu ứng phủ cả cảnh: `M01 M02 M03 M04 M07 M08 M10 M11 M13 M14 M15`. `M18` (bóng tường) cần cảnh `K` và một vai.
- **Phép thuật M21–M42** (dùng được trong phim từ 27/12/2026; trước đó gọi mà máy không vẽ):

| Mã | Cách gọi | Ghi chú |
|---|---|---|
| M21 hồn trong suốt | `M21@vai` | vai mờ dần thành hồn suốt đoạn `fx` |
| M22 hoa bỉ ngạn nở | `M22` | nở lan từ giữa sân khấu; cảnh I17 đã có hoa sẵn |
| M23 lửa ma | `M23@vai` hoặc `M23` | có vai thì tụ vòng quanh vai |
| M24 xuyên tường | `M24@vai` | sóng gợn tại chỗ vai, cho vai đi qua cùng lúc |
| M25 tơ nhện | `M25` hoặc `M25@vai` | |
| M26 nghìn mắt | `M26@vai` | tia từ ngực vai |
| M27 cưỡi mây | `M27@vai` | mây dưới chân, vai tự được nâng 0,4 m |
| M28 phóng to, thu nhỏ | `M28@vai*2.5`, `M28@vai*.3` | số là cỡ mới; cuối đoạn trở lại cỡ cũ. Quay `est` hoặc `full` |
| M29 phân thân | `M29@vai` | sáu bản sao; `*.5` còn ba |
| M30 pháp bảo bay | `M30@vai` | bay món vai đang `hold`; không cầm gì thì là vòng Kim Cang |
| M31 bùa, trận pháp | `M31@vai` | |
| M32 chưởng, kiếm khí | `M32@vai` | tay không thì chưởng trước, cầm vũ khí thì kiếm khí trước |
| M33 hồn rời, nhập | `M33@vai` | rời lúc đầu, nhập lại lúc cuối đoạn |
| M34 gió cuốn người | `M34@vai` | vai bị nhấc xoay tròn |
| M35 vòng luân hồi | `M35` | |
| M36 nước rẽ đôi | `M36` | cảnh có nước; thú đang `boi` tự hạ chân xuống lòng sông |
| M37 tiếng gáy | `M37@ga` | kèm `ga gay`, `sfx P153` |
| M38 lúa trổ bông | `M38` | |
| M39 mặt trời mọc | `M39` | cảnh `night` hoặc `dawn`, quay `est`; trời sáng dần trong 7 giây |
| M40 hoa hóa mào | `M40@ga` | hoa chạm đầu ở giây 2,4: đổi `ga` sang `nhanmao` lúc đó |
| M41 trăng giấy, tiên nữ | `M41` | giấy dán tường 2,4 giây, tiên nữ lớn bằng người ở giây 4,6 |
| M42 khói đen quấn | `M42@vai` | khói sẫm bò sát đất tới rồi leo lên người; `*.4` là khói từ người tan ra |

- `fx M03`: tia sét đánh ở giây 0,5 · 6,1 · 12,7 · 17,3 kể từ lúc gọi; tiếng sấm đặt bằng `sfx` ngay dưới dòng `fx` là khớp tia đầu. `M15` dưới 3 giây thì mực phủ kín khung (chuyển cảnh), dài hơn thì chỉ loang một phần. `M08 M09` cần cảnh có nước.
- Người ghép cưỡi thú: `@ nga on=long`, máy tự cho ngồi. `->R1 chay`: chạy tới chỗ. Thêm `t=5` là đi hết quãng ấy trong năm giây; phi hay chạy băng ngang khung hình thì đặt `OL` rồi `->OR phi t=5`.
- Ảnh bìa `thumb=1`: chỉ giữ nhân vật lớn nhất của cảnh `@intro`, tên phim nằm phía con vật nhìn. Vì vậy cảnh `@intro` phải có linh thú chính của phim.

### Máy quay và diễn xuất tự động (thêm 25/12, kịch bản không phải sửa)
- **Mặt người nói luôn thấy được**: ở khung `ms mcu cu ots low mat`, máy chọn phía thấy mặt; người nhìn ra sau chỉ xoay tới 3/4. Muốn quay lưng thật thì ghi `>away`. `yaw=` vẫn được giữ nguyên, thường không cần ghi.
- **Lời dẫn nhắc tới linh thú đang có mặt** (tên vai, tên tài sản, hoặc "con thú, linh thú…" khi chỉ có một con) thì khung hình tự chọn con vật. Dòng `!` luôn được ưu tiên hơn.
- **`@intro` có linh thú**: khung tên phim chỉ quay linh thú, tối đa hai con.
- `! full|ms|…` quên ghi vai: máy lấy người đang nói, rồi con thú được nhắc, rồi mọi người có mặt. `! ins vai`: cận đôi tay và món đang cầm, khung luôn giữ cả khuôn mặt. `! ins L130`: cận một đạo cụ đã đặt bằng `p`.
- Người còn đang bước trong lúc `! ins`: máy đi theo. `! ots` mà người tiền cảnh đứng cao hơn hẳn người được quay (quỳ, ngồi, trẻ con): máy tự lùi để lấy cả hai đầu.
- Trong nhà: vai nói từ ngoài phòng (`OL`, `OR`) mà máy quay tới thì được đặt ở mép phòng. Linh thú không đứng trong bậc, bàn; bục lớn được tính là sàn.
- `! nuoc vai` mà vai không ở dưới nước thì máy tự đổi thành góc `low`. `! thap thú` tự lùi để đủ cả đầu con thú. Cỡ cận thú có bám theo đầu khi thú gật, vươn cổ.
- Đạo cụ đặt bằng `p` che thân hoặc nằm đúng chỗ phụ đề sẽ được cất khỏi riêng khung hình đó.
- Chỗ đứng rơi xuống vực, lên vách hay dốc đứng thì tự dời về chỗ đất bằng gần nhất. `boi` chỉ có tác dụng nơi có nước; trên cạn người ghép sẽ đứng. Người ở nước sâu nổi tới ngang hông.
- `sit` không có ghế (`p`, `on=`): máy tự đặt đôn gỗ trong nhà, hòn đá ngoài trời.
- Tóc: có `G` thì dùng kiểu tóc của `G`, `H` chỉ còn cho gương mặt.
- Nền sau lưng nhân vật tự tối đi (`DAM` trong `linhthu.js`), chân khung tối nhẹ cho dễ đọc phụ đề.
- `check.mjs <phim> [cảnh đầu-cảnh cuối]`: thêm lỗi `quay lưng N°`, cuối bảng có tổng theo loại.

## Công tắc sửa hình theo phim (đặt trong `film.json` sau khi biên dịch)

| Khoá | Giá trị | Tác dụng |
|---|---|---|
| `khongrau` | danh sách mã nhân vật | bỏ râu đi kèm kiểu mặt |
| `xach` | `{ "mã đạo cụ": { p: [x, y, z] } }` | xách đạo cụ ở tay phải theo vị trí này, không dùng tư thế cầm mặc định |
| `oCao` | `[độ nâng, tỉ lệ cao, [x, y, z] của tay phải]` | giơ ô L46 cao hơn đầu |
| `oTay` | mã nhân vật | ô liền tay chỉ hiện ở khung có `oNay` |
| `sachThap` | `1` | bỏ ba tờ giấy bay trên cùng của sách L22, để không che mặt |
| `quatLien` | mã nhân vật | quạt liền tay ẩn khi ngồi hoặc khi cầm quạt L43 |
| `nghiengQuat` | góc (radian) | nghiêng quạt L43 ra ngoài mặt |
