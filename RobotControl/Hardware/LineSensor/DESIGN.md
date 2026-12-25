# LineSensor — thanh dò line 9 mắt (quang trở + LED trắng)

Mạch 144 × 30 mm, 2 lớp, vi điều khiển STM32F103C8T6 nằm chung. Chân khớp firmware `CDT/LineDetechSensor`, không phải sửa chương trình.

| Khối | Thiết kế |
|---|---|
| Mắt dò | 9 mắt cách nhau 15 mm (tổng 120 mm), hợp vạch 30–50 mm: luôn có 2–4 mắt nằm trên vạch |
| Một mắt | Quang trở GL5516 xuống GND, trở kéo 2.2k lên 3V3 analog, tụ lọc 100 nF. Nền trắng → ADC thấp, vạch đen → ADC cao |
| LED | 9 LED trắng 3528 ở mặt dưới, mỗi LED một trở 330 Ω từ 5 V (khoảng 6 mA), sáng thường trực |
| Nguồn | 5 V vào → AMS1117-3.3 → 3V3; 3V3 analog lọc qua ferrite |
| Giao tiếp | I2C 400 kHz, 2 cổng XH-4P nối song song để móc tiếp 4 thanh |

## Dây nối
Thứ tự chân J1/J2: **1 GND, 2 +5V, 3 SDA, 4 SCL**.

**Chú ý:** cổng I2C2 của bo F4 cùng thứ tự chân nhưng chân 2 là **3V3**. Cắm thẳng thì LED và vi điều khiển thiếu áp, mạch không chạy đúng. Dây từ bo F4 lấy GND, SDA, SCL ở cổng I2C2, còn +5V lấy từ ngõ 5V_HOST của bo nguồn, qua cầu chì 1 A. Bốn thanh tiêu thụ ước tính khoảng 0,4 A, quá sát cầu chì `+5V_IO` 0,5 A dùng chung của bo F4. Khi thử một, hai thanh thì lấy tạm ở chân 2 của một cổng GPIO (`+5V_IO`) được.

Mạch này không có trở kéo lên I2C vì bo F4 đã có 4.7k.

## Địa chỉ I2C
Hàn cầu JP1 (A0), JP2 (A1) là mức 0.

| Địa chỉ | A0 | A1 | Vị trí |
|---|---|---|---|
| 0x10 | hàn | hàn | trước |
| 0x11 | hở | hàn | sau |
| 0x12 | hàn | hở | phải |
| 0x13 | hở | hở | trái |

## Hàn và hiệu chuẩn
1. Hàn mặt trên trước: U2, U1, trở và tụ, thạch anh, nút, cổng XH.
2. Cấp 5 V, đo 3V3, nạp firmware qua J3 (3V3, DIO, CLK, RST, GND).
3. Hàn mặt dưới: LED trắng (vạch dấu là cực âm), rồi quang trở. Quang trở áp sát mạch và cao đều nhau.
4. Đặt cả 9 mắt trên nền trắng, nhấn SANG. Đặt cả 9 mắt trên vạch đen, nhấn TOI. LED chớp 3 lần nhanh là đã lưu.
5. Đọc ADC thô (thanh ghi 0x10). Trở 2.2k chỉ là **giá trị ước tính**, nên hàn thử một mạch trước rồi chỉnh:
   - Cả hai mức đều thấp: tăng trở kéo lên (4.7k, 10k).
   - Cả hai mức đều cao: giảm trở kéo lên (1k).

## Giới hạn cần biết
- **Quang trở chậm**, cỡ vài chục mili giây. Ở 1 m/s, robot đi khoảng 30 mm trong 30 ms, nên vị trí vạch bị trễ. Chạy nhanh thì đổi sang phototransistor 3 mm vỏ trong (không dùng loại vỏ đen): cùng hai lỗ hàn, chân C vào chân 1, chân E vào chân 2, chỉ chỉnh lại trở kéo lên.
- **Ánh sáng ngoài:** quang trở không phân biệt được LED với đèn phòng. Nên in vách che quanh hàng mắt và hiệu chuẩn lại khi đổi chỗ.

## Đặt mạch
Gửi `LineSensor_Gerber.zip`: 2 lớp, 144 × 30 mm, dày 1.6 mm, đồng 1 oz. Dây và khe nhỏ nhất 0.2 mm, lỗ nhỏ nhất 0.35 mm. Mạch chưa được làm thử; nhờ người có chuyên môn xem lại trước khi đặt.

## Sinh lại
`cd ../tools && python line_board.py` ghi đè schematic. PCB: `line_pcb.py` lần lượt với `place`, `finish`, `stitch`, `islands`, `silk`, chạy bằng Python của KiCad 10. **Các lệnh này ghi đè chỉnh sửa tay.**
