# Bộ trục bánh thử (không cần CNC)

Trục bánh là khớp đồng lục giác 12 mm bán sẵn, quay trên hai vòng bi 6901. Gối là một khối in PETG-CF, ấn thẳng vòng bi vào.

Số đo khớp đồng lấy từ ảnh của nơi bán, số đo bánh lấy từ file CAD. **Đo hàng thật trước khi cắt và in.**

## 1. Mua và đo

Cho 1 bánh:

- 1 khớp đồng lục giác 12 mm, lỗ 6 mm, dài 30 mm
- 2 vòng bi 6901-2RS (12x24x6)
- 1 đoạn ống inox hoặc đồng ngoài 12, trong 11 mm, dài 14,6 mm
- 2 vít M3x4 đầu trụ, 1 vít M4x25 đầu trụ để giữ bánh
- Bắt gối: 4 vít M4x25 đầu nấm, 4 long đen rộng M4 12 x 1, 4 đai ốc M4 tự hãm; 2 vít M4x20 đầu nấm, 2 long đen M4 9 x 0,8
- Vòng chêm 12x18 dày 0,1 và 0,2 mm, keo Loctite 638

| Chỗ đo | Thiết kế đang dùng | Nếu lệch |
|---|---|---|
| Thân tròn khớp đồng | Ø11 mm, dài 24 mm | Quá 0,1 mm thì đổi ống lót |
| Tâm vít M3 tới đầu khớp | 5,6 mm | Quá 0,3 mm thì báo lại để dời lỗ và vòng chặn |
| Đầu lục giác | rộng 12 mm (hai cạnh song song), dài 6 mm | Quá 0,2 mm thì sửa mô hình |
| Hốc lục giác của bánh | rộng 12 mm, sâu 4,9 mm | Khớp phải lọt hết, không lắc |
| Vòng ngoài ổ 6901 | Ø24 mm | Chọn cỡ lỗ bằng khối thử |
| Trục động cơ | Ø6 mm, dài 21,5 mm tính từ mặt bích | |

## 2. In (`1_in`), nhựa PETG-CF, in đặc

- `khoi_thu_lo_o_bi.stl`: in trước. Ba lỗ 23,9 / 24,0 / 24,1 mm, đánh dấu bằng một, hai, ba khía. Chọn lỗ mà vòng bi ấn tay chặt vào được, không lỏng.
- `goi_banh_lo_23.9 / 24.0 / 24.1_SL4.stl`: chọn một cỡ theo khối thử, in 4 cái cho cả robot. **Giữ nguyên hướng đặt trong file**: đứng trên một cạnh bên, trục lỗ nằm ngang. In 8 lớp thành, đặc 100 %, bật giá đỡ và vành bám. Nhựa phải sấy khô.
- **Đừng xoay cho mặt đáy lớn nằm xuống bàn** dù trông dễ in hơn: tính ra chân gối bị tách lớp.
- `vong_chan.stl`: vòng mỏng 1 mm, chỉ chạm vòng trong của vòng bi.
- Gỡ giá đỡ, cạo phẳng hai mặt gờ giữa, soi kỹ quanh lỗ ổ bi và hốc vít. Thấy nứt hay hở lớp thì bỏ.

## 3. Gia công (`2_gia_cong`)

| File | Vật liệu | Ghi chú |
|---|---|---|
| `tam_ga_inox304_2mm/*.dxf` | Inox 304 dày 2 | Cắt laser phẳng rồi hàn, số lượng `SL` trong tên file là cho **cả robot**. Lỗ bắt khung chỉ đúng với bánh 97 mm |
| `tam_ga_inox304_2mm/ga_truoc_da_han.step`, `ga_sau_da_han.step` | | Hình sau khi hàn |

### Lắp trục

1. Ấn hai vòng bi vào gối từ hai phía, tì vào vòng ngoài. Không cần keo; đừng để Loctite dính vào nhựa.
2. Dán ống lót 12 x 11 lên thân khớp, sát đầu lục giác, để keo khô.
3. Luồn khớp từ phía bánh, lồng vòng chặn ở phía trong, vặn hai vít M3x4 qua hai lỗ ngang ở hai bên gối.
4. Treo động cơ lên tấm gá trước, ba vít M3 mới vặn vừa chạm: gối sẽ che lên ba vít này. Luồn trục động cơ vào khớp, úp gối vào tấm gá. Vặn hai vít giữa M4x20 vào ren của tấm (đầu vít **không được thò quá mặt sau tấm**, động cơ chỉ cách 1,5 mm), rồi bốn vít ngoài M4x25 với long đen 12 mm và đai ốc. Siết chéo, khoảng 1,2 Nm.
5. Siết vít M3 nằm trên mặt vát trục trước, rồi vít còn lại. Đầu vít phải chặn được vòng chặn; còn rơ dọc trục thì thêm vòng chêm. Sau cùng đưa lục giác 2,5 qua ba lỗ nhỏ trên gối, siết ba vít động cơ tới khi cao su hơi ép.
6. Lắp bánh, siết vít M4x25. Bánh phải quay trơn, không cọ vào gối (khe thiết kế 1,1 mm).
7. Nhựa lún dần nên siết lại sáu vít sau vài giờ chạy đầu, rồi kiểm tra định kỳ. Thấy gối nứt hoặc bánh lắc thì dừng dùng.

### Hàn tấm gá bánh

| Cụm | Số cụm | Mỗi cụm gồm |
|---|---|---|
| Gá trước | 2, **đối xứng nhau** | 1 `tam_truoc`, 1 `tai_tren_truoc`, 1 `ke_dai` (phía mũi xe), 1 `vach_truoc` (phía đuôi xe), 1 `bich_truoc` ở đầu vách |
| Gá sau | 2, giống nhau | 1 `tam_sau`, 1 `tai_tren_sau`, 2 `ke_dai` |

- Bắt tấm và tai lên một đoạn nhôm 2020 thừa làm dưỡng rồi mới đính, để hai mặt ôm sát góc thanh nhôm.
- Góc tai với tấm chỉ hàn phía dưới; phía trên áp vào nhôm nên phải phẳng. Ke và vách hàn hết hai cạnh, mối hàn ở mặt ngoài, hàn từng đoạn ngắn so le cho đỡ vênh.
- Bích của tấm trước hàn sau cùng, song song với tấm và cách mặt trong tấm 19,5 mm. Khi lắp còn hở khoảng 0,5 mm tới má hông, chêm bằng long đen lá.
- Hàn xong mặt áp gối ổ bi phải phẳng, hở quá 0,2 mm thì nắn lại.
- Taro M4 hai lỗ Ø3,3 dưới lỗ trục, cho hai vít giữa của gối.
- Vị trí lỗ bắt gối đã đổi: **không dùng tấm cắt theo file cũ**.
- `pad_L_goc_sau` không cần hàn, bắt bằng vít M5x8 có long đen ở hai góc sau.
- Không dùng các file tấm gá dày 4 mm, trục thép và gối nhôm của bản trước.

Làm một bộ, lắp chạy thử được rồi mới làm ba bộ còn lại. Nhờ người có chuyên môn xem lại trước khi gia công.
