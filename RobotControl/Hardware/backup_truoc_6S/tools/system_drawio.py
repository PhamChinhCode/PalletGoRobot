"""Generate ../SystemDiagram.drawio: editable multi-page draw.io description of the Robot Controller V2 system.

Pages: 1 tong quan he thong, 2 bo nguon (PMU), 3 bo F4 (gan chan), 4 giao thuc & an toan, 5 mo rong & chuyen doi.
Run:  python system_drawio.py
"""
import os
from xml.sax.saxutils import escape

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'SystemDiagram.drawio')

C = {  # fill, stroke
    'f4': ('#dae8fc', '#6c8ebf'), 'pwr': ('#ffe6cc', '#d79b00'), 'mp': ('#d5e8d4', '#82b366'),
    'ext': ('#f5f5f5', '#666666'), 'pmu': ('#e1d5e7', '#9673a6'), 'warn': ('#f8cecc', '#b85450'),
    'note': ('#fff2cc', '#d6b656'), 'w': ('#ffffff', '#6c8ebf'),
}
LINE = {  # color, width, dashed
    'power': ('#d6232b', 3, 0), 'i2c': ('#1f6fd6', 2, 0), 'uart': ('#2e9e44', 2, 0), 'usb': ('#7b3fb5', 2, 0),
    'can': ('#e07b00', 2, 0), 'spi': ('#b5367e', 2, 0), 'sig': ('#555555', 1.5, 1), 'int': ('#d6232b', 2, 1),
}
LEGEND = [('power', 'Nguồn công suất (VIN / VM / rail servo / 5 V)'), ('i2c', 'I2C'), ('uart', 'UART / USART'),
          ('usb', 'USB'), ('can', 'CAN'), ('spi', 'SPI'), ('sig', 'PWM / SBUS / GPIO / analog'),
          ('int', 'Ngắt / E-stop (tích cực mức thấp)')]


class Page:
    def __init__(self, name):
        self.name, self.cells, self.n = name, [], 0

    def nid(self, p):
        self.n += 1
        return f'{p}{self.n}'

    def v(self, label, x, y, w, h, kind='ext', parent='1', style='', id=None):
        id = id or self.nid('v')
        fill, stroke = C[kind]
        st = (f'rounded=1;arcSize=6;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};fontSize=11;'
              'align=left;verticalAlign=top;spacingLeft=6;spacingTop=4;spacingRight=4;' + style)
        self.cells.append(f'<mxCell id="{id}" value="{escape(label, {chr(34): "&quot;"})}" style="{st}" vertex="1" '
                          f'parent="{parent}"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        return id

    def lane(self, label, x, y, w, h, kind, id=None):
        id = id or self.nid('g')
        fill, stroke = C[kind]
        st = (f'swimlane;startSize=34;rounded=1;arcSize=2;html=1;whiteSpace=wrap;fillColor={fill};strokeColor={stroke};'
              'fontStyle=1;fontSize=15;swimlaneFillColor=#fbfbfb;container=1;collapsible=0;')
        self.cells.append(f'<mxCell id="{id}" value="{escape(label, {chr(34): "&quot;"})}" style="{st}" vertex="1" parent="1">'
                          f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        return id

    def text(self, label, x, y, w, h, size=11, style=''):
        id = self.nid('t')
        st = f'text;html=1;whiteSpace=wrap;align=left;verticalAlign=top;fontSize={size};' + style
        self.cells.append(f'<mxCell id="{id}" value="{escape(label, {chr(34): "&quot;"})}" style="{st}" vertex="1" parent="1">'
                          f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        return id

    def e(self, src, tgt, label, kind, ex=None, en=None, pts=(), both=False, lx=None):
        id = self.nid('e')
        color, width, dashed = LINE[kind]
        st = (f'edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;jumpStyle=arc;jumpSize=10;'
              f'strokeColor={color};strokeWidth={width};dashed={dashed};fontSize=10;fontColor={color};'
              f'labelBackgroundColor=#ffffff;endArrow=block;endFill=1;'
              + ('startArrow=block;startFill=1;' if both else ''))
        if ex:
            st += f'exitX={ex[0]};exitY={ex[1]};exitDx=0;exitDy=0;'
        if en:
            st += f'entryX={en[0]};entryY={en[1]};entryDx=0;entryDy=0;'
        geo = '<mxGeometry relative="1" as="geometry">'
        if lx is not None:
            geo = f'<mxGeometry x="{lx}" relative="1" as="geometry">'
        if pts:
            geo += '<Array as="points">' + ''.join(f'<mxPoint x="{a}" y="{b}"/>' for a, b in pts) + '</Array>'
        geo += '</mxGeometry>'
        self.cells.append(f'<mxCell id="{id}" value="{escape(label, {chr(34): "&quot;"})}" style="{st}" edge="1" '
                          f'parent="1" source="{src}" target="{tgt}">{geo}</mxCell>')
        return id

    def legend(self, x, y, kinds=None):
        rows = [r for r in LEGEND if kinds is None or r[0] in kinds]
        lid = self.v('<b>Chú giải đường nối</b>', x, y, 330, 34 + 24 * len(rows), 'ext', style='fillColor=#ffffff;')
        for i, (k, name) in enumerate(rows):
            color, width, dashed = LINE[k]
            yy = 38 + 24 * i
            self.cells.append(f'<mxCell id="{self.nid("l")}" value="" style="endArrow=block;endFill=1;html=1;strokeColor={color};'
                              f'strokeWidth={width};dashed={dashed};" edge="1" parent="{lid}"><mxGeometry relative="1" as="geometry">'
                              f'<mxPoint x="10" y="{yy}" as="sourcePoint"/><mxPoint x="70" y="{yy}" as="targetPoint"/>'
                              '</mxGeometry></mxCell>')
            self.cells.append(f'<mxCell id="{self.nid("lt")}" value="{escape(name)}" style="text;html=1;align=left;verticalAlign=middle;'
                              f'fontSize=11;" vertex="1" parent="{lid}"><mxGeometry x="80" y="{yy - 10}" width="245" height="20" '
                              'as="geometry"/></mxCell>')
        return lid

    def xml(self, w, h):
        return (f'<diagram id="{self.name[:12].replace(" ", "_")}" name="{escape(self.name)}"><mxGraphModel dx="{w}" dy="{h}" grid="1" '
                f'gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" '
                f'pageWidth="{w}" pageHeight="{h}" math="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
                + ''.join(self.cells) + '</root></mxGraphModel></diagram>')


B = '<br>'


def page_overview():
    p = Page('1. Tổng quan hệ thống')
    p.text('<b style="font-size:22px">Robot Controller V2: bo F4 + bo nguồn (PMU) + 2 × MiniPID</b>' + B +
           'Sơ đồ khối kết nối, giao thức và ngoại vi. Chi tiết từng bo ở trang 2 và 3; giao thức và an toàn ở trang 4; mở rộng và chuyển đổi ở trang 5.',
           40, 10, 1200, 50, 12)
    bat = p.v('<b>Pin LiPo 2S–4S</b>' + B + '7.4–16.8 V, dòng đỉnh hệ thống ~25 A' + B + 'Đầu nối XT60', 40, 90, 220, 80, 'warn')
    est = p.v('<b>Nút E-stop (thường đóng)</b>' + B + 'XH-2P trên bo nguồn' + B + 'Nhấn / đứt dây / rút = DỪNG', 40, 250, 220, 80, 'warn')
    pi = p.v('<b>Máy tính nhúng (Pi / Jetson)</b>' + B + 'ROS 2: lập kế hoạch, SLAM, camera' + B +
             'Nguồn: USB-C 5V_HOST 5 A từ bo nguồn' + B + 'Dữ liệu: USB FS (CDC) với bo F4', 1290, 90, 290, 100, 'ext')

    pb = p.lane('BO NGUỒN — PMU STM32G431RBT6 (PowerBoard)', 300, 70, 640, 400, 'pwr', id='pb')
    p.v('<b>Bảo vệ đầu vào</b>' + B + 'LM74502 + 2 × N-FET BSC014N06NS' + B + 'Chống ngược + SW1 (cắt cả PMU), TVS' + B +
        'Shunt 2 mΩ + INA240A2 → I_BAT', 20, 44, 190, 100, 'w', parent=pb)
    p.v('<b>Nguồn phụ luôn bật</b>' + B + 'LMR51606 → 5V_AUX (OR VBUS USB)' + B + 'LMR51606 thứ hai → 3V3 cho PMU, PAC, INA', 225, 44, 190, 100,
        'w', parent=pb)
    p.v('<b>PMU STM32G431RBT6</b>' + B + '• COMP2/COMP4 + DAC3 → TIM1 break → cắt VM (~µs)' + B +
        '• OPAMP2/3 PGA: đo dòng nhỏ chính xác' + B + '• I2C1 slave → F4; I2C3 master → PAC1934' + B +
        '• USB-C: cấu hình / log / DFU' + B + '• Watchdog heartbeat của F4 (200 ms)' + B + '• Đếm mAh, tự nhận 2S/3S/4S',
        430, 44, 190, 186, 'pmu', parent=pb)
    p.v('<b>Rail motor VM</b>' + B + 'N-FET + LM74502: MOTOR_ON ∧ SW2 ∧ ¬ESTOP' + B + 'Shunt 2 mΩ + INA240A2 → I_VM' + B +
        '2 × KF128, cầu chì 10 A mỗi cổng', 20, 158, 190, 100, 'w', parent=pb)
    p.v('<b>3 × buck TPS54560B (5 A)</b>' + B + '• 5V_HOST 5.0 V → USB-C (Pi)' + B + '• VSERVO 5/6 V (JP1) → KF128' + B +
        '• VSBUS 7.36 V → KF128' + B + 'EN do PMU; E-stop ép EN servo = 0', 225, 158, 190, 100, 'w', parent=pb)
    p.v('<b>Đo lường</b>' + B + 'PAC1934: CH1 5V_HOST, CH2 VSERVO, CH3 VSBUS, CH4 VIN_F4' + B + 'NTC1 (FET), NTC2 (buck)' + B +
        'VBAT_SENSE, VM_SENSE', 20, 272, 190, 110, 'w', parent=pb)
    p.v('<b>Giao diện</b>' + B + 'Nút nguồn mềm, 4 LED mức pin' + B + 'LED lỗi, LED chạy (LED đỏ, GPIO 3.3 V)' + B + 'Còi MLT-8530 PWM' + B +
        'Header EXT 2×4 (ADC, USART2) — đo cell / mở rộng', 225, 272, 190, 110, 'w', parent=pb)
    p.v('<b>Header 2×4 → F4</b>' + B + '1-2 VIN_F4 · 3-4-8 GND' + B + '5 SDA · 6 SCL (I2C1)' + B + '7 PMU_INT', 430, 244, 190, 138,
        'note', parent=pb)

    mpa = p.v('<b>MiniPID A (F103C8)</b>' + B + '2 × DRV8871 → M1, M2 (PH2.0-6P)' + B + 'Encoder A/B 3V3, PID nội' + B +
              'J1 VIN · J5 UART · J6 I2C' + B + '<i>Trong hệ này: không lắp R11/R12</i>', 30, 590, 240, 120, 'mp', id='mpa')
    mpb = p.v('<b>MiniPID B (F103C8)</b>' + B + '2 × DRV8871 → M3, M4 (PH2.0-6P)' + B + 'Encoder A/B 3V3, PID nội' + B +
              'J1 VIN · J5 UART · J6 I2C' + B + '<i>Trong hệ này: không lắp R11/R12</i>', 30, 790, 240, 120, 'mp', id='mpb')
    mot = p.v('<b>4 động cơ DC có encoder</b>' + B + 'A: M1, M2 · B: M3, M4' + B + 'Encoder Hall 3.3 V (5 V: kiểm tra mức)' + B + 'I_trip DRV8871 ≈ 2.9 A / kênh',
        30, 960, 240, 90, 'ext', id='mot')

    f4 = p.lane('BO F4 — STM32F407VET6 (MainBoard_F4)', 300, 540, 920, 600, 'f4', id='f4')
    cw, ch = 205, 150
    X = [15, 240, 465, 695]
    Y = [44, 214, 384]
    f4pw = p.v('<b>Nguồn F4 + kết nối PMU</b>' + B + 'Header 2×4 (VIN_PMU, I2C1, PMU_INT→PC8)' + B + 'hoặc XH-2P chạy độc lập' + B +
               'Polyfuse 2 A, P-FET, TVS' + B + 'TPS54560B 5 V/5 A → LMR51606 3V3' + B + 'VIN_SENSE → PC0', X[0], Y[0], cw, ch, 'w', parent=f4, id='f4pw')
    p.v('<b>STM32F407VET6</b> — Cortex-M4F 168 MHz, 512 KB flash, LQFP100' + B + 'HSE 16 MHz · SWD (PA13/PA14) · nút RESET / BOOT0' + B +
        'Timer: TIM8 còi (PC9), TIM9/10/11 servo, TIM1/2/3/5 cho encoder / 4 trục STEP' + B +
        'UART: USART1 debug, USART2 SBUS/UART2, USART3 servo bus/UART3, UART4, UART5 BLE, USART6 MiniPID' + B +
        'I2C1 (MiniPID + PMU), I2C2 mở rộng · SPI1 IMU, SPI2 LCD + đầu nối, SPI3 flash · CAN1 · OTG_FS + OTG_HS',
        X[1], Y[0], 430, ch, 'f4', parent=f4, id='mcu')
    f4sv = p.v('<b>Servo (nguồn riêng)</b>' + B + '4 × PWM: PE5/PE6 TIM9, PB8 TIM10, PB9 TIM11' + B + 'Servo bus: PD8 USART3 half-duplex (JP2)' +
               B + 'VSERVO / VSBUS qua KF128' + B + 'GND_SERVO nối GND tại NT1', X[3], Y[0], cw, ch, 'w', parent=f4, id='f4sv')
    f4mp = p.v('<b>Bus MiniPID</b>' + B + 'UART: USART6 PC6 TX / PC7 RX' + B + '  2 × PicoBlade song song, kéo lên 10k' + B +
               'I2C: I2C1 PB6 / PB7' + B + '  2 × PicoBlade song song, kéo lên 4.7k' + B + 'Chân 3V3 MiniPID: NC; R11/R12 MiniPID: không lắp', X[0], Y[1], cw, ch, 'w',
               parent=f4, id='f4mp')
    p.v('<b>IMU ICM-42605 (SPI1)</b>' + B + 'SCK PA5 · MISO PA6 · MOSI PA7' + B + 'CS PA4 · INT1 PC4 · INT2 PC5' + B +
        '6 trục, nguồn lọc ferrite' + B + 'Fusion trên F4 (Mahony/EKF)', X[1], Y[1], cw, ch, 'w', parent=f4)
    p.v('<b>Cổng XH-4P + SPI flash</b>' + B + '2 × encoder / bước: TIM1 PE9/11, TIM5 PA0/1' + B + '4 × công tắc hành trình (8 EXTI)' + B +
        '3 × analog (PA2, PA3, PB0, PB1, PC1)' + B + '4 × GPIO (PD4, PE8, PE3, PE4, PD7, PA8, PE15)' + B + 'SPI flash 16 MB: SPI3, CS PA15', X[2], Y[1], cw, ch, 'w', parent=f4)
    f4us = p.v('<b>USB × 3</b>' + B + 'USB-C device PA11/PA12: CDC + DFU' + B + 'USB-C debug: CH9102F ↔ USART1' + B +
               'USB-A host: OTG_HS PB14/PB15 (tay cầm)' + B + 'ESD USBLC6 trên cả 3', X[3], Y[1], cw, ch, 'w', parent=f4, id='f4us')
    p.v('<b>Giao diện</b>' + B + 'LCD ST7735 (SPI2 PB13/PC3, CS PD12, DC PD13, RES PD14, BLK PD15)' + B + 'Nút KEY1 PE0, KEY2 PE1' + B +
        'LED PE10 (đỏ) · còi MLT-8530 PC9 (TIM8_CH4)', X[0], Y[2], cw, ch, 'w', parent=f4)
    f4ex = p.v('<b>Cổng mở rộng</b>' + B + 'I2C2 XH-4P (PB10/PB11, kéo lên 4.7k)' + B + 'UART2 XH-4P (PD5/PD6, qua JP3)' + B +
               'UART3 XH-4P (PD8/PD9, qua JP2)' + B + 'UART4 XH-4P (PC10/PC11)' + B + 'SPI2 XH-6P (CS PB12, chung bus LCD)',
               X[1], Y[2], cw, ch, 'w', parent=f4, id='f4ex')
    f4cn = p.v('<b>CAN bus</b>' + B + 'CAN1 PD0 RX / PD1 TX' + B + 'SN65HVD230 3.3 V → XH-3P' + B + 'Điện trở 120 Ω qua solder jumper' + B +
               'Mở rộng module CAN khác', X[2], Y[2], cw, ch, 'w', parent=f4, id='f4cn')
    f4rc = p.v('<b>Điều khiển từ xa</b>' + B + 'SBUS: AO3400A đảo mức (cổng qua 1k) → JP3 → PD6 (USART2 100 kbaud 8E2)' + B +
               'BLE HC-08: UART5 PC12 TX / PD2 RX (socket dùng được như UART5)', X[3], Y[2], cw, ch, 'w', parent=f4, id='f4rc')

    sv1 = p.v('<b>4 × servo PWM</b>' + B + '50–330 Hz, 5/6 V', 1290, 590, 250, 54, 'ext')
    sv2 = p.v('<b>2 × servo bus</b> (LX / SCS)' + B + '7.4 V, 115.2k–1 Mbaud', 1290, 660, 250, 54, 'ext')
    pc = p.v('<b>Máy tính PC</b>' + B + 'Nạp / debug / log qua USB-C', 1290, 770, 250, 54, 'ext')
    gp = p.v('<b>Tay cầm USB</b> (PS2/Xbox receiver)', 1290, 840, 250, 40, 'ext')
    rc = p.v('<b>Bộ thu RC SBUS</b>' + B + 'FrSky / Futaba / ELRS', 1290, 930, 250, 54, 'ext')
    ble = p.v('<b>Module BLE HC-08</b> hoặc thiết bị UART5', 1290, 1010, 250, 40, 'ext')

    i2cs = p.v('<b>Cảm biến I2C</b>' + B + 'ToF, OLED, IMU phụ, encoder từ', 300, 1200, 200, 54, 'ext')
    uarts = p.v('<b>Thiết bị UART</b>' + B + 'GPS, LiDAR, ESP32, Pi UART', 520, 1200, 200, 54, 'ext')
    spis = p.v('<b>Thiết bị SPI</b>' + B + 'Thẻ SD, ADC ngoài, màn hình', 740, 1200, 200, 54, 'ext')
    cann = p.v('<b>Mạng CAN</b>' + B + 'Module CAN khác, PMU tương lai', 960, 1200, 200, 54, 'ext')

    # power
    p.e(bat, pb, 'XT60 · VIN 2S–4S', 'power', ex=(1, 0.5), en=(0, 0.15))
    p.e(est, pb, 'Vòng NC · XH-2P', 'int', ex=(1, 0.5), en=(0, 0.47))
    p.e(pb, pi, 'USB-C 5V_HOST 5 A', 'power', ex=(1, 0.1), en=(0, 0.5))
    p.e(pb, mpa, 'VM · KF128 · 10 A', 'power', ex=(0, 0.75), en=(0.5, 0), pts=[(150, 370)])
    p.e(pb, mpb, 'VM · KF128 · 10 A', 'power', ex=(0, 0.9), en=(0, 0.5), pts=[(20, 430), (20, 850)])
    p.e(pb, f4pw, 'VIN_F4', 'power', ex=(0.06, 1), en=(0.25, 0))
    p.e(pb, f4pw, 'I2C1', 'i2c', ex=(0.18, 1), en=(0.6, 0), both=True)
    p.e(pb, f4pw, 'PMU_INT', 'int', ex=(0.28, 1), en=(0.92, 0), pts=[(480, 510), (500, 510)])
    p.e(pb, f4sv, 'VSERVO', 'power', ex=(1, 0.75), en=(0.3, 0), pts=[(1060, 370)])
    p.e(pb, f4sv, 'VSBUS', 'power', ex=(1, 0.55), en=(0.7, 0), pts=[(1140, 290)])
    # MiniPID data
    p.e(f4mp, mpa, 'USART6 115200–1M', 'uart', ex=(0, 0.3), en=(1, 0.5), both=True)
    p.e(f4mp, mpb, 'I2C1 / USART6', 'i2c', ex=(0, 0.7), en=(1, 0.5), both=True)
    p.e(mpa, mot, '', 'power', ex=(1, 0.9), en=(1, 0.5), pts=[(285, 698), (285, 1000)])
    p.e(mpb, mot, 'M3, M4', 'power', ex=(0.5, 1), en=(0.5, 0))
    # F4 externals
    p.e(f4sv, sv1, 'PWM', 'sig', ex=(1, 0.35), en=(0, 0.5))
    p.e(f4sv, sv2, 'Half-duplex', 'uart', ex=(1, 0.75), en=(0, 0.5), both=True)
    p.e(f4us, pi, 'USB FS CDC', 'usb', ex=(1, 0.15), en=(0.5, 1), pts=[(1250, 777), (1250, 240), (1435, 240)], both=True)
    p.e(f4us, pc, 'USB-C CH9102', 'usb', ex=(1, 0.45), en=(0, 0.5), both=True)
    p.e(f4us, gp, 'USB-A host', 'usb', ex=(1, 0.8), en=(0, 0.5), both=True)
    p.e(rc, f4rc, 'SBUS (đảo mức)', 'sig', ex=(0, 0.5), en=(1, 0.3))
    p.e(f4rc, ble, 'UART5', 'uart', ex=(1, 0.75), en=(0, 0.5), both=True)
    p.e(f4ex, i2cs, 'I2C2', 'i2c', ex=(0.2, 1), en=(0.5, 0), both=True)
    p.e(f4ex, uarts, 'UART2/3/4', 'uart', ex=(0.5, 1), en=(0.5, 0), both=True)
    p.e(f4ex, spis, 'SPI2', 'spi', ex=(0.8, 1), en=(0.5, 0), both=True)
    p.e(f4cn, cann, 'CAN 1 Mbps', 'can', ex=(0.5, 1), en=(0.5, 0), both=True)

    p.legend(1620, 90)
    p.v('<b>Ghi chú hệ thống</b>' + B +
        '1. Dòng lớn (motor, servo, Pi) không đi qua mạch logic của bo F4. Servo dùng GND_SERVO, nối GND logic tại 1 điểm (NT1).' + B +
        '2. Mọi lỗi đều về trạng thái TẮT: chân EN và gate có điện trở kéo xuống; E-stop cắt VM và 2 buck servo bằng phần cứng.' + B +
        '3. F4 ↔ PMU chỉ dùng I2C1 + PMU_INT. F4 ghi HEARTBEAT ≤ 200 ms; mất nhịp → PMU cắt motor và servo.' + B +
        '4. MiniPID: phần cứng có sẵn cả bus UART và I2C. Firmware chọn chế độ (xem trang 4).' + B +
        '5. Nối đất hình sao tại bo nguồn: dòng motor về qua dây GND của KF128, không qua cáp tín hiệu.' + B +
        '6. Bo F4 chạy độc lập được (XH-2P), ví dụ xe nhỏ không dùng PMU.' + B +
        '7. Đầu nối nguồn giữa các bo: KF128 5.08 mm, chân 1 = dương, chân 2 = GND.',
        1620, 330, 330, 330, 'note')
    p.v('<b>Khả năng mở rộng (chi tiết trang 5)</b>' + B +
        '• Tối đa 4 MiniPID = 8 động cơ (cáp chia; VM 2 × 10 A)' + B +
        '• Tối đa 4 trục STEP: ENC1/2 + AIN1/2 (TIM1/5/2/3)' + B +
        '• Encoder phần cứng trên F4: tối đa 2' + B +
        '• Tối đa 5 UART ra ngoài (đổi SBUS / servo bus bằng JP3 / JP2)' + B +
        '• I2C2: PCA9685 (+16 servo), MCP23017, ADS1115' + B +
        '• CAN1: bo con; CAN2 nếu bỏ SPI2 + LCD' + B +
        '• PMU EXT 2×4: đo áp từng cell pin, BMS, quạt',
        1620, 680, 330, 210, 'mp')
    return p, 2000, 1300


def page_power():
    p = Page('2. Bo nguồn (PMU) chi tiết')
    p.text('<b style="font-size:20px">Bo nguồn — luồng năng lượng và mạch PMU STM32G431RBT6</b>', 40, 10, 1200, 40, 12)
    bat = p.v('<b>XT60</b>' + B + 'Pin 2S–4S', 40, 120, 130, 60, 'warn')
    prot = p.v('<b>LM74502 + Q1/Q2</b>' + B + '2 × BSC014N06NS ngược chiều' + B + 'Chống ngược, khởi động mềm', 220, 110, 170, 80, 'pwr')
    sw1 = p.v('<b>SW1 → EN</b>' + B + 'OFF = EN thấp, cắt cả PMU' + B + 'TVS SMAJ18A', 440, 110, 170, 80, 'pwr')
    ibat = p.v('<b>Shunt 2 mΩ + INA240A2</b>' + B + '50 V/V → 0.1 V/A' + B + 'I_BAT → PB0', 660, 110, 180, 80, 'pwr')
    vin = p.v('<b>VIN bus</b>' + B + 'Tụ 10 µF + 100 µF' + B + 'VBAT_SENSE 10k/57k → PC0', 890, 110, 180, 80, 'pwr')
    aux = p.v('<b>Nguồn phụ</b>' + B + 'LMR51606 5.6 V/0.6 A → B5819W → 5V_AUX' + B + 'VBUS USB-C → B5819W → 5V_AUX' + B +
              'LMR51606 → 3V3 (PMU, INA, PAC, LED)', 1120, 100, 260, 100, 'pwr')
    q3 = p.v('<b>Q3 công tắc motor</b>' + B + 'BSC014N06NS + LM74502' + B + 'EN = MOTOR_ON qua SW2' + B + 'ESTOP = 1 kẹp EN (phần cứng)', 40, 320, 190, 90, 'pwr')
    ivm = p.v('<b>Shunt 2 mΩ + INA240A2</b>' + B + '50 V/V → 0.1 V/A' + B + 'I_VM → PA7' + B + 'VM_SENSE → PC1', 40, 450, 190, 90, 'pwr')
    out = p.v('<b>2 × cầu chì 10 A → 2 × KF128</b>' + B + 'MiniPID A / MiniPID B', 40, 580, 190, 60, 'ext')
    bk1 = p.v('<b>TPS54560B 5 V / 5 A</b>' + B + 'EN ← PC10 (EN_5VH)' + B + 'Shunt 10 mΩ → PAC CH1' + B + '→ USB-C 5V_HOST (Rp 10k)', 300, 320, 210, 90, 'pwr')
    bk2 = p.v('<b>TPS54560B 5/6 V / 5 A</b>' + B + 'EN ← PC11 (EN_SPWM), ESTOP kẹp EN' + B + 'JP1: nối = 5.0 V, cắt = 6.0 V' + B +
              'Shunt 10 mΩ → PAC CH2 → KF128', 540, 320, 230, 90, 'pwr')
    bk3 = p.v('<b>TPS54560B 7.36 V / 5 A</b>' + B + 'EN ← PC12 (EN_SBUS), ESTOP kẹp EN' + B + 'Pin 2S: chạy dropout' + B +
              'Shunt 10 mΩ → PAC CH3 → KF128', 800, 320, 230, 90, 'pwr')
    f4o = p.v('<b>Nhánh F4</b>' + B + 'Polyfuse 2 A + shunt 10 mΩ (PAC CH4)' + B + '→ header 2×4 chân 1-2', 1060, 320, 230, 90, 'pwr')

    mcu = p.lane('PMU STM32G431RBT6 (LQFP-64)', 300, 480, 1000, 440, 'pmu', id='pmu')
    p.v('<b>Analog bảo vệ nhanh</b>' + B + 'PB0 I_BAT → COMP4_INP + OPAMP3 PGA' + B + 'PA7 I_VM → COMP2_INP + OPAMP2 PGA' + B +
        'Ngưỡng: DAC3 nội · COMP → TIM1_BKIN' + B + 'PA8 MOTOR_ON = TIM1_CH1 → EN LM74502', 20, 44, 230, 120, 'w', parent=mcu)
    p.v('<b>ADC</b>' + B + 'PC0 VBAT_SENSE · PC1 VM_SENSE' + B + 'PC2 NTC1 (FET) · PC3 NTC2 (buck)' + B + 'EXT: PA1, PA2, PA3, PA5, PC4 (đo cell)',
        270, 44, 230, 120, 'w', parent=mcu)
    p.v('<b>Điều khiển rail</b>' + B + 'PC10 EN_5VH · PC11 EN_SPWM · PC12 EN_SBUS' + B + 'Kéo xuống 100k: mặc định TẮT' + B +
        'PA0 ESTOP (đọc trạng thái)', 520, 44, 230, 120, 'w', parent=mcu)
    p.v('<b>Giao tiếp</b>' + B + 'I2C1 slave PA15/PB7 → F4' + B + 'PB2 PMU_INT open-drain → F4 PC8' + B + 'I2C3 master PC8/PC9 → PAC1934' + B +
        'PB11 PAC_ALERT · USART1 debug PA9/PA10', 770, 44, 210, 120, 'w', parent=mcu)
    p.v('<b>USB / nạp</b>' + B + 'USB FS PA11/PA12 (HSI48 + CRS)' + B + 'SWD PA13/PA14 + NRST' + B + 'PB8 BOOT0: kéo xuống 10k + nút', 20, 184, 230, 100, 'w', parent=mcu)
    p.v('<b>Giao diện</b>' + B + 'PC6 nút nguồn · PB12–15 LED mức pin' + B + 'PB10 LED lỗi · PC13 LED chạy' + B + 'PB5 còi thụ động (TIM3_CH2)',
        270, 184, 230, 100, 'w', parent=mcu)
    p.v('<b>PAC1934 (I2C3)</b>' + B + 'CH1 5V_HOST · CH2 VSERVO' + B + 'CH3 VSBUS · CH4 VIN_F4' + B + 'Áp + dòng + tích lũy năng lượng', 520, 184, 230, 100,
        'w', parent=mcu)
    p.v('<b>Clock / nguồn</b>' + B + 'HSE 16 MHz (tùy chọn)' + B + 'VDDA qua ferrite, 5 × 100 nF + 2.2 µF' + B + 'Chân trống: PA4, PA6, PB1, PB3, PB4, PB9, PC5, PC7',
        770, 184, 210, 100, 'w', parent=mcu)
    p.v('<b>Firmware PMU (đề xuất)</b>' + B +
        'Máy trạng thái OFF → CHECK → RAIL_5V → RAIL_SERVO → WAIT_F4 → RUN → FAULT. Đếm mAh và log lỗi vào flash. '
        'Bảng thanh ghi I2C chung kiểu với MiniPID (trang 4). Cảnh báo pin yếu theo số cell; cắt sâu khi xuống 3.3 V/cell.',
        20, 304, 960, 110, 'note', parent=mcu)
    est = p.v('<b>E-stop NC (XH-2P)</b>' + B + 'Kéo lên 10k: nhấn = 1' + B + 'AO3400A kẹp EN LM74502 (VM) và EN 2 buck servo', 1340, 320, 240, 90, 'warn')

    p.e(bat, prot, '', 'power')
    p.e(prot, sw1, '', 'power')
    p.e(sw1, ibat, '', 'power')
    p.e(ibat, vin, 'VIN', 'power')
    p.e(vin, aux, '', 'power')
    p.e(vin, q3, '', 'power', ex=(0.1, 1), en=(0.5, 0), pts=[(908, 260), (135, 260)])
    p.e(vin, bk1, '', 'power', ex=(0.3, 1), en=(0.5, 0), pts=[(944, 270), (405, 270)])
    p.e(vin, bk2, '', 'power', ex=(0.5, 1), en=(0.5, 0), pts=[(980, 280), (655, 280)])
    p.e(vin, bk3, '', 'power', ex=(0.7, 1), en=(0.5, 0), pts=[(1016, 290), (915, 290)])
    p.e(vin, f4o, '', 'power', ex=(0.9, 1), en=(0.5, 0), pts=[(1052, 300), (1175, 300)])
    p.e(q3, ivm, 'VM', 'power')
    p.e(ivm, out, '', 'power')
    p.e(mcu, q3, 'MOTOR_ON', 'sig', ex=(0, 0.1), en=(1, 0.8), pts=[(270, 524), (270, 392)])
    p.e(est, mcu, 'ESTOP → PA0', 'int', ex=(0.5, 1), en=(1, 0.2))
    p.legend(1340, 480, kinds=['power', 'sig', 'int'])
    return p, 1640, 960


def tbl(title, rows):
    h = f'<b>{title}</b><table style="font-size:10px;border-collapse:collapse;margin-top:4px">'
    for r in rows:
        h += '<tr>' + ''.join(f'<td style="border:1px solid #bbb;padding:1px 4px">{c}</td>' for c in r) + '</tr>'
    return h + '</table>'


def page_f4():
    p = Page('3. Bo F4 — gán chân')
    p.text('<b style="font-size:20px">Bo F4 — ngoại vi và gán chân STM32F407VET6</b>', 40, 10, 1200, 40, 12)
    groups = [
        ('MiniPID / PMU', [('USART6 TX/RX', 'PC6 / PC7', 'Bus UART MiniPID'), ('I2C1 SCL/SDA', 'PB6 / PB7', 'MiniPID + PMU'),
                           ('PMU_INT', 'PC8', 'EXTI8, kéo lên 10k')]),
        ('Servo', [('Servo PWM 1–4', 'PE5, PE6, PB8, PB9', 'TIM9 CH1/2, TIM10, TIM11'), ('Servo bus / UART3', 'PD8 (JP2), PD9', 'USART3')]),
        ('Điều khiển từ xa', [('SBUS / UART2', 'PD6 (JP3), PD5', 'USART2 100k 8E2'), ('BLE HC-08', 'PC12 / PD2', 'UART5')]),
        ('USB', [('USB device', 'PA11 / PA12', 'OTG_FS CDC + DFU'), ('Debug', 'PA9 / PA10', 'USART1 ↔ CH9102F'),
                 ('USB host', 'PB14 / PB15', 'OTG_HS FS PHY')]),
        ('Cảm biến', [('IMU SPI1', 'PA5 SCK, PA6 MISO, PA7 MOSI', 'ICM-42605'), ('IMU CS/INT', 'PA4 / PC4, PC5', ''),
                      ('VIN_SENSE', 'PC0', 'ADC, 10k/57k')]),
        ('Bus mở rộng', [('I2C2', 'PB10 / PB11', 'XH-4P, 4.7k'), ('UART4', 'PC10 / PC11', 'XH-4P'),
                         ('SPI2', 'PB13, PC3, PC2, PB12 CS', 'XH-6P + LCD'), ('CAN1', 'PD0 / PD1', 'SN65HVD230 XH-3P')]),
        ('Giao diện', [('LCD', 'PD12 CS, PD13 DC, PD14 RES, PD15 BLK', 'ST7735 SPI2'), ('Nút', 'PE0 / PE1', 'KEY1 / KEY2'),
                       ('LED / còi', 'PE10 / PC9', 'còi: TIM8_CH4 PWM')]),
        ('Cổng XH-4P + SPI flash', [('ENC1 / ENC2', 'PE9, PE11 / PA0, PA1', 'TIM1 / TIM5 encoder hoặc STEP1/2'),
                                    ('LIM1–4', 'PE2, PD3, PE7, PD10, PD11, PE12, PE13, PE14', 'EXTI 2, 3, 7, 10–14'),
                                    ('AIN1–3', 'PA2, PA3, PB0, PB1, PC1', 'ADC; AIN1/2 = STEP3/4 (TIM2/TIM3)'),
                                    ('GPIO1–4', 'PD4, PE8, PE3, PE4, PD7, PA8, PE15', '+5V, 3.3 V logic'),
                                    ('SPI flash', 'PB3, PB4, PB5, CS PA15', 'SPI3 W25Q128 16 MB')]),
    ]
    for k, (t, rows) in enumerate(groups):
        x = 40 + (k % 4) * 400
        y = 70 + (k // 4) * 190
        p.v(tbl(t, [('<b>Chức năng</b>', '<b>Chân</b>', '<b>Ngoại vi / ghi chú</b>')] + list(rows)), x, y, 380, 170, 'f4' if k % 2 == 0 else 'w')
    p.v(tbl('Đầu nối của bo F4 (thứ tự chân)', [
        ('<b>Đầu nối</b>', '<b>Chân</b>'),
        ('Header PMU 2×4', '1-2 VIN_PMU · 3-4-8 GND · 5 SDA · 6 SCL · 7 PMU_INT'),
        ('MiniPID UART (PicoBlade 4P ×2)', '1 NC · 2 RX · 3 TX · 4 GND (cáp nối thẳng 1:1 vào J5)'),
        ('MiniPID I2C (PicoBlade 4P ×2)', '1 GND · 2 NC · 3 SDA · 4 SCL (cáp nối thẳng 1:1 vào J6)'),
        ('UART2/3/4 XH-4P', '1 GND · 2 +5V · 3 RX · 4 TX (logic 3.3 V)'),
        ('I2C2 XH-4P', '1 GND · 2 +3V3 · 3 SDA · 4 SCL'),
        ('SPI2 XH-6P', '1 GND · 2 +3V3 · 3 MISO · 4 MOSI · 5 SCK · 6 CS'),
        ('KF128 VSERVO / VSBUS', '1 dương · 2 GND_SERVO'),
        ('Servo PWM 1×3', '1 GND_SERVO · 2 VSERVO · 3 tín hiệu (220 Ω)'),
        ('Servo bus PH2.0-3P', '1 tín hiệu · 2 VSBUS · 3 GND_SERVO'),
        ('VIN độc lập XH-2P', '1 VIN · 2 GND'),
        ('ENC / LIM / AIN / GPIO XH-4P', '1 GND · 2 VCC (ENC: 3V3/5V; LIM, AIN: 3V3; GPIO: 5V) · 3 A · 4 B'),
    ]), 40, 460, 780, 270, 'note')
    p.v(tbl('Jumper hàn chọn chức năng', [
        ('<b>Jumper</b>', '<b>Mặc định</b>', '<b>Khi đổi</b>'),
        ('JP3 (PD6)', 'SBUS qua mạch đảo', 'Cắt 1-2, hàn 2-3: UART2 ra XH-4P'),
        ('JP2 (PD8)', 'Servo bus single-wire', 'Cắt 1-2, hàn 2-3: UART3 ra XH-4P'),
        ('JP4 / JP5 (ENC1 / ENC2)', 'Nguồn cổng 3V3', 'Cắt 1-2, hàn 2-3: 5V'),
        ('JP6–JP10 (AIN)', 'Nối: lọc analog 100 nF', 'Cắt: tín hiệu số / STEP'),
        ('JP1 CAN_TERM', 'Hở', 'Hàn = có 120 Ω (nút cuối bus)'),
    ]) + B + '<b>UART ra ngoài tối đa 5:</b> UART2, UART3, UART4, UART5 (socket BLE) + USART6 nếu MiniPID chạy I2C. USART1 dành cho debug qua CH9102F.' + B +
        '<b>Nguồn:</b> VIN → polyfuse 2 A → P-FET chống ngược → TVS → TPS54560B 5 V/5 A → LMR51606 3V3. VBUS USB → B5819W → +5V.',
        840, 460, 760, 300, 'w')
    return p, 1660, 800


def page_proto():
    p = Page('4. Giao thức và an toàn')
    p.text('<b style="font-size:20px">Giao thức, chế độ MiniPID, trình tự bật nguồn và logic an toàn</b>', 40, 10, 1300, 40, 12)
    # safety logic
    p.text('<b>Logic an toàn (bo nguồn)</b>', 40, 55, 400, 24, 13)
    brk = p.v('<b>COMP2 / COMP4</b> (quá dòng)' + B + 'DAC3 ngưỡng → TIM1 break', 40, 90, 170, 50, 'pmu')
    hb = p.v('<b>Watchdog HEARTBEAT</b>' + B + 'F4 ghi ≤ 200 ms; mất nhịp → MOTOR_ON = 0, EN servo = 0, PMU_INT = 0', 250, 85, 300, 60, 'note')
    mon = p.v('<b>MOTOR_ON</b>' + B + 'PMU PA8 (TIM1_CH1)', 40, 190, 170, 50, 'pmu')
    sw2 = p.v('<b>SW2</b> công tắc motor', 40, 260, 170, 40, 'ext')
    est = p.v('<b>ESTOP = 0</b>' + B + 'nút NC đóng, cáp cắm', 40, 320, 170, 50, 'warn')
    andg = p.v('<b>AND</b>', 290, 220, 70, 120, 'note', style='align=center;verticalAlign=middle;fontSize=14;')
    q3 = p.v('<b>Q3 dẫn → VM</b>' + B + 'MiniPID có nguồn', 430, 250, 180, 60, 'pwr')
    sv = p.v('<b>EN buck servo</b>' + B + '= EN_SPWM / EN_SBUS ∧ ESTOP = 0', 430, 380, 250, 60, 'pwr')
    p.e(brk, mon, 'ép = 0', 'int', ex=(0.3, 1), en=(0.3, 0))
    p.e(hb, mon, 'ép = 0', 'int', ex=(0.3, 1), en=(0.85, 0), pts=[(340, 170), (185, 170)])
    p.e(mon, andg, '', 'sig', ex=(1, 0.5), en=(0, 0.15))
    p.e(sw2, andg, '', 'sig', ex=(1, 0.5), en=(0, 0.5))
    p.e(est, andg, '', 'int', ex=(1, 0.5), en=(0, 0.85))
    p.e(andg, q3, '', 'power', ex=(1, 0.6), en=(0, 0.5))
    p.e(est, sv, '', 'int', ex=(0.5, 1), en=(0, 0.5), pts=[(125, 410)])
    # startup sequence
    steps = ['Nhấn PWR_BTN', 'Kiểm tra VBAT (2S/3S/4S), ESTOP, nhiệt độ', 'Bật EN_5VH (Pi khởi động)',
             'Bật EN_SPWM, EN_SBUS', 'Chờ F4 ghi HEARTBEAT', 'Bật MOTOR_ON → RUN', 'Lỗi → FAULT, PMU_INT = 0, LED lỗi + còi']
    prev = None
    for i, t in enumerate(steps):
        cid = p.v(f'<b>{i + 1}.</b> {t}', 760, 90 + 62 * i, 300, 44, 'warn' if i == 6 else 'pwr', style='verticalAlign=middle;')
        if prev:
            p.e(prev, cid, '', 'sig')
        prev = cid
    p.text('<b>Trình tự bật nguồn (PMU)</b>' + B + 'Tắt máy: giữ PWR_BTN 2 s → PMU_INT → F4 tắt Pi → cắt rail theo thứ tự ngược lại.', 1080, 90, 260, 80)
    # MiniPID modes + register map
    p.v(tbl('Chế độ giao tiếp MiniPID (phần cứng giữ nguyên, firmware chọn)', [
        ('<b>Chế độ</b>', '<b>MiniPID A</b>', '<b>MiniPID B</b>', '<b>Giải phóng</b>'),
        ('1', 'UART USART6 (115200–1 Mbaud)', 'I2C1', '—'),
        ('2', 'I2C1, địa chỉ trong flash', 'I2C1, địa chỉ khác', 'USART6'),
        ('3', 'UART multi-drop (TX open-drain + ID)', 'UART multi-drop', 'I2C1 cho PMU / cảm biến'),
    ]) + B + 'Khung UART đề xuất: 0xAA | ID | LEN | REG | DATA… | CRC8. I2C: [địa chỉ][REG][DATA…], tự tăng REG.',
        40, 560, 620, 230, 'mp')
    p.v(tbl('Bảng thanh ghi PMU qua I2C1 (đề xuất, sẽ chốt khi viết firmware)', [
        ('<b>REG</b>', '<b>Tên</b>', '<b>R/W</b>', '<b>Nội dung</b>'),
        ('0x00', 'WHO_AM_I', 'R', 'ID + phiên bản firmware'),
        ('0x01', 'STATUS', 'R', 'bit: ESTOP, VM_ON, SERVO_ON, 5VH_ON, FAULT, LOW_BAT, OVERTEMP, PWR_BTN'),
        ('0x02', 'EVENT', 'R (xóa khi đọc)', 'nguyên nhân PMU_INT'),
        ('0x03', 'CONTROL', 'W', 'yêu cầu bật/tắt VM, servo, 5V_HOST; tắt máy'),
        ('0x04', 'HEARTBEAT', 'W', 'F4 ghi ≤ 200 ms'),
        ('0x10–0x1F', 'VBAT, VM, I_BAT, I_VM', 'R', 'mV / mA, int16'),
        ('0x20–0x2F', 'PAC CH1–CH4', 'R', 'V, I, P từng rail'),
        ('0x30–0x33', 'mAh, NTC1, NTC2, số cell', 'R', ''),
        ('0x40–0x4F', 'Ngưỡng bảo vệ', 'R/W', 'quá dòng, pin thấp, nhiệt độ (lưu flash)'),
    ]), 680, 560, 660, 300, 'pmu')
    p.legend(1360, 560, kinds=['power', 'sig', 'int'])
    return p, 1720, 900


def page_expand():
    p = Page('5. Mở rộng và chuyển đổi')
    p.text('<b style="font-size:20px">Khả năng mở rộng tối đa và cách chuyển đổi chức năng cổng</b>' + B +
           'Mặc định đã dùng gần hết chân F407 (chỉ trống PC13–PC15): mở rộng bằng cách đổi chức năng cổng (jumper / firmware) '
           'hoặc gắn module qua bus (I2C2, CAN1, USB host). Cùng nội dung với mục "Khả năng mở rộng và chuyển đổi" trong SYSTEM_ARCHITECTURE.md.',
           40, 10, 1500, 60, 12)
    p.v(tbl('Mức tối đa của từng chức năng', [
        ('<b>Chức năng</b>', '<b>Mặc định</b>', '<b>Tối đa</b>', '<b>Đánh đổi</b>'),
        ('Động cơ DC (MiniPID)', '2 MiniPID = 4 động cơ', '4 MiniPID = 8 động cơ', 'Cáp chia; VM 2 cổng × 10 A, tổng ~20 A'),
        ('Encoder phần cứng (F4)', '2 (TIM1, TIM5)', '<b>2</b>', 'Timer khác trùng chân IMU, flash, USART6, LCD'),
        ('Động cơ bước (STEP)', '0', '<b>4</b> (TIM1/5/2/3)', 'Mất ENC1, ENC2, AIN1, AIN2; EN lấy từ GPIO'),
        ('Servo PWM', '4', '12 (+16 mỗi PCA9685)', 'Cổng ENC/AIN không có nguồn servo; VSERVO 5 A'),
        ('Servo bus', '2 đầu nối', 'Không giới hạn ID', 'VSBUS 5 A (~2–4 servo tải nặng)'),
        ('UART ra ngoài', 'UART4 + UART5 (BLE)', '<b>5</b>', 'UART2 mất SBUS, UART3 mất servo bus, USART6 → MiniPID chạy I2C'),
        ('I2C ra ngoài', 'I2C2', '1', 'I2C1 là bus nội bộ PMU + MiniPID'),
        ('SPI ra ngoài', 'SPI2 (chung LCD)', '1 bus, nhiều thiết bị', 'Mỗi thiết bị thêm cần 1 CS từ GPIO'),
        ('CAN', 'CAN1', '2', 'CAN2 trên PB12/PB13: bỏ SPI2 + LCD, thêm transceiver'),
        ('ADC', '5 + VIN_SENSE', '7', 'PC2/PC3 nếu bỏ SPI2 + LCD'),
        ('GPIO', '7 I/O + 8 LIM', '+5 (AIN làm số)', 'LIM có lọc 1k/100 nF: chỉ tín hiệu chậm'),
        ('EXTI mới', '—', '~3 line (6, 9, 15)', '13/16 line đã dùng'),
        ('USB host', '1 cổng, 500 mA', 'Nhiều thiết bị qua hub', 'Hub cần nguồn riêng nếu > 500 mA'),
    ]), 40, 90, 800, 290, 'f4')
    p.v(tbl('Chuyển đổi từng cổng bo F4', [
        ('<b>Cổng</b>', '<b>Mặc định</b>', '<b>Jumper hàn</b>', '<b>Firmware</b>'),
        ('ENC1 PE9/PE11', 'Encoder TIM1', 'JP4: 3V3 ↔ 5V', 'STEP1/DIR1, PWM TIM1'),
        ('ENC2 PA0/PA1', 'Encoder TIM5', 'JP5: 3V3 ↔ 5V', 'STEP2/DIR2, PWM, UART4 (trùng cổng UART4)'),
        ('AIN1 PA2/PA3', 'ADC', 'JP6/JP7 cắt', 'STEP3 TIM2_CH3/DIR3, PWM, USART2 (trùng SBUS/UART2)'),
        ('AIN2 PB0/PB1', 'ADC', 'JP8/JP9 cắt', 'STEP4 TIM3_CH3/DIR4, PWM TIM3'),
        ('AIN3 PC1', 'ADC', 'JP10 cắt', 'GPIO'),
        ('SBUS / UART2', 'SBUS → PD6', 'JP3 2-3 → UART2', '—'),
        ('Servo bus / UART3', 'Servo bus PD8', 'JP2 2-3 → UART3', '—'),
        ('I2C XH PB10/PB11', 'I2C2', '—', 'USART3 chỉ khi bỏ servo bus + UART3'),
        ('UART4 PC10/PC11', 'UART4', '—', 'Không đổi được (SPI3 = flash)'),
        ('SPI2 XH-6P', 'SPI2', '—', 'I2S2, CAN2, ADC PC2/PC3 (đều phải bỏ LCD)'),
        ('GPIO1–4', 'GPIO 5 V', '—', 'PE8 TIM1_CH1N; PA8 TIM1_CH1 (trùng ENC1) / MCO'),
        ('CAN XH-3P', 'CAN1', 'JP1: 120 Ω', '—'),
        ('MiniPID', '—', '—', '3 chế độ UART / I2C / multi-drop (trang 4)'),
    ]), 860, 90, 780, 290, 'w')
    p.v(tbl('Bo nguồn: chuyển đổi', [
        ('<b>Mục</b>', '<b>Cách đổi</b>'),
        ('VSERVO', 'JP1 nối = 5.0 V, cắt = 6.0 V'),
        ('VSBUS 12 V (pin 4S)', '82k (R41) → 140k; thay TVS SMAJ8.0A trên F4'),
        ('PMU EXT 2×4', 'PA1/PA3/PA5/PC4 ADC, PA2/PA3 USART2, PA5 DAC, PB6 GPIO/PWM: đo cell, BMS, quạt'),
    ]), 40, 400, 800, 120, 'pwr')
    p.v(tbl('Giới hạn nguồn khi mở rộng', [
        ('<b>Rail</b>', '<b>Giới hạn</b>'),
        ('Pin vào', '~25 A thiết kế; INA240 đo tới ~32 A'),
        ('VM', '~20 A tổng, 2 cổng × 10 A (VMOT driver bước chiếm 1 cổng)'),
        ('5V_HOST / VSERVO / VSBUS', '5 A mỗi rail'),
        ('VIN_F4', 'Polyfuse 2 A (pin 2S: +5V F4 chỉ ~2.5 A)'),
        ('+3V3 F4', '0.6 A tổng; ~0.4 A cho mọi cổng XH 3V3'),
    ]), 860, 400, 780, 160, 'note')
    p.v('<b>Hướng mở rộng nên dùng</b>' + B + 'Qua bus thay vì đổi chân: I2C2 (PCA9685, MCP23017, ADS1115), CAN1 (bo con), USB host. '
        'Cần hơn 2 encoder phần cứng hoặc hơn 4 động cơ bước: thêm MiniPID hoặc node CAN riêng.', 40, 540, 800, 70, 'mp')
    return p, 1700, 640


def main():
    pages = [page_overview(), page_power(), page_f4(), page_proto(), page_expand()]
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<mxfile host="drawio" version="26.0.0">' + \
          ''.join(pg.xml(w, h) for pg, w, h in pages) + '</mxfile>\n'
    open(OUT, 'w', encoding='utf-8', newline='\n').write(xml)
    print('written', os.path.abspath(OUT))


if __name__ == '__main__':
    main()
