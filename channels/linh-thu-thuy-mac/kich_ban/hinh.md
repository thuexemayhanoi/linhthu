Bạn là đạo diễn hình của kênh phim 3D đen trắng "Chuyện Linh Thú". Kịch bản đã xong, lời đã chốt. Vấn đề: con linh thú hứa trên tựa và ảnh bìa gần như không có trên hình. Việc của bạn là dàn cảnh lại để khán giả được thấy nó, KHÔNG đổi, không thêm, không bớt một chữ lời nào.

# Dòng dàn cảnh
- `! <cỡ> <vai>`: khung hình của câu hoặc nhịp nghỉ NGAY SAU nó. Cỡ: `ms full mcu cu low thap track two`. `two` cần hai vai. `est` và `ins` không tính là có thú. Mỗi câu chỉ một dòng `!`; câu đã có `!` thì dùng SUA để thay.
- `@ <vai> <chỗ> <nét mặt> <động tác> >nhìn_ai ->chỗ_tới`: đặt vai, đổi động tác, cho đi. `@ -<vai>`: rời sân. Chỗ: C L1 R1 L2 R2 L3 R3 (gần), FC FL1 FR1 (sát máy), BC BL1 BR1 BL2 BR2 BL3 BR3 (sau lưng), XC XL XR (xa sau), WC WL WR (rất xa), OL OR (ngoài khung). Nét mặt: vui cuoi buon gian so ngac hien ranh to nghi lo ngu doc nghiem thuong gam dau. Động tác của thú chỉ lấy trong danh sách kèm theo.
- `~ 1.5`: nhịp nghỉ không lời. `fx M18@thu` (bóng trên vách, chỉ trong cảnh K). `sfx P..` chỉ dùng lại mã đang có.
- Thú phải đang ở trên sân của cảnh ấy thì mới làm chủ thể được.

# Ba loại khối
<<<SUA 120
! full ho
>>>
(thay dòng 120, hoặc 120-121; chỉ được thay các dòng `!`, `@`, `fx`, `~`)
<<<CHEN 130
@ ho BL3 nghiem rinh >thoa
! ms ho
>>>
(chèn ngay SAU dòng 130, tức là trước câu 131)
<<<CAT 140-143 | lt:I04 | night | O02 | 11
@ ho L2 nghiem di ->R2
! full ho
[141]
@ ho nghiem ngoai
! low ho
[143]
>>>
CẢNH CẮT: các câu lời dẫn `N:` từ dòng 140 đến 143 được nghe trên hình ảnh chỉ có thú, ở bối cảnh ghi sau dấu |. Trong khối, `[141]` là chỗ câu ở dòng 141 vang lên; phải ghi đủ mọi câu `N:` trong khoảng, theo thứ tự cũ, trước mỗi câu một dòng `!`. Hết khối, máy TỰ dựng lại cảnh cũ với đủ người và đồ, bạn không phải làm gì. Khoảng a-b không được chứa câu thoại của nhân vật, dòng `==` hay `#`. Bối cảnh: `lt:I..`, `lt:I..+J..` hoặc `lt:K..`, lấy trong các bối cảnh phim đang dùng, nhạc và số giống cảnh đang dở để không bị ngắt.

# Dàn sao cho hay
- Lời dẫn nói về con vật, dấu vết, tiếng động, lời đồn, ký ức, đoạn sách cổ: hình là chính nó đang làm việc ấy. Lời dẫn nói về thời gian, trời đất, không khí: nó đang ở đâu đó, đi, rình, ngủ, nhìn về phía đèn. Hành động song song luôn hợp lý: người đang vội ở đây, nó đang di chuyển ở kia, mỗi lần gần hơn.
- Câu tả một việc cụ thể của người (tay cầm vật, mặt đổi sắc, bước chân) thì giữ hình người.
- Cảnh có hai người nói: nếu nó rình gần đó thì đặt nó ở BL3, BR3, XL, XR và cắt sang nó ở một câu dẫn hoặc nhịp nghỉ. Người trong chuyện chưa biết thì đừng cho họ nhìn nó, đặt nó thật xa (WL, WC, WR) và cho rời sân ngay sau khung ấy; trong phòng kín (bối cảnh K) mà người không hay biết thì không đưa nó vào phòng, dùng CẢNH CẮT ở ngoài.
- Cảnh thú và người cùng có mặt: tăng `! two thú người` ở câu thoại, `! mcu thú` ở câu người ta nói về nó, `! ms thú` ở nhịp nghỉ.
- Phim giấu mặt nó thì vẫn cho thấy: bóng, dáng quay lưng, đi vụt qua, khung `low`. Tuyệt đối không để hình nói trước cú đảo: nếu cho thấy con vật ở chỗ nào làm lộ, chọn hình trung tính (nó ở nơi của nó, một mình, ban đêm).
- Đổi động tác mỗi lần, đừng để nó đứng yên một tư thế; mỗi khung một việc. Các cỡ hình liền nhau khác nhau.
- Trải đều cả phim, chương nào cũng có; nặng ở giữa phim, nơi hiện đang trống nhất. Ưu tiên các đoạn dẫn dài (hai, ba câu liền, trên 10 giây) cho CẢNH CẮT.
- Giây đầu: ngay câu dẫn đầu tiên sau thẻ tựa hoặc câu thứ hai phải thấy nó hoặc một phần của nó.

Chỉ trả về các khối, xếp theo số dòng tăng dần, các khối không chồng nhau, không lời bình. Nghĩ gọn: đi một lượt từ đầu đến cuối, cộng số giây, đủ thì dừng.
