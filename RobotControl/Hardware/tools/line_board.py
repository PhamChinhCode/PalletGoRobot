"""Thanh do line 9 mat quang tro + LED trang + STM32F103C8T6 -> LineSensor/LineSensor.kicad_sch
Chan theo firmware CDT/LineDetechSensor. Chay: cd tools && python line_board.py"""
import os, sys, json
from schgen import Sch
import check

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'LineSensor')
G = 2.54
s = Sch('LineSensor', 'Thanh do line 9 mat (quang tro + LED trang)', paper='A3', rev='V1.0', date='2026-12-23',
        comments=('Chan khop firmware LineDetechSensor (STM32F103C8T6)',))
R0805 = 'Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder'
C0805 = 'Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder'
n = {}


def add(lib, pre, x, y, r=0, val=None, fp='', lbl='auto', mirror=None, **f):
    n[pre] = n.get(pre, 0) + 1
    return s.add(lib, f'{pre}{n[pre]}', x * G, y * G, r, val, fp, f, lbl, mirror)


def R(x, y, v, r=0, lbl='auto'): return add('Device:R_Small', 'R', x, y, r, v, R0805, lbl)
def C(x, y, v, r=0, lbl='auto'): return add('Device:C_Small', 'C', x, y, r, v, C0805, lbl)
def two(p, a, b):
    """noi chan 1 va 2 cua linh kien vao net a, b bang ky hieu nguon hoac nhan"""
    for k, net in (('1', a), ('2', b)):
        put(p.pin(k), net)
def put(pin, net):
    if net in ('GND', '+5V', '+3V3', 'VDDA'):
        s.pwr(pin, net)
    else:
        s.gl(pin, net)


# ---- 1. cong va nguon
s.box(4*G, 5*G, 60*G, 32*G, '1. CONG I2C + NGUON 5V -> 3V3')
XH = 'Connector_JST:JST_XH_S4B-XH-A_1x04_P2.50mm_Horizontal'
for y, name in ((12, 'VAO S4B-XH-A'), (22, 'RA S4B-XH-A')):
    j = add('Connector_Generic:Conn_01x04', 'J', 12, y, 0, name, XH, 'left', 'y', MPN='S4B-XH-A(LF)(SN)')
    for k, net in (('1', 'GND'), ('2', '+5V'), ('3', 'I2C_SDA'), ('4', 'I2C_SCL')):
        s.gl(j.pin(k), net) if net.startswith('I2C') else s.gl(j.pin(k), net, 'passive')
u = add('Regulator_Linear:AMS1117-3.3', 'U', 38, 12, 0, None, 'Package_TO_SOT_SMD:SOT-223-3_TabPin2', 'top', MPN='AMS1117-3.3')
put(u.pin('3'), '+5V'); put(u.pin('2'), '+3V3'); put(u.pin('1'), 'GND')
two(C(28, 13, '10uF/16V'), '+5V', 'GND')
two(C(48, 13, '22uF/10V'), '+3V3', 'GND')
two(C(54, 13, '100nF'), '+3V3', 'GND')
fb = add('Device:FerriteBead_Small', 'FB', 28, 24, 0, '600R@100MHz', 'Inductor_SMD:L_0805_2012Metric_Pad1.05x1.20mm_HandSolder', 'right', MPN='BLM21PG601SN1D')
two(fb, '+3V3', 'VDDA')
two(C(40, 24, '1uF'), 'VDDA', 'GND')
two(C(46, 24, '100nF'), 'VDDA', 'GND')
for x, net in ((52, '+5V'), (55, 'GND'), (58, 'VDDA')):
    s.pwr_at((round(x*G/1.27)*1.27, 26*G), net, r=0)
    s.flag((round(x*G/1.27)*1.27, 26*G), net, 180 if net != 'GND' else 0)

# ---- 2. MCU
s.box(62*G, 5*G, 112*G, 47*G, '2. STM32F103C8T6')
m = add('MCU_ST_STM32F1:STM32F103C8Tx', 'U', 88, 25, 0, None, 'Package_QFP:LQFP-48_7x7mm_P0.5mm', ((14, -46, 'left'), (14, -43, 'left')), MPN='STM32F103C8T6')
net = {'NRST': 'NRST', 'BOOT0': 'BOOT0', 'PD0': 'OSC_IN', 'PD1': 'OSC_OUT', 'PB0': 'CH8', 'PB6': 'I2C_SCL', 'PB7': 'I2C_SDA',
       'PB3': 'BTN_SANG', 'PB4': 'BTN_TOI', 'PB14': 'ADDR0', 'PB15': 'ADDR1', 'PC13': 'LED_TT', 'PA13': 'SWDIO', 'PA14': 'SWCLK',
       'VBAT': '+3V3', 'VDD': '+3V3', 'VDDA': 'VDDA', 'VSS': 'GND', 'VSSA': 'GND'}
net.update({f'PA{i}': f'CH{i}' for i in range(8)})
seen = set()
for num, pl in m.info.pins.items():
    from schgen import Pin
    p = Pin(m, pl[0])
    if p.xy in seen:
        continue
    seen.add(p.xy)
    t = net.get(p.name)
    if t is None:
        s.nc(p)
    elif t in ('GND', '+3V3', 'VDDA'):
        s._mark(p, t); e = p.at(2.54); s.wire(t, p.xy, e)
        s.gl_at(e, t, {(1, 0): 0, (-1, 0): 180, (0, -1): 90, (0, 1): 270}[(p.ox, p.oy)], 'passive')
    else:
        s.gl(p, t)
for i in range(3):
    two(C(66 + 6*i, 44, '100nF'), '+3V3', 'GND')

# ---- 3. phu tro MCU
s.box(4*G, 34*G, 60*G, 62*G, '3. THACH ANH, RESET, NAP, DIA CHI, NUT')
y1 = add('Device:Crystal', 'Y', 14, 41, 0, '8MHz', 'Crystal:Crystal_SMD_HC49-SD_HandSoldering', 'top')
put(y1.pin('1'), 'OSC_IN'); put(y1.pin('2'), 'OSC_OUT')
two(C(8, 48, '20pF'), 'OSC_IN', 'GND'); two(C(22, 48, '20pF'), 'OSC_OUT', 'GND')
two(R(28, 41, '10k'), '+3V3', 'NRST'); two(C(34, 41, '100nF'), 'NRST', 'GND')
two(R(40, 41, '10k'), 'BOOT0', 'GND')
two(R(46, 41, '1k'), '+3V3', 'LED_A')
d = add('Device:LED_Small', 'D', 53, 41, 90, 'DO', 'LED_SMD:LED_0805_2012Metric_Pad1.15x1.40mm_HandSolder', 'right')
put(d.pin('2'), 'LED_A'); put(d.pin('1'), 'LED_TT')
j = add('Connector_Generic:Conn_01x05', 'J', 12, 56, 0, 'SWD', 'Connector_PinHeader_2.54mm:PinHeader_1x05_P2.54mm_Vertical', 'left', 'y')
for k, t in zip('12345', ('+3V3', 'SWDIO', 'SWCLK', 'NRST', 'GND')):
    s.gl(j.pin(k), t, 'passive' if t in ('+3V3', 'GND') else 'bidirectional')
for y, t, v in ((52, 'ADDR0', 'A0'), (57, 'ADDR1', 'A1')):
    q = add('Jumper:SolderJumper_2_Open', 'JP', 31, y, 0, v, 'Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm', 'top')
    put(q.pin('1'), t); s.gl(q.pin('2'), 'GND', 'passive')
for y, t, v in ((52, 'BTN_SANG', 'SANG'), (57, 'BTN_TOI', 'TOI')):
    q = add('Switch:SW_Push', 'SW', 50, y, 0, v, 'Button_Switch_SMD:SW_SPST_TL3342', 'top')
    put(q.pin('1'), t); s.gl(q.pin('2'), 'GND', 'passive')

# ---- 4. 9 mat do
s.box(4*G, 64*G, 160*G, 104*G, '4. 9 MAT DO: LED TRANG + QUANG TRO (nen trang -> ADC thap, vach den -> ADC cao)')
for i in range(9):
    x = 12 + 16.5*i
    r = R(x, 71, '330'); put(r.pin('1'), '+5V')
    d = add('Device:LED_Small', 'D', x, 77, 90, 'TRANG', 'LED_SMD:LED_PLCC-2_3.4x3.0mm_KA', 'right')
    s.conn(f'_LED{i}', r.pin('2'), d.pin('2')); put(d.pin('1'), 'GND')
    r = R(x, 87, '2.2k'); put(r.pin('1'), 'VDDA')
    q = add('Device:R_Photo', 'R', x, 95, 0, 'GL5516', 'OptoDevice:R_LDR_5.1x4.3mm_P3.4mm_Vertical', 'left')
    c = C(x + 4, 95, '100nF')
    s.conn(f'CH{i}', r.pin('2'), q.pin('1')); put(q.pin('2'), 'GND')
    ym = 90*G
    s.conn(f'CH{i}', (r.pin('2').x, ym), (c.pin('1').x, ym), c.pin('1')); put(c.pin('2'), 'GND')
    s.wire(f'CH{i}', (c.pin('1').x, ym), (c.pin('1').x + G, ym)); s.gl_at((c.pin('1').x + G, ym), f'CH{i}', 0)
s.box(114*G, 5*G, 160*G, 62*G, '5. GHI CHU')
s.text(116*G, 10*G, '\n'.join([
    'J1, J2 noi song song: 1 GND, 2 +5V, 3 SDA, 4 SCL.',
    'Cong I2C2 cua bo F4 co chan 2 la 3V3: lay +5V tu cong GPIO (+5V_IO).',
    'Khong gan tro keo len I2C tren mach nay (bo F4 da co 4.7k).',
    '', 'Dia chi (JP han = 0): 0x10: han A0 + A1',
    '0x11: chi han A1.  0x12: chi han A0.  0x13: de ho ca hai.',
    '', 'Nut SANG: dat ca 9 mat tren nen trang roi nhan.',
    'Nut TOI: dat ca 9 mat tren vach den roi nhan.',
    '', 'Tro 2.2k la gia tri khoi dau, chinh theo do tuong phan do duoc.',
    'Doi sang phototransistor trong: chan 1 = C, chan 2 = E.']), 1.8)

os.makedirs(OUT, exist_ok=True)
path = os.path.join(OUT, 'LineSensor.kicad_sch')
s.save(path)
pro = path.replace('.kicad_sch', '.kicad_pro')
if not os.path.exists(pro):
    json.dump({'meta': {'filename': 'LineSensor.kicad_pro', 'version': 3}}, open(pro, 'w'))
print('NETS', check.check_nets(s, path))
e = check.erc(path); print('ERC', len(e)); print('\n'.join(e[:25]))
g = check.check_geom(s); print('GEOM', len(g)); print('\n'.join(g[:25]))
