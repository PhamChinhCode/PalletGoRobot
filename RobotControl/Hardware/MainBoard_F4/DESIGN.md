# MainBoard_F4 — bo điều khiển chính STM32F407VET6 (V2.0)

Kiến trúc tổng thể, gán chân và các giao tiếp: [../SYSTEM_ARCHITECTURE.md](../SYSTEM_ARCHITECTURE.md).

| # | Khối |
|---|---|
| 1 | Nguồn vào F4 (pin 2S–6S, ≤ 25.2 V): VIN_PMU (header 2×4) hoặc XH-2P độc lập, polyfuse 2 A/33 V, P-FET HD304P140S chống ngược, TVS SMAJ26A, đo VIN 82k/10k (PC0) |
| 2 | Buck TPS54560B 5 V/5 A (giống 5V_HOST bo nguồn) + OR-ing 2×B5819W (`+5V` / `VBUS_USB`) → buck LMR51606 3.3 V (chống back-feed USB về VIN) + 2 × polyfuse 500 mA (`+5V_IO`, `+3V3_IO`) bảo vệ ngắn mạch cổng ngoài |
| 3 | STM32F407VET6 (HSE 16 MHz) |
| 4 | SWD / RESET / BOOT |
| 5–7 | USB device (`VBUS_USB` → OR-ing 3.3 V, không nạp ngược `+5V`), CH9102F (USART1), USB host |
| 8 | IMU ICM-42605 (SPI1) |
| 9 | CAN SN65HVD230 + SRV05-4 ESD + XH-3P (bus CAN riêng của robot) |
| 10 | 4 servo PWM + 2 servo bus, nguồn riêng KF128 VSERVO / VSBUS, GND_SERVO qua NT1 |
| 11 | SBUS (`+5V_IO`, SRV05-4 ESD, JP3, mạch đảo AO3400A cổng qua 1k) + BLE HC-08 (UART5) |
| 12 | Mở rộng: I2C2 (`+3V3_IO`), UART2/3/4 (`+5V_IO`), SPI2 (`+3V3_IO`) + 2 × SRV05-4 ESD |
| 13 | LCD, nút, LED (LED_SYS và LED 3V3 dùng LED đỏ KT-0603R), còi thụ động MLT-8530 SMD (PC9 TIM8_CH4) |
| 14 | MiniPID: 2 × PicoBlade UART (USART6) + 2 × PicoBlade I2C (I2C1). MiniPID dùng trong hệ này không lắp R11/R12 |
| 15 | Header 2×4 nối bo nguồn: chỉ I2C1 + PMU_INT (PC8) |
| 16 | Lỗ bắt vít |
| 17 | SPI flash W25Q128JV 16 MB trên SPI3 (PB3/PB4/PB5, CS PA15) |
| 18 | 2 cổng encoder / động cơ bước XH-4P (TIM1 PE9/PE11, TIM5 PA0/PA1), VCC chọn `+3V3_IO`/`+5V_IO` bằng jumper + SRV05-4 ESD |
| 19 | 4 cổng công tắc hành trình XH-4P (`+3V3_IO`, 8 ngắt EXTI riêng) + 2 × SRV05-4 ESD |
| 20 | 3 cổng analog (`+3V3_IO`, 5 kênh ADC; AIN1/AIN2 có jumper để làm STEP3/STEP4) + 2 × SRV05-4 ESD + 4 cổng GPIO XH-4P (`+5V_IO`) |

Khổ giấy A0. Thứ tự chân mọi cổng XH-4P: 1 GND, 2 VCC, 3 tín hiệu A, 4 tín hiệu B.

## PCB (2 lớp, 1 oz đồng)
- Đã tách 20 khối chức năng thành từng khung riêng trên `MainBoard_F4.kicad_pcb` (238 footprint, 0 lỗi courtyard overlap, 0 sai lệch net), kèm Netclass theo chuẩn IPC-2152 trong `MainBoard_F4.kicad_pro` và ảnh xem trước tại `../pcb_review/`.
- Sinh lại schematic: `cd ../tools && python f4_board.py`. Lệnh này ghi đè `MainBoard_F4.kicad_sch`.
- Sinh lại PCB tách khối: `"C:\Program Files\KiCad\10.0\bin\python.exe" ../tools/pcb_blocks.py`.
