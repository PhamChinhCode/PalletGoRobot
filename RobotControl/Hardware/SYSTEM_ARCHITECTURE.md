# Kiến trúc hệ thống Robot Controller V2

Hệ thống gồm 3 loại module:

- **Bo F4** (`MainBoard_F4/`): điều khiển chính.
- **Bo nguồn** (`PowerBoard/`): có MCU quản lý nguồn (PMU) **STM32G431RBT6**.
- **2 × MiniPID** (`D:\Learning Project\driverDC\Hardware\MiniPID_Manual`): mỗi module điều khiển 2 động cơ DC có encoder.

Bản V1.0 là một bo duy nhất có 4 × DRV8871 (`RobotController/`). Bản này được giữ lại làm tham khảo, không phát triển tiếp.

## Sơ đồ khối

Bản vẽ đầy đủ (5 trang, sửa được): `SystemDiagram.drawio`, xuất kèm `SystemDiagram.pdf` và `SystemDiagram.drawio.png`. Sinh lại bằng `cd tools && python system_drawio.py`.

```
                Pin 2S–6S (≤ 25.2 V)              Nút E-stop NC (XH-2P)
                     │ XT60                                 │
┌────────────────────▼──────────────────────────────────────▼─────────────┐
│ BO NGUỒN (PMU STM32G431RBT6)                                            │
│ LM74502 + 2×N-FET (chống ngược + SW1) → TVS → 2 mΩ + INA240A2 → VIN     │
│  ├ LMR51606 5V_AUX → LMR51606 3V3 (PMU, luôn có điện) ← VBUS USB-C      │
│  ├ N-FET + LM74502 [MOTOR_ON ∧ SW2 ∧ ¬ESTOP] → 2 mΩ → VM → 2×KF128      │
│  ├ TPS54560B 5 V/5 A      → 10 mΩ (PAC CH1) → USB-C 5V_HOST             │
│  ├ TPS54560B 5/6 V (JP1)  → 10 mΩ (PAC CH2) → KF128 VSERVO              │
│  ├ TPS54560B 7.36 V       → 10 mΩ (PAC CH3) → KF128 VSBUS               │
│  └ polyfuse 2 A           → 10 mΩ (PAC CH4) → header 2×4 VIN_F4         │
│ PMU EXT 2×4: ADC, USART2, DAC (đo cell, BMS, quạt)                      │
└───┬─────────────────┬─────────────────────────┬───────────────────┬─────┘
    │ 2×KF128 VM      │ 2×4: VIN_F4, I2C1, INT  │ 2×KF128 servo     │ USB-C 5 V
    ▼                 ▼                         ▼                   ▼
 MiniPID A/B    ┌─────┴─────────────────────────┴─────────┐     Pi / Jetson
 (J1 VIN)       │ BO F4 (STM32F407VET6)                   │◄── USB CDC/DFU
    ▲           │ logic: VIN → buck 5 V → buck 3V3        │
    │ UART/I2C  │ servo: 4 PWM + 2 bus, GND_SERVO (NT1)   │
    └───────────┤ IMU, flash 16 MB, LCD, CAN1, SBUS, BLE  │
                │ 13 × XH-4P: ENC/STEP, LIM, AIN, GPIO    │
 R11/R12:       │ bus ngoài: I2C2, UART2/3/4, SPI2        │
 không lắp      │ USB device + debug (CH9102F) + host     │
                └─────────────────────────────────────────┘
```

## Nguyên tắc thiết kế

1. **Dòng lớn không đi qua bo F4.**
   - Motor nhận VM trực tiếp từ bo nguồn.
   - Servo có hai rail riêng. GND_SERVO chỉ nối với GND logic tại một điểm (net-tie NT1, đặt sát KF128).
2. **Mọi lỗi đều đưa hệ thống về trạng thái tắt.**
   - Mọi chân EN và gate đều có điện trở kéo xuống.
   - E-stop cắt VM và hai buck servo **bằng phần cứng**, không phụ thuộc PMU hay F4.
3. **Giao tiếp đa phương thức.**
   - MiniPID có sẵn cả bus UART và bus I2C.
   - Bo nguồn nối bo F4 chỉ bằng I2C cộng một chân ngắt (PMU_INT).
   - Firmware chọn dùng bus nào, không phải sửa mạch.
4. **Bo F4 chạy được độc lập**, cấp nguồn qua XH-2P mà không cần bo nguồn.

## Kết nối giữa các module

Mọi đầu nối nguồn giữa các bo (VM, VSERVO, VSBUS) dùng **terminal vít KF128 5.08 mm, 2 chân: 1 = dương, 2 = GND**. Đầu vào pin vẫn dùng XT60.

### Header 2×4 giữa bo F4 và bo nguồn: chỉ I2C và một chân ngắt

Hai bên dùng cùng thứ tự chân. Nối bằng cáp IDC hoặc xếp chồng.

| Chân | Tín hiệu | Chân | Tín hiệu |
|---|---|---|---|
| 1 | VIN_F4 (VIN_PMU) | 2 | VIN_F4 (VIN_PMU) |
| 3 | GND | 4 | GND |
| 5 | I2C1_SDA | 6 | I2C1_SCL |
| 7 | PMU_INT | 8 | GND |

| Tín hiệu | Phía PMU (G431) | Phía F4 (F407) | Ghi chú |
|---|---|---|---|
| VIN_F4 | Polyfuse 2 A + shunt 10 mΩ (PAC CH4) | P-FET chống ngược + TVS → buck 5 V | Bo F4 tiêu thụ dưới 1.5 A |
| I2C1 | PA15 SCL / PB7 SDA (PMU là slave) | PB6 / PB7, kéo lên 4.7k | Chung bus với MiniPID khi dùng chế độ I2C |
| PMU_INT | PB2, open-drain, tích cực mức thấp | PC8 (EXTI8), kéo lên 10k | Báo E-stop, pin yếu, quá dòng, quá nhiệt, nút nguồn |

**F4 xử lý ngắt:** khi PMU_INT xuống 0, F4 đọc thanh ghi `STATUS` / `EVENT` qua I2C. PMU giữ PMU_INT ở mức thấp đến khi F4 đọc xong `EVENT`.

**Watchdog thay cho dây F4_ALIVE:**
- F4 phải ghi thanh ghi `HEARTBEAT` ít nhất mỗi 200 ms.
- Quá hạn, PMU cắt VM và hai rail servo, rồi kéo PMU_INT xuống.
- Bus I2C bị treo cũng dẫn tới mất nhịp, nên hệ thống vẫn rơi về trạng thái an toàn.

**E-stop** không còn dây riêng sang bo F4:
- Nút E-stop nối vào bo nguồn và cắt VM cùng hai buck servo bằng phần cứng tại chỗ.
- F4 biết có E-stop qua PMU_INT và bit trong thanh ghi `STATUS`.

### Nguồn servo (2 × KF128, bo nguồn → bo F4)

| Đầu nối | Rail | Nguồn | Tải trên bo F4 |
|---|---|---|---|
| KF128 VSERVO | 5 V (JP1 nối) hoặc 6 V (JP1 cắt), 5 A | TPS54560B, EN = PC11 | 4 cổng servo PWM (PE5, PE6, PB8, PB9) |
| KF128 VSBUS | 7.36 V, 5 A | TPS54560B, EN = PC12 | 2 cổng servo bus (PD8 qua JP2) |

### MiniPID (2 module, mỗi module 2 động cơ)

| Kết nối | Từ | Đến MiniPID | Thứ tự chân |
|---|---|---|---|
| Nguồn | Bo nguồn KF128 MINIPID A/B (VM, cầu chì 10 A) | J1 VIN | — |
| Bus UART | Bo F4 USART6 PC6 TX / PC7 RX (kéo lên 10k), 2 PicoBlade nối song song | J5 | Phía F4: 1 NC, 2 RX, 3 TX, 4 GND (cáp nối thẳng 1:1) |
| Bus I2C | Bo F4 I2C1 PB6 / PB7, 2 PicoBlade nối song song | J6 | Phía F4: 1 GND, 2 NC, 3 SDA, 4 SCL (cáp nối thẳng 1:1) |

Chân 3V3 của MiniPID để **NC**, vì mỗi MiniPID có LDO riêng.

**MiniPID dùng trong hệ này: không lắp R11/R12** (điện trở kéo lên I2C 5.1k trên MiniPID). MiniPID lấy nguồn từ VM; khi VM tắt (chưa bật motor, E-stop, mất heartbeat), R11/R12 nối vào rail 3V3 đã mất điện sẽ kéo SDA/SCL của I2C1 xuống khoảng 1–1.6 V, làm F4 mất liên lạc với PMU. Bo F4 đã có 4.7k kéo lên. Chân PB10/PB11 của F103 chịu 5 V nên không kẹp bus khi MiniPID mất nguồn. Khi dùng MiniPID độc lập thì vẫn lắp R11/R12.

Firmware MiniPID (sẽ viết) hỗ trợ cả UART và I2C, dùng chung một bảng thanh ghi. Địa chỉ I2C và ID UART lưu trong flash. Có ba chế độ:

| Chế độ | MiniPID A | MiniPID B | Ngoại vi F4 được giải phóng |
|---|---|---|---|
| 1 | UART (USART6) | I2C1 | Không |
| 2 | I2C1 (địa chỉ riêng) | I2C1 (địa chỉ riêng) | USART6 |
| 3 | UART multi-drop (TX open-drain + ID) | UART multi-drop | I2C1 chỉ còn dành cho PMU và cảm biến |

## An toàn: E-stop và điều khiển các rail

```
Q3 (VM) dẫn  =  MOTOR_ON (PA8 = TIM1_CH1)  AND  SW2 đóng  AND  ESTOP = 0
Buck servo   =  EN_SPWM / EN_SBUS (PMU)    AND  ESTOP = 0
Buck 5V_HOST =  EN_5VH (PMU)               (không bị E-stop cắt, để Pi vẫn chạy)
```

- **Mạch ESTOP:**
  - Nút E-stop thường đóng (NC) kéo ESTOP xuống GND, kèm điện trở kéo lên 10k lên 3V3.
  - Khi nhấn nút, đứt dây hoặc rút đầu nối, ESTOP lên 1.
  - Khi đó các AO3400A kẹp EN của LM74502 (rail VM) và EN của hai buck servo xuống GND.
- **Bảo vệ quá dòng nhanh (PMU):**
  - I_VM (PA7) vào COMP2, I_BAT (PB0) vào COMP4.
  - Hai comparator so với ngưỡng từ DAC3 nội, rồi đưa vào TIM1_BKIN nội để ép MOTOR_ON = 0 ngay lập tức; LM74502 cần thêm khoảng 2 µs để tắt GATE.
- **Trình tự khởi động (firmware PMU):**
  1. Nhấn PWR_BTN.
  2. Kiểm tra VBAT (tự nhận 2S–6S) và ESTOP.
  3. Bật EN_5VH.
  4. Bật EN_SPWM / EN_SBUS.
  5. Chờ F4 ghi `HEARTBEAT` qua I2C.
  6. Bật MOTOR_ON.
- **Tắt máy:**
  1. Giữ PWR_BTN 2 s.
  2. PMU kéo PMU_INT xuống, F4 đọc sự kiện qua I2C và tắt Pi.
  3. PMU cắt các rail theo thứ tự ngược lại.

## Gán chân PMU (STM32G431RBT6)

| Chức năng | Chân | Ngoại vi |
|---|---|---|
| I_BAT (INA240A2, 0.1 V/A) | PB0 | COMP4_INP, OPAMP3_VINP0 (PGA, VOUT PB1 để trống), ADC |
| I_VM (INA240A2 + 2 mΩ, 0.1 V/A) | PA7 | COMP2_INP, OPAMP2_VINP0 (PGA, VOUT PA6 để trống), ADC |
| VBAT_SENSE / VM_SENSE (10k/92k) | PC0 / PC1 | ADC12_IN6 / IN7 |
| NTC1 (FET) / NTC2 (buck) | PC2 / PC3 | ADC12_IN8 / IN9 |
| MOTOR_ON | PA8 | TIM1_CH1 (có break) |
| EN_5VH / EN_SPWM / EN_SBUS | PC10 / PC11 / PC12 | GPIO |
| ESTOP (mạch E-stop trên bo) | PA0 | EXTI |
| PMU_INT | PB2 | GPIO open-drain |
| I2C1 slave (đến F4) | PA15 SCL / PB7 SDA | I2C1 |
| I2C3 master (đến PAC1934) | PC8 SCL / PC9 SDA | I2C3; PAC_ALERT vào PB11 |
| BOOT0 | PB8 | Kéo xuống 10k + nút BOOT0 (vào DFU / bootloader) |
| USB FS (cấu hình / log / DFU) | PA11 / PA12 | HSI48 + CRS |
| USART1 debug | PA9 / PA10 | Header UART DBG |
| SWD | PA13 / PA14, NRST | |
| HSE 16 MHz | PF0 / PF1 | Cùng mã MiniPID; tùy chọn (có thể dùng HSI) |
| PWR_BTN | PC6 | |
| LED_B1–B4 / LED_FAULT / LED_RUN | PB12–PB15 / PB10 / PC13 | |
| BUZZER (thụ động) | PB5 | TIM3_CH2 |
| Header mở rộng 2×4 | PA1, PA2, PA3, PA5, PC4, PB6 | ADC, USART2, đo áp từng cell |
| Để trống | PA4, PA6, PB1, PB3, PB4, PB9, PC5, PC7, PC14, PC15, PD2 | PA6 / PB1 là VOUT của OPAMP |

**Phải kiểm tra lại toàn bộ gán chân analog và AF bằng STM32CubeMX trước khi layout** (OPAMP, COMP, I2C3, TIM3).

## Thay đổi trên bo F4 so với V1.0

| Mục | V1.0 | Bo F4 (V2.0) |
|---|---|---|
| Nguồn | XT30 → chống ngược → SW1 → các buck (5V_HOST, logic, servo) | VIN_PMU (header 2×4) hoặc XH-2P → polyfuse → P-FET → buck logic 5 V → 3V3 |
| Motor | 4 × DRV8871 + encoder (TIM1/2/3/4/5/8) | Bỏ. Thay bằng bus UART USART6 (PC6/PC7) và bus I2C1 (PB6/PB7) nối MiniPID |
| Servo | Lấy nguồn từ +5V_SERVO và VIN trên bo | Rail riêng VSERVO / VSBUS qua KF128, GND_SERVO nối GND logic qua NT1 |
| Kết nối PMU | — | Header 2×4: chỉ I2C1 (PB6/PB7) và PMU_INT (PC8) |
| Còi | GPIO | PC9 = TIM8_CH4 PWM (TIM1, TIM2, TIM3, TIM5 để trống cho encoder / STEP) |
| SPI flash | — | W25Q128JV 16 MB trên SPI3: PB3 SCK, PB4 MISO, PB5 MOSI, PA15 CS (kéo lên 10k) |
| Cổng XH-4P (thay header GPIO 2×8) | — | Tất cả cùng thứ tự chân: 1 GND, 2 VCC, 3 tín hiệu A, 4 tín hiệu B (bảng bên dưới) |
| Chân không dùng | — | PC13, PC14, PC15 (để dành thạch anh LSE cho RTC) |

Các ngoại vi khác giữ nguyên: USB device / CH9102 / USB host, IMU ICM-42605, CAN (cổng XH-3P riêng của bo F4), SBUS + JP3, servo bus + JP2, BLE trên UART5, UART2/3/4, I2C2, SPI2, LCD, nút, LED.

### Cổng XH-4P của bo F4 (khối 18–20)

| Cổng | Chân 3 / chân 4 | VCC (chân 2) | Mạch kèm theo | Dùng cho |
|---|---|---|---|---|
| ENC1 | PE9 / PE11 (TIM1 CH1/CH2, 16-bit) | JP4: 3V3 (mặc định) / 5V | Kéo lên 10k, nối tiếp 1k, tụ 1 nF | Encoder phần cứng; hoặc động cơ bước STEP / DIR |
| ENC2 | PA0 / PA1 (TIM5 CH1/CH2, 32-bit) | JP5: 3V3 / 5V | Như ENC1 | Như ENC1 |
| LIM1 | PE2 / PD3 (EXTI2 / EXTI3) | +3V3 | Kéo lên 10k, lọc 1k + 100 nF | Công tắc hành trình, cảm biến NPN / Hall |
| LIM2 | PE7 / PD10 (EXTI7 / EXTI10) | +3V3 | Như LIM1 | Như LIM1 |
| LIM3 | PD11 / PE12 (EXTI11 / EXTI12) | +3V3 | Như LIM1 | Như LIM1 |
| LIM4 | PE13 / PE14 (EXTI13 / EXTI14) | +3V3 | Như LIM1 | Như LIM1 |
| AIN1 / STEP3 | PA2 / PA3 (ADC IN2 / IN3; TIM2_CH3) | +3V3 | Nối tiếp 1k + 100 nF qua jumper JP6/JP7 | Cảm biến analog; cắt jumper để làm STEP/DIR |
| AIN2 / STEP4 | PB0 / PB1 (ADC IN8 / IN9; TIM3_CH3) | +3V3 | Như AIN1 (JP8/JP9) | Như AIN1 |
| AIN3 | PC1 (ADC IN11) / NC | +3V3 | Như AIN1 | Như AIN1 |
| GPIO1 | PD4 / PE8 | +5V | Nối thẳng | Relay, cảm biến siêu âm, LED, chân EN của driver bước |
| GPIO2 | PE3 / PE4 | +5V | Nối thẳng | Như GPIO1 (không dùng làm ngắt) |
| GPIO3 | PD7 / PA8 | +5V | Nối thẳng | Như GPIO1 |
| GPIO4 | PE15 / NC | +5V | Nối thẳng | Như GPIO1, có thể dùng EXTI15 |

### Điều khiển động cơ bước (STEP / DIR)

Tối đa **4 động cơ bước**, mỗi động cơ có STEP phát bằng timer phần cứng riêng, nên tần số độc lập nhau:

| Trục | Cổng XH-4P | STEP (chân 3) | DIR (chân 4) | Ghi chú |
|---|---|---|---|---|
| 1 | ENC1 | PE9 = TIM1_CH1 | PE11 | Không dùng chung với encoder ENC1 |
| 2 | ENC2 | PA0 = TIM5_CH1 | PA1 | Không dùng chung với encoder ENC2 |
| 3 | AIN1/STEP3 | PA2 = TIM2_CH3 | PA3 | Cắt jumper JP6/JP7 để bỏ tụ lọc 100 nF |
| 4 | AIN2/STEP4 | PB0 = TIM3_CH3 | PB1 | Cắt JP8/JP9. Còi đã chuyển sang TIM8_CH4 để TIM3 rảnh |

- Chân EN của các driver nối chung vào một chân của cổng GPIO (ví dụ PD4).
- Công tắc hành trình dùng các cổng LIM1–LIM4 (8 ngắt EXTI).
- Muốn chạy nhiều trục hơn nữa: dùng một timer phát xung cho nhiều chân GPIO (kiểu GRBL), phù hợp tốc độ khoảng 30 kHz.

- Tám chân của 4 cổng LIM dùng 8 line EXTI riêng, không trùng KEY1/KEY2 (EXTI0/1), IMU INT (EXTI4/5) và PMU_INT (EXTI8).
- PE9, PE11, PA0, PA1 là chân FT, chịu 5 V khi chạy chế độ số. Vì vậy encoder 5 V dùng được khi gạt jumper sang 5V.
- Cảm biến analog 5 V phải qua cầu chia trước khi vào cổng AIN.
- PC12 chỉ còn nối với socket BLE (UART5); không còn ra header.

## Thông số nguồn đã chốt (bo nguồn)

### Công tắc nguồn: N-FET + LM74502 (thay cho P-FET)

P-FET 40 V có R_DS(on) dưới 5 mΩ gần như không có trên thị trường; loại dễ mua nhất cũng khoảng 8 mΩ, nên ở 25 A sẽ tỏa 5 W. Vì vậy chuyển sang N-FET đặt phía dương (high-side), dùng IC điều khiển có bơm điện tích:

| Vị trí | Linh kiện | Thông số |
|---|---|---|
| Q1 + Q2 (chống ngược + công tắc chính) | 2 × **Infineon BSC014N06NS** (LCSC C113391), nối ngược chiều, chung cực S | 60 V, R_DS(on) ≤ 1.45 mΩ @ 10 V, PG-TDSON-8. Cùng mã với PID-G4 |
| U1, U7 | **TI LM74502DDFR** (bản thường, LCSC C3236215) | 3.2–65 V, chịu ngược −65 V, GATE − SRC ≈ 12 V, nạp gate 60 µA (khởi động mềm), xả gate 2.37 A, tắt GATE ~2 µs |
| Q3 (công tắc VM) | 1 × BSC014N06NS | Điều khiển bởi LM74502 thứ hai |

- **SW1:** khi OFF, kéo EN/UVLO xuống GND nên cắt toàn bộ hệ thống, kể cả PMU. Khi ON, EN được kéo lên VBAT qua 100k.
- **VM:** EN = MOTOR_ON (PA8) → 1k → SW2. Điện trở 100k kéo xuống nên mặc định TẮT. ESTOP = 1 thì AO3400A kẹp EN xuống 0.
- **Hạn dòng khởi động (inrush):** LM74502 bản thường chỉ nạp GATE bằng 60 µA, nên áp ra tăng chậm (khoảng 3 V/ms với Q1 + Q2, khoảng 6 V/ms với Q3; Ciss mỗi FET khoảng 10 nF). Dòng nạp tụ tải chỉ khoảng 1 A, không cần tụ dV/dt. Bản LM74502H (nạp 11 mA) không dùng được mạch tụ dV/dt (datasheet SNOSDE5A, mục 8.3.3.1), nên đã bỏ 100 Ω + 1 µF và đổi sang bản thường. Dòng xả GATE 2.37 A của hai bản như nhau, nên tốc độ cắt không đổi.
- **Tổn hao ở 25 A:** Q1 + Q2 tổng 1.8 W; Q3 ở 20 A là 0.6 W. Cần mảng đồng rộng và via tản nhiệt.
- **Tốc độ cắt quá dòng:** COMP → TIM1 break → PA8 = 0 mất vài ns; LM74502 cần thêm khoảng 2 µs để kéo GATE dưới 1 V (datasheet, C_GATE 4.7 nF). Tổng thời gian cắt dưới 20 µs.

### Nguồn phụ luôn bật: LMR51606 (thay AP63205)

- **TI LMR51606XDBVR** (LCSC C21260865), cùng mã với PID-G4: 4–65 V, 0.6 A, đồng bộ, SOT-23-6. EN nối thẳng VIN.
- Vout = 0.8 × (1 + 60.4k/10k) = 5.63 V. Qua B5819W còn khoảng 5.2 V (5V_AUX), OR với VBUS của USB-C, rồi vào LMR51606 thứ hai đặt 3.33 V (31.6k/10k).
- Cuộn 22 µH: dòng gợn khoảng 0.4 A ở 16.8 V. Tải dưới 150 mA. Cần kiểm tra hậu tố X/Y (400 kHz / 1.1 MHz) khi đặt hàng.

### 3 bộ buck TPS54560B (tính lại)

| Thông số | 5V_HOST | VSERVO (5/6 V) | VSBUS |
|---|---|---|---|
| Vout | 4.98 V (52.3k/10k) | 4.98 V / 6.0 V (JP1, 12.7k) | 7.36 V (82k/10k) |
| fsw (RT) | 400 kHz (243k) | 400 kHz | 400 kHz |
| L (K_ind 0.3, VIN 16.8 V) | tính 5.9 µH → **6.8 µH** (chung mã) | tính 6.4 µH → **6.8 µH** | tính 6.9 µH → **6.8 µH** |
| Dòng gợn / đỉnh ở 5 A | 1.6 A / 5.8 A | 1.4 A / 5.7 A | 1.3 A / 5.7 A |
| Tụ ra | 3 × 47 µF/16 V 1210 (~60 µF hiệu dụng) | 3 × 47 µF/16 V | 3 × 47 µF/16 V |
| Bù (Rc / Cc / Cp) | **10k / 6.8 nF / 100 pF** | như cột bên | như cột bên |
| Tần số cắt fc | ~23 kHz | ~22 kHz | ~16 kHz |
| Tụ vào | 2 × 10 µF/50 V X7R 1210 + 100 nF | như cột bên | như cột bên |

- Công thức (datasheet TPS54560B): Rc = 2π·fc·Vout·Cout / (gm_ps·Vref·gm_ea), Cc = Vout·Cout / (Iout·Rc), Cp = 1/(π·Rc·fsw), với gm_ea = 350 µS, gm_ps = 17 A/V, Vref = 0.8 V.
- Ba bộ dùng chung một bộ giá trị bù, nên BOM gọn hơn. Biên pha nên kiểm tra lại bằng mô phỏng hoặc đo đáp ứng tải.
- Dòng gợn vào khoảng 2.3 A RMS ở 5 A. Tụ 0805 50 V mất nhiều điện dung khi có áp DC, nên chuyển sang 1210 X7R.
- Cuộn cảm SRP1245A (I_sat > 8 A) đủ cho dòng đỉnh 5.8 A.
- Pin 2S với rail 7.36 V: buck chạy ở chế độ dropout, áp ra khoảng VIN − 0.5 V.

## Nâng giới hạn hệ lên pin 6S (2026-11-24)

Điện áp vào tối đa của cả hệ (bo nguồn, bo F4, MiniPID) nâng từ 4S (16.8 V) lên **6S (25.2 V)**. Chỉ sửa schematic; bản trước nằm trong `backup_truoc_6S/` (RobotControl/Hardware và MiniPID_Manual).

| Linh kiện | Trước | Sau | Bo | Footprint |
|---|---|---|---|---|
| TVS đầu vào | SMAJ18A (18 V) | **SMAJ26A** Littelfuse (C148225): Vrwm 26 V, clamp 42.1 V | Bo nguồn, F4, MiniPID | giữ SMA |
| P-FET chống ngược | AONR21357 (−30 V) | **HD304P140S** R+O (C50327547): −40 V, 14 mΩ max @ −10 V, Vgs ±20 V | F4, MiniPID | giữ DFN-8 3×3 (cùng chân S1-3, G4, D5-8 + EP) |
| Polyfuse 2 A | SMD1812P200TF (**chỉ 8 V**) | **SMD2920P200TF/33** RUILON (C46970914): 33 V | Bo nguồn (VIN_F4), F4 (VIN) | **1812 → 2920** |
| Diode bắt buck 5 A | B540C (40 V) | **B560C-13-F** Diodes (C85100): 60 V | Bo nguồn ×3, F4 ×1 | giữ SMC |
| Cầu chia đo áp | 47k/10k (đo tới 18.8 V) | **82k/10k** (đo tới 30 V; 25.2 V → 2.74 V) | VBAT_SENSE, VM_SENSE (PMU), VIN_SENSE (F4) | giữ 0603 |

Giữ nguyên, đã kiểm tra đủ cho 6S:
- BSC014N06NS 60 V, LM74502 65 V (EN/UVLO 65 V), TPS54560B 60 V, LMR51606 65 V, INA240 80 V, DRV8871 45 V, PAC1934 đo tới 32 V.
- Tụ 10 µF/50 V 1210 và 0805, tụ 100 nF 50 V.
- Tụ hóa 100 µF/35 V: 25.2 V là 72 % định mức, vẫn trong mức giảm tải thường dùng (≤ 80 %).
- Cổng P-FET có Zener BZT52C10 kẹp 10 V (dòng Zener ở 25.2 V: 1.5 mA). MiniPID đo VIN bằng 100k/10k nên đo được tới 36 V, không cần đổi.
- Buck TPS54560B 25.2 V → 5 V ở 400 kHz: thời gian đóng 500 ns (tối thiểu 130 ns), dòng gợn cuộn 6.8 µH khoảng 1.5 A, đỉnh 5.7 A (I_sat > 8 A).

Còn phải làm:
- **PCB:** MiniPID chỉ cần *Update PCB from Schematic* (F8), không đổi footprint. Bo nguồn và F4 chưa có PCB; polyfuse giờ là 2920 (7.5 × 5.1 mm).
- **Firmware PMU:** tự nhận 2S–6S; hệ số chia VBAT_SENSE / VM_SENSE là 10/92. Firmware F4: VIN_SENSE cũng là 10/92.
- Xung áp do TVS kẹp (tới 42.1 V) vượt mức đo của PAC1934 (32 V) trong khoảnh khắc; chân SENSE4 nằm sau polyfuse và shunt nên năng lượng nhỏ.

## Khả năng mở rộng và chuyển đổi (2026-11-24)

Thiết kế mặc định đã dùng gần hết chân của F407 (chỉ còn trống PC13–PC15). Muốn thêm chức năng thì **đổi chức năng của cổng có sẵn** (jumper hàn hoặc firmware) hoặc **gắn module qua bus** (I2C2, CAN1, USB host). Bảng dưới lấy từ netlist hai bo và bảng chức năng chân (AF) của STM32F407.

### Mức tối đa của từng chức năng

| Chức năng | Mặc định | Tối đa | Đánh đổi |
|---|---|---|---|
| Động cơ DC (qua MiniPID) | 2 MiniPID = 4 động cơ | 4 MiniPID = 8 động cơ (cáp chia) | Bo nguồn có 2 cổng VM, mỗi cổng cầu chì 10 A, cả rail VM khoảng 20 A. 2 MiniPID chung một cổng thì tổng dòng phải dưới 10 A |
| Encoder phần cứng trên F4 | 2 (TIM1, TIM5) | **2** | Các timer khác trùng chân đã dùng (IMU, flash, USART6, LCD). Cổng LIM đọc encoder bằng ngắt được, nhưng chỉ vài kHz vì có tụ lọc 100 nF |
| Động cơ bước (STEP phần cứng) | 0 | **4** (TIM1, TIM5, TIM2, TIM3) | Mất ENC1, ENC2, AIN1, AIN2. Chân EN của driver lấy từ cổng GPIO |
| Servo PWM | 4 | 12 nếu dùng thêm cổng ENC/AIN; +16 cho mỗi PCA9685 trên I2C2 | Cổng ENC/AIN không có nguồn servo, phải kéo nguồn riêng. Tổng VSERVO 5 A |
| Servo bus | 2 đầu nối, nối tiếp nhiều servo | Không giới hạn số ID | Giới hạn thật là VSBUS 5 A (khoảng 2–4 servo cùng chịu tải nặng) |
| UART ra ngoài | UART4 + socket BLE (UART5) | **5** | UART2 thì mất SBUS, UART3 thì mất servo bus, USART6 thì MiniPID phải chạy I2C. USART1 dành cho debug qua CH9102F |
| I2C ra ngoài | I2C2 (XH-4P, 3V3, kéo lên 4.7k) | 1 | I2C1 là bus nội bộ (PMU + MiniPID), không cắm thêm thiết bị lạ |
| SPI ra ngoài | SPI2 (chung với LCD) | 1 bus, nhiều thiết bị | Mỗi thiết bị thêm cần một chân CS lấy từ cổng GPIO |
| CAN | CAN1 | 2 | CAN2 trên PB12/PB13: phải bỏ SPI2 và LCD, thêm transceiver ngoài |
| ADC | 5 kênh (AIN1–3) + VIN_SENSE | 7 | PC2/PC3 làm ADC nếu bỏ SPI2 và LCD |
| GPIO | 7 I/O (GPIO1–4) + 8 ngõ vào LIM | Thêm 5 nếu dùng AIN làm số | Ngõ vào LIM có lọc 1k/100 nF, chỉ hợp tín hiệu chậm |
| Ngắt ngoài (EXTI) mới | — | Khoảng 3 line (6, 9, 15) | 13/16 line đã dùng cho KEY, IMU, LIM, PMU_INT |
| USB host | 1 cổng USB-A, 500 mA | Nhiều thiết bị qua hub | Hub cần nguồn riêng nếu tải trên 500 mA |

### Cách chuyển đổi từng cổng (bo F4)

| Cổng | Mặc định | Jumper hàn | Firmware |
|---|---|---|---|
| ENC1 (PE9/PE11) | Encoder TIM1 | JP4: nguồn cổng 3V3 ↔ 5V | STEP1/DIR1, PWM TIM1 |
| ENC2 (PA0/PA1) | Encoder TIM5 | JP5: nguồn cổng 3V3 ↔ 5V | STEP2/DIR2, PWM, UART4 (trùng cổng UART4) |
| AIN1 (PA2/PA3) | 2 kênh ADC | JP6/JP7 cắt: bỏ tụ lọc | STEP3 (TIM2_CH3)/DIR3, PWM, USART2 (trùng SBUS/UART2) |
| AIN2 (PB0/PB1) | 2 kênh ADC | JP8/JP9 cắt | STEP4 (TIM3_CH3)/DIR4, PWM TIM3 |
| AIN3 (PC1) | 1 kênh ADC | JP10 cắt | GPIO |
| SBUS / UART2 | SBUS vào PD6 | JP3: cắt 1-2, hàn 2-3 → cổng UART2 | — |
| Servo bus / UART3 | Servo bus trên PD8 | JP2: cắt 1-2, hàn 2-3 → cổng UART3 | — |
| I2C XH (PB10/PB11) | I2C2 | — | USART3, **chỉ khi** không dùng servo bus và cổng UART3 (cùng ngoại vi USART3) |
| UART4 (PC10/PC11) | UART4 | — | Không đổi được (SPI3 đã dùng cho flash, USART3 trùng như trên) |
| SPI2 XH-6P | SPI2 | — | I2S2 (loa/mic số), CAN2 (cần transceiver), ADC trên PC2/PC3. Cả ba đều phải bỏ LCD |
| GPIO1–4 | GPIO, cấp 5 V | — | PE8 = TIM1_CH1N; PA8 = TIM1_CH1 (trùng ENC1) hoặc MCO xuất clock |
| CAN XH-3P | CAN1 | JP1: điện trở đầu cuối 120 Ω | — |
| MiniPID | — | — | 3 chế độ: UART + I2C, cả hai I2C, UART multi-drop theo ID (xem mục MiniPID) |

Ghi chú trên sheet F4 (khối 12) nói cổng I2C "có thể cấu hình thành USART3": chỉ đúng khi bỏ servo bus và cổng UART3.

### Chuyển đổi trên bo nguồn

- **JP1:** VSERVO 5.0 V (nối) hoặc 6.0 V (cắt).
- **VSBUS 12 V** (chỉ với pin 4S–6S): đổi điện trở 82k (R41) thành 140k → 0.8 × (1 + 140k/10k) = 12 V. Khi đó phải thay TVS SMAJ8.0A ở đầu vào VSBUS trên F4, nếu không nó sẽ dẫn.
- **Header PMU EXT 2x4:** PA1, PA3, PA5, PC4 (ADC), PA2/PA3 (USART2), PA5 (DAC1_OUT2), PB6 (GPIO/PWM). Dùng để đo áp từng cell pin (cần cầu chia ngoài), nối UART với BMS, thêm NTC hoặc điều khiển quạt (cần MOSFET ngoài).

### Giới hạn nguồn khi mở rộng

| Rail | Giới hạn |
|---|---|
| Pin vào | Khoảng 25 A thiết kế; INA240 đo tới khoảng 32 A |
| VM (MiniPID, có thể cả VMOT driver bước) | Khoảng 20 A tổng, 2 cổng × 10 A. Driver bước lấy VMOT từ đây sẽ chiếm 1 cổng KF128 |
| 5V_HOST | 5 A |
| VSERVO / VSBUS | 5 A mỗi rail |
| Cấp cho F4 (VIN_F4) | Polyfuse 2 A. Với pin 2S, +5V của F4 chỉ còn khoảng 2.5 A |
| +3V3 của F4 | 0.6 A tổng; trừ MCU còn khoảng 0.4 A cho mọi cổng XH dùng 3V3 |

**Hướng mở rộng nên dùng:** qua bus thay vì đổi chân. I2C2: PCA9685 (servo), MCP23017 (GPIO), ADS1115 (ADC). CAN1: bo con. USB host: thiết bị USB. Cần hơn 2 encoder phần cứng hoặc hơn 4 động cơ bước thì làm bo con riêng (thêm MiniPID hoặc một node CAN).

## Rà soát thiết kế (2026-11-24)

### Đã sửa trong lần này

| # | Vấn đề | Cách sửa |
|---|---|---|
| 1 | P-FET ≥ 60 A, R_DS ≤ 5 mΩ khó mua | Đổi sang N-FET BSC014N06NS + LM74502 (xem mục nguồn) |
| 2 | Đóng VM / VIN nhanh, dòng khởi động hàng trăm A | Dùng LM74502 bản thường (GATE 60 µA, khởi động mềm sẵn). Bản đầu dùng LM74502H + 100 Ω + 1 µF, đã bỏ ở lần rà soát 2 |
| 3 | AP63205 khó mua | Đổi sang LMR51606, cùng mã với PID-G4 |
| 4 | Bù TPS54560B chưa tính; tụ vào 0805 mất điện dung | Tính lại bù (10k / 6.8 nF / 100 pF), tụ vào 2 × 10 µF 1210 |
| 5 | TIM3 bị còi chiếm | Còi chuyển sang PC9 = TIM8_CH4 |
| 6 | Ít chân STEP | Cổng AIN1/AIN2 có jumper bỏ tụ lọc, thành STEP3/STEP4 (TIM2, TIM3) |

### Sửa ở lần rà soát 2 (trước khi làm PCB)

| # | Vấn đề | Cách sửa |
|---|---|---|
| 1 | LM74502H + tụ dV/dt 100 Ω + 1 µF: TI ghi rõ mạch này không dùng được cho bản H; bơm điện tích chỉ 300 µA liên tục | Đổi sang **LM74502DDFR** (C3236215, cùng chân), bỏ 100 Ω + 1 µF ở cả Q1/Q2 và Q3 |
| 2 | MiniPID mất nguồn (VM tắt) thì R11/R12 5.1k kéo sụt I2C1, F4 mất liên lạc với PMU | Không lắp R11/R12 trên MiniPID dùng trong hệ (ghi chú trên sheet F4, khối 14) |
| 3 | Mạch đảo SBUS: 10k vào cổng AO3400A (Ciss vài trăm pF), sườn xuống vài µs so với bit 10 µs | 10k → **1k** |
| 4 | Còi MLT-8530 là SMD 8.5 × 8.5 mm nhưng footprint là xuyên lỗ 12 × 9.5 mm | Footprint mới `RobotController:Buzzer_Huaneng_MLT-8530` theo mục 5.2 datasheet (4 pad 2.3 mm, khe 4.8 mm). Giữ cấp 5 V: datasheet đo dòng định mức 95 mA ở 5 Vp-p |
| 5 | LED xanh dương KT-0603B (Vf ~3.1 V) chạy từ 3.3 V qua 1k chỉ được ~0.2 mA | LED chạy từ 3.3 V đổi sang **đỏ KT-0603R** (C2286, Vf 1.8–2.4 V, ~1.2 mA): 6 LED PMU, LED_SYS và LED 3V3 của F4. LED trên rail 5 V–7.4 V giữ KT-0603B |

### Sửa ở lần rà soát 3 (2026-11-27 — trước khi thiết kế PCB 2 lớp 1 oz)

| # | Vấn đề | Cách sửa |
|---|---|---|
| 1 | USB-C trên F4 nối thẳng `VBUS` qua B5819W vào `+5V` gây back-feed qua body diode `TPS54560B` và `Q1` về `VIN` khi rút pin | Đổi `VBUS_USB` + `+5V` đi qua mạch OR-ing 2 × `B5819W` vào đầu vào `LMR51606` 3.3 V (khối 2 & 5 `MainBoard_F4`) |
| 2 | Xung hot-plug 6S qua TVS `SMAJ26A` (clamp 42.1 V) có thể vượt Abs Max 40 V của `PAC1934` CH4 | Thêm điện trở cân xứng 2 × `10 Ω`, tụ lọc vi sai `100 nF` và TVS `SMAJ26A` ngay tại nhánh đo `PAC_S4P/S4N` (khối 12 `PowerBoard`) |
| 3 | Chập dây cổng ngoài XH-4P làm sập nguồn `+5V`/`+3V3` của MCU | Thêm 2 × Polyfuse `500 mA` (`SMD1206P050TF`) tách thành rail `+5V_IO` và `+3V3_IO` cho toàn bộ cổng cảm biến/UART/GPIO/ENC/LIM/AIN |
| 4 | Các cổng tín hiệu ngoài chưa có bảo vệ ESD | Bổ sung 9 × `SRV05-4` (SOT-23-6) bảo vệ CAN, SBUS, UART2/3/4, I2C2, ENC1/2, LIM1–4, AIN1–3 |

## Bảng độ rộng đường dây PCB (2 lớp, đồng 1 oz / 35 µm — IPC-2152)

Áp dụng cho cả `MainBoard_F4` và `PowerBoard` (cài sẵn trong `*.kicad_pro` Netclasses):

| Netclass | Mạng tiêu biểu | Dòng tối đa | Rộng tối thiểu (IPC-2152 1 oz) | Khuyến nghị thiết kế / Đổ đồng | Clearance | Via (Khoan / ĐK ngoài) |
|---|---|---|---|---|---|---|
| `Default` | GPIO, SPI, UART, I2C, PWM, EXTI, SWD | < 0.2 A | 0.15 mm | **0.20 mm** (0.15 mm tại chân LQFP) | 0.20 mm | 0.3 / 0.6 mm |
| `USB_DIFF` | `USB_FS_D*`, `USB_HS_D*`, `USB_DP/DM`, `Net-(U6-D*)` | Tín hiệu | — | **0.35 mm**, khe 0.15 mm (cặp vi sai) | 0.20 mm | 0.3 / 0.6 mm |
| `CAN_DIFF` | `_CANH`, `_CANL` | Tín hiệu | — | **0.25 mm**, khe 0.20 mm | 0.20 mm | 0.3 / 0.6 mm |
| `SENSE_KELVIN` | Shunt Kelvin `INA240` / `PAC1934`, `*_SENSE`, `NTC*`, `AIN*` | < 10 mA | 0.15 mm | **0.20 mm** (đi cặp Kelvin sát nhau) | 0.25 mm | 0.3 / 0.6 mm |
| `PWR_3V3` | `+3V3`, `VDDA`, `_IMU_3V3`, `VENC*` | ≤ 0.6 A | 0.18 mm ($\Delta T=10^\circ\text{C}$) | **0.50 mm** | 0.20 mm | 0.3 / 0.6 mm |
| `PWR_2A` | `VIN_F4`, `VIN_PMU`, `VIN` (F4), `+5V_AUX`, `+5V_IO`, `+3V3_IO`, `VBUS_USB` | 0.5–2.0 A | 0.77 mm ($\Delta T=10^\circ\text{C}$) | **1.20 mm** | 0.25 mm | 0.4 / 0.8 mm (×2 via) |
| `PWR_5A` | `+5V` (F4), `+5V_HOST`, `VSERVO`, `VSBUS`, nút `SW` buck | 3–5 A | 2.8 mm ($\Delta T=10^\circ\text{C}$) / 1.85 mm ($\Delta T=20^\circ\text{C}$) | **2.50 mm** hoặc Polygon | 0.30 mm | 0.4 / 0.8 mm (×4–6 via) |
| `PWR_10A` | `_VMA`, `_VMB` (cầu chì 10 A → KF128 MiniPID) | 10 A | 4.7 mm ($\Delta T=20^\circ\text{C}$) | **4.5 – 5.0 mm** Polygon (hoặc 2 mặt) | 0.35 mm | 0.4 / 0.8 mm (×8–10 via) |
| `PWR_25A` | `_VBAT`, `_VCOM`, `_VSW`, `VIN` (PowerBoard), `_VM0`, `VM` | 20–25 A | 12–16 mm (1 mặt $\Delta T=20^\circ\text{C}$) | **Polygon kép 2 mặt (`F.Cu` + `B.Cu`, rộng 8–12 mm)** + mở solder mask tráng thiếc | 0.40 mm | 0.4 / 0.8 mm (lưới via bước 2 mm, ≥ 16 via) |
| `GND_POWER` | `GND`, `GND_SERVO` | Tới 25 A | Phủ đồng | **Copper Zone 2 mặt** khâu via dày (`GND_SERVO` chỉ nối `GND` tại `NT1`) | 0.25 mm | 0.3–0.4 / 0.6–0.8 mm |

## Trạng thái kiểm tra

| Bo | Hình học (`check.py`) | Netlist so với thiết kế | ERC (kicad-cli) | PCB tách khối (`pcb_blocks.py`) |
|---|---|---|---|---|
| MainBoard_F4 | 0 lỗi | 0 lỗi | 0 vi phạm | 238 footprint, 20 khối, 0 overlap, 0 lỗi net |
| PowerBoard | 0 lỗi | 0 lỗi | 0 vi phạm | 200 footprint, 14 khối, 0 overlap, 0 lỗi net |

## Việc còn tồn trước khi làm PCB

1. **Đã chốt:** N-FET BSC014N06NS + LM74502 thay cho P-FET.
2. **Đã tính:** bù và cuộn cảm cho 3 × TPS54560B (xem mục nguồn). Còn lại: kiểm tra biên pha bằng đo đáp ứng tải.
3. **Kiểm tra gán chân** G431 và F407 bằng CubeMX (xem mục rà soát).
4. **INA240 cấp nguồn 3.3 V:** điện áp ra tối đa khoảng 3.25 V, tương ứng khoảng 32 A. Đặt ngưỡng COMP theo dòng đỉnh thực tế.
5. **LMR51606:** chốt hậu tố tần số (X/Y) và cuộn 22 µH.
6. **Footprint cầu chì** (giá Keystone 3568) và tiết diện đường VM/GND cho dòng khoảng 25 A.
7. **Đầu nối nguồn KF128 5.08 mm** (footprint tương đương Phoenix MKDS 1,5-2-5.08): mọi cổng KF128 trên hai bo đều có chân 1 = dương, chân 2 = GND. J1 của MiniPID cũng là terminal 5.08 mm, nên nối bằng dây trần là khớp. Loại KF128 thường chịu 10–15 A; cổng VM có cầu chì 10 A nên vẫn nằm trong giới hạn này, nhưng cần đối chiếu datasheet của nhà sản xuất đầu nối đã chọn.
8. **Mã LCSC:** phần lớn linh kiện mới chưa có. Bổ sung trước khi đặt JLCPCB.

## Sinh lại schematic

```
cd tools
python f4_board.py      # -> ../MainBoard_F4/MainBoard_F4.kicad_sch
python power_board.py   # -> ../PowerBoard/PowerBoard.kicad_sch
```

`gen.py` chứa phần chung: helper, bố cục khối và tạo project. Chạy lại script sẽ **ghi đè** mọi chỉnh sửa tay trong file `.kicad_sch`.
