"""Power board (V1.0) with PMU STM32G431RBT6 for the split robot controller.

Battery 2S-6S -> LM74502 + back-to-back N-FET (reverse + main switch + OVP) -> INA240A2 -> VIN bus:
  - VM motor rail (N-FET + LM74502: PMU MOTOR_ON + SW2, hardware E-stop override, INA240A3) -> 2 x KF128 (MiniPID A/B)
  - TPS54560B 5 V / 5 A  -> USB-C 5V_HOST (Pi / Jetson)
  - TPS54560B 5/6 V      -> KF128 VSERVO  (servo PWM rail on the F4 board)
  - TPS54560B 7.4 V      -> KF128 VSBUS   (servo bus rail on the F4 board)
  - polyfuse 2 A         -> header 2x6 VIN_F4 (F4 logic)
PAC1934 measures the 4 secondary rails; INA240 outputs feed G431 COMP (fast trip) + OPAMP PGA + ADC.
Run:  python power_board.py  -> ../PowerBoard/PowerBoard.kicad_sch + geometry / netlist checks.
"""
import gen
gen.init('PowerBoard', 'Robot Controller V2 - Power board / PMU STM32G431RBT6', rev='V1.0',
         comments=('He thong 3 module: bo F4 + bo nguon (PMU) + 2 x MiniPID',
                   'Kien truc: ../SYSTEM_ARCHITECTURE.md',
                   'E-stop cat VM va servo bang phan cung, doc lap voi PMU va F4',
                   'Thiet ke trong KiCad 10'))
from gen import *

SHUNT_FP = 'Resistor_SMD:R_Shunt_Vishay_WSK2512_6332Metric_T1.19mm'


def NBIG(x, y, r=0, lbl='auto', mirror=None):
    return pt.add('Transistor_FET:BSC026N08NS5', 'Q', x, y, r, 'BSC014N06NS', 'Package_TO_SOT_SMD:TDSON-8-1',
                  F('BSC014N06NS', 'Infineon', 'C113391', 'N-MOSFET 60 V, Rds(on) max 1.45 mOhm @10 V, PG-TDSON-8 (nhu PID-G4)'),
                  lbl=lbl, mirror=mirror)


def LM74502(x, y, lbl='auto'):
    return pt.add('RobotController:LM74502', 'U', x, y, 0, 'LM74502DDFR', 'Package_TO_SOT_SMD:SOT-23-8',
                  F('LM74502DDFR', 'Texas Instruments', 'C3236215',
                    'High-side N-FET controller, 3.2-65 V, EN/UVLO + OV; GATE 60 uA (khoi dong mem), sink 2.37 A'),
                  lbl=lbl)


def NFET(x, y, r=0, lbl='auto'):
    return pt.add('Transistor_FET:AO3400A', 'Q', x, y, r, 'AO3400A', 'Package_TO_SOT_SMD:SOT-23', F('AO3400A', 'Alpha & Omega', '', 'Cung ma PID-G4 / coi'), lbl)


def SHUNT(x, y, val, mpn, desc):
    return pt.add('Device:R_Shunt', 'R', x, y, 90, val, SHUNT_FP, F(mpn, 'Vishay', '', desc), lbl='bottom')


def INA240(x, y, gain):
    return pt.add(f'Amplifier_Current:INA240A{gain}D', 'U', x, y, 0, f'INA240A{gain}D', 'Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',
                  F(f'INA240A{gain}DR', 'Texas Instruments', '', 'Current sense amp, CM -4..80 V'),
                  lbl=((3.4, 2.2, 'left'), (3.4, 3.0, 'left')))


# =====================================================================
@block('1. DAU VAO PIN - CHONG NGUOC + CONG TAC (LM74502 + 2 N-FET) - DO DONG TONG')
def b_input():
    j = pt.hdr(2, 3, 5, 'XT60 PIN 2S-6S', 'Connector_AMASS:AMASS_XT60PW-M_1x02_P7.20mm_Horizontal', r=180,
               mirror='x', lbl='left', mpn='XT60PW-M')
    GND(j.pin('2'), d=1)
    q1 = NBIG(12, 6, r=90, lbl=((-2.6, -2.6, 'right'), (-2.6, -1.8, 'right')))
    q2 = NBIG(22, 6, r=270, mirror='x', lbl=((2.6, -2.6, 'left'), (2.6, -1.8, 'left')))
    W('_VBAT', j.pin('1'), q1.pin('D'))
    FLAG((8, 8), '_VBAT')
    W('_VCOM', q1.pin('S'), q2.pin('S'))
    W('_VCOM', (17, 5), (17, 3))
    GLAT((17, 3), '_VCOM', 90)
    W('_QG', q1.pin('G'), (12, 9), (22, 9), q2.pin('G'), how='vh')
    W('_QG', (19, 9), (19, 10))
    GLAT((19, 10), '_QG', 270)
    u = LM74502(17, 16, lbl=((5.6, 4.5, 'left'), (5.6, 5.3, 'left')))
    GL(u.pin('GATE'), '_QG', 'output')
    GL(u.pin('SRC'), '_VCOM', 'input')
    W('_VBAT', (9, 5), (9, 14), u.pin('VS'), how='vh')
    W('_VBAT', (9, 8), (7, 8))
    cv = pt.C(7, 10, '100nF', lbl='left')
    W('_VBAT', (7, 8), cv.pin('1'))
    GND(cv.pin('2'))
    cc = pt.C(11, 12, '100nF', lbl='right')
    W('_VCAP', u.pin('VCAP'), cc.pin('1'))
    W('_VBAT', cc.pin('2'), (11, 14))
    GND(u.pin('GND'))
    NC(u.pin('NC'))
    GND(u.pin('OV'), d=1)
    re1 = pt.R(9, 16, '100k', lbl='left')
    W('_VBAT', (9, 14), re1.pin('1'))
    W('_EN1', re1.pin('2'), (11, 17), (11, 16), u.pin('EN/UVLO'), how='hv')
    sw1 = pt.add('Switch:SW_SPDT', 'SW', 11, 21, 0, 'POWER', 'Button_Switch_THT:SW_Slide_SPDT_Straight_CK_OS102011MS2Q',
                 F('MSK12C02', 'SHOU HAN', '', 'OFF = keo EN xuong GND'), lbl='bottom')
    W('_EN1', (9, 17), sw1.pin('B'))
    GND(sw1.pin('A'), d=1)
    NC(sw1.pin('C'))
    tvs = pt.add('Diode:SMAJ26A', 'D', 31, 7.5, 90, 'SMAJ26A', 'Diode_SMD:D_SMA',
                 F('SMAJ26A', 'Littelfuse', 'C148225', 'TVS 26 V standoff (pin toi 6S = 25.2 V), clamp 42.1 V'), lbl='right')
    W('_VSW', q2.pin('D'), (42, 5))
    W('_VSW', (31, 5), tvs.pin('2'))
    GND(tvs.pin('1'))
    rs = SHUNT(44, 5, '2mR', 'WSK25122L000FEA', '2 mOhm 1% 2512 Kelvin 3 W')
    W('_VSW', (42, 5), rs.pin('1'))
    ina = INA240(50, 0, 2)
    W('_IBP', rs.pin('2'), (43, -1), ina.pin('8'), how='vh')
    W('_IBN', rs.pin('3'), (45, 1), ina.pin('1'), how='vh')
    for pn in ('2', '3', '7'):
        GND(ina.pin(pn))
    W('+3V3', ina.pin('6'), (49, -5), (53, -5))
    SYM((49, -5), '+3V3')
    cap_hang(53, -5, '100nF', '+3V3')
    GL(ina.pin('5'), 'I_BAT', 'output', d=3)
    W('VIN', rs.pin('4'), (77, 5))
    FLAG((54, 5), 'VIN')
    cap_hang(56, 5, '10uF 1210', 'VIN')
    cap_hang(61, 5, '100nF', 'VIN')
    c = pt.CP(64, 7)
    W('VIN', (64, 5), c.pin('1'))
    GND(c.pin('2'))
    r8 = pt.R(71, 7, '82k', lbl='left')
    r9 = pt.R(71, 10, '10k', lbl='left')
    W('VIN', (71, 5), r8.pin('1'))
    W('VBAT_SENSE', r8.pin('2'), r9.pin('1'))
    GND(r9.pin('2'))
    W('VBAT_SENSE', r8.pin('2'), (76, 8))
    cap_hang(74, 8, '100nF', 'VBAT_SENSE')
    GLAT((76, 8), 'VBAT_SENSE', 0, 'output')
    SYM((77, 5), 'VIN')
    W('GND', (3, 10), (3, 11))
    FLAG((3, 10), 'GND')
    SYM((3, 11), 'GND')
    TXT((32, 14), 'Q1 + Q2: 2 N-FET BSC014N06NS (1.45 mOhm) noi nguoc chieu + LM74502: chong nguoc cuc + cong tac chinh.\n'
                  'SW1 ON: EN keo len VBAT qua 100k -> GATE = SRC + ~12 V. SW1 OFF: EN = 0 -> cat ca he thong (ca PMU).\n'
                  'OV noi GND (khong dung). PMU canh bao / cat theo VBAT_SENSE. VCAP 100 nF, VS 100 nF.\n'
                  'Khoi dong mem: LM74502 (ban thuong) nap GATE 60 uA -> VIN tang ~3 V/ms (2 x Ciss ~10 nF), khong can tu dV/dt\n'
                  '(TI SNOSDE5A: so do tu dV/dt khong dung duoc cho LM74502H). Tat van nhanh: sink 2.37 A.\n'
                  'Ton hao o 25 A: 2 x 25^2 x 1.45 mOhm = 1.8 W tong -> dong pour + via tan nhiet.\n'
                  'I_BAT = I x 2 mOhm x 50 = 0.1 V/A -> PB0. VBAT_SENSE = V x 10k/92k -> PC0 (do toi 30 V).')


# =====================================================================
@block('2. NGUON PHU LUON BAT CHO PMU: 2 x LMR51606 (5V_AUX + 3V3)')
def b_aux():
    u = pt.add('RobotController:LMR51606', 'U', 10, 6, 0, 'LMR51606XDBVR', 'Package_TO_SOT_SMD:SOT-23-6',
               F('LMR51606XDBVR', 'Texas Instruments', 'C21260865', 'Sync buck 4-65 V 0.6 A (nhu PID-G4)'), lbl='top')
    SYM((0, 3), 'VIN')
    W('VIN', (0, 3), (6, 3), u.pin('VIN'))
    W('VIN', u.pin('EN'), u.pin('VIN'))
    cap_hang(1, 3, '10uF 1210', 'VIN', lbl='left')
    cap_hang(3, 3, '100nF', 'VIN')
    GND(u.pin('GND'))
    cb = pt.C(16, 4, '100nF', lbl='right')
    W('_CBA', u.pin('CB'), (14, 3), cb.pin('1'), how='hv')
    TAP(cb.pin('1'), '_CBA')
    l = pt.add('Device:L_Small', 'L', 20, 6, 90, '22uH', 'Inductor_SMD:L_Bourns-SRN4018',
               F('SRN4018-220M', 'Bourns', '', 'Isat ~1 A, cung ma PID-G4'), lbl='top')
    W('_SWA', u.pin('SW'), (16, 6), l.pin('1'))
    W('_SWA', cb.pin('2'), (16, 6))
    W('_V5A', l.pin('2'), (35, 6))
    cap_hang(24, 6, '47uF/16V', '_V5A')
    rf1 = pt.R(33, 9, '60.4k', lbl='right')
    rf2 = pt.R(33, 13, '10k', lbl='right')
    W('_V5A', (33, 6), rf1.pin('1'))
    W('_FBA', rf1.pin('2'), rf2.pin('1'))
    W('_FBA', u.pin('FB'), (15, 7), (15, 11), (33, 11), how='hv')
    GND(rf2.pin('2'))
    d = pt.SCH(36, 6, r=180, lbl='top')
    W('_V5A', (35, 6), d.pin('A'))
    W('+5V_AUX', d.pin('K'), (42, 6), (42, 7))
    d2 = pt.SCH(36, 17, r=180, lbl='bottom')
    GLAT((33, 17), 'VBUS_USB', 180, 'input')
    W('VBUS_USB', (33, 17), d2.pin('A'))
    W('+5V_AUX', d2.pin('K'), (42, 17), (42, 8), how='hv')
    cap_hang(40, 6, '10uF 1210', '+5V_AUX', lbl='left')
    FLAG((39, 6), '+5V_AUX')
    u3 = pt.add('RobotController:LMR51606', 'U', 48, 9, 0, 'LMR51606XDBVR', 'Package_TO_SOT_SMD:SOT-23-6',
                F('LMR51606XDBVR', 'Texas Instruments', 'C21260865', 'Sync buck 4-65 V 0.6 A, 3.3 V'), lbl='top')
    W('+5V_AUX', (42, 7), (42, 8), u3.pin('VIN'))
    W('+5V_AUX', u3.pin('EN'), u3.pin('VIN'))
    GND(u3.pin('GND'))
    cb3 = pt.C(54, 7, '100nF', lbl='right')
    W('_CB3A', u3.pin('CB'), (52, 6), cb3.pin('1'), how='vh')
    l3 = pt.add('Device:L_Small', 'L', 58, 9, 90, '22uH', 'Inductor_SMD:L_Bourns-SRN4018',
                F('SRN4018-220M', 'Bourns', '', 'Isat ~1 A, cung ma PID-G4'), lbl='top')
    W('_SW3A', u3.pin('SW'), (54, 9), l3.pin('1'))
    W('_SW3A', cb3.pin('2'), (54, 9))
    W('+3V3', l3.pin('2'), (73, 9))
    FLAG((60, 9), '+3V3')
    cap_hang(62, 9, '47uF/16V', '+3V3')
    cap_hang(67, 9, '100nF', '+3V3')
    rf3 = pt.R(71, 12, '31.6k', lbl='right')
    rf4 = pt.R(71, 16, '10k', lbl='right')
    W('+3V3', (71, 9), rf3.pin('1'))
    W('_FB3A', rf3.pin('2'), rf4.pin('1'))
    W('_FB3A', u3.pin('FB'), (53, 10), (53, 14), (71, 14), how='hv')
    GND(rf4.pin('2'))
    SYM((73, 9), '+3V3')
    SYM((42, 6), '+5V_AUX')
    TXT((1, 21), 'LMR51606XDBVR (LCSC C21260865, cung ma voi PID-G4): 4-65 V, 0.6 A dong bo, EN noi thang VIN.\n'
                 'Vout = 0.8 x (1 + 60.4k/10k) = 5.63 V -> B5819W -> 5V_AUX ~5.2 V (OR voi VBUS USB-C).\n'
                 '3V3: LMR51606 thu hai tu 5V_AUX, 0.8 x (1 + 31.6k/10k) = 3.33 V (thay AP2112K -> cung 1 ma IC nguon).\n'
                 'Tai: PMU + INA240 + PAC1934 + LED + coi < 150 mA. L 22 uH: ripple ~0.4 A o 16.8 V (kiem tra hau to X/Y: 400 kHz / 1.1 MHz).')


# =====================================================================
G4_LEFT = {
    'PC15': None, 'PC14': None, 'PC13': ('LED_RUN', 'output'), 'PC12': ('EN_SBUS', 'output'),
    'PC11': ('EN_SPWM', 'output'), 'PC10': ('EN_5VH', 'output'), 'PC9': ('I2C3_SDA', 'bidirectional'),
    'PC8': ('I2C3_SCL', 'bidirectional'), 'PC7': None, 'PC6': ('PWR_BTN', 'input'), 'PC5': None,
    'PC4': ('PMU_PC4', 'bidirectional'), 'PC3': ('NTC2', 'input'), 'PC2': ('NTC1', 'input'),
    'PC1': ('VM_SENSE', 'input'), 'PC0': ('VBAT_SENSE', 'input'), 'PD2': None, 'PG10': ('NRST', 'bidirectional'),
}
G4_RIGHT = {
    'PB15': ('LED_B4', 'output'), 'PB14': ('LED_B3', 'output'), 'PB13': ('LED_B2', 'output'),
    'PB12': ('LED_B1', 'output'), 'PB11': ('PAC_ALERT', 'input'), 'PB10': ('LED_FAULT', 'output'),
    'PB9': None, 'PB8': ('BOOT0', 'input'), 'PB7': ('I2C1_SDA', 'bidirectional'),
    'PB6': ('PMU_PB6', 'bidirectional'), 'PB5': ('BUZZER', 'output'), 'PB4': None, 'PB3': None,
    'PB2': ('PMU_INT', 'output'), 'PB1': None, 'PB0': ('I_BAT', 'input'), 'PA15': ('I2C1_SCL', 'bidirectional'),
    'PA14': ('SWCLK', 'input'), 'PA13': ('SWDIO', 'bidirectional'), 'PA12': ('USB_DP', 'bidirectional'),
    'PA11': ('USB_DM', 'bidirectional'), 'PA10': ('DBG_RX', 'input'), 'PA9': ('DBG_TX', 'output'),
    'PA8': ('MOTOR_ON', 'output'), 'PA7': ('I_VM', 'input'), 'PA6': None, 'PA5': ('PMU_PA5', 'bidirectional'),
    'PA4': None, 'PA3': ('PMU_PA3', 'bidirectional'), 'PA2': ('PMU_PA2', 'bidirectional'),
    'PA1': ('PMU_PA1', 'bidirectional'), 'PA0': ('ESTOP', 'input'),
}


@block('3. PMU: STM32G431RBT6')
def b_mcu():
    u = pt.add('MCU_ST_STM32G4:STM32G431RBTx', 'U', 0, 0, 0, 'STM32G431RBT6', 'Package_QFP:LQFP-64_10x10mm_P0.5mm',
               F('STM32G431RBT6', 'STMicroelectronics', '', 'Cortex-M4F 170 MHz, 128 KB, 3 OPAMP, 4 COMP, USB'),
               lbl=((-6, 20.5, 'left'), (-6, 21.3, 'left')))
    for name, v in list(G4_LEFT.items()) + list(G4_RIGHT.items()):
        pn = u.pin(name)
        if v is None:
            NC(pn)
        else:
            GL(pn, v[0], v[1])
    PWR(u.pin('VREF+'), 'VDDA', d=1)
    for n in ('1', '16', '32', '48', '64'):
        pn = u.pin(n)
        W('+3V3', pn, (pn.x / 2.54, -21))
    W('+3V3', (-25, -21), (2, -21))
    SYM((0, -21), '+3V3')
    for i, x in enumerate(range(-9, -26, -4)):
        cap_hang(x, -21, '2.2uF' if i == 0 else '100nF', '+3V3')
    pa = u.pin('VDDA')
    W('VDDA', pa, (3, -23), (13, -23), how='vh')
    cap_hang(7, -23, '1uF', 'VDDA')
    cap_hang(10, -23, '100nF', 'VDDA')
    SYM((5, -23), 'VDDA')
    FLAG((12, -23), 'VDDA')
    fb = pt.FB(14, -23, r=90, lbl='top')
    W('VDDA', (13, -23), fb.pin('1'))
    PWR(fb.pin('2'), '+3V3', d=2, orient='std')
    W('GND', u.pin('15'), (0, 21))
    W('GND', u.pin('VSSA'), (1, 21), (0, 21))
    SYM((0, 21), 'GND')
    # HSE 8 MHz (accurate timebase; USB uses HSI48 + CRS)
    y = pt.add('Device:Crystal_GND24_Small', 'Y', -19, -9, 0, '16MHz', 'Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm',
               F('X322516MLB4SI', 'YXC', 'C13738', 'Cung ma MiniPID'), lbl=((0, -2.2, 'center'), (0, -1.5, 'center')))
    W('_OSCIN', u.pin('PF0'), (-21, -12), (-21, -9), y.pin('1'), how='hv')
    W('_OSCOUT', u.pin('PF1'), (-18, -11), y.pin('3'), how='hv')
    GND(y.pin('2'))
    c1 = pt.C(-22, -7, '20pF', lbl='left')
    W('_OSCIN', (-21, -9), (-22, -9), c1.pin('1'), how='hv')
    GND(c1.pin('2'))
    c2 = pt.C(-16, -7, '20pF', lbl='right')
    W('_OSCOUT', y.pin('3'), (-16, -9), c2.pin('1'), how='hv')
    GND(c2.pin('2'))
    TXT((-22, 24), 'VDD/VBAT: 100 nF sat moi chan + 4.7 uF. VDDA qua ferrite. HSE 16 MHz (cung ma MiniPID; co the bo, dung HSI).\n'
                   'PB8 = BOOT0 (keo xuong 10k + nut BOOT0). PA4, PB9 de trong.\n'
                   'I_BAT (PB0): COMP4_INP + OPAMP3_VINP0 (PGA, VOUT PB1 de trong). I_VM (PA7): COMP2_INP + OPAMP2_VINP0 (VOUT PA6 de trong).\n'
                   'COMPx -> TIM1_BKIN noi bo: cat MOTOR_ON (PA8 = TIM1_CH1) trong < 1 us. Nguong = DAC3 noi bo.\n'
                   'Kiem tra lai gan chan analog / AF bang STM32CubeMX truoc khi layout.')


# =====================================================================
@block('4. NAP / GO LOI: SWD - RESET - BOOT0 - UART DEBUG')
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
    ju = pt.hdr(4, 10, 24, 'UART DBG', 'Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical', lbl='right')
    GND(ju.pin('1'), d=1)
    PWR(ju.pin('2'), '+3V3', d=1)
    GL(ju.pin('3'), 'DBG_RX', 'output')
    GL(ju.pin('4'), 'DBG_TX', 'input')
    TXT((-6, 30), 'Nap: SWD (ST-Link) hoac USB DFU (giu BOOT0 + nhan RESET).\nUART DBG: USART1 PA9/PA10, 1 GND 2 3V3 3 RX 4 TX.')


@block('5. USB-C CAU HINH / LOG / DFU')
def b_usb():
    j = pt.add('Connector:USB_C_Receptacle_USB2.0_16P', 'J', 0, 0, 0, 'USB-C PMU',
               'Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12', F('TYPE-C-31-M-12', 'Korean Hroparts Elec', 'C165948'),
               lbl=((-4, -9.5, 'left'), (-4, -8.7, 'left')))
    for pn, dy in (('A5', -4), ('B5', -3)):
        r = pt.R(8, dy, '5.1k', r=90, lbl=((3.4, 0.0, 'left'), (5.4, 0.0, 'left')))
        W('_CC' + pn, j.pin(pn), r.pin('1'))
        GND(r.pin('2'), d=1)
    W('USB_DM', j.pin('A7'), (8, -1), (8, 0), j.pin('B7'))
    W('USB_DP', j.pin('A6'), (9, 1), (9, 2), j.pin('B6'))
    NC(j.pin('A8'))
    NC(j.pin('B8'))
    GND(j.pin('A1'))
    GND(j.pin('SH'))
    esd = pt.add('RobotController:USBLC6-2SC6', 'U', 22, -1, 0, 'USBLC6-2SC6', 'Package_TO_SOT_SMD:SOT-23-6',
                 F('USBLC6-2SC6', 'STMicroelectronics', 'C7519'), lbl=((-1.3, 2.4, 'right'), (-1.3, 3.2, 'right')))
    W('USB_DM', (8, -1), esd.pin('1'))
    W('USB_DP', (9, 1), (10, 1), (10, 0), esd.pin('3'), how='hv')
    GL(esd.pin('6'), 'USB_DM')
    GL(esd.pin('4'), 'USB_DP')
    GND(esd.pin('2'))
    W('VBUS_USB', j.pin('A4'), (22, -6), esd.pin('5'), how='hv')
    W('VBUS_USB', (22, -6), (27, -6))
    GLAT((27, -6), 'VBUS_USB', 0, 'output')
    TXT((-6, 12), 'USB FS (PA11/PA12, HSI48 + CRS): cau hinh, log, DFU.\nVBUS -> B5819W -> +5V_AUX: cap PMU khi chua cam pin.')


# =====================================================================
@block('6. RAIL MOTOR VM: N-FET + LM74502 + E-STOP CUNG + DO DONG -> 2 x KF128 MINIPID')
def b_vm():
    SYM((0, 3), 'VIN')
    q3 = NBIG(8, 4, r=90, lbl=((-2.6, -2.6, 'right'), (-2.6, -1.8, 'right')))
    W('VIN', (0, 3), q3.pin('D'))
    u = LM74502(8, 13, lbl=((5.6, -4.6, 'left'), (5.6, -3.8, 'left')))
    W('_Q3G', q3.pin('G'), (11, 6))
    GLAT((11, 6), '_Q3G', 0)
    GL(u.pin('GATE'), '_Q3G', 'output')
    GL(u.pin('SRC'), '_VM0', 'input')
    W('VIN', (2, 3), (2, 11), u.pin('VS'), how='vh')
    cv = pt.C(0, 12, '100nF', lbl='left')
    W('VIN', (2, 11), (0, 11), cv.pin('1'), how='hv')
    GND(cv.pin('2'))
    cc = pt.C(5, 7.5, '100nF', r=90, lbl=((0, -2.0, 'center'), (0, -1.2, 'center')))
    W('_VCAP3', u.pin('VCAP'), (8, 7.5), cc.pin('2'), how='vh')
    W('VIN', cc.pin('1'), (3, 7.5), (2, 7.5))
    GND(u.pin('GND'))
    NC(u.pin('NC'))
    W('GND', u.pin('OV'), (2, 15), (2, 16))
    SYM((2, 16), 'GND')
    # EN: MOTOR_ON (PA8) -> 1k -> SW2 -> EN; 100k keo xuong; ESTOP = 1 -> AO3400A kep EN = 0
    W('_MEN', u.pin('EN/UVLO'), (1, 13), (1, 21), (7, 21), how='hv')
    rpd = pt.R(4, 23, '100k', lbl='right')
    W('_MEN', (4, 21), rpd.pin('1'))
    GND(rpd.pin('2'))
    sw2 = pt.add('Switch:SW_SPDT', 'SW', 9, 21, 0, 'MOTOR', 'Button_Switch_THT:SW_Slide_SPDT_Straight_CK_OS102011MS2Q',
                 F('MSK12C02', 'SHOU HAN'), lbl='bottom')
    NC(sw2.pin('C'))
    TAP(sw2.pin('B'), '_MEN')
    rin = pt.R(15, 20, '1k', r=90, lbl='top')
    W('_SW2A', sw2.pin('A'), rin.pin('1'))
    W('MOTOR_ON', rin.pin('2'), (19, 20))
    GLAT((19, 20), 'MOTOR_ON', 0, 'input')
    qe = NFET(1, 26, lbl=((2.2, 1.6, 'left'), (2.2, 2.4, 'left')))
    W('_MEN', qe.pin('D'), (2, 21))
    GND(qe.pin('S'))
    W('ESTOP', qe.pin('G'), (-3, 26))
    GLAT((-3, 26), 'ESTOP', 180, 'input')
    # motor current: 1 mOhm + INA240A3 (100 V/V -> 0.1 V/A)
    rs = SHUNT(16, 3, '2mR', 'WSK25122L000FEA', '2 mOhm 1% 2512 Kelvin 3 W (cung ma I_BAT, PID-G4)')
    W('_VM0', q3.pin('S'), rs.pin('1'))
    W('_VM0', (12, 3), (12, 2))
    GLAT((12, 2), '_VM0', 90)
    ina = INA240(22, -2, 2)
    W('_IMP', rs.pin('2'), (15, -3), ina.pin('8'), how='vh')
    W('_IMN', rs.pin('3'), (17, -1), ina.pin('1'), how='vh')
    for pn in ('2', '3', '7'):
        GND(ina.pin(pn))
    W('+3V3', ina.pin('6'), (21, -7), (26, -7))
    SYM((21, -7), '+3V3')
    cap_hang(26, -7, '100nF', '+3V3')
    GL(ina.pin('5'), 'I_VM', 'output', d=2)
    W('VM', rs.pin('4'), (51, 3))
    FLAG((20, 3), 'VM')
    c = pt.CP(28, 5, lbl='left')
    W('VM', (28, 3), c.pin('1'))
    GND(c.pin('2'))
    cap_hang(33, 3, '100nF', 'VM')
    r8 = pt.R(40, 5, '82k', lbl='left')
    r9 = pt.R(40, 8, '10k', lbl='left')
    W('VM', (40, 3), r8.pin('1'))
    W('VM_SENSE', r8.pin('2'), r9.pin('1'))
    GND(r9.pin('2'))
    W('VM_SENSE', r8.pin('2'), (45, 6))
    cap_hang(43, 6, '100nF', 'VM_SENSE')
    GLAT((45, 6), 'VM_SENSE', 0, 'output')
    SYM((36, 3), 'VM')
    W('VM', (51, 3), (51, 9))
    for k, yy in enumerate((3, 9)):
        f = pt.add('Device:Fuse_Small', 'F', 54, yy, 0, '10A', 'Fuse:Fuseholder_Blade_Mini_Keystone_3568',
                   F('0297010.WXNV', 'Littelfuse', '', 'Mini blade fuse 10 A + holder Keystone 3568'), lbl='top')
        W('VM', (51, yy), f.pin('1'))
        jx = pt.hdr(2, 60, yy, f'KF128 MINIPID {"AB"[k]}', 'TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal',
                    lbl='right', mpn='KF128-5.08-2P')
        W(f'_VM{"AB"[k]}', f.pin('2'), jx.pin('1'))
        GND(jx.pin('2'), d=1)
    TXT((28, 16), 'Q3 BSC014N06NS high-side + LM74502 (OV noi GND, chi dung lam cong tac).\n'
                  'Khoi dong mem: GATE nap 60 uA -> VM tang ~6 V/ms (Ciss ~10 nF) -> dong nap tu MiniPID ~1 A, khong can tu dV/dt.\n'
                  'EN = MOTOR_ON (PA8) qua 1k va SW2; keo xuong 100k -> mac dinh TAT. ESTOP = 1 -> AO3400A kep EN = 0.\n'
                  'Tat: EN xuong -> GATE < 1 V trong ~2 us (sink 2.37 A); bat: vai ms (khoi dong mem).\n'
                  'Qua dong: COMP -> TIM1 break -> PA8 = 0 (ns) + 2 us tat GATE.\n'
                  'I_VM = I x 2 mOhm x 50 (INA240A2, cung ma I_BAT) = 0.1 V/A -> PA7. VM_SENSE = V x 10k/92k -> PC1. Ton hao Q3 o 20 A: 0.6 W, shunt 0.8 W.')


@block('7. E-STOP (NUT THUONG DONG)')
def b_estop():
    j = pt.hdr(2, 2, 4, 'E-STOP XH-2P', 'Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical', mirror='y', lbl='left',
               mpn='B2B-XH-A(LF)(SN)')
    GND(j.pin('2'), d=1)
    W('ESTOP', j.pin('1'), (14, 4))
    r = pt.R(8, 2, '10k', lbl='right')
    W('ESTOP', (8, 4), r.pin('2'))
    PWR(r.pin('1'), '+3V3')
    c = pt.C(11, 6, '100nF', lbl='right')
    W('ESTOP', (11, 4), c.pin('1'))
    GND(c.pin('2'))
    GLAT((14, 4), 'ESTOP', 0, 'output')
    TXT((-2, 10), 'Nut E-stop NC noi ESTOP xuong GND: binh thuong ESTOP = 0.\n'
                  'Nhan nut / dut day / rut dau noi -> ESTOP = 1: cat VM + 2 buck servo bang phan cung.\n'
                  'Khong dung nut: cam jumper noi tat XH-2P.')


# =====================================================================
def tps_buck(out, tag, rtop, rbot, lval, lmpn, cout, en_net, estop, jp, sense, vtxt, usb=False):
    u = pt.add('Regulator_Switching:TPS54560BDDA', 'U', 20, 10, 0, 'TPS54560BDDA', '',
               F('TPS54560BDDAR', 'Texas Instruments', '', 'Buck 4.5-60V 5A'), lbl='top')
    SYM((0, 4), 'VIN')
    W('VIN', (0, 4), (14, 4), (14, 8), u.pin('VIN'), how='hv')
    cap_hang(2, 4, '10uF 1210', 'VIN', lbl='left')
    cap_hang(5, 4, '10uF 1210', 'VIN')
    cap_hang(11, 4, '100nF', 'VIN')
    # EN: PMU GPIO via 10k, 100k pull-down -> OFF by default
    en = '_EN' + tag
    GLAT((1, 10), en_net, 180, 'input')
    rs = pt.R(4, 10, '10k', r=90, lbl='top')
    W(en_net, (1, 10), rs.pin('1'))
    W(en, rs.pin('2'), u.pin('EN'))
    rpd = pt.R(7, 12, '100k', lbl='left')
    W(en, (7, 10), rpd.pin('1'))
    GND(rpd.pin('2'))
    if estop:
        qe = NFET(9, 17, lbl=((-1.6, 2.2, 'right'), (-1.6, 3.0, 'right')))
        W(en, (10, 10), qe.pin('D'))
        GND(qe.pin('S'))
        W('ESTOP', qe.pin('G'), (4, 17))
        GLAT((4, 17), 'ESTOP', 180, 'input')
    rrt = pt.R(14, 15, '243k', lbl='right')
    W('_RT' + tag, u.pin('RT/CLK'), (14, 12), rrt.pin('1'), how='hv')
    GND(rrt.pin('2'))
    W('_COMP' + tag, u.pin('COMP'), (13, 11), (13, 21), (7, 21), how='hv')
    cap_hang(10, 21, '100pF', '_COMP' + tag)
    rc = pt.R(7, 23, '10k', lbl='left')
    W('_COMP' + tag, (7, 21), rc.pin('1'))
    cc = pt.C(7, 26, '6.8nF', lbl='left')
    W('_CC' + tag, rc.pin('2'), cc.pin('1'))
    GND(cc.pin('2'))
    GND(u.pin('GND'))
    cb = pt.C(27, 9, '100nF', lbl='right')
    W('_BOOT' + tag, u.pin('BOOT'), cb.pin('1'))
    l = pt.add('Device:L_Small', 'L', 34, 10, 90, lval, 'Inductor_SMD:L_Bourns_SRP1245A',
               F(lmpn, 'Bourns', '', 'Isat > 8 A'), lbl='top')
    W('_SW' + tag, u.pin('SW'), l.pin('1'))
    TAP(cb.pin('2'), '_SW' + tag)
    d = pt.add('Device:D_Schottky_Small', 'D', 30, 12, 270, 'B560C', 'Diode_SMD:D_SMC',
               F('B560C-13-F', 'Diodes Inc', 'C85100', 'Schottky 60 V 5 A (VIN toi 6S + xung TVS)'), lbl='right')
    W('_SW' + tag, (30, 10), d.pin('K'))
    GND(d.pin('A'))
    reg = '_V' + tag
    W(reg, l.pin('2'), (72, 10))
    for x in (39, 45, 51):
        cap_hang(x, 10, cout, reg)
    cap_hang(57, 10, '100nF', reg)
    rf1 = res_hang(61, 10, rtop, reg, bottom=None)
    fb = '_FB' + tag
    if jp:
        rfx = pt.R(61, 15, '12.7k', lbl='left')
        W('_FBX' + tag, rf1.pin('2'), rfx.pin('1'))
        j = pt.add('Jumper:SolderJumper_2_Bridged', 'JP', 64, 15, 90, '5V/6V', 'Jumper:SolderJumper-2_P1.3mm_Bridged_RoundedPad1.0x1.5mm',
                   F('', '', '', 'Bridged = 5.0 V, cut = 6.0 V'), lbl='right')
        W('_FBX' + tag, (61, 13), (64, 13), j.pin('B'), how='hv')
        rf2 = pt.R(61, 19, rbot)
        W(fb, rfx.pin('2'), rf2.pin('1'))
        W(fb, j.pin('A'), (61, 17))
        W(fb, u.pin('FB'), (26, 12), (26, 17), (61, 17), how='hv')
    else:
        rf2 = pt.R(61, 18, rbot)
        W(fb, rf1.pin('2'), (61, 16), rf2.pin('1'))
        W(fb, u.pin('FB'), (26, 12), (26, 16), (61, 16), how='hv')
    GND(rf2.pin('2'))
    rl = res_hang(68, 10, '1k', reg, bottom=None)
    led = pt.LED(68, 15)
    W('_LED' + tag, rl.pin('2'), led.pin('A'))
    GND(led.pin('K'))
    sh = SHUNT(74, 10, '10mR', 'WSL2512R0100FEA', f'10 mOhm 1%% 2512 Kelvin (PAC1934 CH{sense})'.replace('%%', '%'))
    W(reg, (72, 10), sh.pin('1'))
    GL(sh.pin('2'), f'PAC_S{sense}P', 'output')
    GL(sh.pin('3'), f'PAC_S{sense}N', 'output')
    FLAG((78, 10), out)
    if usb:
        j = pt.add('Connector:USB_C_Receptacle_USB2.0_16P', 'J', 92, 22, 0, 'USB-C 5V OUT',
                   'Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12', F('TYPE-C-31-M-12', 'Korean Hroparts Elec', 'C165948'),
                   lbl=((1.0, -10.6, 'left'), (1.0, -9.8, 'left')), mirror='y')
        W(out, sh.pin('4'), (83, 10), (83, 16), j.pin('A4'), how='hv')
        rc1 = res_hang(81, 10, '10k', out, lbl='left', bottom=None)
        rc2 = res_hang(78, 10, '10k', out, lbl='left', bottom=None)
        W('_CC1' + tag, rc1.pin('2'), (81, 18), j.pin('A5'), how='vh')
        W('_CC2' + tag, rc2.pin('2'), (78, 19), j.pin('B5'), how='vh')
        for pn in ('A6', 'A7', 'B6', 'B7', 'A8', 'B8'):
            NC(j.pin(pn))
        GND(j.pin('A1'))
        GND(j.pin('SH'))
        SYM((80, 10), out)
    else:
        jx = pt.hdr(2, 86, 10, f'KF128 {out}', 'TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal', lbl='right',
                    mpn='KF128-5.08-2P')
        W(out, sh.pin('4'), jx.pin('1'))
        GND(jx.pin('2'), d=1)
        SYM((81, 10), out)
    TXT((1, 30), vtxt + '\nEN: PMU qua 10k, keo xuong 100k (mac dinh TAT)' + (', ESTOP = 1 ep EN = 0.' if estop else '.') +
        '\nfsw 400 kHz (RT 243k). Bu Rc 10k / Cc 6.8 nF / Cp 82 pF: fc ~ 20 kHz (gm_ea 350 uS, gm_ps 17 A/V).'
        '\nVao: 2 x 10 uF/50 V X7R 1210 + 100 nF sat chan (I_rms vao ~2.3 A o 5 A).')


@block('8. BUCK 5V / 5A -> USB-C 5V_HOST (Pi / Jetson)')
def b_host():
    tps_buck('+5V_HOST', 'H', '52.3k', '10k', '6.8uH', 'SRP1245A-6R8M', '47uF/16V', 'EN_5VH', False, False, 1,
             'Vout = 0.8 x (1 + 52.3k/10k) = 4.98 V. Shunt 10 mOhm -> PAC1934 CH1. USB-C Rp 10k (5V/3A quang ba).', usb=True)


@block('9. BUCK SERVO PWM 5/6V 5A -> KF128 VSERVO')
def b_spwm():
    tps_buck('VSERVO', 'P', '52.3k', '10k', '6.8uH', 'SRP1245A-6R8M', '47uF/16V', 'EN_SPWM', True, True, 2,
             'JP noi = 0.8 x (1 + 52.3k/10k) = 4.98 V; JP cat = 0.8 x (1 + 65k/10k) = 6.0 V. Shunt -> PAC1934 CH2.')


@block('10. BUCK SERVO BUS 7.4V 5A -> KF128 VSBUS')
def b_sbus():
    tps_buck('VSBUS', 'B', '82k', '10k', '6.8uH', 'SRP1245A-6R8M', '47uF/16V', 'EN_SBUS', True, False, 3,
             'Vout = 0.8 x (1 + 82k/10k) = 7.36 V. Pin 2S: chay dropout (~VIN - 0.5 V). Shunt -> PAC1934 CH3.')


# =====================================================================
@block('11. DO DONG / AP 4 RAIL (PAC1934) + NHIET DO')
def b_meas():
    u = pt.add('Sensor_Energy:PAC1934x-xJQ', 'U', 14, 10, 0, 'PAC1934T-I/JQ', '',
               F('PAC1934T-I/JQ', 'Microchip', '', '4-ch power monitor, 0-32 V, I2C, accumulator'),
               lbl=((-4, -8.2, 'left'), (-4, -7.4, 'left')))
    for ch in range(1, 5):
        GL(u.pin(f'SENSE{ch}+'), f'PAC_S{ch}P', 'input')
        GL(u.pin(f'SENSE{ch}-'), f'PAC_S{ch}N', 'input')
    W('+3V3', u.pin('V_{DD}'), (14, 1), (19, 1))
    W('+3V3', u.pin('V_{DD}IO'), (16, 1))
    SYM((14, 1), '+3V3')
    cap_hang(19, 1, '100nF', '+3V3')
    GND(u.pin('GND'), d=1)
    W('GND', u.pin('EP'), (15, 19), (14, 19), how='vh')
    GL(u.pin('SCL'), 'I2C3_SCL', d=2)
    GL(u.pin('SDA'), 'I2C3_SDA', d=2)
    GL(u.pin('SLOW'), 'PAC_ALERT', 'output', d=2)
    PWR(u.pin('~{PWRDN}'), '+3V3', d=1, orient='std')
    ra = pt.R(21, 16, '0R', lbl='right')
    W('_PACAD', u.pin('ADDRSEL'), (21, 14), ra.pin('1'), how='hv')
    GND(ra.pin('2'))
    for k, net in enumerate(('I2C3_SCL', 'I2C3_SDA', 'PAC_ALERT')):
        r = pt.R(47 + 3 * k, 4, '4.7k' if k < 2 else '10k', lbl='right')
        PWR(r.pin('1'), '+3V3')
        GL(r.pin('2'), net)
    for k, net in enumerate(('NTC1', 'NTC2')):
        x0 = 32 + 9 * k
        r = pt.R(x0, 13, '10k', lbl='left')
        PWR(r.pin('1'), '+3V3')
        t = pt.add('Device:Thermistor_NTC', 'TH', x0, 17.5, 0, '10k B3380', 'Resistor_SMD:R_0603_1608Metric',
                   F('NCP18XH103F03RB', 'Murata', '', f'NTC 10k, {"FET Q1-Q3" if k == 0 else "buck TPS54560B"}'),
                   lbl='left')
        W(net, r.pin('2'), t.pin('1'))
        GND(t.pin('2'))
        W(net, (x0, 15), (x0 + 4, 15))
        cap_hang(x0 + 2, 15, '100nF', net)
        GLAT((x0 + 4, 15), net, 0, 'output')
    TXT((0, 25), 'PAC1934 (I2C3 PC8/PC9, dia chi ADDRSEL 0R): CH1 5V_HOST, CH2 VSERVO, CH3 VSBUS, CH4 VIN_F4.\n'
                 'Moi kenh: dong (shunt Kelvin) + ap VBUS + tich luy nang luong. PAC_ALERT -> PB11.\n'
                 'NTC1 dan sat Q1-Q3, NTC2 giua 3 buck: PMU giam/cat tai khi qua nhiet.')


@block('12. KET NOI BO F4: I2C + NGAT (HEADER 2x4)')
def b_link():
    SYM((0, 3), 'VIN')
    pf = pt.add('Device:Polyfuse_Small', 'F', 4, 3, 90, '2A', 'Fuse:Fuse_2920_7451Metric',
                F('SMD2920P200TF/33', 'RUILON', 'C46970914', 'PTC 2 A hold, 33 V max (SMD1812P200TF chi 8 V)'),
                lbl='top')
    W('VIN', (0, 3), pf.pin('1'))
    sh = SHUNT(9, 3, '10mR', 'WSL2512R0100FEA', '10 mOhm 1% 2512 Kelvin (PAC1934 CH4, cung ma 3 rail buck)')
    W('_VF4', pf.pin('2'), sh.pin('1'))
    rp = pt.R(12, -4, '10R', r=90, lbl='top')
    rn = pt.R(12, 0, '10R', r=90, lbl='bottom')
    W('_P4P_RAW', sh.pin('2'), (8, -4), rp.pin('1'), how='vh')
    W('_P4N_RAW', sh.pin('3'), (10, 0), rn.pin('1'), how='vh')
    W('PAC_S4P', rp.pin('2'), (23, -4))
    W('PAC_S4N', rn.pin('2'), (23, 0))
    cdiff = pt.C(16, -2, '100nF', lbl='right')
    W('PAC_S4P', (16, -4), cdiff.pin('1'))
    W('PAC_S4N', (16, 0), cdiff.pin('2'))
    tvs = pt.add('Diode:SMAJ26A', 'D', 19, -5.5, 270, 'SMAJ26A', 'Diode_SMD:D_SMA',
                 F('SMAJ26A', 'Littelfuse', 'C148225', 'TVS 26 V standoff bao ve PAC1934 CH4 khi hot-plug 6S'), lbl='right')
    W('PAC_S4P', (19, -4), tvs.pin('2'))
    GND(tvs.pin('1'), d=1)
    GLAT((23, -4), 'PAC_S4P', 0, 'output')
    GLAT((23, 0), 'PAC_S4N', 0, 'output')
    W('VIN_F4', sh.pin('4'), (15, 3))
    GLAT((15, 3), 'VIN_F4', 0, 'output')
    h = pt.add('Connector_Generic:Conn_02x04_Odd_Even', 'J', 30, 6, 0, 'F4 LINK 2x4',
               'Connector_PinHeader_2.54mm:PinHeader_2x04_P2.54mm_Vertical', F(), lbl='top')
    left = {1: 'VIN_F4', 3: 'GND', 5: 'I2C1_SDA', 7: 'PMU_INT'}
    right = {2: 'VIN_F4', 4: 'GND', 6: 'I2C1_SCL', 8: 'GND'}
    shapes = {'VIN_F4': 'input', 'PMU_INT': 'input'}
    for n, net in list(left.items()) + list(right.items()):
        pn = h.pin(str(n))
        if net == 'GND':
            GND(pn, d=1)
        else:
            GL(pn, net, shapes.get(net, 'bidirectional'))
    TXT((-1, 13), 'Header 2x4 (cap det IDC hoac xep chong) - giong het thu tu chan ben bo F4.\n'
                  'Chi 2 tin hieu: I2C1 (PA15 SCL / PB7 SDA, PMU la slave, keo len o bo F4) + PMU_INT (PB2 open-drain, active-low).\n'
                  'VIN_F4: polyfuse 2 A + shunt 10 mOhm (PAC1934 CH4) + loc RC 10R/100nF + TVS SMAJ26A chong xung 6S.\n'
                  'E-stop xu ly tai bo nguon; F4 doc trang thai qua I2C khi PMU_INT xuong 0.\n'
                  'Watchdog I2C: F4 khong ghi thanh ghi HEARTBEAT trong 200 ms -> PMU cat motor + servo.')


# =====================================================================
@block('13. GIAO DIEN: NUT NGUON - LED MUC PIN - COI - MO RONG')
def b_hmi():
    sw = pt.BTN(8, 3, 'PWR', lbl='top')
    W('PWR_BTN', (0, 3), sw.pin('1'))
    GLAT((0, 3), 'PWR_BTN', 180, 'output')
    r = pt.R(3, 1, '10k', lbl='right')
    W('PWR_BTN', r.pin('2'), (3, 3))
    PWR(r.pin('1'), '+3V3')
    cap_hang(5, 3, '100nF', 'PWR_BTN')
    GND(sw.pin('2'), d=1)
    leds = (('LED_B1', 'xanh'), ('LED_B2', 'xanh'), ('LED_B3', 'xanh'), ('LED_B4', 'xanh'), ('LED_FAULT', 'do'),
            ('LED_RUN', 'xanh duong'))
    for k, (net, _) in enumerate(leds):
        yk = 10 + 4 * k
        rl = pt.R(3, yk, '1k', r=90, lbl='top')
        led = pt.LED(7, yk, r=180, lbl='top', color='KT-0603R')
        W(net, (0, yk), rl.pin('1'))
        GLAT((0, yk), net, 180, 'input')
        W('_L' + net, rl.pin('2'), led.pin('A'))
        GND(led.pin('K'), d=1)
    q = pt.NMOS(24, 9, lbl='right')
    rg = pt.R(19, 9, '1k', r=90, lbl='top')
    W('BUZZER', (16, 9), rg.pin('1'))
    GLAT((16, 9), 'BUZZER', 180, 'input')
    W('_BZG', rg.pin('2'), q.pin('G'))
    res_hang(21, 9, '100k', '_BZG', lbl='left')
    GND(q.pin('S'))
    bz = pt.add('Device:Buzzer', 'BZ', 26, 5, 0, 'BUZZER 5V', 'RobotController:Buzzer_Huaneng_MLT-8530',
                F('MLT-8530', 'Jiangsu Huaneng', 'C94599', 'Passive SMD 8.5x8.5 mm, 16 Ohm, 2.7 kHz, max 95 mA @ 5 Vp-p; PB5 PWM'),
                lbl='right')
    W('_BZD', bz.pin('2'), q.pin('D'))
    dfly = pt.add('Diode:1N4148W', 'D', 33, 5.5, 270, '1N4148W', 'Diode_SMD:D_SOD-123', F('1N4148W', 'Changjiang'),
                  lbl='right')
    W('+5V_AUX', bz.pin('1'), (24, 4), (24, 2), (33, 2), dfly.pin('K'), how='hv')
    SYM((24, 2), '+5V_AUX')
    W('_BZD', dfly.pin('A'), (25, 7))
    h = pt.add('Connector_Generic:Conn_02x04_Odd_Even', 'J', 26, 22, 0, 'PMU EXT 2x4',
               'Connector_PinHeader_2.54mm:PinHeader_2x04_P2.54mm_Vertical', F(), lbl='top')
    left = {1: '+3V3', 3: 'PMU_PA1', 5: 'PMU_PA3', 7: 'PMU_PC4'}
    right = {2: 'GND', 4: 'PMU_PA2', 6: 'PMU_PA5', 8: 'PMU_PB6'}
    for n, net in list(left.items()) + list(right.items()):
        pn = h.pin(str(n))
        if net == 'GND':
            GND(pn, d=1)
        elif net.startswith('+'):
            PWR(pn, net, d=1)
        else:
            GL(pn, net)
    TXT((-2, 35), 'PWR_BTN (PC6): nhan = bat he thong (bat rail theo trinh tu), giu 2 s = tat (bao F4/Pi truoc).\n'
                  'LED_B1-B4: muc pin (PB12-PB15), LED_FAULT (PB10), LED_RUN (PC13). Coi thu dong PB5 (TIM3 PWM).\n'
                  'PMU EXT: PA1/PA2/PA3/PA5/PC4 (ADC, USART2), PB6 - do ap tung cell / mo rong.')


@block('14. LO BAT VIT')
def b_mech():
    for k in range(4):
        pt.add('Mechanical:MountingHole', 'H', 2 + 6 * k, 3, 0, 'M3', 'MountingHole:MountingHole_3.2mm_M3_Pad_Via',
               F(), lbl='bottom')


# =====================================================================
LAYOUT = [
    [['1.', '7.'], ['6.'], ['2.', '4.']],
    [['8.'], ['9.']],
    [['10.'], ['3.'], ['5.', '14.']],
    [['11.'], ['12.'], ['13.']],
]

if __name__ == '__main__':
    run(LAYOUT)
