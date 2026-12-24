"""Shared helpers for the boxed-block schematic generators (f4_board.py, power_board.py).

Usage in a board script:
    import gen
    gen.init('PowerBoard', 'title', ...)
    from gen import *
All coordinates inside a block are grid units (1 gu = 2.54 mm) relative to the block origin.
"""
import json, os, shutil
from schgen import Sch
from parts import Parts, P, g, F
import kilib

HERE = os.path.dirname(os.path.abspath(__file__))
s = None
pt = None
PRJ = None
NAME = None
BLOCKS = []


def init(name, title, rev='V1.0', date='2026-11-24', comments=(), paper='A1'):
    """Create the sheet and make sure the KiCad project folder exists (libs copied from RobotController)."""
    global s, pt, PRJ, NAME
    NAME = name
    PRJ = os.path.join(HERE, '..', name)
    os.makedirs(PRJ, exist_ok=True)
    src = os.path.join(HERE, '..', 'RobotController')
    for f in ('RobotController.kicad_sym', 'sym-lib-table', 'fp-lib-table'):
        dst = os.path.join(PRJ, f)
        if not os.path.exists(dst):
            shutil.copy(os.path.join(src, f), dst)
    if not os.path.exists(os.path.join(PRJ, 'RobotController.pretty')):
        shutil.copytree(os.path.join(src, 'RobotController.pretty'), os.path.join(PRJ, 'RobotController.pretty'))
    pro = os.path.join(PRJ, name + '.kicad_pro')
    if not os.path.exists(pro):
        txt = open(os.path.join(src, 'RobotController.kicad_pro'), encoding='utf-8').read()
        open(pro, 'w', encoding='utf-8', newline='\n').write(txt.replace('RobotController.kicad_', name + '.kicad_')
                                                             .replace('"RobotController"', '"%s"' % name))
    kilib.EXTRA['RobotController'] = os.path.join(PRJ, 'RobotController.kicad_sym')
    s = Sch(name, title, paper=paper, rev=rev, date=date, company='', comments=comments)
    pt = Parts(s)
    BLOCKS.clear()


# ---------------- helpers (grid units) ----------------
def W(net, *items, how='hv'):
    s.conn(net, *[P(*i) if isinstance(i, tuple) else i for i in items], how=how)


def GND(pin, d=0, orient='auto', net='GND'):
    return s.pwr(pin, net, d=g(d), orient=orient)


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


def cap_hang(x, y, val, net, lbl='auto', gnd='GND'):
    """Capacitor hanging below a horizontal line at (x, y); bottom to ground."""
    c = pt.C(x, y + 2, val, lbl=lbl)
    W(net, (x, y), c.pin('1'))
    GND(c.pin('2'), net=gnd)
    return c


def res_hang(x, y, val, net, lbl='auto', bottom='GND'):
    r = pt.R(x, y + 2, val, lbl=lbl)
    W(net, (x, y), r.pin('1'))
    if bottom == 'GND':
        GND(r.pin('2'))
    return r


def block(title):
    def deco(fn):
        BLOCKS.append((title, fn))
        return fn
    return deco


# ---------------- layout + output ----------------
PAD = 2.5      # gu inside box
GAP = 2.0      # gu between boxes
MARGIN = 8.0   # gu from sheet edge
TITLE_H = 5.0  # mm reserved for the block title


def build(layout):
    made = {}
    block_parts = {}
    for title, fn in BLOCKS:
        st = s.begin()
        fn()
        grp = s.end(st)
        a, b = grp['parts']
        block_parts[title] = [p.ref for p in s.parts[a:b]]
        x1, y1, x2, y2 = s.extents(grp)
        pad = PAD * 2.54
        w = max((x2 - x1) + 2 * pad, len(title) * 2.54 * 0.85 + 6)
        h = (y2 - y1) + 2 * pad + TITLE_H
        made[title.split()[0]] = (title, grp, (x1, y1), w, h)
    s.block_parts = block_parts
    missing = set(made) - {k for row in layout for col in row for k in col}
    assert not missing, f'blocks not in layout: {missing}'
    gap = GAP * 2.54
    y = MARGIN * 2.54
    maxw = 0
    for row in layout:
        x = MARGIN * 2.54
        rowh = 0
        for col in row:
            colw = max(made[k][3] for k in col)
            yy = y
            for k in col:
                title, grp, (x1, y1), w, h = made[k]
                s.move(grp, x + (colw - w) / 2 + PAD * 2.54 - x1, yy + PAD * 2.54 + TITLE_H - y1)
                s.box(round(x, 2), round(yy, 2), round(x + colw, 2), round(yy + h, 2), title)
                yy += h + gap
            x += colw + gap
            rowh = max(rowh, yy - gap - y)
        maxw = max(maxw, x)
        y += rowh + gap
    return maxw, y


def run(layout):
    import check
    w, h = build(layout)
    print(f'used area: {w:.0f} x {h:.0f} mm')
    out = os.path.join(PRJ, NAME + '.kicad_sch')
    s.save(out)
    with open(os.path.join(PRJ, NAME + '_blocks.json'), 'w', encoding='utf-8') as bf:
        json.dump(s.block_parts, bf, indent=2, ensure_ascii=False)
    errs = check.check_geom(s)
    print('GEOMETRY:', len(errs))
    for e in errs[:400]:
        print('  ', e)
    nerr = check.check_nets(s, out)
    print('NETS:', len(nerr))
    for e in nerr[:200]:
        print('  ', e)
    return out
