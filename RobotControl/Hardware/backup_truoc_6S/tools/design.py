"""RobotController schematic (single sheet, boxed blocks, global labels between blocks).

Coordinates inside each block are in grid units (1 gu = 2.54 mm), relative to the block origin.
Run:  python design.py  -> writes ../RobotController/RobotController.kicad_sch and runs the checks.
"""
import sys, os
from schgen import Sch
from parts import Parts, P, g, F
import kilib

HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.join(HERE, '..', 'RobotController')
kilib.EXTRA['RobotController'] = os.path.join(PRJ, 'RobotController.kicad_sym')

s = Sch('RobotController', 'Robot Controller - STM32F407VET6 / 4x DRV8871 / ICM-42605', paper='A1',
        rev='V1.0', date='2026-11-23', company='',
        comments=('Tham khao: Hiwonder ROS Robot Controller V1.1/V1.2',
                  'Gan chan toi uu theo chuc nang (khong giu tuong thich firmware Hiwonder)',
                  'Linh kien uu tien tu MiniPID_Manual va PID-G4-Master-Control',
                  'Thiet ke trong KiCad 10'))
pt = Parts(s)


# ---------------- helpers (grid units) ----------------
def W(net, *items, how='hv'):
    s.conn(net, *[P(*i) if isinstance(i, tuple) else i for i in items], how=how)


def GND(pin, d=0, orient='auto'):
    return s.pwr(pin, 'GND', d=g(d), orient=orient)


def PWR(pin, net, d=0, orient='auto'):
    return s.pwr(pin, net, d=g(d), orient=orient)


def SYM(xy, net, r=0):
    return s.pwr_at(P(*xy), net, r=r)


def FLAG(xy, net, r=0):
    s.flag(P(*xy), net, r)


def GL(pin, name, shape='bidirectional', d=1):
    return s.gl(pin, name, shape, d=g(d))


def GLAT(xy, name, ang, shape='bidirectional'):
    s.gl_at(P(*xy), name, ang, shape)


def NC(pin):
    s.nc(pin)


def TAP(pin, net):
    s._mark(pin, net)


def TXT(xy, text, size=1.27):
    s.text(g(xy[0]), g(xy[1]), text, size)


def cap_hang(x, y, val, net, lbl='auto'):
    """Capacitor hanging below a horizontal line at (x, y); bottom to GND."""
    c = pt.C(x, y + 2, val, lbl=lbl)
    W(net, (x, y), c.pin('1'))
    GND(c.pin('2'))
    return c


def res_hang(x, y, val, net, lbl='auto', bottom='GND'):
    r = pt.R(x, y + 2, val, lbl=lbl)
    W(net, (x, y), r.pin('1'))
    if bottom == 'GND':
        GND(r.pin('2'))
    return r


BLOCKS = []


def block(title):
    def deco(fn):
        BLOCKS.append((title, fn))
        return fn
    return deco


# =====================================================================
@block('1. NGUON VAO - BAO VE NGUOC CUC - CONG TAC NGUON / MOTOR')
def b_power_in():
    j = pt.hdr(2, 3, 6, 'XT30 VIN 7-18V', 'Connector_AMASS:AMASS_XT30PW-M_1x02_P2.50mm_Horizontal', r=180,
               mirror='x', lbl='left', mpn='XT30PW-M', lcsc='')
    GND(j.pin('2'), d=1)
    q1 = pt.PFET(11, 7, r=90, lbl=((-2.6, 2.2, 'right'), (-2.6, 3.0, 'right')))
    W('_VIN_RAW', j.pin('1'), q1.pin('D'))
    FLAG((7, 6), '_VIN_RAW')
    d2 = pt.ZEN(15, 8, r=270, lbl='right')
    r1 = pt.R(11, 11, '10k', lbl='left')
    W('_Q1G', q1.pin('G'), d2.pin('A'))
    W('_Q1G', q1.pin('G'), r1.pin('1'))
    GND(r1.pin('2'))
    q2 = pt.PFET(30, 5, r=270, lbl=((1.6, -1.6, 'left'), (1.6, -0.8, 'left')))
    W('_VPROT', q1.pin('S'), q2.pin('S'))
    W('_VPROT', (15, 6), d2.pin('K'))
    tvs = pt.add('Diode:SMAJ18A', 'D', 21, 8.5, 90, 'SMAJ18A', 'Diode_SMD:D_SMA',
                 F('SMAJ18A', 'Littelfuse', 'C400806', 'TVS 18V standoff'), lbl='right')
    W('_VPROT', (21, 6), tvs.pin('2'))
    GND(tvs.pin('1'))
    d3 = pt.ZEN(24, 4, r=90, lbl='left')
    r2 = pt.R(26, 4, '100k', lbl=((0.6, -0.4, 'left'), (0.6, 0.4, 'left')))
    W('_VPROT', (24, 6), d3.pin('K'))
    W('_VPROT', (26, 6), r2.pin('2'))
    W('_Q2G', d3.pin('A'), q2.pin('G'))
    TAP(r2.pin('1'), '_Q2G')
    r3 = pt.R(30, 1, '10k', lbl='left')
    W('_Q2G', q2.pin('G'), r3.pin('2'))
    sw1 = pt.add('Switch:SW_SPDT', 'SW', 35, 0, 0, 'POWER', 'Button_Switch_THT:SW_Slide_SPDT_Straight_CK_OS102011MS2Q',
                 F('MSK12C02', 'SHOU HAN'), lbl='top')
    W('_SW1', r3.pin('1'), sw1.pin('B'))
    GND(sw1.pin('A'), d=1)
    NC(sw1.pin('C'))
    # VIN rail
    q3 = pt.PFET(58, 5, r=270, lbl=((1.6, -1.6, 'left'), (1.6, -0.8, 'left')))
    W('VIN', q2.pin('D'), q3.pin('S'))
    cap_hang(35, 6, '10uF/50V', 'VIN')
    cap_hang(41, 6, '100nF', 'VIN')
    SYM((44, 6), 'VIN')
    FLAG((38, 6), 'VIN')
    r4 = pt.R(48, 8, '47k', lbl='left')
    r5 = pt.R(48, 11, '10k', lbl='left')
    W('VIN', (48, 6), r4.pin('1'))
    W('VIN_SENSE', r4.pin('2'), r5.pin('1'))
    GND(r5.pin('2'))
    W('VIN_SENSE', r4.pin('2'), (53, 9))
    cap_hang(51, 9, '100nF', 'VIN_SENSE')
    GLAT((53, 9), 'VIN_SENSE', 0, 'output')
    d4 = pt.ZEN(52, 4, r=90, lbl='left')
    r6 = pt.R(54, 4, '100k', lbl=((0.6, -0.4, 'left'), (0.6, 0.4, 'left')))
    W('VIN', (52, 6), d4.pin('K'))
    W('VIN', (54, 6), r6.pin('2'))
    W('_Q3G', d4.pin('A'), q3.pin('G'))
    TAP(r6.pin('1'), '_Q3G')
    r7 = pt.R(58, 1, '10k', lbl='left')
    W('_Q3G', q3.pin('G'), r7.pin('2'))
    sw2 = pt.add('Switch:SW_SPDT', 'SW', 63, 0, 0, 'MOTOR', 'Button_Switch_THT:SW_Slide_SPDT_Straight_CK_OS102011MS2Q',
                 F('MSK12C02', 'SHOU HAN'), lbl='top')
    W('_SW2', r7.pin('1'), sw2.pin('B'))
    GND(sw2.pin('A'), d=1)
    NC(sw2.pin('C'))
    # VM rail
    W('VM', q3.pin('D'), (86, 6))
    SYM((67, 6), 'VM')
    for x in (64, 71, 78):
        c = pt.CP(x, 8)
        W('VM', (x, 6), c.pin('1'))
        GND(c.pin('2'))
    FLAG((74, 6), 'VM')
    r8 = pt.R(86, 8, '47k', lbl='left')
    r9 = pt.R(86, 11, '10k', lbl='left')
    W('VM', (86, 6), r8.pin('1'))
    W('VM_SENSE', r8.pin('2'), r9.pin('1'))
    GND(r9.pin('2'))
    W('VM_SENSE', r8.pin('2'), (91, 9))
    cap_hang(89, 9, '100nF', 'VM_SENSE')
    GLAT((91, 9), 'VM_SENSE', 0, 'output')
    # GND flag
    W('GND', (3, 11), (3, 12))
    FLAG((3, 11), 'GND')
    SYM((3, 12), 'GND')
    TXT((1, 15), 'Q1: chong nguoc cuc. Q2 + SW1: cong tac nguon chinh. Q3 + SW2: cong tac nguon motor (VM).\n'
                 'VIN_SENSE / VM_SENSE = V x 10k/57k (toi da 18.6 V -> 3.26 V).')


# =====================================================================
@block('2. BUCK 5V / 5A CHO MAY TINH (RPi / Jetson) - TPS54560B')
def b_buck_host():
    u = pt.add('Regulator_Switching:TPS54560BDDA', 'U', 20, 10, 0, 'TPS54560BDDA', '',
               F('TPS54560BDDAR', 'Texas Instruments', '', 'Buck 4.5-60V 5A'), lbl='top')
    SYM((0, 4), 'VIN')
    W('VIN', (0, 4), (14, 4), (14, 8), u.pin('VIN'), how='hv')
    cap_hang(2, 4, '10uF/50V', 'VIN', lbl='left')
    cap_hang(5, 4, '100nF', 'VIN')
    ren1 = res_hang(11, 4, '442k', 'VIN', lbl='left', bottom=None)
    W('_EN', ren1.pin('2'), (11, 10), u.pin('EN'), how='vh')
    ren2 = pt.R(11, 12, '90.9k', lbl='left')
    W('_EN', (11, 10), ren2.pin('1'))
    GND(ren2.pin('2'))
    rrt = pt.R(14, 15, '243k', lbl='right')
    W('_RT', u.pin('RT/CLK'), (14, 12), rrt.pin('1'), how='hv')
    GND(rrt.pin('2'))
    W('_COMP', u.pin('COMP'), (13, 11), (13, 17), (7, 17), how='hv')
    cp = cap_hang(10, 17, '47pF', '_COMP')
    rc = pt.R(7, 19, '16.9k', lbl='left')
    W('_COMP', (7, 17), rc.pin('1'))
    cc = pt.C(7, 22, '4.7nF', lbl='left')
    W('_CC', rc.pin('2'), cc.pin('1'))
    GND(cc.pin('2'))
    GND(u.pin('GND'))
    cb = pt.C(27, 9, '100nF', lbl='right')
    W('_BOOT', u.pin('BOOT'), cb.pin('1'))
    l = pt.add('Device:L_Small', 'L', 34, 10, 90, '5.6uH', 'Inductor_SMD:L_Bourns_SRP1245A',
               F('SRP1245A-5R6M', 'Bourns', '', 'Isat > 8 A'), lbl='top')
    W('_SW5', u.pin('SW'), l.pin('1'))
    TAP(cb.pin('2'), '_SW5')
    d = pt.add('Device:D_Schottky_Small', 'D', 30, 12, 270, 'B540C', 'Diode_SMD:D_SMC',
               F('B540C-13-F', 'Diodes Inc', '', 'Schottky 40V 5A'), lbl='right')
    W('_SW5', (30, 10), d.pin('K'))
    GND(d.pin('A'))
    W('+5V_HOST', l.pin('2'), (77, 10), (77, 16))
    FLAG((36, 10), '+5V_HOST')
    for x in (39, 45, 51):
        cap_hang(x, 10, '47uF/10V', '+5V_HOST')
    cap_hang(57, 10, '100nF', '+5V_HOST')
    rf1 = res_hang(61, 10, '52.3k', '+5V_HOST', bottom=None)
    rf2 = pt.R(61, 18, '10k')
    W('_FB5', rf1.pin('2'), (61, 16), rf2.pin('1'))
    W('_FB5', u.pin('FB'), (26, 12), (26, 16), (61, 16), how='hv')
    GND(rf2.pin('2'))
    rl = res_hang(65, 10, '1k', '+5V_HOST', bottom=None)
    led = pt.LED(65, 15)
    W('_LEDH', rl.pin('2'), led.pin('A'))
    GND(led.pin('K'))
    SYM((68, 10), '+5V_HOST')
    j = pt.add('Connector:USB_C_Receptacle_USB2.0_16P', 'J', 84, 22, 0, 'USB-C 5V OUT',
               'Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12', F('TYPE-C-31-M-12', 'Korean Hroparts Elec', 'C165948'),
               lbl=((1.0, -10.6, 'left'), (1.0, -9.8, 'left')), mirror='y')
    W('+5V_HOST', (77, 16), j.pin('A4'))
    rc1 = res_hang(75, 10, '10k', '+5V_HOST', lbl='left', bottom=None)
    rc2 = res_hang(72, 10, '10k', '+5V_HOST', lbl='left', bottom=None)
    W('_CC1H', rc1.pin('2'), (75, 18), j.pin('A5'), how='vh')
    W('_CC2H', rc2.pin('2'), (72, 19), j.pin('B5'), how='vh')
    for pn in ('A6', 'A7', 'B6', 'B7', 'A8', 'B8'):
        NC(j.pin(pn))
    GND(j.pin('A1'))
    GND(j.pin('SH'))
    TXT((1, 25), 'Vout = 0.8 V x (1 + 52.3k/10k) = 4.98 V; fsw ~ 400 kHz (RT = 243k); EN UVLO ~ 4.7 V.\n'
                 'Bu (Rc 16.9k, Cc 4.7nF, Cp 47pF): kiem tra lai bang TI WEBENCH truoc khi dat mach.\n'
                 'USB-C nguon: Rp 10k -> quang ba 5V/3A (5A can PD/e-marker).')


# =====================================================================
def lmr_buck(net, led_net, with_ldo):
    u = pt.add('Regulator_Switching:LMR51430', 'U', 16, 6, 0, 'LMR51430', 'Package_TO_SOT_SMD:SOT-23-6',
               F('LMR51430XDDCR', 'Texas Instruments', '', 'Sync buck 4.5-36V 3A'), lbl='top')
    SYM((0, 3), 'VIN')
    W('VIN', (0, 3), (11, 3), (11, 5), u.pin('VIN'), how='hv')
    cap_hang(1, 3, '10uF/50V', 'VIN', lbl='left')
    cap_hang(4, 3, '100nF', 'VIN')
    ren = res_hang(10, 3, '100k', 'VIN', lbl='left', bottom=None)
    W('_EN' + net, ren.pin('2'), (10, 7), u.pin('EN'), how='vh')
    GND(u.pin('GND'))
    cb = pt.C(22, 4, '100nF', lbl='right')
    W('_CB' + net, u.pin('CB'), (21, 5), (21, 3), cb.pin('1'), how='hv')
    l = pt.add('Device:L_Small', 'L', 27, 6, 90, '6.8uH', 'Inductor_SMD:L_Bourns_SRP7028A_7.3x6.6mm',
               F('SRP7028A-6R8M', 'Bourns', '', 'Isat > 4.5 A'), lbl='top')
    W('_SW' + net, u.pin('SW'), l.pin('1'))
    W('_SW' + net, (22, 6), cb.pin('2'))
    W(net, l.pin('2'), (56, 6))
    FLAG((29, 6), net)
    cap_hang(32, 6, '22uF/16V', net)
    cap_hang(38, 6, '22uF/16V', net)
    cap_hang(44, 6, '100nF', net)
    rf1 = res_hang(48, 6, '100k', net, bottom=None, lbl='right')
    rf2 = pt.R(48, 13, '13.7k', lbl='right')
    W('_FB' + net, rf1.pin('2'), (48, 11), rf2.pin('1'))
    W('_FB' + net, u.pin('FB'), (21, 7), (21, 11), (48, 11), how='hv')
    GND(rf2.pin('2'))
    rl = res_hang(52, 6, '1k', net, bottom=None)
    led = pt.LED(52, 11)
    W(led_net, rl.pin('2'), led.pin('A'))
    GND(led.pin('K'))
    SYM((56, 6), net)
    TXT((1, 16), f'{net}: Vout = 0.6 V x (1 + 100k/13.7k) = 4.98 V, 3 A, fsw 500 kHz.')
    if with_ldo:
        ldo = pt.add('Regulator_Linear:AMS1117-3.3', 'U', 16, 22, 0, 'AMS1117-3.3', 'Package_TO_SOT_SMD:SOT-223-3_TabPin2',
                     F('AMS1117-3.3', 'Advanced Monolithic Systems', '', 'LDO 3.3V 1A'), lbl='top')
        SYM((5, 22), '+5V')
        W('+5V', (5, 22), ldo.pin('VI'))
        cap_hang(8, 22, '10uF/50V', '+5V')
        GND(ldo.pin('GND'))
        W('+3V3', ldo.pin('VO'), (36, 22))
        cap_hang(22, 22, '22uF/16V', '+3V3')
        cap_hang(28, 22, '100nF', '+3V3')
        r = res_hang(32, 22, '1k', '+3V3', bottom=None)
        led2 = pt.LED(32, 27)
        W('_LED33', r.pin('2'), led2.pin('A'))
        GND(led2.pin('K'))
        SYM((36, 22), '+3V3')
        TXT((1, 31), '+3V3: MCU, IMU, CAN, encoder (~300 mA). AMS1117 tan ~0.5 W - dat vung dong lam mat.')


@block('3. BUCK 5V / 3A LOGIC (+5V) - LDO 3.3V')
def b_buck_logic():
    lmr_buck('+5V', '_LED5', True)


@block('4. BUCK 5V / 3A CHO SERVO PWM (+5V_SERVO)')
def b_buck_servo():
    lmr_buck('+5V_SERVO', '_LED5S', False)


# =====================================================================
MCU_LEFT = {
    'NRST': ('NRST', 'bidirectional'), 'BOOT0': ('BOOT0', 'input'),
    'PE0': ('KEY1', 'input'), 'PE1': ('KEY2', 'input'), 'PE2': None, 'PE3': None, 'PE4': None,
    'PE5': ('SERVO1_PWM', 'output'), 'PE6': ('SERVO2_PWM', 'output'), 'PE7': ('EXT_PE7', 'bidirectional'),
    'PE8': ('EXT_PE8', 'bidirectional'), 'PE9': ('M1_IN1', 'output'), 'PE10': ('LED_SYS', 'output'),
    'PE11': ('M1_IN2', 'output'), 'PE12': ('EXT_PE12', 'bidirectional'), 'PE13': ('M2_IN1', 'output'), 'PE14': ('M2_IN2', 'output'),
    'PE15': None, 'PD0': ('CAN_RX', 'input'), 'PD1': ('CAN_TX', 'output'), 'PD2': ('BLE_RX', 'input'),
    'PD3': ('EXT_PD3', 'bidirectional'), 'PD4': ('EXT_PD4', 'bidirectional'), 'PD5': ('UART2_TX', 'output'),
    'PD6': ('USART2_RX', 'input'), 'PD7': None, 'PD8': ('USART3_TX', 'bidirectional'),
    'PD9': ('UART3_RX', 'input'), 'PD10': ('EXT_PD10', 'bidirectional'), 'PD11': ('EXT_PD11', 'bidirectional'),
    'PD12': ('LCD_CS', 'output'), 'PD13': ('LCD_DC', 'output'), 'PD14': ('LCD_RES', 'output'),
    'PD15': ('LCD_BLK', 'output'),
}
MCU_RIGHT = {
    'PA0': ('M1_ENCA', 'input'), 'PA1': ('M1_ENCB', 'input'), 'PA2': ('EXT_PA2', 'bidirectional'),
    'PA3': ('EXT_PA3', 'bidirectional'), 'PA4': ('IMU_CS', 'output'), 'PA5': ('IMU_SCK', 'output'),
    'PA6': ('IMU_MISO', 'input'), 'PA7': ('IMU_MOSI', 'output'), 'PA8': ('BUZZER', 'output'),
    'PA9': ('DBG_TX', 'output'), 'PA10': ('DBG_RX', 'input'), 'PA11': ('USB_FS_DM', 'bidirectional'),
    'PA12': ('USB_FS_DP', 'bidirectional'), 'PA13': ('SWDIO', 'bidirectional'), 'PA14': ('SWCLK', 'input'),
    'PA15': ('M2_ENCA', 'input'), 'PB0': ('EXT_PB0', 'bidirectional'), 'PB1': ('EXT_PB1', 'bidirectional'),
    'PB2': ('BOOT1', 'input'), 'PB3': ('M2_ENCB', 'input'), 'PB4': ('M3_ENCA', 'input'),
    'PB5': ('M3_ENCB', 'input'), 'PB6': ('M4_ENCA', 'input'), 'PB7': ('M4_ENCB', 'input'),
    'PB8': ('SERVO3_PWM', 'output'), 'PB9': ('SERVO4_PWM', 'output'), 'PB10': ('I2C_SCL', 'bidirectional'),
    'PB11': ('I2C_SDA', 'bidirectional'), 'PB12': ('SPI2_CS', 'output'), 'PB13': ('SPI2_SCK', 'output'),
    'PB14': ('USB_HS_DM', 'bidirectional'), 'PB15': ('USB_HS_DP', 'bidirectional'), 'PC0': ('VIN_SENSE', 'input'),
    'PC1': ('VM_SENSE', 'input'), 'PC2': ('SPI2_MISO', 'input'), 'PC3': ('SPI2_MOSI', 'output'),
    'PC4': ('IMU_INT1', 'input'), 'PC5': ('IMU_INT2', 'input'), 'PC6': ('M3_IN1', 'output'),
    'PC7': ('M3_IN2', 'output'), 'PC8': ('M4_IN1', 'output'), 'PC9': ('M4_IN2', 'output'),
    'PC10': ('UART4_TX', 'output'), 'PC11': ('UART4_RX', 'input'), 'PC12': ('BLE_TX', 'output'), 'PC13': None,
    'PC14': None, 'PC15': None,
}


@block('5. VI DIEU KHIEN STM32F407VET6')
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
        cap_hang(x, -31, '4.7uF' if i == 0 else '100nF', '+3V3')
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
    # HSE crystal 8 MHz
    y = pt.add('Device:Crystal_GND24_Small', 'Y', -28, -21, 0, '8MHz', 'Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm',
               F('X322508MSB4SI', 'YXC'), lbl=((0, -2.2, 'center'), (0, -1.5, 'center')))
    W('_OSCIN', u.pin('PH0'), (-27, -19), y.pin('3'), how='hv')
    W('_OSCOUT', u.pin('PH1'), (-29, -18), y.pin('1'), how='hv')
    GND(y.pin('2'))
    cl1 = pt.C(-32, -19, '20pF', lbl='left')
    W('_OSCOUT', y.pin('1'), (-32, -21), cl1.pin('1'))
    GND(cl1.pin('2'))
    cl2 = pt.C(-24, -23, '20pF', lbl='right')
    W('_OSCIN', y.pin('3'), (-27, -25), (-24, -25), cl2.pin('1'), how='vh')
    GND(cl2.pin('2'))
    TXT((-34, 24), 'Moi chan VDD/VBAT: 100 nF sat chan; 4.7 uF chung.\n'
                   'VCAP_1/2: 2.2 uF ESR thap. HSE 8 MHz, tai 20 pF.\n'
                   'PC13-PC15, PD7, PE2-PE4, PE15: khong dung (X).')


# =====================================================================
@block('6. NAP / GO LOI: SWD - RESET - BOOT')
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


@block('7. USB DEVICE (USB FS -> RPi / Jetson, USB DFU)')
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
    W('_VBUSD', j.pin('A4'), (22, -6), esd.pin('5'), how='hv')
    d = pt.SCH(28, -6, r=180, lbl='top')
    W('_VBUSD', (22, -6), d.pin('A'))
    PWR(d.pin('K'), '+5V', d=2, orient='std')
    TXT((-6, 12), 'USB FS (PA11/PA12): CDC toi may tinh + DFU.\nVBUS -> B5819W -> +5V: cap nguon logic khi chi cam USB.')


@block('8. USB-UART CH9102F (UART1: debug / nap)')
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


@block('9. USB HOST (OTG_HS FS PHY: tay cam PS2 USB)')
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
    cap_hang(9, -7, '10uF/50V', '_VBUSH')
    FLAG((12, -7), '_VBUSH')
    f = pt.add('Device:Polyfuse_Small', 'F', 16, -7, 90, '500mA', 'Fuse:Fuse_1206_3216Metric',
               F('SMD1206P050TF', 'PTTC'), lbl='top')
    W('_VBUSH', (14, -7), f.pin('1'))
    PWR(f.pin('2'), '+5V', d=2, orient='std')
    W('GND', j.pin('Shield'), (-1, 5), (0, 5), j.pin('GND'), how='vh')
    SYM((0, 5), 'GND')


# =====================================================================
def motor(i, enc_tim):
    u = pt.add('Driver_Motor:DRV8871DDA', 'U', 10, 8, 0, 'DRV8871DDA',
               'Package_SO:Texas_HSOP-8-1EP_3.9x4.9mm_P1.27mm_ThermalVias',
               F('DRV8871DDAR', 'Texas Instruments', 'C75864', 'Brushed DC driver 45V 3.6A'),
               lbl=((-3.5, 1, 'right'), (-3.5, 2, 'right')))
    GL(u.pin('IN1'), f'M{i}_IN1', 'input')
    GL(u.pin('IN2'), f'M{i}_IN2', 'input')
    W('VM', u.pin('VM'), (10, 0), (-3, 0), how='vh')
    SYM((-3, 0), 'VM')
    cap_hang(-1, 0, '10uF/50V', 'VM')
    cap_hang(5, 0, '100nF', 'VM')
    GND(u.pin('GND'))
    ril = pt.R(15, 12, '22k', lbl='left')
    W(f'_ILIM{i}', u.pin('ILIM'), (15, 10), ril.pin('1'))
    GND(ril.pin('2'))
    j = pt.hdr(6, 36, 10, f'MOTOR{i} PH2.0-6P', 'Connector_JST:JST_PH_S6B-PH-K_1x06_P2.00mm_Horizontal',
               lbl='right', mpn='S6B-PH-K-S(LF)(SN)', lcsc='C157920')
    W(f'_M{i}A', u.pin('OUT1'), (16, 6), (16, 1), (32, 1), (32, 8), j.pin('1'), how='hv')
    W(f'_M{i}B', u.pin('OUT2'), (17, 7), (17, 20), (32, 20), (32, 13), j.pin('6'), how='hv')
    GND(j.pin('2'), d=1)
    PWR(j.pin('5'), '+3V3', d=1)
    # encoder A
    W(f'_E{i}A', j.pin('3'), (31, 10), (31, 7), (27, 7), how='hv')
    rpa = pt.R(29, 5, '10k', lbl='right')
    W(f'_E{i}A', rpa.pin('2'), (29, 7))
    PWR(rpa.pin('1'), '+3V3')
    rsa = pt.R(26, 7, '1k', r=90, lbl='top')
    TAP(rsa.pin('2'), f'_E{i}A')
    W(f'M{i}_ENCA', rsa.pin('1'), (22, 7))
    cap_hang(24, 7, '1nF', f'M{i}_ENCA')
    GLAT((22, 7), f'M{i}_ENCA', 180, 'output')
    # encoder B
    W(f'_E{i}B', j.pin('4'), (29.5, 11), (29.5, 15), (27, 15), how='hv')
    rpb = pt.R(28, 13, '10k', lbl='left')
    W(f'_E{i}B', rpb.pin('2'), (28, 15))
    PWR(rpb.pin('1'), '+3V3')
    rsb = pt.R(26, 15, '1k', r=90, lbl='bottom')
    TAP(rsb.pin('2'), f'_E{i}B')
    W(f'M{i}_ENCB', rsb.pin('1'), (22, 15))
    cap_hang(24, 15, '1nF', f'M{i}_ENCB', lbl='left')
    GLAT((22, 15), f'M{i}_ENCB', 180, 'output')
    TXT((-3, 22), f'PWM: {"TIM1" if i <= 2 else "TIM8"}  |  Encoder: {enc_tim}  |  I_trip = 64/R_ILIM(k) = 2.9 A')


for _i, _tim in ((1, 'TIM5 (32-bit)'), (2, 'TIM2 (32-bit)'), (3, 'TIM3'), (4, 'TIM4')):
    block(f'{9 + _i}. MOTOR {_i} - DRV8871')(lambda i=_i, t=_tim: motor(i, t))


# =====================================================================
@block('14. IMU ICM-42605 (SPI1)')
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
    cap_hang(32, 4, '10nF', '_IMU_3V3')
    FLAG((35, 4), '_IMU_3V3')
    fb = pt.FB(16, 4, r=90, lbl='bottom')
    TAP(fb.pin('2'), '_IMU_3V3')
    PWR(fb.pin('1'), '+3V3', d=1, orient='std')
    TXT((1, 25), 'DS-000292 r1.6: chan 7 (RESV) bat buoc noi GND; chan 2, 3, 10, 11 noi GND.\n'
                 'VDD: 0.1 uF + 2.2 uF; VDDIO: 10 nF. INT2/FSYNC dung lam INT2.')


@block('15. CAN BUS - SN65HVD230')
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
    j = pt.hdr(3, 34, 9, 'CAN XH-3P', 'Connector_JST:JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical', lbl='right',
               mpn='B3B-XH-A(LF)(SN)')
    W('_CANH', u.pin('CANH'), (20, 8), (20, 1), (30, 1), (30, 8), j.pin('1'), how='hv')
    W('_CANL', u.pin('CANL'), j.pin('2'))
    GND(j.pin('3'), d=1)
    rt = pt.R(24, 3, '120R', lbl='right')
    W('_CANH', (24, 1), rt.pin('1'))
    jp = pt.add('Jumper:SolderJumper_2_Open', 'JP', 24, 6, 90, 'CAN_TERM', 'Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm',
                F(), lbl='right')
    W('_CANT', rt.pin('2'), jp.pin('B'))
    W('_CANL', jp.pin('A'), (24, 9))
    TXT((1, 17), 'Han JP khi board la nut cuoi bus (dien tro dau cuoi 120 R).')


@block('16. SERVO PWM x4 + SERVO BUS (USART3 half-duplex)')
def b_servo():
    for k in range(4):
        y0 = 5 * k
        j = pt.hdr(3, 12, y0 + 2, f'SERVO{k + 1}', 'Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical',
                   lbl='right')
        GND(j.pin('1'), d=1)
        PWR(j.pin('2'), '+5V_SERVO', d=1)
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
        j = pt.hdr(3, 20, yy + 1, f'BUS SERVO{k + 1}', 'Connector_JST:JST_PH_S3B-PH-K_1x03_P2.00mm_Horizontal', lbl='right',
                   mpn='S3B-PH-K-S(LF)(SN)')
        W('_BUSSERVO', (14, yy), j.pin('1'))
        PWR(j.pin('2'), 'VIN', d=1)
        GND(j.pin('3'), d=1)
    TXT((1, 35), 'Servo PWM: TIM9 CH1/CH2 (PE5/PE6), TIM10 (PB8), TIM11 (PB9) - cap +5V_SERVO.\n'
                 'Servo bus: PD8 USART3 single-wire open-drain, keo len 5 V; nguon = VIN (kiem tra dien ap servo!).\n'
                 'JP mac dinh 1-2: PD8 -> servo bus. Cat 1-2, han 2-3: PD8 = UART3_TX ra header UART3.')


@block('17. DIEU KHIEN TU XA: SBUS + BLUETOOTH')
def b_rc():
    j = pt.hdr(3, 2, 4, 'SBUS RX', 'Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical', mirror='y',
               lbl='left')
    PWR(j.pin('2'), '+5V', d=1)
    GND(j.pin('3'), d=1)
    q = pt.NPN(14, 3, lbl='right')
    rb = pt.R(9, 3, '10k', r=90, lbl='top')
    W('_SBUSIN', j.pin('1'), rb.pin('1'))
    W('_SBUSB', rb.pin('2'), q.pin('B'))
    res_hang(11, 3, '100k', '_SBUSB')
    GND(q.pin('E'))
    W('_SBUSOUT', q.pin('C'), (15, 0), (21, 0), how='vh')
    rpu = pt.R(17, -2, '10k', lbl='right')
    W('_SBUSOUT', rpu.pin('2'), (17, 0))
    PWR(rpu.pin('1'), '+3V3')
    jp = pt.add('Jumper:SolderJumper_3_Bridged12', 'JP', 23, 0, 0, 'SBUS/UART2', 'Jumper:SolderJumper-3_P1.3mm_Bridged12_RoundedPad1.0x1.5mm',
                F('', '', '', 'Bridged 1-2 = SBUS; cut 1-2 + solder 2-3 = UART2 header'), lbl='top')
    W('_SBUSOUT', (21, 0), jp.pin('1'))
    GL(jp.pin('3'), 'UART2_RX', 'input')
    W('USART2_RX', jp.pin('2'), (23, 4), (26, 4), how='vh')
    GLAT((26, 4), 'USART2_RX', 0, 'output')
    jb = pt.hdr(4, 2, 12, 'BLE HC-08', 'Connector_PinSocket_2.54mm:PinSocket_1x04_P2.54mm_Vertical', mirror='y',
                lbl='left')
    PWR(jb.pin('1'), '+5V', d=1)
    GND(jb.pin('2'), d=1)
    GL(jb.pin('3'), 'BLE_TX', 'input')
    GL(jb.pin('4'), 'BLE_RX', 'output')
    TXT((-1, 17), 'SBUS dao muc bang MMBT3904 -> JP -> USART2_RX (PD6), 100 kbaud 8E2.\nJP mac dinh 1-2 = SBUS. Cat 1-2, han 2-3: PD6 = RX cua header UART2 (TX = PD5).\nBLE: UART5 (PC12 TX / PD2 RX), 3.3 V TTL - socket dung lam cong UART5.')


@block('18. MO RONG: I2C - UART2/3/4 - SPI2 - GPIO')
def b_exp():
    j = pt.hdr(4, 2, 4, 'I2C XH-4P', 'Connector_JST:JST_XH_B4B-XH-A_1x04_P2.50mm_Vertical', mirror='y', lbl='left',
               mpn='B4B-XH-A(LF)(SN)')
    GND(j.pin('1'), d=1)
    PWR(j.pin('2'), '+3V3', d=1)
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
    # UART headers: 1 GND, 2 +5V, 3 RX (MCU in), 4 TX (MCU out) -- same order as I2C in USART3 mode (PB11 RX / PB10 TX)
    for k, n in enumerate((2, 3, 4)):
        y0 = 15 + 6 * k
        ju = pt.hdr(4, 2, y0, f'UART{n} XH-4P', 'Connector_JST:JST_XH_B4B-XH-A_1x04_P2.50mm_Vertical', mirror='y',
                    lbl='left', mpn='B4B-XH-A(LF)(SN)')
        GND(ju.pin('1'), d=1)
        PWR(ju.pin('2'), '+5V', d=1)
        GL(ju.pin('3'), f'UART{n}_RX', 'output')
        GL(ju.pin('4'), f'UART{n}_TX', 'input')
    js = pt.hdr(6, 20, 16, 'SPI2 XH-6P', 'Connector_JST:JST_XH_B6B-XH-A_1x06_P2.50mm_Vertical', mirror='y',
                lbl='left', mpn='B6B-XH-A(LF)(SN)')
    GND(js.pin('1'), d=1)
    PWR(js.pin('2'), '+3V3', d=1)
    GL(js.pin('3'), 'SPI2_MISO', 'output')
    GL(js.pin('4'), 'SPI2_MOSI', 'input')
    GL(js.pin('5'), 'SPI2_SCK', 'input')
    GL(js.pin('6'), 'SPI2_CS', 'input')
    h = pt.add('Connector_Generic:Conn_02x08_Odd_Even', 'J', 36, 6, 0, 'GPIO 2x8',
               'Connector_PinHeader_2.54mm:PinHeader_2x08_P2.54mm_Vertical', F(), lbl='top')
    left = {1: '+3V3', 3: 'EXT_PA2', 5: 'EXT_PA3', 7: 'EXT_PB0', 9: 'EXT_PB1', 11: 'EXT_PD3', 13: 'EXT_PD4', 15: 'GND'}
    right = {2: '+5V', 4: 'EXT_PD10', 6: 'EXT_PD11', 8: 'EXT_PE7', 10: 'EXT_PE8', 12: 'EXT_PE12', 14: 'BLE_TX', 16: 'GND'}
    for n, net in list(left.items()) + list(right.items()):
        pn = h.pin(str(n))
        if net == 'GND':
            GND(pn, d=1)
        elif net.startswith('+'):
            PWR(pn, net, d=1)
        else:
            GL(pn, net)
    TXT((1, 35), 'I2C2 (PB10/PB11), keo len 4.7k (co the cau hinh thanh USART3: PB10 TX chan 4, PB11 RX chan 3).\n'
                 'UART2: PD6 RX (qua JP SBUS) / PD5 TX. UART3: PD9 RX / PD8 TX (qua JP servo bus). UART4: PC11 RX / PC10 TX.\n'
                 'Header UART: 1 GND, 2 +5V, 3 RX, 4 TX (logic 3.3 V). SPI2 dung chung bus voi LCD (CS rieng PB12).\n'
                 'GPIO: PA2/PA3/PB0/PB1 co ADC; chan 14 = PC12 (chung BLE_TX; rut BLE -> PC10/PC11/PC12 = SPI3).')


@block('19. GIAO DIEN: LCD - NUT - LED - COI')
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
    led = pt.LED(27, 14, r=180, lbl='top')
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
    bz = pt.add('Device:Buzzer', 'BZ', 30, 20, 0, 'BUZZER 5V', 'Buzzer_Beeper:Buzzer_12x9.5RM7.6',
                F('MLT-8530', 'Jiangsu Huaneng'), lbl='right')
    W('_BZD', bz.pin('2'), q.pin('D'))
    dfly = pt.add('Diode:1N4148W', 'D', 37, 20.5, 270, '1N4148W', 'Diode_SMD:D_SOD-123', F('1N4148W', 'Changjiang'),
                  lbl='right')
    W('+5V', bz.pin('1'), (28, 19), (28, 17), (37, 17), dfly.pin('K'), how='hv')
    SYM((28, 17), '+5V')
    W('_BZD', dfly.pin('A'), (29, 22))


@block('20. LO BAT VIT')
def b_mech():
    for k in range(4):
        pt.add('Mechanical:MountingHole', 'H', 2 + 6 * k, 3, 0, 'M3', 'MountingHole:MountingHole_3.2mm_M3_Pad_Via',
               F(), lbl='bottom')


# =====================================================================
LAYOUT = [  # rows -> columns -> stacked blocks (title prefixes)
    [['1.'], ['2.'], ['3.', '4.'], ['14.', '15.']],
    [['5.'], ['6.', '17.'], ['10.', '12.'], ['11.', '13.'], ['16.', '18.']],
    [['7.', '9.'], ['8.'], ['19.', '20.']],
]
PAD = 2.5     # gu inside box
GAP = 2.0     # gu between boxes
MARGIN = 8.0  # gu from sheet edge
TITLE_H = 5.0  # mm reserved for the block title


def build():
    made = {}
    for title, fn in BLOCKS:
        st = s.begin()
        fn()
        grp = s.end(st)
        x1, y1, x2, y2 = s.extents(grp)
        pad = PAD * 2.54
        w = max((x2 - x1) + 2 * pad, len(title) * 2.54 * 0.85 + 6)
        h = (y2 - y1) + 2 * pad + TITLE_H
        made[title.split()[0]] = (title, grp, (x1, y1), w, h)
    gap = GAP * 2.54
    y = MARGIN * 2.54
    maxw = 0
    for row in LAYOUT:
        x = MARGIN * 2.54
        rowh = 0
        for col in row:
            colw = max(made[k][3] for k in col)
            yy = y
            for k in col:
                title, grp, (x1, y1), w, h = made[k]
                s.move(grp, x + (colw - (w - 0)) / 2 + PAD * 2.54 - x1 + 0, yy + PAD * 2.54 + TITLE_H - y1)
                s.box(round(x, 2), round(yy, 2), round(x + colw, 2), round(yy + h, 2), title)
                yy += h + gap
            x += colw + gap
            rowh = max(rowh, yy - gap - y)
        maxw = max(maxw, x)
        y += rowh + gap
    return maxw, y


if __name__ == '__main__':
    import check
    w, h = build()
    print(f'used area: {w:.0f} x {h:.0f} mm')
    out = os.path.join(PRJ, 'RobotController.kicad_sch')
    s.save(out)
    errs = check.check_geom(s)
    print('GEOMETRY:', len(errs))
    for e in errs[:400]:
        print('  ', e)
    nerr = check.check_nets(s, out)
    print('NETS:', len(nerr))
    for e in nerr[:200]:
        print('  ', e)
