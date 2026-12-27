"""Dữ liệu SEO gốc của 55 phim: từ khóa chính (mỗi phim một ý định tìm kiếm riêng) và phần được phép nói là "sách cổ ghi".
Chữ trong SU_THAT là giới hạn: mô tả không được thêm chi tiết cổ văn nào ngoài đây. Kịch bản đổi nguồn thì sửa ở đây trước."""
import json, os
GOC = os.path.abspath(f'{os.path.dirname(os.path.abspath(__file__))}/../../..')
KENH = f'{GOC}/channels/linh-thu-thuy-mac'; SEO = f'{KENH}/seo'; MATRIX = f'{KENH}/MASTER_MATRIX_55_PHIM.xlsx'; FONT = f'{GOC}/cine3d/opus3d/assets/fonts'
TEN_KENH = 'Chuyện Linh Thú'; TEN_CAM = ['ngọc linh', 'ngoc linh', 'ngoclinh']   # tên giọng máy: không được lộ ra ngoài
def ma(i): return f'dt-{i:03d}'
NHAN_NGUON = {'SH01': 'Sơn Hải Kinh, Nam Sơn Kinh', 'SH': 'Sơn Hải Kinh', 'HL': 'Hình tượng rồng trong tư liệu Bảo tàng Quốc gia Kyoto', 'LM': 'Truyền thuyết cá chép vượt Long Môn', 'TD': 'Tây Du Ký', 'LR': 'Lý Đông Dương, Hoài Lộc Đường tập (Ký long sinh cửu tử)', 'ZT': 'Trang Tử, thiên Liệt Ngự Khấu', 'HY': 'Truyền thuyết Long Mã và Hà đồ', 'TB': 'Thái Bình Quảng Ký, quyển 467', 'TT': 'Tứ tượng: Thanh Long, Bạch Hổ, Chu Tước, Huyền Vũ', 'KL': 'Hình tượng kỳ lân trong tư liệu The Met', 'PH': 'Hình tượng phượng hoàng trong tư liệu The Met', 'BT': 'Truyền thuyết Bạch Trạch và Hoàng Đế', 'TV': 'Hình tượng Tỳ Hưu trong tư liệu Worcester Art Museum', 'GT': 'Hình tượng Giải Trãi trong tư liệu Cố Cung', 'MT': 'Tranh lụa mộ Tân Truy (Mã Vương Đôi)', 'YT': 'Hình tượng Ngọc Thố trong tư liệu Hong Kong Space Museum', 'TF': 'Tả Truyện, Văn Công năm thứ 18', 'NT': 'Truyện dân gian Niên Thú', 'BX': 'Cảnh Thế Thông Ngôn, quyển 28', 'LT': 'Liêu Trai Chí Dị, truyện Họa Bì', 'OR': 'Truyện nguyên bản của kênh'}
# id: (từ khóa chính, sách cổ ghi gì)
SU_THAT = {
1: ('cửu vĩ hồ', 'Nam Sơn Kinh: núi Thanh Khâu có loài thú hình như cáo, chín đuôi, tiếng kêu như trẻ sơ sinh, ăn thịt người; ai ăn thịt nó thì không bị mê hoặc.'),
2: ('chúc long', 'Sơn Hải Kinh, Đại Hoang Bắc Kinh: ở núi Chương Vĩ có vị thần mặt người mình rắn, màu đỏ; nhắm mắt thì trời tối, mở mắt thì trời sáng, gọi là Chúc Long. Hải Ngoại Bắc Kinh chép một vị rất giống ở Chung Sơn, tên Chúc Âm.'),
3: ('tinh vệ lấp biển', 'Bắc Sơn Kinh: núi Phát Cưu có loài chim hình như quạ, đầu có hoa văn, mỏ trắng, chân đỏ, tên là Tinh Vệ. Vốn là con gái Viêm Đế tên Nữ Oa (女娃, khác Nữ Oa vá trời), ra chơi Đông Hải rồi chết đuối, hóa chim tha gỗ đá Tây Sơn lấp biển.'),
4: ('tất phương', 'Tây Sơn Kinh: núi Chương Nga có loài chim hình như hạc, một chân, nền xanh vằn đỏ, mỏ trắng, tự kêu tên mình; thấy nó thì trong ấp có lửa lạ.'),
5: ('đế giang', 'Tây Sơn Kinh: Thiên Sơn có vị thần hình như túi vàng, đỏ như lửa, sáu chân bốn cánh, không có mặt mũi, biết ca múa, gọi là Đế Giang.'),
6: ('lục ngô', 'Tây Sơn Kinh: gò Côn Lôn là đô thành dưới hạ giới của Thiên Đế, thần Lục Ngô cai quản; thần thân hổ chín đuôi, mặt người, vuốt hổ.'),
7: ('lộc thục', 'Nam Sơn Kinh: núi Nữu Dương có loài thú hình như ngựa, đầu trắng, vằn như hổ, đuôi đỏ, tiếng kêu như tiếng người hát.'),
8: ('dị thú tranh sơn hải kinh', 'Tây Sơn Kinh: núi Chương Nga có loài thú hình như báo đỏ, năm đuôi một sừng, tiếng kêu như đá va nhau, tên là Tranh (猙).'),
9: ('thú bác sơn hải kinh', 'Tây Sơn Kinh: núi Trung Khúc có loài thú hình như ngựa, thân trắng đuôi đen, một sừng, răng và vuốt hổ, tiếng như tiếng trống, ăn cả hổ báo, tên là Bác (駮).'),
10: ('toan dữ', 'Bắc Sơn Kinh: Cảnh Sơn có loài chim hình như rắn, bốn cánh, sáu mắt, ba chân, tên là Toan Dữ, tự kêu tên mình; thấy nó thì trong ấp có chuyện kinh sợ.'),
11: ('quỳ ngưu', 'Đại Hoang Đông Kinh: núi Lưu Ba giữa Đông Hải có loài thú hình như bò, thân xanh, không sừng, một chân; ra vào nước ắt có mưa gió, tiếng như sấm, tên là Quỳ. Hoàng Đế lấy da nó làm trống, tiếng vang năm trăm dặm.'),
12: ('giao long', 'Giao long là một loại rồng trong thư tịch cổ, gắn với nước sâu. Cách tả hình dáng khác nhau tùy sách. Chiếc giếng khóa là phần sáng tác của kênh.'),
13: ('ứng long', 'Sơn Hải Kinh, Đại Hoang Đông Kinh và Đại Hoang Bắc Kinh: Ứng Long giết Xi Vưu và Khoa Phụ, không trở lại trời được nên dưới hạ giới hay hạn; hạn hán thì người ta làm hình Ứng Long để cầu mưa. Sách đời sau tả đây là rồng có cánh.'),
14: ('cá chép vượt long môn', 'Truyền thuyết Long Môn: cá chép bơi ngược dòng, con nào vượt được Long Môn thì hóa rồng.'),
15: ('đông hải long vương', 'Tây Du Ký hồi 3: Tôn Ngộ Không xuống long cung Đông Hải của Long Vương Ngao Quảng để tìm binh khí.'),
16: ('kính hà long vương', 'Tây Du Ký hồi 9–10: Long Vương sông Kính đánh cuộc với thầy bói Viên Thủ Thành về giờ và lượng mưa, rồi làm sai lệnh trời.'),
17: ('bồ lao', 'Lý Đông Dương chép về chín con của rồng: Bồ Lao thích kêu, hình thú trên quai chuông là di tượng của nó. Danh sách chín con khác nhau giữa các sách.'),
18: ('tù ngưu', 'Lý Đông Dương chép về chín con của rồng: Tù Ngưu thích âm nhạc, hình thú khắc trên đầu cây hồ cầm là di tượng của nó. Danh sách chín con khác nhau giữa các sách.'),
19: ('ly long', 'Trang Tử, thiên Liệt Ngự Khấu: viên ngọc nghìn vàng nằm dưới cằm con ly long ở vực sâu chín tầng; người lấy được ngọc là nhờ gặp lúc rồng ngủ.'),
20: ('long mã', 'Truyền thuyết: Long Mã từ sông Hoàng Hà hiện lên, trên lưng mang đồ hình gọi là Hà đồ, thường gắn với Phục Hy. Có nhiều dị bản.'),
21: ('vô chi kỳ', 'Thái Bình Quảng Ký quyển 467, mục Lý Thang: Vô Chi Kỳ là thủy thần sông Hoài và sông Qua, hình như vượn, mũi tẹt trán cao, mình xanh đầu trắng, mắt vàng răng trắng, sức hơn chín con voi, gắn với chuyện Đại Vũ trị thủy.'),
22: ('nhai tí', 'Lý Đông Dương chép về chín con của rồng: Nhai Tí thích giết chóc, hình miệng rồng nuốt lưỡi trên chuôi đao là di tượng của nó. Danh sách chín con khác nhau giữa các sách.'),
23: ('thanh long tứ tượng', 'Thanh Long là linh vật phương Đông trong Tứ tượng, gắn với bảy chòm sao phương Đông trong nhị thập bát tú và mùa xuân.'),
24: ('bạch hổ tứ tượng', 'Bạch Hổ là linh vật phương Tây trong Tứ tượng, gắn với bảy chòm sao phương Tây trong nhị thập bát tú và mùa thu.'),
25: ('chu tước', 'Chu Tước là linh vật phương Nam trong Tứ tượng, gắn với bảy chòm sao phương Nam trong nhị thập bát tú và mùa hạ. Chu Tước và phượng hoàng là hai hình tượng khác nhau, tuy đời sau hay bị lẫn.'),
26: ('huyền vũ tứ tượng', 'Huyền Vũ là linh vật phương Bắc trong Tứ tượng, tạo hình rùa và rắn, gắn với bảy chòm sao phương Bắc trong nhị thập bát tú và mùa đông.'),
27: ('kỳ lân', 'Kỳ lân là thú báo điềm lành trong văn hóa Trung Hoa. Tả Truyện, Ai Công năm thứ 14 chép chuyện đi săn phía tây bắt được lân.'),
28: ('chim phượng hoàng', 'Nam Sơn Kinh: núi Đan Huyệt có loài chim hình như gà, năm sắc có hoa văn, tên là phượng hoàng, tự ca tự múa, thấy nó thì thiên hạ yên ổn.'),
29: ('bạch trạch', 'Truyền thuyết: Hoàng Đế đi tuần phương Đông gặp Bạch Trạch, con thú biết nói và rõ chuyện quỷ thần trong thiên hạ; Hoàng Đế cho vẽ lại thành đồ hình gọi là Bạch Trạch đồ.'),
30: ('tỳ hưu', 'Sử Ký, Ngũ Đế bản kỷ nhắc tên tỳ hưu trong số mãnh thú gắn với chuyện Hoàng Đế ra trận. Việc coi tỳ hưu là linh vật giữ của là quan niệm dân gian đời sau. Tên gọi và tạo hình có nhiều dị bản.'),
31: ('giải trãi', 'Luận Hành của Vương Sung: Giải Trãi là con dê một sừng, tính biết ai có tội; Cao Dao xử án thì dùng nó húc kẻ có tội. Về sau thành biểu tượng của việc xét xử.'),
32: ('tam túc kim ô', 'Hoài Nam Tử chép trong mặt trời có con quạ (踆烏). Hình quạ trong mặt trời có trên tranh lụa mộ Tân Truy. Con quạ ba chân là cách kể phổ biến về sau.'),
33: ('ngọc thố', 'Dân gian Trung Hoa kể trên cung trăng có thỏ ngọc giã thuốc, thường đi cùng chuyện Hằng Nga. Có nhiều cách kể.'),
34: ('thao thiết', 'Tả Truyện, Văn Công năm thứ 18: Thao Thiết là tên thiên hạ gọi người con bất tài, tham ăn tham của của họ Tấn Vân, xếp cạnh ba hung kia thành Tứ hung. Tên "hoa văn thao thiết" trên đồ đồng là cách gọi của người đời sau.'),
35: ('cùng kỳ', 'Tả Truyện, Văn Công năm thứ 18 xếp Cùng Kỳ vào Tứ hung. Hải Nội Bắc Kinh tả thú hình như hổ có cánh. Thần Dị Kinh kể nó ăn thịt người ngay thẳng và đem thú rừng tặng kẻ gian ác.'),
36: ('đào ngột', 'Tả Truyện, Văn Công năm thứ 18 xếp Đào Ngột vào Tứ hung, tả là kẻ không thể dạy bảo. Thần Dị Kinh tả thú hình như hổ lông dài, mặt người, chân hổ, răng nanh lợn, đuôi rất dài.'),
37: ('hung thú hỗn độn', 'Tả Truyện, Văn Công năm thứ 18 xếp Hỗn Độn vào Tứ hung. Trang Tử có ngụ ngôn về Hỗn Độn không có bảy khiếu. Hai nguồn nói về hai hình tượng khác nhau dù trùng tên.'),
38: ('niên thú', 'Truyện dân gian Tết: con Niên đến vào đêm cuối năm, sợ màu đỏ, ánh lửa và tiếng nổ. Đây là truyện kể dân gian, không phải ghi chép trong kinh sách cổ.'),
39: ('bạch xà truyện', 'Cảnh Thế Thông Ngôn quyển 28 của Phùng Mộng Long kể chuyện Bạch nương tử và chàng Hứa Tuyên gặp nhau trong mưa ở Tây Hồ, có chi tiết mượn ô. Các bản đời sau gọi chàng là Hứa Tiên.'),
40: ('họa bì liêu trai', 'Liêu Trai Chí Dị của Bồ Tùng Linh, truyện Họa Bì: chàng thư sinh họ Vương ở Thái Nguyên đưa một cô gái gặp trên đường về nhà, rồi thấy con quỷ trải tấm da người ra để tô vẽ.'),
41: ('ngưu ma vương', 'Tây Du Ký hồi 59–61: thầy trò Đường Tăng bị Hỏa Diệm Sơn chặn đường, phải mượn quạt ba tiêu của Thiết Phiến công chúa, vợ Ngưu Ma Vương.'),
42: ('bạch cốt tinh', 'Tây Du Ký hồi 27: yêu tinh xương trắng ba lần biến hình lừa thầy trò Đường Tăng: thiếu nữ, bà lão, ông lão.'),
43: ('hoàng bào quái', 'Tây Du Ký hồi 28–31: công chúa Bách Hoa Tu nước Bảo Tượng bị Hoàng Bào Quái giữ ở động Ba Nguyệt suốt mười ba năm và nhờ Đường Tăng mang thư về cho vua cha.'),
44: ('cửu đầu trùng', 'Tây Du Ký hồi 62–63: Cửu Đầu Trùng là phò mã của Vạn Thánh Long Vương ở đầm Bích Ba, dính vào vụ mất xá lợi Phật trên tháp chùa Kim Quang nước Tế Tái.'),
45: ('truyện kỳ ảo bản đồ sông chảy ngược', ''), 46: ('truyện con hạc gọi tên người', ''), 47: ('truyện con hổ trong bóng tối', ''), 48: ('truyện phiên chợ mặt nạ', ''),
49: ('truyện cá khổng lồ dưới lòng đất', ''), 50: ('truyện tiệm đèn ký ức', ''), 51: ('truyện đảo rùa khổng lồ', ''), 52: ('truyện nghê đá canh đền', ''),
53: ('truyện chim mang lửa', ''), 54: ('truyện rồng cát sa mạc', ''), 55: ('truyện trang sách tự viết', '')}
def phim():
    import openpyxl
    w = openpyxl.load_workbook(MATRIX, data_only=True, read_only=True); o = {}
    for r in w['Master Matrix'].iter_rows(values_only=True):
        if r and len(r) > 12 and str(r[1]).startswith('DT-'):
            i = int(r[1][3:]); o[i] = dict(id=r[1], mua=r[2], ten=r[3], phut=int(r[4]), linh_thu=r[7], hinh_thuc=r[8], mo_dau=r[9], huong=r[10], canh_dinh=r[11], nguon=r[12], tu_khoa=SU_THAT[i][0], su_that=SU_THAT[i][1])
    assert len(o) == 55, len(o)
    for k, x in json.load(open(f'{SEO}/_phim_37.json')).items(): o[int(k[3:])] = x      # 37 phim dài: con giáp, Liêu Trai, Tây Du, cõi âm
    return o
