# Bộ trục bánh thử (không cần CNC)

Trục bánh là khớp đồng lục giác 12 mm bán sẵn, quay trên hai vòng bi 6901. Gối là bích inox cắt laser hàn với khúc ống inox, bên trong lót nhựa in.

Số đo khớp đồng lấy từ ảnh của nơi bán, số đo bánh lấy từ file CAD. **Đo hàng thật trước khi cắt và in.**

## 1. Mua và đo

Cho 1 bánh:

- 1 khớp đồng lục giác 12 mm, lỗ 6 mm, dài 30 mm
- 2 vòng bi 6901-2RS (12x24x6)
- 1 đoạn ống inox hoặc đồng ngoài 12, trong 11 mm, dài 14,6 mm
- 1 đoạn ống inox 304 phi 31,8 dày 2 mm, dài 27 mm
- 2 vít M3x4 đầu trụ, 1 vít M4x25 đầu trụ, 4 vít M4x16 và đai ốc tự hãm
- Vòng chêm 12x18 dày 0,1 và 0,2 mm, keo Loctite 638

| Chỗ đo | Thiết kế đang dùng | Nếu lệch |
|---|---|---|
| Thân tròn khớp đồng | Ø11 mm, dài 24 mm | Quá 0,1 mm thì đổi ống lót |
| Tâm vít M3 tới đầu khớp | 5,6 mm | Quá 0,3 mm thì báo lại để dời lỗ và vòng chặn |
| Đầu lục giác | rộng 12 mm (hai cạnh song song), dài 6 mm | Quá 0,2 mm thì sửa mô hình |
| Hốc lục giác của bánh | rộng 12 mm, sâu 4,9 mm | Khớp phải lọt hết, không lắc |
| Lỗ trong ống inox, đo sau khi hàn | 27,8 mm | Chọn file lót khác |
| Trục động cơ | Ø6 mm, dài 21,5 mm tính từ mặt bích | |

## 2. In (`1_in`), nhựa PETG-CF, in đặc

- `lot_goi_ong_27.4.stl` tới `28.0`: chọn file theo lỗ trong của ống thật. Đứng trục lên, bật giá đỡ trong lỗ cho gờ giữa. Lót phải lọt vừa tay vào ống, vòng bi ấn vào phải khít.
- `vong_chan.stl`: vòng mỏng 1 mm, chỉ chạm vòng trong của vòng bi.
- Cả hai chỉ chịu ép. Đừng in cả cái gối bằng nhựa: tính thử thì lớp in ở chân gối bị tách.

## 3. Gia công (`2_gia_cong`)

| File | Vật liệu | Ghi chú |
|---|---|---|
| `goi_banh_inox304_4mm/bich_goi_4mm_SL4.dxf` | Inox 304 dày 4 | Cắt laser, 4 tấm cho cả robot. Lỗ Ø32 cho ống 31,8, hở ở mép dưới |
| `goi_banh_inox304_4mm/goi_banh_da_han.step` | | Hình gối sau khi hàn, để thợ hàn đối chiếu |
| `tam_ga_inox304_2mm/*.dxf` | Inox 304 dày 2 | Cắt laser phẳng rồi hàn, số lượng `SL` trong tên file là cho **cả robot**. Lỗ bắt khung chỉ đúng với bánh 97 mm |
| `tam_ga_inox304_2mm/ga_truoc_da_han.step`, `ga_sau_da_han.step` | | Hình sau khi hàn |

### Làm gối bánh

1. Cưa ống dài 27 mm, hai đầu vuông góc, dũa sạch ba via.
2. Luồn ống qua lỗ bích, một đầu ngang mặt sau bích. Kê ê ke cho ống vuông góc với bích, lệch không quá 0,2 mm ở đầu ống.
3. Hàn TIG ở phía ống nhô ra, đính bốn điểm rồi hàn từng đoạn ngắn. Mặt sau bích để phẳng. Phần ống lộ dưới mép bích không hàn.
4. Khoan xuyên ống mũi 6,5 mm, tâm cách mặt sau bích 8,6 mm, theo hướng lên xuống của robot.
5. Đo lỗ trong ống rồi mới in lót.

### Lắp trục

1. Dán lót vào ống bằng Loctite 638, mép ngoài lót ngang mép ống. Ấn hai vòng bi vào từ hai phía.
2. Dán ống lót 12 x 11 lên thân khớp, sát đầu lục giác, để keo khô.
3. Luồn khớp từ phía bánh, lồng vòng chặn ở phía trong, vặn hai vít M3x4 qua hai lỗ trên ống.
4. Bắt gối vào tấm gá, luồn trục động cơ vào khớp, siết vít nằm trên mặt vát trước. Đầu vít phải chặn được vòng chặn; còn rơ dọc trục thì thêm vòng chêm.
5. Lắp bánh, siết vít M4x25. Bánh phải quay trơn, không cọ vào gối (khe thiết kế 1,1 mm).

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
- Không dùng các file tấm gá dày 4 mm, trục thép và gối nhôm của bản trước.

Làm một bộ, lắp chạy thử được rồi mới làm ba bộ còn lại. Nhờ người có chuyên môn xem lại trước khi gia công.
