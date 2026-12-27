# Bàn giao dự án PalletGo (cập nhật 2026-12-27)

Đọc file này trước khi làm tiếp trên máy khác. Claude mở phiên mới cũng nên đọc đầu tiên.

## Mô hình robot
- Mô hình nằm trên Claude 3D Builds, lưu trong tài khoản Claude: https://claude.ai/artifact/VHZgrucPxoAN9SBEJ57ETW (riêng tư, phải đăng nhập đúng tài khoản). Slug: `e50fed52-0714-431c-884e-30b24b8e10e5`.
- Bản sao đầy đủ nguồn: `Models/3D_Build/nguon_mo_hinh/project` (khớp trang ngày 2026-12-27). Nếu khác nhau thì **bản trên trang là bản đúng**.
- `nguon_mo_hinh/script_sinh`: script Python đã dùng để sinh mô hình, chỉ để tham khảo; **chưa có nắp pin phẳng, trụ quay ±180°, bốn thanh dò line, vỏ in và tấm đế trụ mới, chạy lại sẽ ghi đè các phần này**; đường dẫn bên trong là của máy cũ. Thứ tự chạy sau khi đổi hình học: `mk8.sh`, `tabs8.sh`, `tab_tip8.py`, `mk8.sh` lần nữa.

## Yêu cầu đã chốt
- Mỗi cạnh 45–60 cm khi thu gọn, được vươn ra ngoài khi hoạt động; bánh mecanum và động cơ cũ, thêm động cơ bước.
- Khoang 2×2×3 = 12 pallet; pallet rộng 100, sâu 90 mm, dưới 300 g.
- Khung nhôm 2020, chi tiết in PETG-CF (máy Bambu Lab H2S), vòng bi và ray. **Không để nhựa trượt lên nhựa.**
- Trụ nâng trên tay chữ L ngược thò ra trước, quay ở ngoài rồi thụt vào.
- Jetson Orin Nano, D435i trên càng, cảm biến dò line dưới gầm, các bo trong `RobotControl/Hardware`.
- Ảnh người dùng gửi chỉ là mẫu, thiết kế sao cho hợp với robot.

## Trạng thái
- Kích thước thu gọn 518×493 mm (551 tính cả càng), nặng khoảng 18,6 kg.
- Pin: hai khối 4S2P BAK INR21700-45D, mỗi hộp bên hông một khối, thân tối đa 94×52×78 mm kể cả BMS, rút ngang qua cửa hông. Khối phải nuôi động cơ và bo, khối trái nuôi Jetson. **Không nối song song.**
- Nắp cửa pin phẳng với tấm hông, tì lên hai thanh đỡ in PETG-CF dày 5 mm ở mặt trong (ren đồng M3 ép từ mặt sau), giữ bằng hai vít M3x8 đầu chìm (cần lục giác 2 mm để thay pin).
- Trụ càng quay từ -180 tới 180°, vào khoang bằng cả hai chiều. Đai 260 mm ăn răng quanh puly vành 107 răng, cữ cứng ở khoảng 183°, công tắc gốc loại con lăn ở 0°: công tắc nằm úp dưới tấm đế trụ, quay cùng trụ; vấu in đứng yên trên nhôm tay trái. Ổ xoay là hàng mua RU42 (20×70×12 mm), vành ngoài lỗ trơn: sáu vít M3x20 từ trên xuống, xuyên vành ép inox, ổ và tấm mũi tay, đai ốc M3 tự hãm ở mặt dưới. Puly vành in PETG-CF, bắt vào vành ép bằng sáu vít từ dưới nên lực siết ổ không đi qua nhựa. Moay ơ là chồng 11 lá inox cắt laser (9 lá 2 mm, 2 lá 1,5 mm, cao 21 mm), siết bằng vít, không hàn.
- Bốn động cơ băng tải GA25 nối thẳng trục sau, sát đuôi xe.
- **Không còn chi tiết nào phải phay CNC hay chấn.** Chi tiết chịu lực là inox 304 cắt laser rồi hàn (đế trụ, ke đỡ con trượt tay, ke đai ốc, tấm xe nâng, gối trên vít me, gá động cơ ngang, ke bắt má khoang, pad góc sau) hoặc xếp lá (moay ơ); chi tiết nhẹ in PETG-CF; còn lại mua sẵn. File cắt, hình sau khi hàn và file in: `Models/3D_Build/V0.1/bo_cat_laser_han`, xem `HUONG_DAN.md`.
- Má khoang vẫn là nhôm 5 mm cắt laser. **Tấm mũi tay và tấm xe ngang là inox 304 dày 2 mm phẳng** (file trong `bo_cat_laser_han/inox304_2mm`): võng nhiều hơn nhôm 6 mm khoảng 8 lần nhưng vẫn đạt 5,1 và 5,8, đầu càng ước hạ thêm 0,3–0,4 mm (tính tay). Tấm xe ngang kê trên hai tấm đệm, mỗi tấm hai lá inox 2 mm chồng nhau (`dem_xe_truoc`, `dem_xe_sau`), nên độ cao tay và càng không đổi. Bắt hai ke L bằng M5x8 với đai ốc M5 thường: khi xe chạy hết sang phải, dưới đai ốc chỉ còn 2 mm, **đừng thay bằng đai ốc tự hãm hay vít dài hơn**. Công tắc gốc của tay kê thêm miếng in 4 mm. **Tấm nối đuôi tay cũng là inox 2 mm phẳng**: đạt 2,4 khi tay đâm ụ chặn 10 kg và 2,7 khi đai kéo 6 kg; bắt vào đầu nhôm bằng M5x10, kẹp đai sau và gá dây bằng M3x8 có long đen 1 mm.
- Chân trụ nằm trong hộp hở hàn trên đế trụ (`tam_de_tru`): vách sau cao 90, vách trái 50, vách phải 10 mm và hai gân. Ổ vít me là hai vòng bi có vành F688ZZ, trên và dưới.
- Trụ nhôm dài 325 mm, đỉnh cao 432 mm. Gối trên vít me là ba pad hàn thành chữ U úp lên đỉnh trụ.
- **Tấm hông là mica đúc 3 mm, khay mạch là mica đúc 5 mm**, cắt laser (`Models/3D_Build/V0.1/bo_cat_laser_han/mica`). Sườn xe dày thêm 1 mm nên nẹp nóc, nẹp góc trước, vỏ sau, giá vòm và nắp cửa pin cũng nới ra 1 mm cho phẳng. Hàng vít giữa của tấm hông dời lên cao 125 và 178 mm (tính từ mép dưới tấm) để chống oằn. Tính ở 45 °C, trừ bớt cho mép cắt laser: khay chịu pin nảy 3 g cộng tay tì 5 kg đạt 2,57 và 2,35; tấm hông chịu 100 N xô dọc đạt từ 2,36. Mica giòn, dễ cháy và không dẫn nhiệt: không keo khóa ren, không cồn, vỏ bộ nguồn Jetson phải đo dưới 60 °C.
- Khay mạch gồm tấm mica phẳng và hai cánh in PETG-CF. Khay có bốn ô khoét cho lưng cảm biến khoang. Bên phải: bo nguồn dựng đứng sau hộc pin, một MiniPID sau bo nguồn, ba cái phía trên. Cánh trước bên trái là loại riêng, khoét mỏng 2 mm cho mép Jetson.
- Má khoang nhôm dày 5 mm. Mỗi đầu má có pad chữ L **in PETG-CF** bắt lên thanh ngang (M5x10 có long đen); pad chỉ giữ má đứng vuông, ke inox bên dưới mới chịu lực chính. Riêng đầu trước má giữa bắt vào lưỡi của gờ chặn bằng hai vít M3x14 và đai ốc vuông, vì hai bên chỉ hở pallet 2,5 mm.
- Gờ chặn cửa khoang và ke chặn cuối làn cũng **in PETG-CF**. Gờ chặn dày 5 mm, mỗi cái tám vít **M4x10** đầu nấm có long đen, đai ốc T ren M4: đừng thay bằng M5, vì đầu vít to sẽ sát đế trụ khi tay thụt hết (đế trụ cách gờ 2 mm). Tính ở nhiệt độ phòng cho 50 N đẩy bằng tay: gờ 2,0, ke chặn 2,4, thanh đỡ nắp 2,7; pad chịu 60 N theo hai hướng 2,25. Đó là in đặc 100 %, đúng hướng trong file STL; bản in kém có thể gãy ở dưới mức 50 N.
- Máng đỡ đai trái và phải **không giống nhau**: ba lỗ phía má giữa của máng phải là 4 mm (ép ốc cấy M3), của máng trái là 6 mm để lồng qua đầu ba vít M3x10 của máng phải.
- Bánh mecanum 97 x 48 mm, lấy từ file CAD người dùng đưa (đo được 97,6 mm ngoài con lăn, 9 con lăn, hốc lục giác 12 mm). Tâm trục cao 48,8 mm. Phần mềm tính quãng đường theo đường kính 97 mm, đo lại trên bánh thật. Khối lượng 190 g mỗi bánh là ước tính.
- Tấm gá bánh là inox 304 dày 2 mm cắt laser rồi hàn: tấm đứng, tai trên bắt vào mặt dưới thanh dọc (2 vít M5) và hai ke. Mỗi tấm giữ thanh dọc ở hai mặt: ba vít rãnh ngoài, hai vít rãnh dưới, M5x8 có long đen. Hai tấm trước đối xứng nhau, ke phía đuôi là một vách cao hết tấm có bích bắt thẳng vào đầu dầm ray trước (vít M5x20 đầu trụ, chêm khe 0,5 mm): **không được bỏ mối này**, thiếu nó mũi thanh dọc bị xoắn gấp hai tới ba lần. Hai tấm sau giống nhau.
- Má hông đỡ tay là **inox 304 dày 2 mm** cắt laser phẳng (`bo_cat_laser_han/inox304_2mm/ma_hong_do_tay_2mm_SL2.dxf`), hai dầm ray dài 336 mm. Bắt vào thanh dọc bằng M5x8 có long đen, vì tấm mỏng nên M5x10 sẽ chạm đáy rãnh. Tính 100 N ở đầu dầm, 50 N quẹt ngang và 80 N đai kéo: đạt 2,7, võng 0,25 mm. Tấm có vấu bắt vào chân cột trước, làm việc như pad chữ L ở góc sau. Tấm hông làm nhiệm vụ thanh chéo của khung, đừng cho robot chạy hay nhấc khi đang tháo tấm hông hoặc khi mica đã nứt.
- Bốn góc trong giữa hai dầm ray và má hông có **ke góc in PETG-CF** (`ke_dam_ray`, file in ở `Models/3D_Build/V0.1/ke_dam_ray`). Mỗi ke hai vít có long đen: M5x12 vào đai ốc T của dầm, M5x16 vặn từ ngoài má vào đai ốc tự hãm M5 nằm trong hốc lục giác của ke. Ke bản cũ không có hốc này, phải in lại. In với mặt áp dầm xuống bàn. Ke trước phải mang luôn công tắc gốc trục ngang, thay `ga_cong_tac`. Tính ở 45 °C, một ke chịu trọn 100 N theo từng hướng đạt 2,38 trở lên, bản in kém có thể gãy ở khoảng 90 N; chịu lâu dài thì bản trước chỉ khoảng 28 N, bản này chưa tính lại, nên ke chỉ phụ giữ vuông góc: vít ở đầu dầm vẫn là chỗ mang tải chính, **không được bỏ**.
- Trục bánh **không cần CNC**: khớp đồng lục giác 12 mm, lỗ 6, dài 30 mm bán sẵn, lót ống 12 x 11 rồi quay trên hai ổ 6901-2RS (12x24x6). Hai vít M3x4 vừa khóa trục động cơ vừa chặn ổ bi. Số đo khớp lấy từ ảnh bán hàng, phải đo hàng thật.
- Gối ổ bi là **một khối in PETG-CF** (thay bích inox hàn ống), ấn thẳng hai ổ 6901. Phải in đứng trên cạnh bên như trong file STL; in với mặt đáy xuống bàn thì chân gối tách lớp. Mỗi gối 6 vít M4: bốn vít ngoài có đai ốc, hai vít giữa vặn vào ren tấm gá. Tính ở 45 °C: vấp gờ (250 N đứng, 100 N ngang, 100 N dọc) đạt 2,8; tải nặng cộng dồn 2000 giờ đạt 2,06; đứng yên 5 năm đạt 2,85. Nhựa in kém thì thấp hơn nhiều, nên phải soi kỹ và in thử. Phải treo động cơ lên tấm gá trước khi úp gối. Tấm gá inox 2 mm khi vấp gờ như trên chỉ đạt khoảng 1,0 ở góc lỗ vít tai trên (bản trước cũng vậy, con số 3,3 ghi trước đây không còn đúng), tải thường đạt 2,07; khớp đồng khoảng 1,2–2. Vì vậy tránh lao qua gờ. Lực siết vít, mỏi và mối hàn chưa tính, chưa thử thật.
- Mỗi bánh dời ra ngoài 4 mm: hai bánh trái phải cách tâm 232,5 mm (vết bánh 465 mm), khoảng cách trục trước sau vẫn 367 mm. Phần mềm tính động học mecanum phải dùng số này. Xe rộng 518 mm tính cả vòm bánh.
- Đuôi xe **không còn** thanh ngang đáy và dầm đuôi. Hai góc sau có pad chữ L inox 2 mm ở mặt trong, nối chân cột với thanh dọc: **không được bỏ**, thiếu pad thì thanh dọc vặn gấp khoảng hai lần. Thanh dò line sau treo dưới thanh ngang sau của tầng một.
- Chân hai cột trước có **ke T inox 2 mm ở mặt ngoài**, ba vít vào thanh dọc đáy và hai vít vào cột (M5x8, long đen 10 x 1 mm). Bên phải là tấm riêng (`ke_t_truoc_phai_2mm_SL1.dxf`), bên trái liền với pad khung của gá động cơ ngang. Tấm hông mica khuyết góc dưới phía trước để ôm ke, vít dưới cùng ở đó dời lên cao 128 mm. Tính 100 N xô dọc: hông trái 2,6, hông phải 2,4 (dải mica cạnh cửa pin chỉ rộng 7 mm). Riêng một ke chịu khoảng 30 N đẩy đỉnh cột theo chiều dọc xe ở hệ số 2; tấm hông mới gánh phần chính.
- Tám góc khung (bốn ở mặt trước, bốn ở mặt sau, chỗ thanh ngang hai tầng gặp cột) có **ke L inox 2 mm** (`ke_l_goc_khung_2mm_SL8.dxf`), mỗi ke bốn vít M5x8 đầu nấm có long đen 10 x 1 mm. Mặt trước **không dùng vít đầu cao hơn**: đế trụ lướt qua cách đầu vít khoảng 1,5 mm khi tay thụt hết và xe chạy hết sang bên. Nẹp góc trước khoét hốc ôm ke, vít dưới dời lên cao 155 mm; vỏ sau dời bốn vít ngoài vào x = 123 mm, chân tì dưới lên cao 146 mm và bớt mỗi bên một khe gió.
- Va chạm, dây điện và 30 phép thử độ bền đạt **trên máy tính**. Chưa có gì được lắp thật.
- Bộ trục bánh thử: `Models/3D_Build/V0.1/bo_truc_banh_thu`, xem `HUONG_DAN.md`.
- Bốn thanh dò line ở bốn cạnh gầm; hai thanh hông nằm giữa hai trục bánh. Mạch: `RobotControl/Hardware/LineSensor`, chưa thử mạch thật. Địa chỉ I2C: trước 0x10, sau 0x11, phải 0x12, trái 0x13.
- Vỏ in PETG-CF, cạnh ngoài vát 45°: vỏ sau hai nửa, nắp nóc, hai nẹp góc trước, hai ốp mũi. Vỏ chỉ để che, không nhấc robot bằng vỏ; chưa thử độ bền riêng. **Ốp mũi in đặc để bù trọng lượng, đừng in rỗng**; thêm đồ nặng ở nóc hoặc đuôi xe thì phải tính lại độ lật.

## Giới hạn khi vận hành
- Phanh khi lùi, đầy hàng, càng cao chỉ vừa đạt (bắt đầu lật ở 10,07–10,21 m/s² tùy độ cao trọng tâm hàng; mức cần đạt 9,75. Tính tay từ trọng tâm mô hình, thay cho các số ghi trước đây): hạ càng trước rồi mới lùi, giới hạn tốc độ lùi.
- Chạy khi tay thò ra: dưới 0,3 m/s.
- Khóa liên động: trụ quay trong -180..180°, chỉ khi x = 0, càng ≥ 156,5 và tay thò ≥ 122 mm (không tải) hoặc ≥ 132 mm (có tải); càng dưới 45 mm chỉ khi hướng thẳng trước; nâng tối đa 297 mm.

## Việc còn chờ
1. Mua một khớp đồng và đo (thân tròn, vị trí vít M3), đo hốc lục giác của bánh thật, rồi làm thử một bộ trục bánh.
2. Xem số vòng/phút trên nhãn JGA37-520 (nên dùng loại 107–178 vòng/phút, mô-men định mức từ 5 kg·cm).
3. Đo cell và BMS thật trước khi chốt khối pin, đo dòng để chọn cầu chì, theo dõi nhiệt trong hộp.
4. Thử vòng dây quanh chân trụ bằng sợi dây thật: mỗi phía cần dư khoảng 290 mm (ước tính), thử cả ở 180 và -180° khi tay thụt về 27 mm. Dây chưa có trong mô hình.
5. Đo công tắc con lăn thật (mô hình vẽ thân 20×6×10, đỉnh con lăn khi ấn 16,9 mm) trước khi in vấu và gia công tấm đế trụ. Đo cả lỗ của ổ RU42, vòng bi F688ZZ, ống đồng 8 x 5 và bề dày inox thật trước khi cắt tấm mũi tay, vành ép, moay ơ và đế trụ. Đầu vít bắt động cơ dưới tấm đế không cao quá 5 mm kể cả long đen.
6. Đo dòng bốn thanh dò line (ước tính 0,4 A) và thử lấy 5 V từ ngõ 5V_HOST của bo nguồn; nhánh `+5V_IO` của bo F4 chỉ có cầu chì 0,5 A dùng chung.
7. Nhờ người có chuyên môn xem lại phần pin và cơ khí trước khi gia công.

## Không có trong kho này
- Bộ cài và file nén của Hiwonder (khoảng 6 GB): tải lại từ https://drive.google.com/drive/folders/1ITrr0a_EAi3al5hOrIHmCNFlZunjZ0LM, để vào `RobotControl/Docs/Hiwonder/GoogleDrive`.
- Robot cũ (`RoboconBN/CDT`): nằm ngoài dự án này. `Models/Template/Models.lnk` là lối tắt tới đó nên không mở được trên máy khác.
