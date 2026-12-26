# Bộ trục bánh thử (1 bánh)

Kích thước lỗ bánh lấy từ file CAD của bánh mecanum 97 x 48 mm, chưa đo trên bánh thật. In và ướm bản nhựa trước, vừa rồi mới gia công kim loại.

## 1. In thử (`1_in_thu`)

- Mở `bo_truc_banh_in_thu.3mf` bằng Bambu Studio, chọn máy H2S và nhựa PETG-CF. Cả 3 chi tiết nằm trên một bàn, không cần support, khoảng 30 g nhựa.
- Ba file STL là từng chi tiết riêng, đã đặt đúng mặt xuống bàn in.
- Bản in đã nới khe so với bản kim loại: lục giác 11,9; ngõng ổ bi 16,8; lỗ động cơ 6,3; lỗ ổ bi 26,2; rãnh phe 16,0; lỗ vít M3 2,6 mm.
- **Chỉ để ướm. Không lắp lên robot để chạy.**

Cần kiểm tra:

| Chỗ ướm | Thiết kế đang dùng |
|---|---|
| Lục giác trên trục vào hốc bánh | rộng 12 mm (hai cạnh song song), sâu 4,9 mm |
| Vai trục tì sát đáy bánh, không kênh | vai Ø19 mm |
| Khoảng trống quanh hốc, phía động cơ | rộng ít nhất Ø42 mm, sâu ít nhất 10 mm |
| Vít M3x25 từ mặt ngoài bánh bắt vào trục | ăn ren khoảng 8 mm |
| Trục động cơ vào trục bánh | trục Ø6 mm, dài 21,5 mm tính từ mặt bích |
| Ba lỗ vít động cơ trên tấm gá | lỗ Ø4,5 mm cho vít M3 |
| Bánh quay tự do, không cọ vào gối | |

Tấm gá in thử là bản cũ, chỉ dùng để ướm động cơ và gối ổ bi; đừng lấy theo lỗ bắt khung của nó.

## 2. Gia công (`2_gia_cong`), chỉ đặt sau khi ướm vừa

File STEP không chứa dung sai, hãy gửi kèm bảng này. Đơn vị mm.

| File | Vật liệu | Dung sai và ren |
|---|---|---|
| `truc_banh_thep.step` | Thép C45 | Ngõng Ø17 **j6** (cả hai đoạn, đồng tâm với lỗ Ø6); lỗ Ø6 **H7**; lục giác 12 **h9**; rãnh phe Ø16,2 rộng 1,1 (DIN 471, cỡ 17); lỗ Ø2,5 taro **M3** sâu 10; lỗ ngang Ø3,3 taro **M4** |
| `goi_o_bi_nhom.step` | Nhôm 6061-T6 | Hai lỗ Ø26 **H7**, đồng tâm trong 0,03 |
| `tam_ga_truoc_inox304_4mm.dxf` / `.step` (hai bánh trước) | Inox 304 dày 4 | Cắt laser hoặc tia nước, khoan lại lỗ nếu cần. Lỗ bắt khung chỉ đúng với bánh 97 mm |
| `tam_ga_sau_inox304_4mm.dxf` / `.step` (hai bánh sau) | Inox 304 dày 4 | Như trên |

Mua kèm cho 1 bánh: 2 ổ bi 6803-2RS (17x26x5), 1 phe ngoài DIN 471 17x1, 4 vít M4x16 và đai ốc tự hãm, 1 vít hãm M4x5, 1 vít M3x25.

Làm một bộ kim loại, lắp chạy thử được rồi mới làm ba bộ còn lại. Nhờ người có chuyên môn xem lại trước khi gia công.
