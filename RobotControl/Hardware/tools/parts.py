"""Part helpers: values, footprints, MPN/LCSC fields.  Coordinates in grid units (2.54 mm)."""
GU = 2.54


def g(v):
    return round(v * GU, 3)


def P(x, y):
    return (g(x), g(y))


# Known LCSC numbers are taken only from the reference projects (MiniPID_Manual, PID-G4).
RES = {
    '1k': ('0603WAF1001T5E', 'C21190'), '5.1k': ('0603WAF5101T5E', 'C23186'), '10k': ('0603WAF1002T5E', 'C25804'),
    '22k': ('0603WAF2202T5E', 'C31850'), '100k': ('0603WAF1003T5E', 'C25803'), '1.5k': ('0603WAF1501T5E', 'C22843'),
}
CAP = {  # value -> (MPN, manufacturer, LCSC, footprint)
    '100nF': ('CC0603KRX7R9BB104', 'YAGEO', 'C14663', '0603'),
    '10uF/50V': ('GRM21BR61H106KE43L', 'Murata', 'C440198', '0805'),
    '4.7uF': ('CL10A475KO8NNNC', 'Samsung', 'C19666', '0603'),
    '20pF': ('CL10C200JB8NNNC', 'Samsung', 'C1648', '0603'),
    '1nF': ('CL10B102KB8NNNC', 'Samsung', 'C1588', '0603'),
    '2.2uF': ('CL10A225KO8NNNC', 'Samsung', '', '0603'),
    '1uF': ('CL10A105KB8NNNC', 'Samsung', '', '0603'),
    '10nF': ('CL10B103KB8NNNC', 'Samsung', '', '0603'),
    '4.7nF': ('CL10B472KB8NNNC', 'Samsung', '', '0603'),
    '47pF': ('CL10C470JB8NNNC', 'Samsung', '', '0603'),
    '22uF/16V': ('CL21A226MOQNNNE', 'Samsung', '', '0805'),
    '47uF/10V': ('GRM32ER61A476KE20L', 'Murata', '', '1210'),
    '47uF/16V': ('GRM32ER61C476KE15L', 'Murata', '', '1210'),
    '10uF 1210': ('GRM32ER71H106KA12L', 'Murata', '', '1210'),
    '82pF': ('CL10C820JB8NNNC', 'Samsung', '', '0603'),
    '100pF': ('CL10C101JB8NNNC', 'Samsung', '', '0603'),
    '6.8nF': ('CL10B682KB8NNNC', 'Samsung', '', '0603'),
}
CFP = {'0603': 'Capacitor_SMD:C_0603_1608Metric', '0805': 'Capacitor_SMD:C_0805_2012Metric',
       '1210': 'Capacitor_SMD:C_1210_3225Metric'}


def ohms(v):
    v = v.replace('R', '')
    mult = 1
    if v.endswith('k'):
        mult, v = 1e3, v[:-1]
    elif v.endswith('M'):
        mult, v = 1e6, v[:-1]
    return float(v) * mult


def res_mpn(val):
    o = ohms(val)
    if o == 0:
        return '0603WAF0000T5E'
    if o < 100:
        s = ('%.1f' % o).replace('.', 'R')
        return '0603WAF%sT5E' % s.ljust(4, '0')
    m, e = ('%.2e' % o).split('e')
    digits = m.replace('.', '')
    return '0603WAF%s%dT5E' % (digits, int(e) - 2)


def F(mpn='', mfr='', lcsc='', desc=None):
    d = {'MPN': mpn, 'Manufacturer': mfr}
    if lcsc:
        d['LCSC'] = lcsc
    if desc:
        d['Description'] = desc
    return d


class Parts:
    def __init__(self, sch):
        self.s = sch
        self.n = {}

    def ref(self, prefix):
        self.n[prefix] = self.n.get(prefix, 0) + 1
        return f'{prefix}{self.n[prefix]}'

    def add(self, lib, prefix, x, y, r=0, value=None, fp='', fields=None, lbl='auto', mirror=None):
        if isinstance(lbl, tuple):
            lbl = tuple((g(a), g(b), j) for a, b, j in lbl)
        return self.s.add(lib, self.ref(prefix), g(x), g(y), r, value, fp, fields or {}, lbl, mirror)

    # ---- passives ----
    def R(self, x, y, val, r=0, lbl='auto'):
        mpn, lcsc = RES.get(val, (res_mpn(val), ''))
        return self.add('Device:R_Small', 'R', x, y, r, val, 'Resistor_SMD:R_0603_1608Metric',
                        F(mpn, 'UNI-ROYAL(Uniroyal Elec)', lcsc), lbl)

    def C(self, x, y, val, r=0, lbl='auto'):
        mpn, mfr, lcsc, size = CAP[val]
        return self.add('Device:C_Small', 'C', x, y, r, val, CFP[size], F(mpn, mfr, lcsc), lbl)

    def CP(self, x, y, val='100uF/35V', lbl='auto'):
        return self.add('Device:C_Polarized_Small', 'C', x, y, 0, val, 'Capacitor_THT:CP_Radial_D6.3mm_P2.50mm',
                        F('NXA35VB100M6.3*11_LO', 'NCC', 'C346956'), lbl)

    def LED(self, x, y, r=90, lbl='auto', color='KT-0603B'):
        # KT-0603B: blue, Vf ~3.1 V (5 V rails only); KT-0603R: red, Vf 1.8-2.4 V (LEDs driven from 3.3 V)
        lcsc = {'KT-0603B': 'C2288', 'KT-0603R': 'C2286'}[color]
        return self.add('Device:LED_Small', 'D', x, y, r, color, 'LED_SMD:LED_0603_1608Metric',
                        F(color, 'Hubei KENTO Elec', lcsc), lbl)

    def FB(self, x, y, r=0, lbl='auto'):
        return self.add('Device:FerriteBead_Small', 'FB', x, y, r, '600R', 'Inductor_SMD:L_0805_2012Metric',
                        F('BLM21PG601SN1D', 'Murata'), lbl)

    def SCH(self, x, y, r=0, lbl='auto'):
        return self.add('Device:D_Schottky_Small', 'D', x, y, r, 'B5819W', 'Diode_SMD:D_SOD-123',
                        F('B5819W SL', 'Changjiang', 'C8598'), lbl)

    def ZEN(self, x, y, r=0, lbl='auto'):
        return self.add('Device:D_Zener_Small', 'D', x, y, r, 'BZT52C10', 'Diode_SMD:D_SOD-123',
                        F('BZT52C10', 'Changjiang', 'C707140'), lbl)

    def PFET(self, x, y, r=0, lbl='auto'):
        return self.add('Transistor_FET:IRF7404', 'Q', x, y, r, 'HD304P140S',
                        'RobotController:DFN-8-1EP_3x3mm_P0.65mm_EP1.55x2.4mm_EPdrain',
                        F('HD304P140S', 'R+O (Hongjiacheng)', 'C50327547',
                          'P-MOSFET -40 V, 14 mOhm @ -10 V, PDFN3030 (S1-3, G4, D5-8 + EP), cung ma MiniPID'), lbl)

    def NPN(self, x, y, r=0, lbl='auto'):
        return self.add('Transistor_BJT:MMBT3904', 'Q', x, y, r, 'MMBT3904', 'Package_TO_SOT_SMD:SOT-23',
                        F('MMBT3904', 'onsemi'), lbl)

    def NMOS(self, x, y, r=0, lbl='auto'):
        return self.add('Transistor_FET:AO3400A', 'Q', x, y, r, 'AO3400A', 'Package_TO_SOT_SMD:SOT-23',
                        F('AO3400A', 'Alpha & Omega'), lbl)

    def SRV05(self, x, y, r=0, lbl='auto'):
        return self.add('Power_Protection:SRV05-4', 'U', x, y, r, 'SRV05-4', 'Package_TO_SOT_SMD:SOT-23-6',
                        F('SRV05-4', 'Tech Public / Semtech', 'C85364', '4-ch low-cap ESD diode array, SOT-23-6'), lbl)

    def BTN(self, x, y, val, r=0, lbl='auto'):
        return self.add('Switch:SW_Push', 'SW', x, y, r, val, 'Button_Switch_SMD:SW_SPST_TS-1088-xR020',
                        F('TS-1088-AR02016', 'XKB Connection', 'C720477'), lbl)

    def hdr(self, n, x, y, val, fp, r=0, lbl='auto', mirror=None, mpn='', lcsc=''):
        return self.add(f'Connector_Generic:Conn_01x{n:02d}', 'J', x, y, r, val, fp, F(mpn, '', lcsc), lbl, mirror)
