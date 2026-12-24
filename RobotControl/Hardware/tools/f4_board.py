"""F4 main board (V2): STM32F407VET6 controller of the split system (F4 board + power board + MiniPID).

Motor drivers removed (2 x MiniPID modules on USART6 / I2C1), servo ports keep their own power inputs
from the power board, logic power from the power-board header (or a stand-alone VIN connector).
Run:  python f4_board.py  -> ../MainBoard_F4/MainBoard_F4.kicad_sch + geometry / netlist checks.
"""
import gen
gen.init('MainBoard_F4', 'Robot Controller V2 - Main board STM32F407VET6', rev='V2.0', paper='A0',
         comments=('He thong 3 module: bo F4 + bo nguon (PMU STM32G431RBT6) + 2 x MiniPID',
                   'Kien truc: ../SYSTEM_ARCHITECTURE.md',
                   'Gan chan toi uu theo chuc nang; servo co nguon rieng tu bo nguon',
                   'Thiet ke trong KiCad 10'))
from gen import *


# =====================================================================
@block('1. NGUON VAO F4 - CHONG NGUOC - DO VIN')
def b_power_in():
    j = pt.hdr(2, 3, 6, 'VIN DOC LAP XH-2P', 'Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical', r=180,
               mirror='x', lbl='left', mpn='B2B-XH-A(LF)(SN)')
    GND(j.pin('2'), d=1)
    W('VIN_PMU', j.pin('1'), (5, 3), (9, 3), how='vh')
    GLAT((5, 3), 'VIN_PMU', 90, 'input')
    FLAG((7, 3), 'VIN_PMU')
    f = pt.add('Device:Polyfuse_Small', 'F', 9, 5, 0, '2A', 'Fuse:Fuse_2920_7451Metric',
                F('SMD2920P200TF/33', 'RUILON', 'C46970914', 'PTC 2 A hold, 33 V max (SMD1812P200TF chi 8 V)'),
               lbl='right')
    W('VIN_PMU', (9, 3), f.pin('1'))
    q1 = pt.PFET(15, 7, r=90, lbl=((-2.6, 2.2, 'right'), (-2.6, 3.0, 'right')))
    W('_VINF', f.pin('2'), q1.pin('D'))
    d2 = pt.ZEN(19, 8, r=270, lbl='right')
    r1 = pt.R(15, 11, '10k', lbl='left')
    W('_Q1G', q1.pin('G'), d2.pin('A'))
    W('_Q1G', q1.pin('G'), r1.pin('1'))
    GND(r1.pin('2'))
    W('VIN', q1.pin('S'), (46, 6))
    W('VIN', (19, 6), d2.pin('K'))
    tvs = pt.add('Diode:SMAJ26A', 'D', 25, 8.5, 90, 'SMAJ26A', 'Diode_SMD:D_SMA',
                 F('SMAJ26A', 'Littelfuse', 'C148225', 'TVS 26 V standoff (pin toi 6S = 25.2 V), clamp 42.1 V'), lbl='right')
    W('VIN', (25, 6), tvs.pin('2'))
    GND(tvs.pin('1'))
    cap_hang(30, 6, '10uF 1210', 'VIN')
    cap_hang(35, 6, '100nF', 'VIN')
    FLAG((28, 6), 'VIN')
    SYM((46, 6), 'VIN')
    r4 = pt.R(40, 8, '82k', lbl='left')
    r5 = pt.R(40, 11, '10k', lbl='left')
    W('VIN', (40, 6), r4.pin('1'))
    W('VIN_SENSE', r4.pin('2'), r5.pin('1'))
    GND(r5.pin('2'))
    W('VIN_SENSE', r4.pin('2'), (46, 9))
    cap_hang(43, 9, '100nF', 'VIN_SENSE')
    GLAT((46, 9), 'VIN_SENSE', 0, 'output')
    W('GND', (3, 11), (3, 12))
    FLAG((3, 11), 'GND')
    SYM((3, 12), 'GND')
    TXT((1, 15), 'VIN_PMU: tu header 2x4 bo nguon (2 chan) hoac XH-2P khi dung doc lap (pin 2S-6S, <= 25.2 V).\n'
                 'Polyfuse 2 A + Q1 chong nguoc + TVS. Dong tieu thu bo F4 < 1.5 A.\n'
                 'VIN_SENSE = VIN x 10k/92k (PC0, do toi 30 V).')


# =====================================================================
@block('2. NGUON LOGIC: BUCK 5V/5A TPS54560B + BUCK 3.3V LMR51606')
def b_logic_power():
    u = pt.add('Regulator_Switching:TPS54560BDDA', 'U', 20, 10, 0, 'TPS54560BDDA', '',
               F('TPS54560BDDAR', 'Texas Instruments', '', 'Buck 4.5-60V 5A (cung ma bo nguon)'), lbl='top')
    SYM((0, 4), 'VIN')
    W('VIN', (0, 4), (14, 4), (14, 8), u.pin('VIN'), how='hv')
    cap_hang(2, 4, '10uF 1210', 'VIN', lbl='left')
    cap_hang(5, 4, '10uF 1210', 'VIN')
    cap_hang(11, 4, '100nF', 'VIN')
    NC(u.pin('EN'))
    rrt = pt.R(14, 15, '243k', lbl='right')
    W('_RT5', u.pin('RT/CLK'), (14, 12), rrt.pin('1'), how='hv')
    GND(rrt.pin('2'))
    W('_COMP5', u.pin('COMP'), (13, 11), (13, 21), (7, 21), how='hv')
    cap_hang(10, 21, '100pF', '_COMP5')
    rc = pt.R(7, 23, '10k', lbl='left')
    W('_COMP5', (7, 21), rc.pin('1'))
    cc = pt.C(7, 26, '6.8nF', lbl='left')
    W('_CC5', rc.pin('2'), cc.pin('1'))
    GND(cc.pin('2'))
    GND(u.pin('GND'))
    cb = pt.C(27, 9, '100nF', lbl='right')
    W('_BOOT5', u.pin('BOOT'), cb.pin('1'))
    l = pt.add('Device:L_Small', 'L', 34, 10, 90, '6.8uH', 'Inductor_SMD:L_Bourns_SRP1245A',
               F('SRP1245A-6R8M', 'Bourns', '', 'Isat > 8 A (cung ma bo nguon)'), lbl='top')
    W('_SW5', u.pin('SW'), l.pin('1'))
    TAP(cb.pin('2'), '_SW5')
    d = pt.add('Device:D_Schottky_Small', 'D', 30, 12, 270, 'B560C', 'Diode_SMD:D_SMC',
               F('B560C-13-F', 'Diodes Inc', 'C85100', 'Schottky 60 V 5 A (VIN toi 6S + xung TVS)'), lbl='right')
    W('_SW5', (30, 10), d.pin('K'))
    GND(d.pin('A'))
    W('+5V', l.pin('2'), (68, 10))
    FLAG((37, 10), '+5V')
    for x in (39, 45, 51):
        cap_hang(x, 10, '47uF/16V', '+5V')
    cap_hang(57, 10, '100nF', '+5V')
    rf1 = res_hang(61, 10, '52.3k', '+5V', bottom=None)
    rf2 = pt.R(61, 18, '10k')
    W('_FB5', rf1.pin('2'), (61, 16), rf2.pin('1'))
    W('_FB5', u.pin('FB'), (26, 12), (26, 16), (61, 16), how='hv')
    GND(rf2.pin('2'))
    rl = res_hang(65, 10, '1k', '+5V', bottom=None)
    led = pt.LED(65, 15)
    W('_LED5', rl.pin('2'), led.pin('A'))
    GND(led.pin('K'))
    SYM((68, 10), '+5V')
    f5io = pt.add('Device:Polyfuse_Small', 'F', 71, 10, 90, '500mA', 'Fuse:Fuse_1206_3216Metric',
                  F('SMD1206P050TF', 'PTTC', '', 'PTC 500 mA hold, bao ve ngan mach cong ngoai 5 V'), lbl='top')
    W('+5V', (68, 10), f5io.pin('1'))
    W('+5V_IO', f5io.pin('2'), (80, 10))
    FLAG((74, 10), '+5V_IO')
    cap_hang(76, 10, '100nF', '+5V_IO')
    SYM((80, 10), '+5V_IO')
    # 3.3 V: LMR51606 from OR-ing (+5V / VBUS_USB) via dual B5819W (prevents USB back-feeding +5V/VIN)
    SYM((0, 31), '+5V')
    d_5v = pt.SCH(4, 31, r=180, lbl='top')
    W('+5V', (0, 31), d_5v.pin('A'))
    W('_V3IN', d_5v.pin('K'), (18, 31))
    GLAT((0, 36), 'VBUS_USB', 180, 'input')
    d_usb = pt.SCH(4, 36, r=180, lbl='bottom')
    W('VBUS_USB', (0, 36), d_usb.pin('A'))
    W('_V3IN', d_usb.pin('K'), (8, 36), (8, 31), how='hv')
    FLAG((10, 31), '_V3IN')
    u2 = pt.add('RobotController:LMR51606', 'U', 22, 34, 0, 'LMR51606XDBVR', 'Package_TO_SOT_SMD:SOT-23-6',
                F('LMR51606XDBVR', 'Texas Instruments', 'C21260865', 'Sync buck 4-65 V 0.6 A (cung ma bo nguon, PID-G4)'), lbl='top')
    W('_V3IN', (18, 31), u2.pin('VIN'))
    W('_V3IN', u2.pin('EN'), u2.pin('VIN'))
    cap_hang(13, 31, '10uF 1210', '_V3IN', lbl='left')
    cap_hang(15, 31, '100nF', '_V3IN')
    GND(u2.pin('GND'))
    cb3 = pt.C(28, 32, '100nF', lbl='right')
    W('_CB3', u2.pin('CB'), (26, 31), cb3.pin('1'), how='vh')
    l3 = pt.add('Device:L_Small', 'L', 32, 34, 90, '22uH', 'Inductor_SMD:L_Bourns-SRN4018',
                F('SRN4018-220M', 'Bourns', '', 'Isat ~1 A, cung ma PID-G4 + bo nguon'), lbl='top')
    W('_SW3', u2.pin('SW'), (28, 34), l3.pin('1'))
    W('_SW3', cb3.pin('2'), (28, 34))
    W('+3V3', l3.pin('2'), (52, 34))
    FLAG((34, 34), '+3V3')
    cap_hang(36, 34, '47uF/16V', '+3V3')
    cap_hang(41, 34, '100nF', '+3V3')
    rf3 = pt.R(45, 37, '31.6k', lbl='right')
    rf4 = pt.R(45, 41, '10k', lbl='right')
    W('+3V3', (45, 34), rf3.pin('1'))
    W('_FB3', rf3.pin('2'), rf4.pin('1'))
    W('_FB3', u2.pin('FB'), (27, 35), (27, 39), (45, 39), how='hv')
    GND(rf4.pin('2'))
    rl2 = res_hang(49, 34, '1k', '+3V3', bottom=None)
    led2 = pt.LED(49, 39, color='KT-0603R')
    W('_LED33', rl2.pin('2'), led2.pin('A'))
    GND(led2.pin('K'))
    SYM((52, 34), '+3V3')
    f3io = pt.add('Device:Polyfuse_Small', 'F', 55, 34, 90, '500mA', 'Fuse:Fuse_1206_3216Metric',
                  F('SMD1206P050TF', 'PTTC', '', 'PTC 500 mA hold, bao ve ngan mach cong ngoai 3.3 V'), lbl='top')
    W('+3V3', (52, 34), f3io.pin('1'))
    W('+3V3_IO', f3io.pin('2'), (64, 34))
    FLAG((58, 34), '+3V3_IO')
    cap_hang(60, 34, '100nF', '+3V3_IO')
    SYM((64, 34), '+3V3_IO')
    TXT((1, 46), '+5V: TPS54560B 5 A (cung ma + cung gia tri voi 5V_HOST bo nguon): 6.8 uH, 3 x 47 uF/16 V, bu 10k / 6.8 nF / 100 pF.\n'
                 '+3V3: LMR51606 tu OR-ing (+5V / VBUS_USB qua 2x B5819W chong cap nguoc ve +5V/VIN khi chi cam USB), toi da 0.6 A.\n'
                 '+5V_IO, +3V3_IO: qua polyfuse 500 mA cap cho cac cong ngoai (chong sap nguon MCU khi chap day cam bien).')


# =====================================================================
MCU_LEFT = {
    'NRST': ('NRST', 'bidirectional'), 'BOOT0': ('BOOT0', 'input'),
    'PE0': ('KEY1', 'input'), 'PE1': ('KEY2', 'input'), 'PE2': ('LIM1_A', 'input'), 'PE3': ('IO_PE3', 'bidirectional'), 'PE4': ('IO_PE4', 'bidirectional'),
    'PE5': ('SERVO1_PWM', 'output'), 'PE6': ('SERVO2_PWM', 'output'), 'PE7': ('LIM2_A', 'input'),
    'PE8': ('IO_PE8', 'bidirectional'), 'PE9': ('ENC1_A', 'bidirectional'), 'PE10': ('LED_SYS', 'output'),
    'PE11': ('ENC1_B', 'bidirectional'), 'PE12': ('LIM3_B', 'input'), 'PE13': ('LIM4_A', 'input'), 'PE14': ('LIM4_B', 'input'),
    'PE15': ('IO_PE15', 'bidirectional'), 'PD0': ('CAN_RX', 'input'), 'PD1': ('CAN_TX', 'output'), 'PD2': ('BLE_RX', 'input'),
    'PD3': ('LIM1_B', 'input'), 'PD4': ('IO_PD4', 'bidirectional'), 'PD5': ('UART2_TX', 'output'),
    'PD6': ('USART2_RX', 'input'), 'PD7': ('IO_PD7', 'bidirectional'), 'PD8': ('USART3_TX', 'bidirectional'),
    'PD9': ('UART3_RX', 'input'), 'PD10': ('LIM2_B', 'input'), 'PD11': ('LIM3_A', 'input'),
    'PD12': ('LCD_CS', 'output'), 'PD13': ('LCD_DC', 'output'), 'PD14': ('LCD_RES', 'output'),
    'PD15': ('LCD_BLK', 'output'),
}
MCU_RIGHT = {
    'PA0': ('ENC2_A', 'bidirectional'), 'PA1': ('ENC2_B', 'bidirectional'), 'PA2': ('AIN1_A', 'input'),
    'PA3': ('AIN1_B', 'input'), 'PA4': ('IMU_CS', 'output'), 'PA5': ('IMU_SCK', 'output'),
    'PA6': ('IMU_MISO', 'input'), 'PA7': ('IMU_MOSI', 'output'), 'PA8': ('IO_PA8', 'bidirectional'),
    'PA9': ('DBG_TX', 'output'), 'PA10': ('DBG_RX', 'input'), 'PA11': ('USB_FS_DM', 'bidirectional'),
    'PA12': ('USB_FS_DP', 'bidirectional'), 'PA13': ('SWDIO', 'bidirectional'), 'PA14': ('SWCLK', 'input'),
    'PA15': ('FLASH_CS', 'output'), 'PB0': ('AIN2_A', 'input'), 'PB1': ('AIN2_B', 'input'),
    'PB2': ('BOOT1', 'input'), 'PB3': ('SPI3_SCK', 'output'), 'PB4': ('SPI3_MISO', 'input'),
    'PB5': ('SPI3_MOSI', 'output'), 'PB6': ('I2C1_SCL', 'bidirectional'), 'PB7': ('I2C1_SDA', 'bidirectional'),
    'PB8': ('SERVO3_PWM', 'output'), 'PB9': ('SERVO4_PWM', 'output'), 'PB10': ('I2C_SCL', 'bidirectional'),
    'PB11': ('I2C_SDA', 'bidirectional'), 'PB12': ('SPI2_CS', 'output'), 'PB13': ('SPI2_SCK', 'output'),
    'PB14': ('USB_HS_DM', 'bidirectional'), 'PB15': ('USB_HS_DP', 'bidirectional'), 'PC0': ('VIN_SENSE', 'input'),
    'PC1': ('AIN3', 'input'), 'PC2': ('SPI2_MISO', 'input'), 'PC3': ('SPI2_MOSI', 'output'),
    'PC4': ('IMU_INT1', 'input'), 'PC5': ('IMU_INT2', 'input'), 'PC6': ('USART6_TX', 'output'),
    'PC7': ('USART6_RX', 'input'), 'PC8': ('PMU_INT', 'input'), 'PC9': ('BUZZER', 'output'),
    'PC10': ('UART4_TX', 'output'), 'PC11': ('UART4_RX', 'input'), 'PC12': ('BLE_TX', 'output'), 'PC13': None,
    'PC14': None, 'PC15': None,
}


@block('3. VI DIEU KHIEN STM32F407VET6')
def b_mcu():
    u = pt.add('MCU_ST_STM32F4:STM32F407VETx', 'U', 0, 0, 0, 'STM32F407VET6', 'Package_QFP:LQFP-100_14x14mm_P0.5mm',
               F('STM32F407VET6', 'STMicroelectronics', '', 'Cortex-M4F 168 MHz, 512 KB Flash'),
               lbl=((-8, 27.5, 'left'), (-8, 28.3, 'left')))
    for name, v in list(MCU_LEFT.items()) + list(MCU_RIGHT.items()):
        pn = u.pin(name)
        if v is None:
            NC(pn)
        else:
            GL(pn, v[0], v[1])
    # VREF+ -> VDDA
    PWR(u.pin('VREF+'), 'VDDA', d=1)
    # +3V3 bar for VDD / VBAT
    vdd = ['6', '11', '19', '28', '50', '75', '100']
    for n in vdd:
        pn = u.pin(n)
        W('+3V3', pn, (pn.x / 2.54, -31))
    W('+3V3', (-35, -31), (3, -31))
    SYM((0, -31), '+3V3')
    for i, x in enumerate(range(-7, -36, -4)):
        cap_hang(x, -31, '2.2uF' if i == 0 else '100nF', '+3V3')
    # VDDA filter
    pa = u.pin('VDDA')
    W('VDDA', pa, (4, -33), (15, -33), how='vh')
    cap_hang(8, -33, '1uF', 'VDDA')
    cap_hang(12, -33, '100nF', 'VDDA')
    SYM((6, -33), 'VDDA')
    FLAG((14, -33), 'VDDA')
    fb = pt.FB(16, -33, r=90, lbl='top')
    W('VDDA', (15, -33), fb.pin('1'))
    PWR(fb.pin('2'), '+3V3', d=2, orient='std')
    # GND
    W('GND', u.pin('VSS'), (0, 29))
    W('GND', u.pin('VSSA'), (1, 29), (0, 29))
    SYM((0, 29), 'GND')
    # VCAP
    c1 = pt.C(-14, 20, '2.2uF', lbl='left')
    W('_VCAP1', u.pin('VCAP_1'), (-14, 18), c1.pin('1'))
    GND(c1.pin('2'))
    c2 = pt.C(-12, 21, '2.2uF', lbl='right')
    W('_VCAP2', u.pin('VCAP_2'), (-12, 19), c2.pin('1'), how='hv')
    GND(c2.pin('2'))
    # HSE crystal 16 MHz
    y = pt.add('Device:Crystal_GND24_Small', 'Y', -28, -21, 0, '16MHz', 'Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm',
               F('X322516MLB4SI', 'YXC', 'C13738', 'Cung ma MiniPID'), lbl=((0, -2.2, 'center'), (0, -1.5, 'center')))
    W('_OSCIN', u.pin('PH0'), (-27, -19), y.pin('3'), how='hv')
    W('_OSCOUT', u.pin('PH1'), (-29, -18), y.pin('1'), how='hv')
    GND(y.pin('2'))
    cl1 = pt.C(-32, -19, '20pF', lbl='left')
    W('_OSCOUT', y.pin('1'), (-32, -21), cl1.pin('1'))
    GND(cl1.pin('2'))
    cl2 = pt.C(-24, -23, '20pF', lbl='right')
    W('_OSCIN', y.pin('3'), (-27, -25), (-24, -25), cl2.pin('1'), how='vh')
    GND(cl2.pin('2'))
    TXT((-34, 24), 'Moi chan VDD/VBAT: 100 nF sat chan; 2.2 uF chung.\n'
                   'VCAP_1/2: 2.2 uF ESR thap. HSE 16 MHz (cung ma MiniPID), tai 20 pF.\n'
                   'Khong dung (X): PC13-PC15 (de danh LSE / RTC).\n'
                   'Moi chan con lai da ra cong XH-4P (khoi 18-20).')


# =====================================================================
@block('4. NAP / GO LOI: SWD - RESET - BOOT')
def b_debug():
    j = pt.hdr(5, 10, 2, 'SWD', 'Connector_PinHeader_2.54mm:PinHeader_1x05_P2.54mm_Vertical', lbl='right')
    PWR(j.pin('1'), '+3V3', d=1)
    GL(j.pin('2'), 'SWDIO')
    GL(j.pin('3'), 'SWCLK', 'output')
    GL(j.pin('4'), 'NRST')
    GND(j.pin('5'), d=1)
    sw = pt.BTN(5, 9, 'RESET', lbl='top')
    W('NRST', (-1, 9), sw.pin('1'))
    GLAT((-1, 9), 'NRST', 180)
    cap_hang(1, 9, '100nF', 'NRST')
    GND(sw.pin('2'), d=1)
    sw2 = pt.BTN(5, 16, 'BOOT0', lbl='top')
    W('BOOT0', (-1, 16), sw2.pin('1'))
    GLAT((-1, 16), 'BOOT0', 180, 'output')
    res_hang(1, 16, '10k', 'BOOT0')
    PWR(sw2.pin('2'), '+3V3', d=1)
    W('BOOT1', (-1, 23), (1, 23))
    GLAT((-1, 23), 'BOOT1', 180, 'output')
    res_hang(1, 23, '10k', 'BOOT1')
    TXT((-6, 29), 'Nap firmware: SWD (ST-Link/J-Link),\nUSB DFU (giu BOOT0 + nhan RESET)\nhoac UART1 qua CH9102F.')


# =====================================================================
def usbc_front(j, tag, dm, dp):
    """CC pull-downs and D+/D- merge for a USB-C sink at J (rot 0, pins to the right at x=Jx+6)."""
    jx = j.x / 2.54
    jy = j.y / 2.54
    for pn, dy in (('A5', -4), ('B5', -3)):
        r = pt.R(jx + 8, jy + dy, '5.1k', r=90, lbl=((3.4, 0.0, 'left'), (5.4, 0.0, 'left')))
        W('_CC' + pn + tag, j.pin(pn), r.pin('1'))
        GND(r.pin('2'), d=1)
    W(dm, j.pin('A7'), (jx + 8, jy - 1), (jx + 8, jy), j.pin('B7'))
    W(dp, j.pin('A6'), (jx + 9, jy + 1), (jx + 9, jy + 2), j.pin('B6'))
    NC(j.pin('A8'))
    NC(j.pin('B8'))
    GND(j.pin('A1'))
    GND(j.pin('SH'))


@block('5. USB DEVICE (USB FS -> RPi / Jetson, USB DFU)')
def b_usb_dev():
    j = pt.add('Connector:USB_C_Receptacle_USB2.0_16P', 'J', 0, 0, 0, 'USB-C HOST LINK',
               'Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12', F('TYPE-C-31-M-12', 'Korean Hroparts Elec', 'C165948'),
               lbl=((-4, -9.5, 'left'), (-4, -8.7, 'left')))
    usbc_front(j, 'D', 'USB_FS_DM', 'USB_FS_DP')
    esd = pt.add('RobotController:USBLC6-2SC6', 'U', 22, -1, 0, 'USBLC6-2SC6', 'Package_TO_SOT_SMD:SOT-23-6',
                 F('USBLC6-2SC6', 'STMicroelectronics', 'C7519'), lbl=((-1.3, 2.4, 'right'), (-1.3, 3.2, 'right')))
    W('USB_FS_DM', (8, -1), esd.pin('1'))
    W('USB_FS_DP', (9, 1), (10, 1), (10, 0), esd.pin('3'), how='hv')
    GL(esd.pin('6'), 'USB_FS_DM')
    GL(esd.pin('4'), 'USB_FS_DP')
    GND(esd.pin('2'))
    W('VBUS_USB', j.pin('A4'), (22, -6), esd.pin('5'), how='hv')
    FLAG((24, -6), 'VBUS_USB')
    W('VBUS_USB', (22, -6), (27, -6))
    GLAT((27, -6), 'VBUS_USB', 0, 'output')
    TXT((-6, 12), 'USB FS (PA11/PA12): CDC toi may tinh + DFU.\nVBUS_USB -> B5819W (OR voi +5V) -> LMR51606 3V3: chi cap logic 3.3 V khi cam USB, khong cap nguoc ve VIN.')


@block('6. USB-UART CH9102F (UART1: debug / nap)')
def b_usb_uart():
    j = pt.add('Connector:USB_C_Receptacle_USB2.0_16P', 'J', 0, 0, 0, 'USB-C DEBUG',
               'Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12', F('TYPE-C-31-M-12', 'Korean Hroparts Elec', 'C165948'),
               lbl=((-4, -9.5, 'left'), (-4, -8.7, 'left')))
    usbc_front(j, 'U', '_DMU', '_DPU')
    esd = pt.add('RobotController:USBLC6-2SC6', 'U', 22, -1, 0, 'USBLC6-2SC6', 'Package_TO_SOT_SMD:SOT-23-6',
                 F('USBLC6-2SC6', 'STMicroelectronics', 'C7519'), lbl=((-1.3, 2.4, 'right'), (-1.3, 3.2, 'right')))
    W('_DMU', (8, -1), esd.pin('1'))
    W('_DPU', (9, 1), (10, 1), (10, 0), esd.pin('3'), how='hv')
    GND(esd.pin('2'))
    ch = pt.add('Interface_USB:CH9102F', 'U', 35, 2, 0, 'CH9102F', 'Package_DFN_QFN:QFN-24-1EP_4x4mm_P0.5mm_EP2.7x2.7mm',
                F('CH9102F', 'WCH', '', 'USB-UART bridge'), lbl=((-4, 13.8, 'left'), (-4, 14.6, 'left')))
    W('_DMU', esd.pin('6'), ch.pin('D-'))
    W('_DPU', esd.pin('4'), ch.pin('D+'))
    W('_VBUSU', j.pin('A4'), (22, -6), esd.pin('5'), how='hv')
    W('_VBUSU', (22, -6), (28, -6), (28, -15), (34, -15), ch.pin('VDD5'), how='hv')
    W('_VBUSU', (28, -6), (28, -3), ch.pin('VBUS'), how='vh')
    cap_hang(31, -15, '100nF', '_VBUSU')
    FLAG((14, -6), '_VBUSU')
    W('_V3U', ch.pin('V3'), (35, -12), (44, -12))
    W('_V3U', ch.pin('VIO'), (36, -12))
    cap_hang(44, -12, '100nF', '_V3U')
    rtx = pt.R(47, -7, '1k', r=90, lbl='top')
    W('_TXDU', ch.pin('TXD'), rtx.pin('1'))
    GL(rtx.pin('2'), 'DBG_RX', 'output', d=1)
    rrx = pt.R(47, -3, '1k', r=90, lbl='top')
    W('_RXDU', ch.pin('RXD'), (42, -6), (42, -3), rrx.pin('1'), how='hv')
    GL(rrx.pin('2'), 'DBG_TX', 'input', d=1)
    for pn in ('~{RI}', '~{CTS}', '~{RTS}', '~{DSR}', '~{DTR}', '~{DCD}', 'SUSPEND', '~{SUSPEND}', 'TXS/GPIO0',
               'RXS/GPIO1', 'TNOW/GPIO2', '~{WAKEUP}/GPIO3', 'GPIO4', '~{ACT}', '~{RST}'):
        NC(ch.pin(pn))
    GND(ch.pin('GND'))
    TXT((-6, 12), 'VIO = V3 (3.3 V noi cua CH9102F); 1k noi tiep chong cap nguon nguoc khi rut USB.')


@block('7. USB HOST (OTG_HS FS PHY: tay cam PS2 USB)')
def b_usb_host():
    j = pt.add('Connector:USB_A', 'J', 0, 0, 0, 'USB-A HOST', 'Connector_USB:USB_A_Molex_67643_Horizontal',
               F('67643-0910', 'Molex'), lbl='left')
    esd = pt.add('RobotController:USBLC6-2SC6', 'U', 12, 0, 0, 'USBLC6-2SC6', 'Package_TO_SOT_SMD:SOT-23-6',
                 F('USBLC6-2SC6', 'STMicroelectronics', 'C7519'), lbl=((-1.3, 3.4, 'right'), (-1.3, 4.2, 'right')))
    W('USB_HS_DP', j.pin('D+'), esd.pin('1'))
    W('USB_HS_DM', j.pin('D-'), esd.pin('3'))
    TAP(esd.pin('6'), 'USB_HS_DP')
    TAP(esd.pin('4'), 'USB_HS_DM')
    GL(esd.pin('6'), 'USB_HS_DP')
    GL(esd.pin('4'), 'USB_HS_DM')
    GND(esd.pin('2'))
    W('_VBUSH', j.pin('VBUS'), esd.pin('5'))
    W('_VBUSH', (5, -2), (5, -7), (14, -7), how='vh')
    cap_hang(9, -7, '10uF 1210', '_VBUSH')
    FLAG((12, -7), '_VBUSH')
    f = pt.add('Device:Polyfuse_Small', 'F', 16, -7, 90, '500mA', 'Fuse:Fuse_1206_3216Metric',
               F('SMD1206P050TF', 'PTTC'), lbl='top')
    W('_VBUSH', (14, -7), f.pin('1'))
    PWR(f.pin('2'), '+5V', d=2, orient='std')
    W('GND', j.pin('Shield'), (-1, 5), (0, 5), j.pin('GND'), how='vh')
    SYM((0, 5), 'GND')


# =====================================================================
# =====================================================================
@block('8. IMU ICM-42605 (SPI1)')
def b_imu():
    u = pt.add('RobotController:ICM-42605', 'U', 20, 14, 0, 'ICM-42605', 'Package_LGA:LGA-14_3x2.5mm_P0.5mm_LayoutBorder3x4y',
               F('ICM-42605', 'TDK InvenSense', '', '6-axis IMU'), lbl=((8.5, -4, 'left'), (8.5, -3.2, 'left')))
    GL(u.pin('13'), 'IMU_SCK', 'input')
    GL(u.pin('14'), 'IMU_MOSI', 'input')
    GL(u.pin('1'), 'IMU_MISO', 'output')
    GL(u.pin('12'), 'IMU_CS', 'input')
    GL(u.pin('4'), 'IMU_INT1', 'output')
    GL(u.pin('9'), 'IMU_INT2', 'output')
    for n in ('6', '7', '2', '3', '10', '11'):
        pn = u.pin(n)
        W('GND', pn, (pn.x / 2.54, 22))
    W('GND', (17, 22), (22, 22))
    SYM((17, 22), 'GND')
    W('_IMU_3V3', u.pin('8'), (19, 4))
    W('_IMU_3V3', u.pin('5'), (21, 4))
    W('_IMU_3V3', (17, 4), (35, 4))
    cap_hang(24, 4, '2.2uF', '_IMU_3V3')
    cap_hang(28, 4, '100nF', '_IMU_3V3')
    cap_hang(32, 4, '100nF', '_IMU_3V3')
    FLAG((35, 4), '_IMU_3V3')
    fb = pt.FB(16, 4, r=90, lbl='bottom')
    TAP(fb.pin('2'), '_IMU_3V3')
    PWR(fb.pin('1'), '+3V3', d=1, orient='std')
    TXT((1, 25), 'DS-000292 r1.6: chan 7 (RESV) bat buoc noi GND; chan 2, 3, 10, 11 noi GND.\n'
                 'VDD: 0.1 uF + 2.2 uF; VDDIO: 10 nF. INT2/FSYNC dung lam INT2.')


@block('9. CAN BUS - SN65HVD230')
def b_can():
    u = pt.add('Interface_CAN_LIN:SN65HVD230', 'U', 12, 8, 0, 'SN65HVD230', 'Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',
               F('SN65HVD230DR', 'Texas Instruments', '', 'CAN transceiver 3.3V'), lbl=((-3, 6.3, 'left'), (-3, 7.1, 'left')))
    GL(u.pin('D'), 'CAN_TX', 'input')
    GL(u.pin('R'), 'CAN_RX', 'output')
    NC(u.pin('Vref'))
    GND(u.pin('Rs'), d=1)
    GND(u.pin('GND'))
    W('+3V3', u.pin('VCC'), (12, 3), (16, 3), how='vh')
    SYM((12, 3), '+3V3')
    cap_hang(16, 3, '100nF', '+3V3')
    j = pt.hdr(3, 46, 9, 'CAN XH-3P', 'Connector_JST:JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical', lbl='right',
               mpn='B3B-XH-A(LF)(SN)')
    W('_CANH', u.pin('CANH'), (20, 8), (20, 1), (42, 1), (42, 8), j.pin('1'), how='hv')
    W('_CANL', u.pin('CANL'), j.pin('2'))
    GND(j.pin('3'), d=1)
    rt = pt.R(24, 3, '120R', lbl='right')
    W('_CANH', (24, 1), rt.pin('1'))
    jp = pt.add('Jumper:SolderJumper_2_Open', 'JP', 24, 6, 90, 'CAN_TERM', 'Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm',
                F(), lbl='right')
    W('_CANT', rt.pin('2'), jp.pin('B'))
    W('_CANL', jp.pin('A'), (24, 9))
    esd = pt.SRV05(35, 5, r=90, lbl=((0, 6.2, 'center'), (0, 7.2, 'center')))
    W('_CANH', (34, 1), esd.pin('4'))
    W('_CANL', (34, 9), esd.pin('1'))
    NC(esd.pin('3'))
    NC(esd.pin('6'))
    PWR(esd.pin('5'), '+5V', d=1)
    GND(esd.pin('2'), d=1)
    TXT((1, 17), 'Han JP khi board la nut cuoi bus (dien tro dau cuoi 120 R). SRV05-4 bao ve ESD tren CANH/CANL.')


@block('10. SERVO PWM x4 + SERVO BUS - NGUON SERVO RIENG')
def b_servo():
    for k in range(4):
        y0 = 5 * k
        j = pt.hdr(3, 12, y0 + 2, f'SERVO{k + 1}', 'Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical',
                   lbl='right')
        GND(j.pin('1'), d=1, net='GND_SERVO')
        PWR(j.pin('2'), 'VSERVO', d=1)
        r = pt.R(7, y0 + 3, '220R', r=90, lbl='bottom')
        W(f'_SV{k}', r.pin('2'), j.pin('3'))
        GL(r.pin('1'), f'SERVO{k + 1}_PWM', 'input')
    ys = 26
    jp = pt.add('Jumper:SolderJumper_3_Bridged12', 'JP', 3, ys, 180, 'SERVO/UART3', 'Jumper:SolderJumper-3_P1.3mm_Bridged12_RoundedPad1.0x1.5mm',
                F('', '', '', 'Bridged 1-2 = servo bus; cut 1-2 + solder 2-3 = UART3 header'), lbl='bottom')
    W('USART3_TX', jp.pin('2'), (3, ys - 3), (0, ys - 3), how='vh')
    GLAT((0, ys - 3), 'USART3_TX', 180)
    GL(jp.pin('3'), 'UART3_TX', 'output')
    W('_BUSSERVO', jp.pin('1'), (14, ys), (14, ys + 5), how='hv')
    rpu = pt.R(8, ys - 2, '4.7k', lbl='right')
    W('_BUSSERVO', (8, ys), rpu.pin('2'))
    PWR(rpu.pin('1'), '+5V')
    for k, yy in enumerate((ys, ys + 5)):
        j = pt.hdr(3, 22, yy + 1, f'BUS SERVO{k + 1}', 'Connector_JST:JST_PH_S3B-PH-K_1x03_P2.00mm_Horizontal', lbl='right',
                   mpn='S3B-PH-K-S(LF)(SN)')
        W('_BUSSERVO', (14, yy), j.pin('1'))
        PWR(j.pin('2'), 'VSBUS', d=1)
        GND(j.pin('3'), d=1, net='GND_SERVO')
    # separate servo supplies from the power board (KF128) + single-point ground tie
    for k, (net, name, tvsv) in enumerate((('VSERVO', 'KF128 SERVO PWM 5-6V', 'SMAJ8.0A'),
                                            ('VSBUS', 'KF128 SERVO BUS 7.4V', 'SMAJ8.0A'))):
        y0 = 2 + 9 * k
        jx = pt.hdr(2, 32, y0, name, 'TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal', mirror='y',
                    lbl='left', mpn='KF128-5.08-2P')
        GND(jx.pin('2'), d=1, net='GND_SERVO')
        W(net, jx.pin('1'), (57, y0))
        FLAG((36, y0), net)
        for xb in (38, 44):
            cb = pt.CP(xb, y0 + 2, lbl='right')
            W(net, (xb, y0), cb.pin('1'))
            GND(cb.pin('2'), net='GND_SERVO')
        cap_hang(50, y0, '100nF', net, gnd='GND_SERVO')
        tv = pt.add('Diode:' + tvsv, 'D', 54, y0 + 2.5, 90, tvsv, 'Diode_SMD:D_SMA', F(tvsv, 'Littelfuse'), lbl='right')
        W(net, (54, y0), tv.pin('2'))
        GND(tv.pin('1'), net='GND_SERVO')
        SYM((57, y0), net)
    tie = pt.add('Device:NetTie_2', 'NT', 40, 20, 0, 'GND_SERVO-GND', 'NetTie:NetTie-2_SMD_Pad2.0mm', F(), lbl='top')
    W('GND_SERVO', tie.pin('1'), (35, 20))
    FLAG((36, 20), 'GND_SERVO')
    SYM((35, 20), 'GND_SERVO')
    W('GND', tie.pin('2'), (45, 20))
    SYM((45, 20), 'GND')
    TXT((1, 35), 'Servo PWM: TIM9 CH1/CH2 (PE5/PE6), TIM10 (PB8), TIM11 (PB9). Nguon VSERVO 5-6 V tu bo nguon (KF128).\n'
                 'Servo bus: PD8 USART3 single-wire open-drain, keo len 5 V; nguon VSBUS 7.4 V tu bo nguon (KF128).\n'
                 'GND_SERVO chi noi GND logic tai NT (dat sat KF128): dong servo khong chay qua vung MCU/IMU.\n'
                 'JP mac dinh 1-2: PD8 -> servo bus. Cat 1-2, han 2-3: PD8 = UART3_TX ra header UART3.')


@block('11. DIEU KHIEN TU XA: SBUS + BLUETOOTH')
def b_rc():
    j = pt.hdr(3, 2, 4, 'SBUS RX', 'Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical', mirror='y',
               lbl='left')
    PWR(j.pin('2'), '+5V_IO', d=1)
    GND(j.pin('3'), d=1)
    esd = pt.SRV05(11, -3, r=90, lbl='top')
    NC(esd.pin('3'))
    NC(esd.pin('4'))
    NC(esd.pin('6'))
    PWR(esd.pin('5'), '+5V', d=1)
    GND(esd.pin('2'), d=1)
    q = pt.NMOS(24, 3, lbl='right')
    rb = pt.R(19, 3, '1k', r=90, lbl='top')
    W('_SBUSIN', j.pin('1'), rb.pin('1'))
    W('_SBUSIN', (10, 3), esd.pin('1'))
    W('_SBUSB', rb.pin('2'), q.pin('G'))
    res_hang(21, 3, '100k', '_SBUSB')
    GND(q.pin('S'))
    W('_SBUSOUT', q.pin('D'), (25, 0), (31, 0), how='vh')
    rpu = pt.R(27, -2, '10k', lbl='right')
    W('_SBUSOUT', rpu.pin('2'), (27, 0))
    PWR(rpu.pin('1'), '+3V3')
    jp = pt.add('Jumper:SolderJumper_3_Bridged12', 'JP', 33, 0, 0, 'SBUS/UART2', 'Jumper:SolderJumper-3_P1.3mm_Bridged12_RoundedPad1.0x1.5mm',
                F('', '', '', 'Bridged 1-2 = SBUS; cut 1-2 + solder 2-3 = UART2 header'), lbl='top')
    W('_SBUSOUT', (31, 0), jp.pin('1'))
    GL(jp.pin('3'), 'UART2_RX', 'input')
    W('USART2_RX', jp.pin('2'), (33, 4), (36, 4), how='vh')
    GLAT((36, 4), 'USART2_RX', 0, 'output')
    jb = pt.hdr(4, 2, 12, 'BLE HC-08', 'Connector_PinSocket_2.54mm:PinSocket_1x04_P2.54mm_Vertical', mirror='y',
                lbl='left')
    PWR(jb.pin('1'), '+5V', d=1)
    GND(jb.pin('2'), d=1)
    GL(jb.pin('3'), 'BLE_TX', 'input')
    GL(jb.pin('4'), 'BLE_RX', 'output')
    TXT((-1, 17), 'SBUS: ESD SRV05-4 -> dao muc AO3400A (cong qua 1k: Ciss vai tram pF, 10k lam meo bit 10 us) -> JP -> USART2_RX (PD6).\nJP mac dinh 1-2 = SBUS. Cat 1-2, han 2-3: PD6 = RX cua header UART2 (TX = PD5). Nguon +5V_IO.\nBLE: UART5 (PC12 TX / PD2 RX), 3.3 V TTL - socket dung lam cong UART5.')


@block('12. MO RONG: I2C - UART2/3/4 - SPI2')
def b_exp():
    j = pt.hdr(4, 2, 4, 'I2C XH-4P', 'Connector_JST:JST_XH_B4B-XH-A_1x04_P2.50mm_Vertical', mirror='y', lbl='left',
               mpn='B4B-XH-A(LF)(SN)')
    GND(j.pin('1'), d=1)
    PWR(j.pin('2'), '+3V3_IO', d=1)
    W('I2C_SDA', j.pin('3'), (14, 5))
    GLAT((14, 5), 'I2C_SDA', 0)
    W('I2C_SCL', j.pin('4'), (6, 6), (6, 10), (14, 10), how='hv')
    GLAT((14, 10), 'I2C_SCL', 0)
    r1 = pt.R(10, 3, '4.7k', lbl='right')
    W('I2C_SDA', r1.pin('2'), (10, 5))
    PWR(r1.pin('1'), '+3V3')
    r2 = pt.R(10, 8, '4.7k', lbl='right')
    W('I2C_SCL', r2.pin('2'), (10, 10))
    PWR(r2.pin('1'), '+3V3')
    # UART headers: 1 GND, 2 +5V_IO, 3 RX (MCU in), 4 TX (MCU out) -- same order as I2C in USART3 mode (PB11 RX / PB10 TX)
    for k, n in enumerate((2, 3, 4)):
        y0 = 15 + 6 * k
        ju = pt.hdr(4, 2, y0, f'UART{n} XH-4P', 'Connector_JST:JST_XH_B4B-XH-A_1x04_P2.50mm_Vertical', mirror='y',
                    lbl='left', mpn='B4B-XH-A(LF)(SN)')
        GND(ju.pin('1'), d=1)
        PWR(ju.pin('2'), '+5V_IO', d=1)
        GL(ju.pin('3'), f'UART{n}_RX', 'output')
        GL(ju.pin('4'), f'UART{n}_TX', 'input')
    js = pt.hdr(6, 20, 16, 'SPI2 XH-6P', 'Connector_JST:JST_XH_B6B-XH-A_1x06_P2.50mm_Vertical', mirror='y',
                lbl='left', mpn='B6B-XH-A(LF)(SN)')
    GND(js.pin('1'), d=1)
    PWR(js.pin('2'), '+3V3_IO', d=1)
    GL(js.pin('3'), 'SPI2_MISO', 'output')
    GL(js.pin('4'), 'SPI2_MOSI', 'input')
    GL(js.pin('5'), 'SPI2_SCK', 'input')
    GL(js.pin('6'), 'SPI2_CS', 'input')
    esd1 = pt.SRV05(40, 8, lbl=((3.5, -4.2, 'left'), (3.5, -3.2, 'left')))
    GL(esd1.pin('1'), 'UART2_RX')
    GL(esd1.pin('3'), 'UART2_TX')
    GL(esd1.pin('4'), 'UART3_RX')
    GL(esd1.pin('6'), 'UART3_TX')
    PWR(esd1.pin('5'), '+5V', d=1)
    GND(esd1.pin('2'), d=1)
    esd2 = pt.SRV05(40, 24, lbl=((3.5, -4.2, 'left'), (3.5, -3.2, 'left')))
    GL(esd2.pin('1'), 'UART4_RX')
    GL(esd2.pin('3'), 'UART4_TX')
    GL(esd2.pin('4'), 'I2C_SDA')
    GL(esd2.pin('6'), 'I2C_SCL')
    PWR(esd2.pin('5'), '+5V', d=1)
    GND(esd2.pin('2'), d=1)
    TXT((1, 35), 'I2C2 (PB10/PB11), keo len 4.7k (co the cau hinh thanh USART3: PB10 TX chan 4, PB11 RX chan 3).\n'
                 'UART2: PD6 RX (qua JP SBUS) / PD5 TX. UART3: PD9 RX / PD8 TX (qua JP servo bus). UART4: PC11 RX / PC10 TX.\n'
                 'Header UART: 1 GND, 2 +5V_IO, 3 RX, 4 TX (logic 3.3 V). I2C/SPI2: +3V3_IO. 2 x SRV05-4 bao ve ESD.')


@block('13. GIAO DIEN: LCD - NUT - LED - COI')
def b_hmi():
    j = pt.hdr(8, 2, 5, 'LCD ST7735 0.96"', 'Connector_PinSocket_2.54mm:PinSocket_1x08_P2.54mm_Vertical', mirror='y',
               lbl='left')
    GND(j.pin('1'), d=1)
    PWR(j.pin('2'), '+3V3', d=1)
    for n, net in ((3, 'SPI2_SCK'), (4, 'SPI2_MOSI'), (5, 'LCD_RES'), (6, 'LCD_DC'), (7, 'LCD_CS'), (8, 'LCD_BLK')):
        GL(j.pin(str(n)), net, 'input')
    for k, (name, yk) in enumerate((('KEY1', 4), ('KEY2', 10))):
        sw = pt.BTN(27, yk, name, lbl='top')
        W(name, (20, yk), sw.pin('1'))
        GLAT((20, yk), name, 180, 'output')
        r = pt.R(22, yk - 2, '10k', lbl='right')
        W(name, r.pin('2'), (22, yk))
        PWR(r.pin('1'), '+3V3')
        GND(sw.pin('2'), d=1)
    rl = pt.R(23, 14, '1k', r=90, lbl='top')
    led = pt.LED(27, 14, r=180, lbl='top', color='KT-0603R')
    W('LED_SYS', (20, 14), rl.pin('1'))
    GLAT((20, 14), 'LED_SYS', 180, 'input')
    W('_LEDS', rl.pin('2'), led.pin('A'))
    GND(led.pin('K'), d=1)
    q = pt.NMOS(28, 24, lbl='right')
    rg = pt.R(23, 24, '1k', r=90, lbl='top')
    W('BUZZER', (20, 24), rg.pin('1'))
    GLAT((20, 24), 'BUZZER', 180, 'input')
    W('_BZG', rg.pin('2'), q.pin('G'))
    res_hang(25, 24, '100k', '_BZG', lbl='left')
    GND(q.pin('S'))
    bz = pt.add('Device:Buzzer', 'BZ', 30, 20, 0, 'BUZZER 5V', 'RobotController:Buzzer_Huaneng_MLT-8530',
                F('MLT-8530', 'Jiangsu Huaneng', 'C94599',
                  'Passive SMD 8.5x8.5 mm, 16 Ohm, 2.7 kHz, max 95 mA @ 5 Vp-p; PC9 = TIM8_CH4 PWM (TIM3 de cho STEP4)'),
                lbl='right')
    W('_BZD', bz.pin('2'), q.pin('D'))
    dfly = pt.add('Diode:1N4148W', 'D', 37, 20.5, 270, '1N4148W', 'Diode_SMD:D_SOD-123', F('1N4148W', 'Changjiang'),
                  lbl='right')
    W('+5V', bz.pin('1'), (28, 19), (28, 17), (37, 17), dfly.pin('K'), how='hv')
    SYM((28, 17), '+5V')
    W('_BZD', dfly.pin('A'), (29, 22))


@block('16. LO BAT VIT')
def b_mech():
    for k in range(4):
        pt.add('Mechanical:MountingHole', 'H', 2 + 6 * k, 3, 0, 'M3', 'MountingHole:MountingHole_3.2mm_M3_Pad_Via',
               F(), lbl='bottom')


# =====================================================================
PB_FP = 'Connector_Molex:Molex_PicoBlade_53261-0471_1x04-1MP_P1.25mm_Horizontal'


@block('14. MINIPID: BUS UART (USART6) + BUS I2C (I2C1)')
def b_minipid():
    # UART bus: 2 PicoBlade in parallel, 1:1 cable to MiniPID J5 (1 3V3, 2 TX, 3 RX, 4 GND)
    for k in range(2):
        j = pt.add('Connector_Generic_MountingPin:Conn_01x04_MountingPin', 'J', 2, 3 + 7 * k, 0, f'MINIPID UART {"AB"[k]}',
                   PB_FP, F('53261-0471', 'Molex', 'C240847', 'Cung ma MiniPID J5/J6'), lbl='left', mirror='y')
        GND(j.pin('MP'))
        NC(j.pin('1'))
        GL(j.pin('2'), 'USART6_RX', 'output')
        GL(j.pin('3'), 'USART6_TX', 'input')
        GND(j.pin('4'), d=1)
    # I2C bus: 2 PicoBlade in parallel, 1:1 cable to MiniPID J6 (1 GND, 2 3V3, 3 SDA, 4 SCL)
    for k in range(2):
        j = pt.add('Connector_Generic_MountingPin:Conn_01x04_MountingPin', 'J', 2, 17 + 7 * k, 0, f'MINIPID I2C {"AB"[k]}',
                   PB_FP, F('53261-0471', 'Molex', 'C240847', 'Cung ma MiniPID J5/J6'), lbl='left', mirror='y')
        GND(j.pin('MP'))
        GND(j.pin('1'), d=1)
        NC(j.pin('2'))
        GL(j.pin('3'), 'I2C1_SDA')
        GL(j.pin('4'), 'I2C1_SCL')
    for k, (net, val) in enumerate((('USART6_RX', '10k'), ('I2C1_SDA', '4.7k'), ('I2C1_SCL', '4.7k'))):
        r = pt.R(20 + 6 * k, 4, val, lbl='right')
        PWR(r.pin('1'), '+3V3')
        GL(r.pin('2'), net)
    TXT((1, 31), 'Moi MiniPID (2 dong co) noi 1 cap UART va/hoac 1 cap I2C; 2 dau noi moi bus noi song song.\n'
                 'Che do do firmware chon: A-UART/B-I2C, ca hai I2C (dia chi trong flash), hoac UART multi-drop (TX open-drain + ID).\n'
                 'Chan 3V3 cua MiniPID de NC (MiniPID co LDO rieng). I2C1 dung chung voi PMU (header 2x6).\n'
                 'MiniPID dung trong he nay: KHONG lap R11/R12 (keo len I2C 5.1k) - MiniPID mat nguon khi VM tat se keo sut bus I2C1 (ca PMU).')


@block('15. KET NOI BO NGUON (PMU): I2C + NGAT - HEADER 2x4')
def b_pmu_link():
    h = pt.add('Connector_Generic:Conn_02x04_Odd_Even', 'J', 14, 6, 0, 'PMU 2x4',
               'Connector_PinHeader_2.54mm:PinHeader_2x04_P2.54mm_Vertical', F(), lbl='top')
    left = {1: 'VIN_PMU', 3: 'GND', 5: 'I2C1_SDA', 7: 'PMU_INT'}
    right = {2: 'VIN_PMU', 4: 'GND', 6: 'I2C1_SCL', 8: 'GND'}
    shapes = {'VIN_PMU': 'output', 'PMU_INT': 'output'}
    for n, net in list(left.items()) + list(right.items()):
        pn = h.pin(str(n))
        if net == 'GND':
            GND(pn, d=1)
        else:
            GL(pn, net, shapes.get(net, 'bidirectional'))
    r = pt.R(32, 4, '10k', lbl='right')
    PWR(r.pin('1'), '+3V3')
    GL(r.pin('2'), 'PMU_INT')
    TXT((1, 13), 'Header 2x4 (cap det hoac xep chong): VIN_PMU x2, GND x3, I2C1, PMU_INT.\n'
                 'PMU_INT: open-drain active-low tu PMU -> PC8 (EXTI8, keo len 10k): E-stop, pin yeu, qua dong, nut nguon.\n'
                 'I2C1 dung chung voi MiniPID. F4 ghi HEARTBEAT cho PMU <= 200 ms/lan, mat nhip -> PMU cat motor + servo.')


# =====================================================================
@block('17. SPI FLASH W25Q128 (SPI3)')
def b_flash():
    u = pt.add('Memory_Flash:W25Q128JVS', 'U', 20, 8, 0, 'W25Q128JVSIQ', 'Package_SO:SOIC-8_5.3x5.3mm_P1.27mm',
               F('W25Q128JVSIQ', 'Winbond', '', '128 Mbit (16 MB) SPI NOR flash, 133 MHz'),
               lbl=((5, 0, 'left'), (5, 0.8, 'left')))
    GL(u.pin('1'), 'FLASH_CS', 'input')
    GL(u.pin('6'), 'SPI3_SCK', 'input')
    GL(u.pin('5'), 'SPI3_MOSI', 'input')
    GL(u.pin('2'), 'SPI3_MISO', 'output')
    W('_FWPH', u.pin('3'), (14, 9), (14, 10), u.pin('7'), how='hv')
    rw = pt.R(14, 12, '10k', lbl='left')
    W('_FWPH', (14, 10), rw.pin('1'))
    PWR(rw.pin('2'), '+3V3', d=1)
    W('+3V3', u.pin('8'), (20, 1), (26, 1), how='vh')
    SYM((20, 1), '+3V3')
    cap_hang(26, 1, '100nF', '+3V3')
    GND(u.pin('4'))
    r = pt.R(34, 4, '10k', lbl='right')
    PWR(r.pin('1'), '+3V3')
    GL(r.pin('2'), 'FLASH_CS')
    TXT((5, 17), 'SPI3: PB3 SCK, PB4 MISO, PB5 MOSI (AF6), PA15 CS (GPIO). Toi da 21 MHz (APB1 42 MHz / 2).\n'
                 'CS keo len 10k: flash khong duoc chon khi MCU reset. /WP, /HOLD keo len 10k (SPI 1 bit).\n'
                 'Dung cho: log du lieu, tham so, font / anh LCD, ban firmware du phong (cap nhat qua bootloader).')


# =====================================================================
XH4 = 'Connector_JST:JST_XH_B4B-XH-A_1x04_P2.50mm_Vertical'


def port4(x0, y0, name, vcc, a, b, kind, esd_nets=None):
    """XH-4P port: 1 GND, 2 VCC, 3 signal A, 4 signal B.
    kind: 'enc' (10k pull-up + 1k + 1 nF), 'lim' (10k pull-up + 1k + 100 nF), 'ain' (1k + 100 nF), 'io' (direct)."""
    j = pt.hdr(4, x0 + 2, y0, name, XH4, mirror='y', lbl='left', mpn='B4B-XH-A(LF)(SN)')
    GND(j.pin('1'), d=1)
    if vcc.startswith('+'):
        PWR(j.pin('2'), vcc, d=1)
    else:
        GL(j.pin('2'), vcc, 'input')
    if kind == 'io':
        GL(j.pin('3'), a)
        GL(j.pin('4'), b)
        return
    shape = {'enc': 'bidirectional', 'lim': 'output', 'ain': 'output'}[kind]
    yb = y0 + (10 if kind == 'ain' else 6)
    for k, (net, pn, yr) in enumerate(((a, j.pin('3'), y0 + 1), (b, j.pin('4'), yb))):
        if net is None:
            NC(pn)
            continue
        cnet = esd_nets[k] if esd_nets else ('_' + net)
        rs = pt.R(x0 + 15, yr, '1k', r=90, lbl='bottom')
        if k == 0:
            W(cnet, pn, rs.pin('1'))
        else:
            W(cnet, pn, (x0 + 6, y0 + 2), (x0 + 6, yr), rs.pin('1'), how='hv')
        if esd_nets and esd_nets[k]:
            if k == 0:
                W(cnet, (x0 + 12, yr), (x0 + 12, yr - 2))
                GLAT((x0 + 12, yr - 2), cnet, 90)
            else:
                W(cnet, (x0 + 12, yr), (x0 + 12, yr + 2))
                GLAT((x0 + 12, yr + 2), cnet, 270)
        W(net, rs.pin('2'), (x0 + 22, yr))
        GLAT((x0 + 22, yr), net, 0, shape)
        if kind in ('enc', 'lim'):
            rp = pt.R(x0 + 18, yr - 2, '10k', lbl='left')
            W(net, (x0 + 18, yr), rp.pin('2'))
            PWR(rp.pin('1'), '+3V3')
        if kind == 'ain':
            # tu loc noi qua jumper: noi = analog, cat = dung chan lam STEP/DIR (khong lam cham suon xung)
            jp = pt.add('Jumper:SolderJumper_2_Bridged', 'JP', x0 + 20, yr + 2, 90, 'AIN/STEP',
                        'Jumper:SolderJumper-2_P1.3mm_Bridged_RoundedPad1.0x1.5mm',
                        F('', '', '', 'Bridged = loc analog 100 nF; cut = tin hieu so / STEP'), lbl='right')
            W(net, (x0 + 20, yr), jp.pin('B'))
            c = pt.C(x0 + 20, yr + 6, '100nF', lbl='right')
            W('_F' + net, jp.pin('A'), c.pin('1'))
            GND(c.pin('2'))
        else:
            cap_hang(x0 + 20, yr, '1nF' if kind == 'enc' else '100nF', net)


@block('18. ENCODER / DONG CO BUOC (TIM1, TIM5) - XH-4P')
def b_enc():
    for k, (t, a, b) in enumerate((('TIM1', 'ENC1_A', 'ENC1_B'), ('TIM5', 'ENC2_A', 'ENC2_B'))):
        x0 = 38 * k
        y0 = 10
        jp = pt.add('Jumper:SolderJumper_3_Bridged12', 'JP', x0 + 6, y0 - 10, 0, f'VENC{k + 1}',
                    'Jumper:SolderJumper-3_P1.3mm_Bridged12_RoundedPad1.0x1.5mm',
                    F('', '', '', 'Bridged 1-2 = 3V3_IO (mac dinh), cut 1-2 + solder 2-3 = 5V_IO'), lbl='top')
        PWR(jp.pin('1'), '+3V3_IO', d=1)
        PWR(jp.pin('3'), '+5V_IO', d=1)
        GL(jp.pin('2'), f'VENC{k + 1}', 'output')
        port4(x0, y0, f'ENC{k + 1} {t} XH-4P', f'VENC{k + 1}', a, b, 'enc',
              esd_nets=(f'ESD_ENC{k + 1}_A', f'ESD_ENC{k + 1}_B'))
    esd = pt.SRV05(84, 12, lbl=((3.5, -4.2, 'left'), (3.5, -3.2, 'left')))
    GL(esd.pin('1'), 'ESD_ENC1_A')
    GL(esd.pin('3'), 'ESD_ENC1_B')
    GL(esd.pin('4'), 'ESD_ENC2_A')
    GL(esd.pin('6'), 'ESD_ENC2_B')
    PWR(esd.pin('5'), '+5V', d=1)
    GND(esd.pin('2'), d=1)
    TXT((0, 23), 'XH-4P: 1 GND, 2 VCC (JP: +3V3_IO mac dinh / +5V_IO), 3 A, 4 B. SRV05-4 ESD + keo len 10k (3V3), noi tiep 1k, loc 1 nF.\n'
                 'Encoder: ENC1 = TIM1 CH1/CH2 (PE9/PE11, 16-bit), ENC2 = TIM5 CH1/CH2 (PA0/PA1, 32-bit) - che do encoder phan cung.\n'
                 'Dong co buoc (driver A4988 / DRV8825 / TMC): chan 3 = STEP (PWM timer, xuat xung phan cung), chan 4 = DIR (GPIO).\n'
                 'EN cua driver lay tu cong GPIO. Encoder 5 V: dung JP 5V; PE9, PE11, PA0, PA1 la chan FT (chiu 5 V khi dung che do so).')


@block('19. CONG TAC HANH TRINH (NGAT EXTI) - XH-4P')
def b_lim():
    ports = (('LIM1 PE2/PD3', 'LIM1_A', 'LIM1_B'), ('LIM2 PE7/PD10', 'LIM2_A', 'LIM2_B'),
             ('LIM3 PD11/PE12', 'LIM3_A', 'LIM3_B'), ('LIM4 PE13/PE14', 'LIM4_A', 'LIM4_B'))
    for k, (name, a, b) in enumerate(ports):
        port4(38 * (k % 2), 4 + 21 * (k // 2), name + ' XH-4P', '+3V3_IO', a, b, 'lim',
              esd_nets=(f'ESD_LIM{k + 1}_A', f'ESD_LIM{k + 1}_B'))
    for row, (n1, n2) in enumerate(((1, 2), (3, 4))):
        esd = pt.SRV05(84, 7 + 21 * row, lbl=((3.5, -4.2, 'left'), (3.5, -3.2, 'left')))
        GL(esd.pin('1'), f'ESD_LIM{n1}_A')
        GL(esd.pin('3'), f'ESD_LIM{n1}_B')
        GL(esd.pin('4'), f'ESD_LIM{n2}_A')
        GL(esd.pin('6'), f'ESD_LIM{n2}_B')
        PWR(esd.pin('5'), '+3V3', d=1)
        GND(esd.pin('2'), d=1)
    TXT((0, 40), 'XH-4P: 1 GND, 2 +3V3_IO, 3 SW A, 4 SW B. 2 x SRV05-4 ESD + keo len 10k, loc 1k/100 nF (~100 us).\n'
                 'EXTI rieng tung chan: LIM1 = EXTI2/EXTI3, LIM2 = EXTI7/EXTI10, LIM3 = EXTI11/EXTI12, LIM4 = EXTI13/EXTI14.\n'
                 'Khong trung line voi KEY1/KEY2 (EXTI0/1), IMU INT (EXTI4/5), PMU_INT (EXTI8). Cam bien NPN / Hall cung dung duoc.')


@block('20. ANALOG + GPIO - XH-4P')
def b_aio():
    port4(0, 4, 'AIN1/STEP3 PA2/PA3 XH-4P', '+3V3_IO', 'AIN1_A', 'AIN1_B', 'ain', esd_nets=('ESD_AIN1_A', 'ESD_AIN1_B'))
    port4(38, 4, 'AIN2/STEP4 PB0/PB1 XH-4P', '+3V3_IO', 'AIN2_A', 'AIN2_B', 'ain', esd_nets=('ESD_AIN2_A', 'ESD_AIN2_B'))
    port4(0, 29, 'AIN3 PC1 XH-4P', '+3V3_IO', 'AIN3', None, 'ain', esd_nets=('ESD_AIN3', None))
    esd1 = pt.SRV05(84, 9, lbl=((3.5, -4.2, 'left'), (3.5, -3.2, 'left')))
    GL(esd1.pin('1'), 'ESD_AIN1_A')
    GL(esd1.pin('3'), 'ESD_AIN1_B')
    GL(esd1.pin('4'), 'ESD_AIN2_A')
    GL(esd1.pin('6'), 'ESD_AIN2_B')
    PWR(esd1.pin('5'), '+3V3', d=1)
    GND(esd1.pin('2'), d=1)
    esd2 = pt.SRV05(84, 29, lbl=((3.5, -4.2, 'left'), (3.5, -3.2, 'left')))
    GL(esd2.pin('1'), 'ESD_AIN3')
    NC(esd2.pin('3'))
    NC(esd2.pin('4'))
    NC(esd2.pin('6'))
    PWR(esd2.pin('5'), '+3V3', d=1)
    GND(esd2.pin('2'), d=1)
    j = pt.hdr(4, 40, 29, 'GPIO1 PD4/PE8 XH-4P', XH4, mirror='y', lbl='left', mpn='B4B-XH-A(LF)(SN)')
    GND(j.pin('1'), d=1)
    PWR(j.pin('2'), '+5V_IO', d=1)
    GL(j.pin('3'), 'IO_PD4')
    GL(j.pin('4'), 'IO_PE8')
    for k, (name, a, b) in enumerate((('GPIO2 PE3/PE4', 'IO_PE3', 'IO_PE4'), ('GPIO3 PD7/PA8', 'IO_PD7', 'IO_PA8'),
                                      ('GPIO4 PE15', 'IO_PE15', None))):
        jj = pt.hdr(4, 2 + 18 * k, 45, name + ' XH-4P', XH4, mirror='y', lbl='left', mpn='B4B-XH-A(LF)(SN)')
        GND(jj.pin('1'), d=1)
        PWR(jj.pin('2'), '+5V_IO', d=1)
        GL(jj.pin('3'), a)
        if b:
            GL(jj.pin('4'), b)
        else:
            NC(jj.pin('4'))
    TXT((0, 51), 'AIN: 1 GND, 2 +3V3_IO, 3/4 analog 0-3.3 V (ADC12_IN2/3, IN8/9, IN11), 2 x SRV05-4 ESD + 1k + 100 nF. Cam bien 5 V: them cau chia.\n'
                 'AIN1/AIN2 lam dong co buoc: cat JP (bo tu 100 nF). STEP3 = PA2 TIM2_CH3, DIR3 = PA3; STEP4 = PB0 TIM3_CH3, DIR4 = PB1.\n'
                 'GPIO: 1 GND, 2 +5V_IO, 3/4 tin hieu 3.3 V (relay module, sieu am, LED...). PE3/PE4/PA8 khong dung lam ngat (trung EXTI).\n'
                 'Ngat con dung duoc: PD4 (EXTI4 neu bo IMU INT1), PE8 (EXTI8 neu bo PMU_INT), PD7 (EXTI7 neu khong dung LIM2_A), PE15 (EXTI15).')


# =====================================================================
LAYOUT = [
    [['1.', '2.'], ['3.'], ['4.', '11.', '15.'], ['10.', '9.']],
    [['5.', '7.'], ['6.', '17.', '16.'], ['8.', '14.'], ['12.', '13.'], ['18.', '20.'], ['19.']],
]

if __name__ == '__main__':
    run(LAYOUT)
