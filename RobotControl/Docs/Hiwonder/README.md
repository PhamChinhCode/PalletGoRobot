# Hiwonder ROS Robot Controller (RRC) — Tổng hợp tài liệu

> Thu thập ngày 2026-11-22 từ wiki chính thức và trang sản phẩm Hiwonder.
> Lưu ý: tài liệu chính thức **không có trang riêng cho V1.2**. Wiki chỉ nhắc tới V1.0 và V1.1 (mục 1.1.2 FAQ). Nội dung dưới đây áp dụng chung cho dòng board RRC; khi gặp khác biệt, hãy đối chiếu với board thật (chữ in lụa phiên bản ở mặt sau, ký hiệu trên chip).

## Các file trong thư mục

| File | Nội dung |
| --- | --- |
| [1_Controller_Hardware_Course.md](1_Controller_Hardware_Course.md) | Sơ đồ board, 23 chức năng, FAQ, giải thích schematic (nguồn, motor, servo, IMU, USB, I2C, SWD, …) |
| [2_STM32_Development_Fundamentals.md](2_STM32_Development_Fundamentals.md) | Cài Keil MDK, J-Link, STM32CubeMX; nháy LED; biên dịch & nạp qua USB; debug SWD; FreeRTOS |
| [3_RosRobot_Controller_Program_Analysis.md](3_RosRobot_Controller_Program_Analysis.md) | Phân tích firmware RRC: kiến trúc, LED/buzzer, nút, ADC đo áp, IMU, servo PWM/bus, motor + encoder + PID, tay cầm PS2, SBUS, **giao thức giao tiếp với máy chủ (3.14–3.16)**, Bluetooth, LCD/LVGL |
| [Appendix.md](Appendix.md) | Link Google Drive: SDK ROS1/ROS2, PDF giao thức, firmware gốc `RosRobotControllerM4.hex`, file 3D `STM32.stp`, công cụ nạp, Keil, CubeMX |
| `images/` | Hình minh hoạ từ wiki (đường dẫn ảnh trong các file .md trỏ vào đây) |

## Thông số chính (theo trang sản phẩm)

| Mục | Giá trị |
| --- | --- |
| MCU | STM32F407VET6 — Cortex-M4, 168 MHz, FPU, Flash 512 KB, RAM 192 KB |
| IMU | MPU6050 (trang sản phẩm / mục phần cứng); firmware mới hơn có mục dành cho **QMI8658** — kiểm tra chip trên board của bạn |
| Motor encoder | 4 kênh, điều khiển tốc độ PID (2WD, 4WD, mecanum, omni, Ackermann) |
| Servo PWM | 4 cổng (2 cổng 5 V + 2 cổng điện áp pin) |
| Servo bus (serial) | 2 cổng, điện áp = điện áp nguồn vào |
| USB serial | 2 (cổng 1: nạp firmware/debug; cổng 2: khuyên dùng để giao tiếp với Pi/Jetson) |
| Giao tiếp khác | USB HOST (đầu thu tay cầm), SBUS, I2C (line follower 4/6 kênh), UART Bluetooth, CAN (có chip CAN), LCD/OLED SPI, GPIO + SWD |
| Nguồn vào | DC 7–14 V theo trang sản phẩm (wiki ghi 5–12,6 V) |
| Nguồn ra | Type‑C 5 V 5 A riêng cho Raspberry Pi / Jetson |
| Bảo vệ | Quá nhiệt, ngắn mạch, quá dòng, ngược cực |
| Khác | 2 nút user, 1 LED user, buzzer, nút reset, công tắc nguồn chính + công tắc cho phép motor |
| Kích thước / khối lượng | 85 × 60 mm, 39,5 g, lỗ bắt 57 × 49 mm, PCB 4 lớp |
| Phần mềm | SDK ROS1 & ROS2 (Python 3), mã nguồn firmware đầy đủ |

## Nguồn

- Wiki: https://wiki.hiwonder.com/projects/ROS-Robot-Control-Board/en/latest/
- Trang sản phẩm: https://www.hiwonder.com/products/ros-robot-control
- Tài nguyên (Google Drive): https://drive.google.com/drive/folders/1ITrr0a_EAi3al5hOrIHmCNFlZunjZ0LM
