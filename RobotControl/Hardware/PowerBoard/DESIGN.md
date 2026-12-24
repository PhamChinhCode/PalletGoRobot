# PowerBoard — bo nguồn với PMU STM32G431RBT6 (V1.0)

Kiến trúc tổng thể, gán chân PMU, logic E-stop và các giao tiếp: [../SYSTEM_ARCHITECTURE.md](../SYSTEM_ARCHITECTURE.md).

| # | Khối |
|---|---|
| 1 | XT60 (pin 2S–6S, ≤ 25.2 V), LM74502 + 2 × BSC014N06NS (chống ngược + công tắc SW1, khởi động mềm nhờ GATE 60 µA), TVS SMAJ26A, đo dòng tổng (2 mΩ + INA240A2), VBAT_SENSE 82k/10k |
| 2 | Nguồn phụ luôn bật: LMR51606 5V_AUX (OR với VBUS USB) → LMR51606 3V3 |
| 3 | PMU STM32G431RBT6, HSE 16 MHz (tùy chọn, cùng mã MiniPID) |
| 4 | SWD, RESET, BOOT0, UART debug |
| 5 | USB-C cấu hình / log / DFU |
| 6 | Rail motor VM: BSC014N06NS + LM74502 (MOTOR_ON ∧ SW2 ∧ ¬ESTOP, khởi động mềm), 2 mΩ + INA240A2, 2 × cầu chì 10 A → 2 × KF128 MiniPID |
| 7 | Đầu nối E-stop thường đóng |
| 8 | TPS54560B 5 V/5 A → USB-C 5V_HOST (PAC CH1) |
| 9 | TPS54560B 5/6 V (JP1) → KF128 VSERVO (PAC CH2), bị E-stop cắt |
| 10 | TPS54560B 7.36 V → KF128 VSBUS (PAC CH3), bị E-stop cắt |
| 11 | PAC1934 (4 kênh dòng/áp, I2C3) + 2 × NTC |
| 12 | Header 2×4 nối bo F4: VIN_F4 (polyfuse 2 A/33 V + shunt 10 mΩ PAC CH4 + lọc 2×10 Ω / 100 nF + TVS SMAJ26A chống xung hot-plug 6S), I2C1, PMU_INT |
| 13 | Nút nguồn, 4 LED mức pin, LED lỗi, LED chạy (LED đỏ KT-0603R vì chạy từ GPIO 3.3 V), còi MLT-8530 SMD, header mở rộng 2×4 |
| 14 | Lỗ bắt vít |

## PCB (2 lớp, 1 oz đồng)
- Đã tách 14 khối chức năng thành từng khung riêng trên `PowerBoard.kicad_pcb` (200 footprint, 0 lỗi courtyard overlap, 0 sai lệch net), kèm Netclass theo chuẩn IPC-2152 trong `PowerBoard.kicad_pro` và ảnh xem trước tại `../pcb_review/`.
- Sinh lại schematic: `cd ../tools && python power_board.py`. Lệnh này ghi đè `PowerBoard.kicad_sch`.
- Sinh lại PCB tách khối: `"C:\Program Files\KiCad\10.0\bin\python.exe" ../tools/pcb_blocks.py`.
