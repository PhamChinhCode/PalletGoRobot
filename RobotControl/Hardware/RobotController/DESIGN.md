# RobotController — tài liệu thiết kế (schematic V1.0)

Thiết kế trong **KiCad 10**, một sheet A1 duy nhất. Mỗi khối nằm trong một ô nét đứt. Trong một khối, linh kiện nối bằng dây; giữa các khối, tín hiệu nối bằng **global label**. Các đường nguồn (VIN, VM, +5V_HOST, +5V, +5V_SERVO, +3V3, VDDA, GND) dùng power symbol.
Tham khảo: Hiwonder ROS Robot Controller V1.1/V1.2. Khác biệt: IMU là **ICM-42605 (SPI)**, driver động cơ là **DRV8871**, và gán chân đã được tối ưu lại (không giữ tương thích firmware Hiwonder).

| File | Nội dung |
|---|---|
| `RobotController.kicad_sch` | Schematic (sinh bởi `../tools/design.py`) |
| `RobotController.pdf` | Bản in schematic |
| `RobotController_BOM.csv` | BOM xuất từ schematic |
| `RobotController.kicad_sym` | Symbol riêng: ICM-42605, USBLC6-2SC6 (khai báo chân 1-6, 3-4 nối trong) |
| `RobotController.pretty/` | Footprint DFN-8 3x3 của AONR21357 (chép từ MiniPID_Manual) |

## Các khối

| # | Khối | Linh kiện chính |
|---|---|---|
| 1 | Nguồn vào, chống ngược cực, công tắc | XT30, AONR21357 ×3 (Q1 chống ngược, Q2+SW1 công tắc chính, Q3+SW2 công tắc motor), SMAJ18A, đo VIN/VM |
| 2 | Buck 5 V/5 A cho máy tính | TPS54560B, 5.6 µH, B540C, đầu ra USB-C (Rp 10k) |
| 3 | Buck 5 V/3 A logic + LDO 3.3 V | LMR51430, AMS1117-3.3 |
| 4 | Buck 5 V/3 A cho servo | LMR51430 (+5V_SERVO) |
| 5 | MCU | STM32F407VET6, HSE 8 MHz, VCAP 2×2.2 µF, lọc VDDA bằng ferrite |
| 6 | SWD / RESET / BOOT | Header SWD 1×5, nút RESET, nút BOOT0, BOOT1 kéo xuống |
| 7 | USB device (FS) | USB-C → PA11/PA12 (CDC + DFU), USBLC6, VBUS→B5819W→+5V |
| 8 | USB-UART | CH9102F → USART1, USB-C, USBLC6 |
| 9 | USB host | USB-A → PB14/PB15 (OTG_HS FS PHY), polyfuse 500 mA |
| 10–13 | Motor 1–4 | DRV8871 + RILIM 22k (I_trip ≈ 2.9 A) + PH2.0-6P, encoder kéo lên 10k / nối tiếp 1k / tụ 1 nF (theo MiniPID) |
| 14 | IMU | ICM-42605 qua SPI1, nguồn lọc ferrite |
| 15 | CAN | SN65HVD230, 120 Ω qua solder jumper |
| 16 | Servo | 4 servo PWM (+5V_SERVO), 2 cổng servo bus (VIN, USART3 single-wire), JP2 chọn servo bus / UART3 |
| 17 | SBUS + Bluetooth | MMBT3904 đảo mức SBUS → JP3 → USART2_RX (PD6), socket HC-08 → UART5 |
| 18 | Mở rộng | I2C XH-4P (kéo lên 4.7k), UART2 / UART3 / UART4 XH-4P, SPI2 XH-6P, header GPIO 2×8 |
| 19 | Giao diện | LCD ST7735 (SPI2), 2 nút, LED, còi 5 V (AO3400A) |
| 20 | Lỗ bắt vít | 4 × M3 |

## Gán chân STM32F407VET6 (tối ưu theo chức năng)

| Chức năng | Chân | Ngoại vi |
|---|---|---|
| Motor 1 IN1/IN2 | PE9 / PE11 | TIM1 CH1/CH2 |
| Motor 2 IN1/IN2 | PE13 / PE14 | TIM1 CH3/CH4 |
| Motor 3 IN1/IN2 | PC6 / PC7 | TIM8 CH1/CH2 |
| Motor 4 IN1/IN2 | PC8 / PC9 | TIM8 CH3/CH4 |
| Encoder 1 A/B | PA0 / PA1 | TIM5 (32-bit) |
| Encoder 2 A/B | PA15 / PB3 | TIM2 (32-bit) |
| Encoder 3 A/B | PB4 / PB5 | TIM3 |
| Encoder 4 A/B | PB6 / PB7 | TIM4 |
| Servo PWM 1–4 | PE5, PE6, PB8, PB9 | TIM9 CH1/CH2, TIM10, TIM11 (PWM phần cứng) |
| Servo bus / UART3 | PD8 TX (qua JP2), PD9 RX | USART3: single-wire servo bus hoặc UART3 thường |
| USB device | PA11 / PA12 | OTG_FS (CDC, DFU) |
| USB host | PB14 / PB15 | OTG_HS dùng PHY FS nội |
| Debug UART | PA9 / PA10 | USART1 (bootloader ROM) |
| Bluetooth | PC12 TX / PD2 RX | UART5 |
| SBUS / UART2 | PD6 RX (qua JP3), PD5 TX | USART2: SBUS hoặc UART2 thường |
| UART4 | PC10 TX / PC11 RX | UART4 |
| CAN | PD0 / PD1 | CAN1 RX/TX |
| IMU | PA5 SCK, PA6 MISO, PA7 MOSI, PA4 CS, PC4 INT1, PC5 INT2 | SPI1 |
| LCD | PB13 SCK, PC3 MOSI, PD12 CS, PD13 DC, PD14 RES, PD15 BLK | SPI2 |
| Đầu nối SPI2 | PB13 SCK, PC3 MOSI, PC2 MISO, PB12 CS | SPI2 (chung bus với LCD) |
| I2C mở rộng | PB10 / PB11 | I2C2 |
| Nút / LED / còi | PE0, PE1 / PE10 / PA8 | GPIO |
| Đo áp | PC0 VIN_SENSE, PC1 VM_SENSE | ADC123_IN10/IN11 |
| GPIO header 2×8 | PA2, PA3, PB0, PB1, PD3, PD4, PD10, PD11, PE7, PE8, PE12, PC12 | PA2/PA3/PB0/PB1 có ADC; PC12 nối chung BLE_TX |
| SWD | PA13 / PA14 (+ NRST) | |
| Không dùng | PC13–PC15, PD7, PE2–PE4, PE15 | đánh dấu NC |

## Cổng UART và jumper chọn chức năng

STM32F407 không đảo mức RX bằng phần mềm được (USART thế hệ cũ không có bit RXINV), nên SBUS vẫn cần mạch đảo MMBT3904.
UART nào gắn mạch chức năng thì có một **jumper hàn 3 pad** (mặc định nối 1-2 = mạch chức năng). Muốn dùng làm UART thường: **cắt cầu 1-2, hàn 2-3**, chân MCU đi thẳng ra đầu nối UART riêng.

| UART | Chân | Jumper | Mặc định (1-2) | Hàn 2-3 | Đầu nối |
|---|---|---|---|---|---|
| USART1 | PA9 / PA10 | — | CH9102F (USB debug/nạp) | — | USB-C |
| USART2 | PD5 TX / PD6 RX | JP3 (trên PD6) | SBUS qua mạch đảo | UART2 thường | UART2 XH-4P |
| USART3 | PD8 TX / PD9 RX | JP2 (trên PD8) | Servo bus single-wire | UART3 thường | UART3 XH-4P |
| UART4 | PC10 TX / PC11 RX | — | — | — | UART4 XH-4P |
| UART5 | PC12 TX / PD2 RX | — | — | — | Socket BLE HC-08 (dùng được như cổng UART) |

- Tối đa **4 UART ra ngoài cùng lúc** (UART2, UART3, UART4, UART5) cộng USART1 qua USB, trong khi I2C2 và SPI2 vẫn dùng song song.
- Chân TX của UART2 (PD5) và RX của UART3 (PD9) nối thẳng ra đầu nối, vì SBUS chỉ dùng RX và servo bus chỉ dùng TX.
- Điện trở kéo lên 5 V của servo bus nằm phía pad 1 của JP2, nên khi chuyển sang UART3 thì đầu nối UART3 không bị kéo lên 5 V.
- Đầu nối I2C vẫn có thể cấu hình thành USART3 (PB10 TX chân 4, PB11 RX chân 3) nếu cần.

Thứ tự chân đầu nối XH-4P: **1 GND, 2 VCC, 3 RX, 4 TX** (RX/TX nhìn từ MCU, logic 3.3 V). Đầu nối UART cấp +5V; I2C cấp +3V3.
Đầu nối SPI2 XH-6P: **1 GND, 2 +3V3, 3 MISO, 4 MOSI, 5 SCK, 6 CS**. Dùng chung bus với LCD (CS riêng), nên firmware phải chia thời gian truy cập bus.

## Cây nguồn

```
XT30 (7–18 V) → Q1 (chống ngược) → TVS → Q2/SW1 → VIN ─┬→ Q3/SW2 → VM → DRV8871 ×4
                                                      ├→ TPS54560B → +5V_HOST (5 A, USB-C)
                                                      ├→ LMR51430 → +5V (3 A) → AMS1117 → +3V3 → ferrite → VDDA / IMU
                                                      ├→ LMR51430 → +5V_SERVO (3 A) → servo PWM
                                                      └→ servo bus (VIN)
USB device VBUS → B5819W → +5V (cấp logic khi chỉ cắm USB)
```

## Kiểm tra đã chạy

- **ERC (kicad-cli): 0 vi phạm.**
- **Netlist:** so từng chân với ý đồ trong `design.py`: khớp 100%, không chân nào bị bỏ sót.
- **Hình học:** không có dây cắt nhau, không có dây xuyên symbol, không có chữ/nhãn chồng nhau (`tools/check.py`).

## Cần kiểm tra lại trước khi làm PCB

1. **Bù TPS54560B** (Rc 16.9k, Cc 4.7 nF, Cp 47 pF) và cuộn cảm 5.6 µH: tính lại bằng TI WEBENCH theo dải VIN thực tế.
2. **AONR21357:** cả ba FET (chống ngược, công tắc chính, công tắc motor) mang toàn bộ dòng 4 motor. Kiểm tra lại dòng định mức và R_DS(on) so với dòng đỉnh (4 × 2.9 A). Nếu không đủ, đổi sang P-FET lớn hơn.
3. **Servo bus** lấy nguồn VIN như Hiwonder. Servo bus 6–8.4 V sẽ hỏng nếu dùng pin 3S/4S, khi đó cần thêm một buck riêng.
4. **Thứ tự chân đầu nối:** motor PH2.0-6P theo MiniPID (1 M+, 2 GND, 3 A, 4 B, 5 3V3, 6 M-). Cổng servo bus: 1 SIG, 2 VIN, 3 GND. Đối chiếu với dây động cơ/servo thực tế.
5. **Nạp firmware:** không có mạch tự động nạp DTR/RTS. Nạp qua SWD, qua USB DFU (giữ BOOT0 + nhấn RESET), hoặc qua UART1.
6. **LCSC:** chỉ điền mã LCSC cho linh kiện đã dùng trong MiniPID / PID-G4 (70 linh kiện còn trống). Bổ sung trước khi đặt hàng JLCPCB.

## Sinh lại schematic

```
cd ../tools
python make_lib.py ../RobotController/RobotController.kicad_sym
python design.py      # ghi .kicad_sch, kiểm tra hình học + netlist
```
Lưu ý: chạy `design.py` sẽ **ghi đè** mọi chỉnh sửa tay trên `RobotController.kicad_sch`. Nếu bắt đầu sửa trong KiCad thì không chạy lại script nữa.
