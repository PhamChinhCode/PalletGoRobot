# Bàn giao dự án PalletGo (cập nhật 2026-12-24)

Đọc file này trước khi làm tiếp trên máy khác. Claude mở phiên mới cũng nên đọc đầu tiên.

## Mô hình robot
- Mô hình nằm trên Claude 3D Builds, lưu trong tài khoản Claude: https://claude.ai/artifact/VHZgrucPxoAN9SBEJ57ETW (riêng tư, phải đăng nhập đúng tài khoản). Slug: `e50fed52-0714-431c-884e-30b24b8e10e5`.
- Bản sao đầy đủ nguồn: `Models/3D_Build/nguon_mo_hinh/project` (177 file, khớp trang ngày 2026-12-24). Nếu khác nhau thì **bản trên trang là bản đúng**.
- `nguon_mo_hinh/script_sinh`: script Python đã dùng để sinh mô hình, chỉ để tham khảo; đường dẫn bên trong là của máy cũ. Thứ tự chạy sau khi đổi hình học: `mk8.sh`, `tabs8.sh`, `tab_tip8.py`, `mk8.sh` lần nữa.

## Yêu cầu đã chốt
- Mỗi cạnh 45–60 cm khi thu gọn, được vươn ra ngoài khi hoạt động; bánh mecanum và động cơ cũ, thêm động cơ bước.
- Khoang 2×2×3 = 12 pallet; pallet rộng 100, sâu 90 mm, dưới 300 g.
- Khung nhôm 2020, chi tiết in PETG-CF (máy Bambu Lab H2S), vòng bi và ray. **Không để nhựa trượt lên nhựa.**
- Trụ nâng trên tay chữ L ngược thò ra trước, quay ở ngoài rồi thụt vào.
- Jetson Orin Nano, D435i trên càng, cảm biến dò line dưới gầm, các bo trong `RobotControl/Hardware`.
- Ảnh người dùng gửi chỉ là mẫu, thiết kế sao cho hợp với robot.

## Trạng thái
- Kích thước thu gọn 508×475 mm (537 tính cả càng), nặng khoảng 16,6 kg.
- Pin: hai khối 4S2P BAK INR21700-45D, mỗi hộp bên hông một khối, thân tối đa 94×52×78 mm kể cả BMS, rút ngang qua cửa hông. Khối phải nuôi động cơ và bo, khối trái nuôi Jetson. **Không nối song song.**
- Bốn động cơ băng tải GA25 nối thẳng trục sau, sát đuôi xe.
- Va chạm, dây điện và 30 phép thử độ bền đạt **trên máy tính**. Chưa có gì được lắp thật.
- Bộ trục bánh thử: `Models/3D_Build/V0.1/bo_truc_banh_thu`, xem `HUONG_DAN.md`.
- Mạch dò line: `RobotControl/Hardware/LineSensor`, chưa thử mạch thật.

## Giới hạn khi vận hành
- Phanh khi lùi, đầy hàng, càng cao chỉ vừa đạt (bắt đầu lật ở 9,9 m/s²; mức cần đạt 9,75): hạ càng trước rồi mới lùi, giới hạn tốc độ lùi.
- Chạy khi tay thò ra: dưới 0,3 m/s.
- Khóa liên động: chỉ quay trụ khi x = 0, càng ≥ 156,5 và tay thò ≥ 122 mm (không tải) hoặc ≥ 132 mm (có tải); càng dưới 45 mm chỉ khi hướng thẳng trước; nâng tối đa 297 mm.

## Việc còn chờ
1. In và ướm bộ trục bánh thử, đo hốc lục giác của bánh thật.
2. Xem số vòng/phút trên nhãn JGA37-520 (nên dùng loại 107–178 vòng/phút, mô-men định mức từ 5 kg·cm).
3. Đo cell và BMS thật trước khi chốt khối pin, đo dòng để chọn cầu chì, theo dõi nhiệt trong hộp.
4. Nhờ người có chuyên môn xem lại phần pin và cơ khí trước khi gia công.

## Không có trong kho này
- Bộ cài và file nén của Hiwonder (khoảng 6 GB): tải lại từ https://drive.google.com/drive/folders/1ITrr0a_EAi3al5hOrIHmCNFlZunjZ0LM, để vào `RobotControl/Docs/Hiwonder/GoogleDrive`.
- Robot cũ (`RoboconBN/CDT`): nằm ngoài dự án này. `Models/Template/Models.lnk` là lối tắt tới đó nên không mở được trên máy khác.
