"""Create the project symbol library RobotController.kicad_sym (ICM-42605)."""
import sys
from sexp import Sym, dump

S = Sym


def eff(hide=False, just=None):
    e = [S('effects'), [S('font'), [S('size'), 1.27, 1.27]]]
    if just:
        e.append([S('justify'), S(just)])
    if hide:
        e.append([S('hide'), S('yes')])
    return e


def prop(name, val, x, y, hide=False, just=None):
    p = [S('property'), name, val, [S('at'), x, y, 0], [S('show_name'), S('no')], [S('do_not_autoplace'), S('no')]]
    if hide:
        p.append([S('hide'), S('yes')])
    p.append(eff(just=just))
    return p


def pin(etype, x, y, a, name, num, length=5.08):
    return [S('pin'), S(etype), S('line'), [S('at'), x, y, a], [S('length'), length],
            [S('name'), name, eff()], [S('number'), num, eff()]]


def icm42605():
    pins = [
        pin('input', -20.32, 5.08, 0, 'AP_SCL/AP_SCLK', '13'),
        pin('bidirectional', -20.32, 2.54, 0, 'AP_SDA/AP_SDIO/AP_SDI', '14'),
        pin('bidirectional', -20.32, 0, 0, 'AP_SDO/AP_AD0', '1'),
        pin('input', -20.32, -2.54, 0, 'AP_CS', '12'),
        pin('output', 20.32, 5.08, 180, 'INT1/INT', '4'),
        pin('bidirectional', 20.32, -2.54, 180, 'INT2/FSYNC', '9'),
        pin('power_in', -2.54, 17.78, 270, 'VDD', '8'),
        pin('power_in', 2.54, 17.78, 270, 'VDDIO', '5'),
        pin('power_in', -7.62, -17.78, 90, 'GND', '6'),
        pin('passive', -5.08, -17.78, 90, 'RESV', '7'),
        pin('passive', -2.54, -17.78, 90, 'RESV', '2'),
        pin('passive', 0, -17.78, 90, 'RESV', '3'),
        pin('passive', 2.54, -17.78, 90, 'RESV', '10'),
        pin('passive', 5.08, -17.78, 90, 'RESV', '11'),
    ]
    body = [S('rectangle'), [S('start'), -15.24, 12.7], [S('end'), 15.24, -12.7],
            [S('stroke'), [S('width'), 0.254], [S('type'), S('default')]], [S('fill'), [S('type'), S('background')]]]
    return [S('symbol'), 'ICM-42605', [S('exclude_from_sim'), S('no')], [S('in_bom'), S('yes')], [S('on_board'), S('yes')],
            [S('in_pos_files'), S('yes')], [S('duplicate_pin_numbers_are_jumpers'), S('no')],
            prop('Reference', 'U', -15.24, 13.97, just='left'),
            prop('Value', 'ICM-42605', 15.24, 13.97, just='right'),
            prop('Footprint', 'Package_LGA:LGA-14_3x2.5mm_P0.5mm_LayoutBorder3x4y', 0, 0, hide=True),
            prop('Datasheet', 'https://invensense.tdk.com/download-resource/ds-000292-icm-42605-datasheet', 0, 0, hide=True),
            prop('Description', '6-axis IMU (gyro + accel), SPI/I2C/I3C, LGA-14 2.5x3 mm. DS-000292 Rev 1.6: pin 7 RESV must go to GND; pins 2,3,10,11 NC or GND', 0, 0, hide=True),
            [S('symbol'), 'ICM-42605_0_1', body],
            [S('symbol'), 'ICM-42605_1_1'] + pins,
            [S('embedded_fonts'), S('no')]]


def usblc6():
    import copy
    from kilib import load
    s = copy.deepcopy(load('Power_Protection:USBLC6-2SC6'))
    s[1] = 'USBLC6-2SC6'
    for x in s:
        if isinstance(x, list) and x and x[0] == 'property' and x[1] == 'Description':
            x[2] = 'Very low capacitance ESD protection, SOT-23-6. Pins 1-6 and 3-4 are internally connected (jumper pin groups).'
    i = [k for k, x in enumerate(s) if isinstance(x, list) and x and x[0] == 'duplicate_pin_numbers_are_jumpers'][0]
    s.insert(i + 1, [S('jumper_pin_groups'), ['1', '6'], ['3', '4']])
    return s


def lm74502():
    pins = [
        pin('power_in', -12.7, 5.08, 0, 'VS', '5'),
        pin('input', -12.7, 0, 0, 'EN/UVLO', '1'),
        pin('input', -12.7, -5.08, 0, 'OV', '7'),
        pin('output', 12.7, 5.08, 180, 'GATE', '6'),
        pin('input', 12.7, 0, 180, 'SRC', '8'),
        pin('passive', 0, 12.7, 270, 'VCAP', '4'),
        pin('power_in', 0, -12.7, 90, 'GND', '2'),
        pin('no_connect', 2.54, -12.7, 90, 'NC', '3'),
    ]
    body = [S('rectangle'), [S('start'), -7.62, 7.62], [S('end'), 7.62, -7.62],
            [S('stroke'), [S('width'), 0.254], [S('type'), S('default')]], [S('fill'), [S('type'), S('background')]]]
    return [S('symbol'), 'LM74502', [S('exclude_from_sim'), S('no')], [S('in_bom'), S('yes')], [S('on_board'), S('yes')],
            [S('in_pos_files'), S('yes')], [S('duplicate_pin_numbers_are_jumpers'), S('no')],
            prop('Reference', 'U', -7.62, 8.89, just='left'),
            prop('Value', 'LM74502', 7.62, 8.89, just='right'),
            prop('Footprint', 'Package_TO_SOT_SMD:SOT-23-8', 0, 0, hide=True),
            prop('Datasheet', 'https://www.ti.com/lit/gpn/lm74502', 0, 0, hide=True),
            prop('Description', 'Reverse polarity / load switch controller, back-to-back N-FET, 3.2-65 V, SOT-23-8 (DDF). LM74502 and LM74502H share this pinout (SNOSDE5A Pin Functions)', 0, 0, hide=True),
            [S('symbol'), 'LM74502_0_1', body],
            [S('symbol'), 'LM74502_1_1'] + pins,
            [S('embedded_fonts'), S('no')]]


def lmr51606():
    import copy
    from kilib import load, EXTRA
    EXTRA['PID_G4'] = r'D:/Learning Project/driverDC/Hardware/PID-G4-Master-Control/PID_G4.kicad_sym'
    s = copy.deepcopy(load('PID_G4:LMR51606'))
    s[1] = 'LMR51606'
    return s


lib = [S('kicad_symbol_lib'), [S('version'), 20251024], [S('generator'), 'kicad_symbol_editor'],
       [S('generator_version'), '10.0'], icm42605(), usblc6(), lm74502(), lmr51606()]
open(sys.argv[1], 'w', encoding='utf-8', newline='\n').write(dump(lib) + '\n')
print('written', sys.argv[1])
