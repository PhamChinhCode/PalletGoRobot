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

Tấm gá và gối in thử là bản cũ (tấm 4 mm, bích gối 4 mm; bản kim loại là 2 mm và 6 mm, tổng vẫn 8 mm; hai lỗ M4 trên của bản kim loại thấp hơn 1 mm), chỉ dùng để ướm động cơ, trục và ổ bi; đừng lấy theo lỗ bắt khung của nó.

## 2. Gia công (`2_gia_cong`), chỉ đặt sau khi ướm vừa

File STEP không chứa dung sai, hãy gửi kèm bảng này. Đơn vị mm.

| File | Vật liệu | Dung sai và ren |
|---|---|---|
| `truc_banh_thep.step` | Thép C45 | Ngõng Ø17 **j6** (cả hai đoạn, đồng tâm với lỗ Ø6); lỗ Ø6 **H7**; lục giác 12 **h9**; rãnh phe Ø16,2 rộng 1,1 (DIN 471, cỡ 17); lỗ Ø2,5 taro **M3** sâu 10; lỗ ngang Ø3,3 taro **M4** |
| `goi_o_bi_nhom.step` | Nhôm 6061-T6 | Hai lỗ Ø26 **H7**, đồng tâm trong 0,03 |
| `tam_ga_inox304_2mm/*.dxf` | Inox 304 dày 2 | Cắt laser phẳng rồi hàn, số lượng `SL` trong tên file là cho **cả robot**. Lỗ bắt khung chỉ đúng với bánh 97 mm |
| `tam_ga_inox304_2mm/ga_truoc_da_han.step`, `ga_sau_da_han.step` | | Hình sau khi hàn, để thợ hàn đối chiếu |

### Hàn tấm gá bánh

| Cụm | Số cụm | Mỗi cụm gồm |
|---|---|---|
| Gá trước | 2, **đối xứng nhau** | 1 `tam_truoc`, 1 `tai_tren_truoc`, 1 `ke_dai` (phía mũi xe), 1 `vach_truoc` (phía đuôi xe), 1 `bich_truoc` ở đầu vách |
| Gá sau | 2, giống nhau | 1 `tam_sau`, 1 `tai_tren_sau`, 2 `ke_dai` |

- Bắt tấm và tai lên một đoạn nhôm 2020 thừa làm dưỡng rồi mới đính, để hai mặt ôm sát góc thanh nhôm.
- Góc tai với tấm chỉ hàn phía dưới; phía trên áp vào nhôm nên phải phẳng. Ke và vách hàn hết hai cạnh, mối hàn ở mặt ngoài, hàn từng đoạn ngắn so le cho đỡ vênh.
- Bích của tấm trước hàn sau cùng, song song với tấm và cách mặt trong tấm 19,5 mm. Khi lắp còn hở khoảng 0,5 mm tới má hông, chêm bằng long đen lá.
- Hàn xong mặt áp gối ổ bi phải phẳng, hở quá 0,2 mm thì nắn lại.
- `pad_L_goc_sau` không cần hàn, bắt bằng vít M5x8 có long đen ở hai góc sau.
- Không dùng các file tấm gá dày 4 mm của bản trước: gối ổ bi mới dày hơn, lắp lẫn thì bánh sẽ lệch 2 mm.

Mua kèm cho 1 bánh: 2 ổ bi 6803-2RS (17x26x5), 1 phe ngoài DIN 471 17x1, 4 vít M4x16 và đai ốc tự hãm, 1 vít hãm M4x5, 1 vít M3x25.

Làm một bộ kim loại, lắp chạy thử được rồi mới làm ba bộ còn lại. Nhờ người có chuyên môn xem lại trước khi gia công.
