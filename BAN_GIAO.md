# Bàn giao dự án PalletGo (cập nhật 2026-12-27)

Đọc file này trước khi làm tiếp trên máy khác. Claude mở phiên mới cũng nên đọc đầu tiên.

## Mô hình robot
- Mô hình nằm trên Claude 3D Builds, lưu trong tài khoản Claude: https://claude.ai/artifact/VHZgrucPxoAN9SBEJ57ETW (riêng tư, phải đăng nhập đúng tài khoản). Slug: `e50fed52-0714-431c-884e-30b24b8e10e5`.
- Bản sao đầy đủ nguồn: `Models/3D_Build/nguon_mo_hinh/project` (188 file, khớp trang ngày 2026-12-27). Nếu khác nhau thì **bản trên trang là bản đúng**.
- `nguon_mo_hinh/script_sinh`: script Python đã dùng để sinh mô hình, chỉ để tham khảo; **chưa có nắp pin phẳng, trụ quay ±180°, bốn thanh dò line, vỏ in và tấm đế trụ mới, chạy lại sẽ ghi đè các phần này**; đường dẫn bên trong là của máy cũ. Thứ tự chạy sau khi đổi hình học: `mk8.sh`, `tabs8.sh`, `tab_tip8.py`, `mk8.sh` lần nữa.

## Yêu cầu đã chốt
- Mỗi cạnh 45–60 cm khi thu gọn, được vươn ra ngoài khi hoạt động; bánh mecanum và động cơ cũ, thêm động cơ bước.
- Khoang 2×2×3 = 12 pallet; pallet rộng 100, sâu 90 mm, dưới 300 g.
- Khung nhôm 2020, chi tiết in PETG-CF (máy Bambu Lab H2S), vòng bi và ray. **Không để nhựa trượt lên nhựa.**
- Trụ nâng trên tay chữ L ngược thò ra trước, quay ở ngoài rồi thụt vào.
- Jetson Orin Nano, D435i trên càng, cảm biến dò line dưới gầm, các bo trong `RobotControl/Hardware`.
- Ảnh người dùng gửi chỉ là mẫu, thiết kế sao cho hợp với robot.

## Trạng thái
- Kích thước thu gọn 508×493 mm (551 tính cả càng), nặng khoảng 17,8 kg.
- Pin: hai khối 4S2P BAK INR21700-45D, mỗi hộp bên hông một khối, thân tối đa 94×52×78 mm kể cả BMS, rút ngang qua cửa hông. Khối phải nuôi động cơ và bo, khối trái nuôi Jetson. **Không nối song song.**
- Nắp cửa pin phẳng với tấm hông, tì lên hai thanh đỡ thép ở mặt trong, giữ bằng hai vít M3 đầu chìm (cần lục giác 2 mm để thay pin).
- Trụ càng quay từ -180 tới 180°, vào khoang bằng cả hai chiều. Đai 260 mm ăn răng quanh puly vành 107 răng, cữ cứng ở khoảng 183°, công tắc gốc loại con lăn ở 0°: công tắc nằm úp dưới tấm đế trụ, quay cùng trụ; vấu in đứng yên trên nhôm tay trái. Ổ xoay là hàng mua RU42 (20×70×12 mm), vành ngoài lỗ trơn: sáu vít M3x25 từ trên xuống, xuyên puly vành và ổ, ăn ren M3 ở tấm mũi tay.
- Bốn động cơ băng tải GA25 nối thẳng trục sau, sát đuôi xe.
- Chân trụ nằm trong đế ôm phay liền khối từ nhôm 6061 (`chan_tru`), cao 90 mm, bắt bốn vít M4x20 xuyên tấm đế xuống moay ơ; thay hai ke chấn 3 mm. Mô phỏng gần đúng: đỉnh trụ lắc ít đi khoảng một nửa.
- Gối trên vít me phay từ nhôm 6061, úp lên đỉnh trụ như chữ U: hai vít M5x8 mỗi bên và một vít M5x16 từ trên xuống. Trụ nhôm dài 325 mm để đỉnh vẫn cao 432 mm.
- Má khoang nhôm dày 5 mm. Mỗi đầu má có pad chữ L bắt lên thanh ngang; riêng đầu trước má giữa bắt vào lưỡi của gờ chặn bằng hai vít M3x12 và đai ốc vuông, vì hai bên chỉ hở pallet 2,5 mm.
- Máng đỡ đai trái và phải **không giống nhau**: ba lỗ phía má giữa của máng phải là 4 mm (ép ốc cấy M3), của máng trái là 6 mm để lồng qua đầu ba vít M3x10 của máng phải.
- Bánh mecanum 97 x 48 mm, lấy từ file CAD người dùng đưa (đo được 97,6 mm ngoài con lăn, 9 con lăn, hốc lục giác 12 mm). Tâm trục cao 48,8 mm. Phần mềm tính quãng đường theo đường kính 97 mm, đo lại trên bánh thật. Khối lượng 190 g mỗi bánh là ước tính.
- Tấm gá bánh là inox 304 dày 2 mm cắt laser rồi hàn: tấm đứng, tai trên bắt vào mặt dưới thanh dọc (2 vít M5) và hai ke. Mỗi tấm giữ thanh dọc ở hai mặt: ba vít rãnh ngoài, hai vít rãnh dưới, M5x8 có long đen. Hai tấm trước đối xứng nhau, ke phía đuôi là một vách cao hết tấm có bích bắt thẳng vào đầu dầm ray trước (vít M5x20 đầu trụ, chêm khe 0,5 mm): **không được bỏ mối này**, thiếu nó mũi thanh dọc bị xoắn gấp hai tới ba lần. Hai tấm sau giống nhau.
- Má hông đỡ tay có vấu bắt vào chân cột trước, làm việc như pad chữ L ở góc sau. Tấm hông làm nhiệm vụ thanh chéo của khung, đừng cho robot chạy hay nhấc khi đang tháo tấm hông.
- Gối ổ bi bích dày 6 mm, rộng 68, cao 31 mm, phủ tới đường hàn để tấm 2 mm không võng. **Không lắp lẫn với tấm 4 mm cũ**, bánh sẽ lệch 2 mm. Ước tính trên mô hình ghép liền: kênh một bánh (127 N đứng, 60 N ngang) hệ số khoảng 7, vấp gờ (250 N đứng, 100 N ngang, 100 N dọc) khoảng 3,3–4,3; bài thử lưu trên trang bỏ qua mặt tì vào nhôm nên chỉ ra 2,24; mối hàn và lực siết vít chưa tính, chưa thử thật.
- Đuôi xe **không còn** thanh ngang đáy và dầm đuôi. Hai góc sau có pad chữ L inox 2 mm ở mặt trong, nối chân cột với thanh dọc: **không được bỏ**, thiếu pad thì thanh dọc vặn gấp khoảng hai lần. Thanh dò line sau treo dưới thanh ngang sau của tầng một.
- Va chạm, dây điện và 30 phép thử độ bền đạt **trên máy tính**. Chưa có gì được lắp thật.
- Bộ trục bánh thử: `Models/3D_Build/V0.1/bo_truc_banh_thu`, xem `HUONG_DAN.md`.
- Bốn thanh dò line ở bốn cạnh gầm; hai thanh hông nằm giữa hai trục bánh. Mạch: `RobotControl/Hardware/LineSensor`, chưa thử mạch thật. Địa chỉ I2C: trước 0x10, sau 0x11, phải 0x12, trái 0x13.
- Vỏ in PETG-CF, cạnh ngoài vát 45°: vỏ sau hai nửa, nắp nóc, hai nẹp góc trước, hai ốp mũi. Vỏ chỉ để che, không nhấc robot bằng vỏ; chưa thử độ bền riêng. **Ốp mũi in đặc để bù trọng lượng, đừng in rỗng**; thêm đồ nặng ở nóc hoặc đuôi xe thì phải tính lại độ lật.

## Giới hạn khi vận hành
- Phanh khi lùi, đầy hàng, càng cao chỉ vừa đạt (bắt đầu lật ở 9,91–10,05 m/s² tùy độ cao trọng tâm hàng; mức cần đạt 9,75. Tính tay từ trọng tâm mô hình, thay cho các số ghi trước đây): hạ càng trước rồi mới lùi, giới hạn tốc độ lùi.
- Chạy khi tay thò ra: dưới 0,3 m/s.
- Khóa liên động: trụ quay trong -180..180°, chỉ khi x = 0, càng ≥ 156,5 và tay thò ≥ 122 mm (không tải) hoặc ≥ 132 mm (có tải); càng dưới 45 mm chỉ khi hướng thẳng trước; nâng tối đa 297 mm.

## Việc còn chờ
1. In và ướm bộ trục bánh thử, đo hốc lục giác của bánh thật.
2. Xem số vòng/phút trên nhãn JGA37-520 (nên dùng loại 107–178 vòng/phút, mô-men định mức từ 5 kg·cm).
3. Đo cell và BMS thật trước khi chốt khối pin, đo dòng để chọn cầu chì, theo dõi nhiệt trong hộp.
4. Thử vòng dây quanh chân trụ bằng sợi dây thật: mỗi phía cần dư khoảng 290 mm (ước tính), thử cả ở 180 và -180° khi tay thụt về 27 mm. Dây chưa có trong mô hình.
5. Đo công tắc con lăn thật (mô hình vẽ thân 20×6×10, đỉnh con lăn khi ấn 16,9 mm) trước khi in vấu và gia công tấm đế trụ. Đo cả lỗ của ổ RU42 thật trước khi gia công tấm mũi tay, puly vành và moay ơ. Đầu vít bắt động cơ dưới tấm đế không cao quá 2,2 mm kể cả long đen.
6. Đo dòng bốn thanh dò line (ước tính 0,4 A) và thử lấy 5 V từ ngõ 5V_HOST của bo nguồn; nhánh `+5V_IO` của bo F4 chỉ có cầu chì 0,5 A dùng chung.
7. Nhờ người có chuyên môn xem lại phần pin và cơ khí trước khi gia công.

## Không có trong kho này
- Bộ cài và file nén của Hiwonder (khoảng 6 GB): tải lại từ https://drive.google.com/drive/folders/1ITrr0a_EAi3al5hOrIHmCNFlZunjZ0LM, để vào `RobotControl/Docs/Hiwonder/GoogleDrive`.
- Robot cũ (`RoboconBN/CDT`): nằm ngoài dự án này. `Models/Template/Models.lnk` là lối tắt tới đó nên không mở được trên máy khác.
