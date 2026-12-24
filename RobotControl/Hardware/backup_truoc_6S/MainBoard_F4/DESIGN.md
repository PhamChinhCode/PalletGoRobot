# MainBoard_F4 — bo điều khiển chính STM32F407VET6 (V2.0)

Kiến trúc tổng thể, gán chân và các giao tiếp: [../SYSTEM_ARCHITECTURE.md](../SYSTEM_ARCHITECTURE.md).

| # | Khối |
|---|---|
| 1 | Nguồn vào F4: VIN_PMU (header 2×4) hoặc XH-2P độc lập, polyfuse 2 A, P-FET chống ngược, TVS, đo VIN (PC0) |
| 2 | Buck TPS54560B 5 V/5 A (giống 5V_HOST bo nguồn) + buck LMR51606 3.3 V từ +5V |
| 3 | STM32F407VET6 |
| 4 | SWD / RESET / BOOT |
| 5–7 | USB device (CDC/DFU), CH9102F (USART1), USB host |
| 8 | IMU ICM-42605 (SPI1) |
| 9 | CAN SN65HVD230 + XH-3P (bus CAN riêng của robot) |
| 10 | 4 servo PWM + 2 servo bus, nguồn riêng KF128 VSERVO / VSBUS, GND_SERVO qua NT1 |
| 11 | SBUS (JP3, mạch đảo AO3400A cổng qua 1k) + BLE HC-08 (UART5) |
| 12 | Mở rộng: I2C2, UART2/3/4, SPI2 |
| 13 | LCD, nút, LED (LED_SYS và LED 3V3 dùng LED đỏ KT-0603R), còi thụ động MLT-8530 SMD (PC9 TIM8_CH4) |
| 14 | MiniPID: 2 × PicoBlade UART (USART6) + 2 × PicoBlade I2C (I2C1). MiniPID dùng trong hệ này không lắp R11/R12 |
| 15 | Header 2×4 nối bo nguồn: chỉ I2C1 + PMU_INT (PC8) |
| 16 | Lỗ bắt vít |
| 17 | SPI flash W25Q128JV 16 MB trên SPI3 (PB3/PB4/PB5, CS PA15) |
| 18 | 2 cổng encoder / động cơ bước XH-4P (TIM1 PE9/PE11, TIM5 PA0/PA1), VCC chọn 3V3/5V bằng jumper |
| 19 | 4 cổng công tắc hành trình XH-4P (8 ngắt EXTI riêng) |
| 20 | 3 cổng analog (5 kênh ADC; AIN1/AIN2 có jumper để làm STEP3/STEP4) + 4 cổng GPIO XH-4P |

Khổ giấy A0. Thứ tự chân mọi cổng XH-4P: 1 GND, 2 VCC, 3 tín hiệu A, 4 tín hiệu B.

Sinh lại: `cd ../tools && python f4_board.py`. Lệnh này ghi đè `MainBoard_F4.kicad_sch`.
