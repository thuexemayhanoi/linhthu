# Danh mục tài sản A–Z · nâng cấp repo trước khi làm 55 phim

Dựa trên `KE_HOACH_TAI_SAN_55_PHIM.md` và 55 dòng của `MASTER_MATRIX_55_PHIM.xlsx`. Mỗi món có mã riêng để đánh dấu khi xong.
Tổng: **557 món, chia 16 nhóm (A–P)**. Tạo hình đều theo thiết kế riêng của kênh, không chép tạo hình của phim hay game nào đã có.

| Nhóm | Nội dung | Số món |
|---|---|---|
| A | Nâng cấp engine và công cụ | 13 |
| B | Dạng thân linh thú | 6 |
| C | Bộ phận linh thú | 25 |
| D | Linh thú chính | 55 |
| E | Nhân vật thần thoại phụ | 21 |
| F | Trang phục | 35 |
| G | Tóc và mũ | 15 |
| H | Kiểu mặt | 12 |
| I | Địa hình | 15 |
| J | Kiến trúc | 12 |
| K | Nội thất | 15 |
| L | Đạo cụ | 93 |
| M | Hiệu ứng | 20 |
| N | Giọng | 30 |
| O | Nhạc | 40 |
| P | Tiếng động | 150 |
| | **Tổng** | **557** |

## A. Nâng cấp engine và công cụ (13)
- A01 Gộp `cine3d/opus3d` từ nhánh `cine3d-film-dsl`, chạy thử trên GitHub (secret `CINE3D_RUN_KEY`)
- A02 Look đen trắng điện ảnh (nâng `silver-bw`): ngược sáng, sương thể tích, hạt phim, vignette, halation
- A03 Bộ kiểm độ tách sáng tối giữa nhân vật và nền, thêm vào `check.mjs`
- A04 Cấu trúc chương và hồi cho phim 12–40 phút, thêm vào `compile.py`
- A05 Chia đoạn dựng song song và ghép cho phim dài hơn 20 phút
- A06 Góc máy dọc 9:16 với look `inkwash` cho short cắt từ cảnh đinh
- A07 Sổ đăng ký vai chống trùng giữa các phim (`cast_registry`)
- A08 Sổ tài sản (manifest) và bảng mẫu xem từng tài sản (modelsheet)
- A09 Khung bộ lắp linh thú (creature builder)
- A10 Bộ sinh nhân vật cổ trang Trung Hoa (mặt, dáng, tuổi)
- A11 Thêm góc máy: cận mắt, góc thấp, bám theo, xuyên mặt nước, cẩu cao
- A12 Giọng riêng cho vai chính bằng Voice Director (VieNeu, chạy offline)
- A13 Quy trình tạo nhạc nhạc cụ Trung Hoa (ACE-Step trên GitHub)

## B. Dạng thân linh thú (6)
- B1 Thân dài kiểu rồng và rắn (uốn lượn, cuộn, bay)
- B2 Thú bốn chân (đi, chạy, vồ, ngồi, nằm)
- B3 Chim (bay, lượn, đậu, sải cánh)
- B4 Thủy quái (cá lớn, vượn nước, rùa)
- B5 Vô định (khối túi, khối mực xoắn)
- B6 Yêu quái hình người (người lai thú, bộ xương, quỷ đội lốt)

## C. Bộ phận linh thú (25)
- C01 Nhiều đuôi (1–9)
- C02 Đuôi lông xòe quạt
- C03 Nhiều đầu (tới 9)
- C04 Đôi cánh lông
- C05 Bốn cánh
- C06 Cánh da kiểu dơi
- C07 Một sừng
- C08 Sừng rồng phân nhánh
- C09 Sừng trâu
- C10 Râu rồng và râu cằm
- C11 Vảy
- C12 Bờm và lông dài
- C13 Mặt người trên thân thú
- C14 Một chân
- C15 Ba chân
- C16 Nhiều mắt (6)
- C17 Không mặt
- C18 Mai rùa
- C19 Thân rắn quấn
- C20 Móng vuốt rồng
- C21 Vây và đuôi cá lớn
- C22 Hoa văn thân (vằn, đốm, đồ hình)
- C23 Ngọc phát sáng
- C24 Biến hình người ↔ thú
- C25 Thân bằng mực và khói

## D. Linh thú chính (55)

**Mùa 1 · Dị thú Sơn Hải Kinh**
- D01 Cửu Vĩ Hồ
- D02 Chúc Long
- D03 Tinh Vệ
- D04 Tất Phương
- D05 Đế Giang
- D06 Lục Ngô
- D07 Lộc Thục
- D08 Tranh
- D09 Bác
- D10 Toan Dữ
- D11 Quỳ

**Mùa 2 · Rồng và thủy quái**
- D12 Giao Long
- D13 Ứng Long
- D14 Cá chép hóa rồng
- D15 Đông Hải Long Vương (dạng rồng)
- D16 Kính Hà Long Vương (dạng rồng)
- D17 Bồ Lao
- D18 Tù Ngưu
- D19 Ly Long
- D20 Long Mã
- D21 Vô Chi Kỳ
- D22 Nhai Tí

**Mùa 3 · Thần thú và linh vật**
- D23 Thanh Long
- D24 Bạch Hổ
- D25 Chu Tước
- D26 Huyền Vũ
- D27 Kỳ Lân
- D28 Phượng Hoàng
- D29 Bạch Trạch
- D30 Tỳ Hưu
- D31 Giải Trãi
- D32 Tam Túc Ô
- D33 Ngọc Thố

**Mùa 4 · Hung thú và yêu quái**
- D34 Thao Thiết
- D35 Cùng Kỳ
- D36 Đào Ngột
- D37 Hỗn Độn
- D38 Niên Thú
- D39 Bạch Xà
- D40 Họa Bì
- D41 Ngưu Ma Vương
- D42 Bạch Cốt Tinh
- D43 Hoàng Bào Quái
- D44 Cửu Đầu Trùng

**Mùa 5 · Truyện kỳ ảo nguyên bản**
- D45 Linh xà canh mực
- D46 Hạc sương
- D47 Hổ đèn
- D48 Thú đeo mặt nạ
- D49 Kình mực
- D50 Cáo giữ ký ức
- D51 Rùa chở đảo
- D52 Nghê đá
- D53 Chim chở lửa
- D54 Long thú cát
- D55 Thú giữ tên trên mực

## E. Nhân vật thần thoại phụ (21)
- E01 Đông Hải Long Vương (dạng người)
- E02 Kính Hà Long Vương (dạng người)
- E03 Thủy binh tôm
- E04 Thủy binh cua
- E05 Đàn cá chép
- E06 Đường Tăng
- E07 Tôn Ngộ Không
- E08 Trư Bát Giới
- E09 Sa Tăng
- E10 Hằng Nga
- E11 Đại Vũ
- E12 Hoàng Đế
- E13 Viêm Đế
- E14 Hứa Tiên
- E15 Pháp Hải
- E16 Tiểu Thanh
- E17 Ngụy Trưng
- E18 Viên Thủ Thành
- E19 Ngọc Hoàng
- E20 Thiết Phiến công chúa
- E21 Công chúa Bách Hoa Tu

## F. Trang phục cổ trang (35)
- F01 Nông dân
- F02 Ngư phủ áo tơi
- F03 Thợ săn da thú
- F04 Tiều phu
- F05 Lữ khách
- F06 Thư sinh
- F07 Quan văn
- F08 Tướng mặc giáp
- F09 Lính
- F10 Vua
- F11 Hoàng hậu
- F12 Cung nữ
- F13 Thái giám
- F14 Đạo sĩ
- F15 Hòa thượng
- F16 Ni cô
- F17 Thầy bói
- F18 Thầy thuốc
- F19 Thợ rèn
- F20 Thương nhân
- F21 Người chép sử
- F22 Người vẽ bản đồ
- F23 Thợ lặn
- F24 Người gác cổng
- F25 Đầu bếp cung
- F26 Nhạc công
- F27 Bé trai
- F28 Bé gái
- F29 Ông lão
- F30 Bà lão
- F31 Tiên nữ
- F32 Thiếu nữ làng
- F33 Phu nhân nhà giàu
- F34 Người lái đò
- F35 Lái buôn đường dài

## G. Tóc và mũ (15)
- G01 Búi tóc nam
- G02 Búi tóc nữ cài trâm
- G03 Tóc xõa
- G04 Đầu cạo trọc
- G05 Mũ quan cánh chuồn
- G06 Mũ miện vua
- G07 Mũ trụ tướng
- G08 Nón lá rộng vành
- G09 Khăn vấn
- G10 Mũ đạo sĩ
- G11 Mũ phu nhân
- G12 Mũ lông thợ săn
- G13 Mũ lính
- G14 Khăn trùm đầu bà lão
- G15 Mũ tiên nữ có dải lụa

## H. Kiểu mặt (12)
- H01–H08 Nam và nữ, mỗi giới 4 độ tuổi: trẻ em, thanh niên, trung niên, già
- H09 Mặt gầy khắc khổ
- H10 Mặt tròn phúc hậu
- H11 Mặt nhà sư hiền
- H12 Mặt dữ, mày rậm

## I. Địa hình (15)
- I01 Núi tuyết
- I02 Rừng rậm
- I03 Rừng khô
- I04 Khe đá và vực
- I05 Bờ biển vách đá
- I06 Sông và bến
- I07 Thác Long Môn
- I08 Hồ băng
- I09 Đầm lầy
- I10 Sa mạc cồn cát
- I11 Núi lửa
- I12 Đồng hạn nứt nẻ
- I13 Dưới nước
- I14 Biển mây
- I15 Cung trăng

## J. Kiến trúc (12)
- J01 Làng mái ngói
- J02 Thành cổ bốn cổng
- J03 Cung điện
- J04 Chùa có lầu chuông
- J05 Đền thờ
- J06 Long cung
- J07 Phố cổ
- J08 Chợ phiên
- J09 Giếng cổ
- J10 Cầu đá
- J11 Bến thuyền
- J12 Côn Lôn và cổng đá bậc thang

## K. Nội thất (15)
- K01 Thư phòng
- K02 Bếp cung
- K03 Nhà hoang
- K04 Phòng ngủ
- K05 Tiệm đèn
- K06 Điện xử án
- K07 Kho kiếm
- K08 Nhà thuốc
- K09 Hang đá
- K10 Lễ đường cung
- K11 Đài thiên văn
- K12 Thư viện
- K13 Kho báu
- K14 Phòng vẽ bản đồ
- K15 Khoang thuyền

## L. Đạo cụ (93)

**Cung đình và nghi lễ (20)**
- L01 Đỉnh đồng
- L02 Chuông chùa lớn
- L03 Chuông nhỏ
- L04 Khánh đá
- L05 Trống lớn
- L06 Trống trận
- L07 Lư hương
- L08 Nến
- L09 Đèn lồng giấy
- L10 Đèn dầu
- L11 Đèn cung đình
- L12 Ngai vàng
- L13 Bình phong
- L14 Ấn ngọc
- L15 Cuộn lệnh trời
- L16 Thẻ hốt
- L17 Bia đá
- L18 Cặp thú đá
- L19 Tượng nghê
- L20 Cột rồng chạm

**Văn thư và học thuật (14)**
- L21 Sách cổ đóng chỉ
- L22 Sách trắng
- L23 Bản đồ cuộn
- L24 Bút lông
- L25 Nghiên mực
- L26 Giá bút
- L27 Tranh treo
- L28 Bức chân dung
- L29 Sổ chép sử
- L30 La bàn
- L31 Đồng hồ nước
- L32 Hồn thiên nghi
- L33 Thư niêm phong
- L34 Ống thư

**Vũ khí (11)**
- L35 Kiếm chuôi rồng
- L36 Đao
- L37 Giáo
- L38 Cung tên
- L39 Khiên
- L40 Gậy Như Ý
- L41 Đinh ba
- L42 Nguyệt nha sạn
- L43 Quạt Ba Tiêu
- L44 Thiền trượng
- L45 Bộ giáp treo

**Đời sống (23)**
- L46 Ô giấy
- L47 Gùi
- L48 Giỏ
- L49 Thúng
- L50 Chum
- L51 Vò rượu
- L52 Bát
- L53 Mâm
- L54 Ấm trà
- L55 Cối chày giã thuốc
- L56 Hộp thuốc
- L57 Rìu
- L58 Cuốc
- L59 Lưới
- L60 Cần câu
- L61 Mái chèo
- L62 Neo
- L63 Xích sắt
- L64 Dây thừng
- L65 Đèn lồng đỏ Tết
- L66 Pháo
- L67 Câu đối
- L68 Đuốc

**Nhạc cụ (4)**
- L69 Cổ cầm
- L70 Tỳ bà
- L71 Sáo
- L72 Nhị

**Vật thần kỳ (17)**
- L73 Ngọc rồng
- L74 Dạ minh châu
- L75 Gương đồng
- L76 Bùa giấy
- L77 Bát khất thực
- L78 Tràng hạt
- L79 Bình ngọc
- L80–L89 Mười mặt nạ gỗ khác nhau

**Xe và thuyền (4)**
- L90 Thuyền nhỏ
- L91 Thuyền buồm
- L92 Xe ngựa
- L93 Kiệu

## M. Hiệu ứng (20)
- M01 Tuyết rơi
- M02 Mưa
- M03 Giông sét
- M04 Sương thể tích
- M05 Khói hương
- M06 Lửa và đuốc
- M07 Tro và dung nham
- M08 Sóng lớn
- M09 Xoáy nước
- M10 Thác nước
- M11 Bão cát
- M12 Băng nứt
- M13 Chòm sao nối hình
- M14 Nhật thực và trăng tròn
- M15 Mực loang chuyển cảnh
- M16 Thần thú phát sáng
- M17 Biến hình
- M18 Bóng đổ lên tường
- M19 Mực bò, chữ tự viết
- M20 Lá và cánh hoa bay

## N. Giọng (30)

**Người kể chuyện (1)**
- N01 Người kể chuyện

**Nam (11)**
- N02 Nam trẻ
- N03 Nam trung niên trầm
- N04 Ông lão khàn
- N05 Quan uy nghiêm
- N06 Tướng
- N07 Đạo sĩ
- N08 Nhà sư
- N09 Thư sinh
- N10 Thương nhân
- N11 Ngư phủ
- N12 Bé trai

**Nữ (7)**
- N13 Nữ trẻ
- N14 Nữ trung niên
- N15 Bà lão
- N16 Tiên nữ
- N17 Công chúa
- N18 Yêu nữ
- N19 Bé gái

**Linh thú và yêu quái (11)**
- N20 Rồng trầm vang
- N21 Thú gầm
- N22 Quái khàn rè
- N23 Chim cao vút
- N24 Giọng nhiều đầu chồng nhau
- N25 Giọng hát không lời
- N26 Long Vương
- N27 Ngộ Không
- N28 Bát Giới
- N29 Sa Tăng
- N30 Đường Tăng

## O. Nhạc (40)
- O01–O08 Bí ẩn và hồi hộp (8)
- O09–O14 Hùng tráng (6)
- O15–O19 Buồn (5)
- O20–O23 Hành trình (4)
- O24–O27 Cung đình và lễ nghi (4)
- O28–O31 Giao tranh (4)
- O32–O34 Huyền ảo (3)
- O35–O37 Làng quê yên bình (3)
- O38–O40 Kết phim (3)

## P. Tiếng động (150)
- P001–P030 Thiên nhiên (30): gió, mưa, sấm, sóng, thác, suối, lửa, băng nứt, cát, lá, côn trùng đêm
- P031–P065 Thú (35): rồng, hổ, cáo, chim, ngựa, trâu, quái, rắn, vỗ cánh
- P066–P090 Người (25): bước chân trên tuyết, đá, gỗ, nước, cát; tiếng vải; hơi thở; đám đông; trẻ khóc; tiếng cười
- P091–P125 Đồ vật (35): chuông, trống, kiếm, xích, cửa gỗ, cửa đá, giấy, đàn, nến, giếng, đá va, cối chày, đồng hồ nước
- P126–P150 Thần kỳ và nhấn cảnh (25): tiếng ngân, tiếng sáng lên, biến hình, mực loang, tiếng vọng, chuyển cảnh, tiếng nhấn

## Bổ sung cho 37 phim mới (181)

Mã DT-056 tới DT-092: 12 con giáp, Liêu Trai, Tây Du Ký, cõi âm. 149 món theo kế hoạch, 23 món thêm lúc dựng, 9 món bù sau khi đối chiếu cốt truyện từng phim. Sổ chi tiết: `DANH_MUC_TAI_SAN_37_PHIM.xlsx`.

**Dạng thân (1)**
- B7 Dạng thân chân đốt (rết, nhện, bọ cạp, dế, ong)

**Linh thú chính (29)**
- D56 Chuột
- D57 Trâu
- D58 Hổ
- D59 Mèo
- D60 Rắn có bốn chân
- D61 Ngựa có cánh
- D62 Dê thần
- D63 Khỉ
- D64 Gà Trống (có sừng và không sừng)
- D65 Chó
- D66 Lợn
- D67 Rết
- D68 Ếch
- D69 Hươu xạ
- D70 Quạ thường
- D71 Dế chọi
- D72 Ong xanh
- D73 Cá tinh Bạch Thu Luyện
- D74 Dạ Xoa
- D75 Nhện tinh
- D76 Đế Thính
- D77 Kim Sí Đại Bàng
- D78 Thanh Sư
- D79 Bạch Tượng
- D80 Bọ cạp tinh
- D81 Thanh Ngưu
- D82 Kim Mao Hống
- D83 Chuột tinh lông vàng
- D84 Chồn vàng
- D85 Rồng chưa có sừng
- D86 Rùa già gác cổng

**Thần thoại phụ (25)**
- E22 Hắc Vô Thường
- E23 Bạch Vô Thường
- E24 Phán Quan
- E25 Diêm Vương (10 biến thể)
- E26 Mạnh Bà
- E27 Ngưu Đầu
- E28 Mã Diện
- E29 Quỷ sai
- E30 Nhiếp Tiểu Thiến
- E31 Dân nước La Sát
- E32 Lục Nhĩ Mỹ Hầu
- E33 Hồng Hài Nhi
- E34 Quan Âm
- E35 Phật Như Lai
- E36 Thái Thượng Lão Quân
- E37 Bộ Bồ Tát (Linh Cát, Văn Thù, Phổ Hiền)
- E38 Mão Nhật Tinh Quan
- E39 Lý Thiên Vương
- E40 Na Tra
- E41 Bách Nhãn Ma Quân
- E42 Thiên Bồng Nguyên Soái
- E43 Yến Xích Hà
- E44 Tỳ Lam Bà
- E45 Long nữ
- E46 Thái Bạch Kim Tinh
- E47 Linh Cát Bồ Tát
- E48 Lính quỷ cầm đèn
- E49 Người La Sát tai to, ba lỗ mũi
- E50 Người La Sát mũi dài
- E51 Người La Sát mắt lồi, đeo gùi

**Trang phục (6)**
- F36 Áo vong hồn
- F37 Quan phục âm phủ
- F38 Áo choàng lông quạ
- F39 Triều phục nước La Sát
- F40 Áo kiếm khách
- F41 Giáp thiên binh

**Tóc và mũ (2)**
- G16 Mũ cao Vô Thường
- G17 Mũ thần tướng

**Địa hình (7)**
- I16 Ruộng lúa
- I17 Đường Hoàng Tuyền
- I18 Sông Vong Xuyên
- I19 Núi chó dữ
- I20 Hồ Động Đình
- I21 Sông Ngân
- I22 Núi gà vàng

**Kiến trúc (10)**
- J13 Thiên đình, Nam Thiên Môn
- J14 Quỷ Môn Quan
- J15 Cầu Nại Hà
- J16 Thập điện (10 biến thể)
- J17 Chùa hoang Lan Nhược
- J18 Thành và chợ biển La Sát
- J19 Linh Sơn
- J20 Sân đình làng Việt ngày Tết
- J21 Chuồng gia súc (lợn, trâu)
- J22 Nhà đầy hoa giữa núi

**Nội thất (5)**
- K16 Quán canh Mạnh Bà
- K17 Động Bàn Tơ
- K18 Cung Đâu Suất và lò bát quái
- K19 Động Sư Đà
- K20 Trong bụng yêu quái
- K21 Lòng đê, hầm đất hẹp
- K22 Vách chiếu bóng

**Đạo cụ (33)**
- L94 Bó lúa ngũ cốc
- L95 Bè gỗ qua sông
- L96 Sổ sinh tử
- L97 Bút phán quan
- L98 Lệnh bài câu hồn
- L99 Nồi canh lớn
- L100 Cơm nắm
- L101 Đài gương soi tội
- L102 Lồng dế
- L103 Chậu chọi dế
- L104 Hũ hài cốt
- L105 Hộp kiếm
- L106 Vòng Kim Cang
- L107 Ba chuông Tử Kim Linh
- L108 Hỏa Tiêm Thương
- L109 Phong Hỏa Luân
- L110 Bảo tháp Lý Thiên Vương
- L111 Bài vị thờ
- L112 Lưới thợ săn yểm bùa
- L113 Bình âm dương nhị khí
- L114 Kim thêu phá phép
- L115 Giày thêu
- L116 Năm vòng kim cô
- L117 Trượng Phi Long
- L118 Bình cam lộ cành liễu
- L119 Bát vàng úp yêu
- L120 Cày gỗ
- L121 Mâm cỗ mười món
- L122 Cân công tội
- L123 Cây nêu ngày Tết
- L124 Bảng vàng 12 con giáp
- L125 Bông hoa trời ban
- L126 Nấm mộ cũ và bia
- L127 Cây cổ thụ có cành ngang
- L128 Đôi sừng mượn
- L129 Tảng đá giữa sông
- L130 Dấu chân trên bùn
- L131 Chiếc lông ngựa trời

**Hiệu ứng (21)**
- M21 Hồn người trong suốt
- M22 Hoa bỉ ngạn nở
- M23 Lửa ma lập lòe
- M24 Đi xuyên tường
- M25 Tơ nhện phủ
- M26 Ánh sáng nghìn mắt
- M27 Cưỡi mây, bay trên mây lành
- M28 Phóng to, thu nhỏ thân hình
- M29 Phân thân, tạo thân giả
- M30 Pháp bảo bay và hút đồ vật
- M31 Bùa chú và trận pháp phát sáng
- M32 Chưởng lực và kiếm khí
- M33 Hồn phách, nguyên khí rời thân và nhập thân
- M34 Gió yêu cuốn người
- M35 Vòng luân hồi
- M36 Nước rẽ đôi
- M37 Tiếng gáy thành sóng sáng
- M38 Lúa trổ bông, mưa sáng
- M39 Mặt trời mọc
- M40 Hoa trời hóa mào gà
- M41 Trăng giấy, đũa hóa tiên nữ
- M42 Khói đen quấn
- M43 Bóng tách khỏi thân

**Giọng (8)**
- N31 Giọng thú nhỏ lanh lợi
- N32 Giọng thú lớn chậm rãi
- N33 Diêm Vương
- N34 Phán Quan
- N35 Mạnh Bà
- N36 Hồng Hài Nhi
- N37 Quan Âm
- N38 Lão Quân

**Nhạc (10)**
- O41 Sáng mùng một (Nhạc Tết dân gian 1)
- O42 Trống hội làng (Nhạc Tết dân gian 2)
- O43 Bếp bánh chưng (Nhạc Tết dân gian 3)
- O44 Xuân gõ cửa (Nhạc Tết dân gian 4)
- O45 Qua Quỷ Môn Quan (Nhạc cõi âm 1)
- O46 Cầu Nại Hà (Nhạc cõi âm 2)
- O47 Mười điện phán xét (Nhạc cõi âm 3)
- O48 Bát canh quên (Nhạc cõi âm 4)
- O49 Người trong tranh (Nhạc tình buồn Liêu Trai 1)
- O50 Gà gáy thì xa (Nhạc tình buồn Liêu Trai 2)

**Tiếng động (24)**
- P151 Tiếng chuột kêu
- P152 Tiếng mèo kêu
- P153 Tiếng gà gáy
- P154 Tiếng chó sủa
- P155 Tiếng lợn kêu
- P156 Tiếng dê kêu
- P157 Tiếng khỉ kêu
- P158 Tiếng ếch kêu
- P159 Tiếng trống hội Tết
- P160 Tiếng nước xiết và bơi qua sông
- P161 Tiếng gọi hồn xa
- P162 Tiếng nước sông Vong Xuyên
- P163 Tiếng nồi canh sôi
- P164 Tiếng cổng âm phủ mở
- P165 Tiếng đóng dấu phán quyết
- P166 Tiếng dế gáy
- P167 Tiếng dế đấu
- P168 Tiếng ong vo ve
- P169 Tiếng quạ kêu
- P170 Tiếng nhện bò, tơ căng
- P171 Tiếng voi rống
- P172 Tiếng đại bàng thét
- P173 Tiếng sư tử gầm
- P174 Tiếng chuông Tử Kim Linh
