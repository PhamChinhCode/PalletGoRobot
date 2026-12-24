"""Tiny schematic generator for KiCad 10 (.kicad_sch).

Every connection call declares its net name, so the generated file can be
checked against kicad-cli's netlist (see check.py).
"""
import math, uuid, copy
from sexp import Sym, dump, find, first
from kilib import SymInfo

G = 1.27


def U():
    return str(uuid.uuid4())


def snap(v):
    return round(round(v / G) * G, 3)


def rot(px, py, a):
    a = math.radians(a)
    return (px * math.cos(a) - py * math.sin(a), px * math.sin(a) + py * math.cos(a))


_DIR = {0: (1, 0), 90: (0, -1), 180: (-1, 0), 270: (0, 1)}  # sheet coords (y down)


class Pin:
    def __init__(self, part, p):
        self.part, self.p = part, p
        rx, ry = part.tf(p['x'], p['y'])
        self.x, self.y = round(part.x + rx, 3), round(part.y - ry, 3)
        # inward direction in lib coords -> outward in sheet coords
        a = (p['rot'] + part.rot) % 360
        ix, iy = _DIR[a]
        if part.mirror == 'x':
            iy = -iy
        elif part.mirror == 'y':
            ix = -ix
        self.ox, self.oy = -ix, -iy      # outward unit vector (sheet coords)
        self.num, self.name = p['num'], p['name']

    @property
    def xy(self):
        return (self.x, self.y)

    def at(self, d):
        return (round(self.x + self.ox * d, 3), round(self.y + self.oy * d, 3))

    def key(self):
        return (self.part.ref, self.num)


class Part:
    def __init__(self, sch, lib_id, ref, x, y, r, value, fp, fields, unit=1, mirror=None):
        self.sch, self.lib_id, self.ref = sch, lib_id, ref
        self.mirror = mirror
        self.x, self.y, self.rot, self.unit = x, y, r, unit
        self.info = sch.lib(lib_id)
        self.value = value if value is not None else first(self.info.node, 'property') and \
            [p for p in find(self.info.node, 'property') if p[1] == 'Value'][0][2]
        self.fp = fp
        self.fields = fields or {}
        self.uuid = U()
        self.field_pos = {}

    def pin(self, k):
        k = str(k)
        if k in self.info.pins:
            cands = self.info.pins[k]
        else:
            cands = self.info.pin_by_name(k)
            if not cands:
                raise KeyError(f'{self.ref}: no pin {k}')
            if len({c['num'] for c in cands}) > 1:
                vis = [c for c in cands if not c['hidden']]
                cands = vis[:1] if vis else cands[:1]
        vis = [c for c in cands if not c['hidden']] or cands
        return Pin(self, vis[0])

    def all_pins(self):
        return [Pin(self, q) for v in self.info.pins.values() for q in v[:1]]

    def tf(self, px, py):
        rx, ry = rot(px, py, self.rot)
        if self.mirror == 'x':
            ry = -ry
        elif self.mirror == 'y':
            rx = -rx
        return rx, ry

    def bbox(self):
        x1, y1, x2, y2 = self.info.body
        pts = [self.tf(x1, y1), self.tf(x2, y2), self.tf(x1, y2), self.tf(x2, y1)]
        xs = [self.x + p[0] for p in pts]
        ys = [self.y - p[1] for p in pts]
        return (min(xs), min(ys), max(xs), max(ys))


class Sch:
    def __init__(self, project, title, paper='A1', rev='V1.0', date='', company='', comments=()):
        self.project, self.title, self.paper = project, title, paper
        self.rev, self.date, self.company, self.comments = rev, date, company, comments
        self.root = U()
        self._lib = {}
        self.parts = []
        self.wires = []      # (x1,y1,x2,y2,net)
        self.glabels = []    # (name, x, y, angle, shape, net)
        self.labels = []
        self.ncs = []
        self.boxes = []
        self.texts = []
        self.power = []      # power symbol parts
        self.expect = {}     # pin key -> net
        self.pwr_n = 0
        self.flags = 0

    # ---------- library ----------
    def lib(self, lib_id):
        if lib_id not in self._lib:
            self._lib[lib_id] = SymInfo(lib_id)
        return self._lib[lib_id]

    # ---------- placement ----------
    def add(self, lib_id, ref, x, y, r=0, value=None, fp='', fields=None, lbl='auto', mirror=None):
        p = Part(self, lib_id, ref, snap(x), snap(y), r, value, fp, fields, mirror=mirror)
        p.lbl = lbl
        self.parts.append(p)
        return p

    # ---------- nets ----------
    def _mark(self, pin, net):
        for other in pin.part.all_pins() if hasattr(pin.part, 'all_pins') else [pin]:
            if other.xy != pin.xy:
                continue
            k = other.key()
            old = self.expect.get(k)
            if old and old != net:
                raise ValueError(f'{k} declared as {old} and {net}')
            self.expect[k] = net

    def wire(self, net, *pts):
        pts = [p.xy if isinstance(p, Pin) else p for p in pts]
        for a, b in zip(pts, pts[1:]):
            if a == b:
                continue
            if a[0] != b[0] and a[1] != b[1]:
                raise ValueError(f'diagonal wire {a}->{b} on {net}')
            self.wires.append((a[0], a[1], b[0], b[1], net))

    def conn(self, net, *items, how='hv'):
        """Connect pins/points in sequence with orthogonal routes.
        items: Pin, (x,y) tuple, or ('h'|'v') route hints between items."""
        pts = []
        mode = how
        prev = None
        for it in items:
            if it in ('hv', 'vh'):
                mode = it
                continue
            if isinstance(it, Pin):
                self._mark(it, net)
                pt = it.xy
            else:
                pt = it
            if prev is not None:
                if prev[0] != pt[0] and prev[1] != pt[1]:
                    mid = (pt[0], prev[1]) if mode == 'hv' else (prev[0], pt[1])
                    self.wire(net, prev, mid, pt)
                else:
                    self.wire(net, prev, pt)
            prev = pt
            mode = how

    def pwr(self, pin, net, d=2.54, lib=None, orient='auto'):
        """Power symbol attached to pin through a stub of length d (outward).
        orient='auto': symbol points along the pin's outward direction.
        orient='std' : rails point up, GND points down (stub direction unchanged)."""
        self._mark(pin, net)
        if d:
            end = pin.at(d)
            self.wire(net, pin.xy, end)
        else:
            end = pin.xy
        gnd = net.startswith('GND')
        if orient == 'std':
            r = 0
        else:
            o = (pin.ox, pin.oy)
            if gnd:
                r = {(0, 1): 0, (0, -1): 180, (-1, 0): 270, (1, 0): 90}[o]
            else:
                r = {(0, -1): 0, (0, 1): 180, (-1, 0): 90, (1, 0): 270}[o]
        return self.pwr_at(end, net, lib, r)

    def pwr_at(self, xy, net, lib=None, r=0):
        if lib is None:
            lib = {'GND': 'power:GND', '+3V3': 'power:+3V3', '+5V': 'power:+5V', 'VDDA': 'power:VDDA',
                   'GND_SERVO': 'power:GNDPWR'}.get(net, 'power:VCC')
        self.pwr_n += 1
        p = Part(self, lib, f'#PWR{self.pwr_n:03d}', xy[0], xy[1], r, net, '', None)
        p.is_power = True
        self.power.append(p)
        return p

    def flag(self, xy, net, r=0):
        self.flags += 1
        p = Part(self, 'power:PWR_FLAG', f'#FLG{self.flags:02d}', xy[0], xy[1], r, 'PWR_FLAG', '', None)
        p.is_power = True
        self.power.append(p)

    def gl(self, pin, name, shape='bidirectional', d=2.54):
        """Global label on pin, through stub of length d."""
        self._mark(pin, name)
        end = pin.at(d) if d else pin.xy
        if d:
            self.wire(name, pin.xy, end)
        ang = {(1, 0): 0, (-1, 0): 180, (0, -1): 90, (0, 1): 270}[(pin.ox, pin.oy)]
        self.glabels.append((name, end[0], end[1], ang, shape))
        return end

    def gl_at(self, xy, name, ang, shape='bidirectional'):
        self.glabels.append((name, xy[0], xy[1], ang, shape))

    def nc(self, pin):
        self._mark(pin, None)
        self.ncs.append(pin.xy)

    def box(self, x1, y1, x2, y2, title):
        self.boxes.append((x1, y1, x2, y2, title))

    def text(self, x, y, s, size=1.27, bold=False):
        self.texts.append((x, y, s, size, bold))


    # ---------- groups (blocks) ----------
    _LISTS = ('parts', 'wires', 'glabels', 'ncs', 'texts', 'power')

    def begin(self):
        return {k: len(getattr(self, k)) for k in self._LISTS}

    def end(self, start):
        return {k: (start[k], len(getattr(self, k))) for k in self._LISTS}

    def extents(self, g):
        from check import glabel_box, text_box
        xs, ys = [], []
        a, b = g['parts']
        for p in self.parts[a:b]:
            bx = p.bbox(); xs += [bx[0], bx[2]]; ys += [bx[1], bx[3]]
            for pn in p.all_pins():
                xs.append(pn.x); ys.append(pn.y)
            for name, x, y, j in self._fields_xy(p):
                s = p.ref if name == 'Reference' else str(p.value)
                tb = text_box(x, y, s, j); xs += [tb[0], tb[2]]; ys += [tb[1], tb[3]]
        a, b = g['power']
        for p in self.power[a:b]:
            bx = p.bbox(); xs += [bx[0], bx[2]]; ys += [bx[1] - 1.3, bx[3] + 1.3]
        a, b = g['wires']
        for w in self.wires[a:b]:
            xs += [w[0], w[2]]; ys += [w[1], w[3]]
        a, b = g['glabels']
        for name, x, y, ang, _ in self.glabels[a:b]:
            gb = glabel_box(name, x, y, ang); xs += [gb[0], gb[2]]; ys += [gb[1], gb[3]]
        a, b = g['texts']
        for x, y, s, size, bold in self.texts[a:b]:
            lines = s.split(chr(10))
            xs += [x, x + max(len(l) for l in lines) * size * 0.82]; ys += [y, y + len(lines) * size * 1.6]
        return min(xs), min(ys), max(xs), max(ys)

    def move(self, g, dx, dy):
        dx, dy = snap(dx), snap(dy)
        a, b = g['parts']
        for p in self.parts[a:b]:
            p.x = round(p.x + dx, 3); p.y = round(p.y + dy, 3)
        a, b = g['power']
        for p in self.power[a:b]:
            p.x = round(p.x + dx, 3); p.y = round(p.y + dy, 3)
        a, b = g['wires']
        self.wires[a:b] = [(round(x1 + dx, 3), round(y1 + dy, 3), round(x2 + dx, 3), round(y2 + dy, 3), n)
                           for x1, y1, x2, y2, n in self.wires[a:b]]
        a, b = g['glabels']
        self.glabels[a:b] = [(nm, round(x + dx, 3), round(y + dy, 3), an, sh) for nm, x, y, an, sh in self.glabels[a:b]]
        a, b = g['ncs']
        self.ncs[a:b] = [(round(x + dx, 3), round(y + dy, 3)) for x, y in self.ncs[a:b]]
        a, b = g['texts']
        self.texts[a:b] = [(round(x + dx, 3), round(y + dy, 3), s, sz, bd) for x, y, s, sz, bd in self.texts[a:b]]

    # ---------- junctions ----------
    def junctions(self):
        pts = {}
        def add(pt):
            pts[pt] = pts.get(pt, 0) + 1
        for x1, y1, x2, y2, _ in self.wires:
            add((x1, y1)); add((x2, y2))
        for part in self.parts + self.power:
            for pn in part.all_pins():
                if pn.xy in pts:
                    pts[pn.xy] += 1
        js = set()
        for pt, n in pts.items():
            if n >= 3:
                js.add(pt)
        # endpoint lying on interior of another wire
        for pt in pts:
            for x1, y1, x2, y2, _ in self.wires:
                if (pt == (x1, y1)) or (pt == (x2, y2)):
                    continue
                if x1 == x2 == pt[0] and min(y1, y2) < pt[1] < max(y1, y2):
                    js.add(pt)
                if y1 == y2 == pt[1] and min(x1, x2) < pt[0] < max(x1, x2):
                    js.add(pt)
        # pin on interior of a wire (pin taps a passing wire)
        for part in self.parts + self.power:
            for pn in part.all_pins():
                pt = pn.xy
                for x1, y1, x2, y2, _ in self.wires:
                    if x1 == x2 == pt[0] and min(y1, y2) < pt[1] < max(y1, y2):
                        js.add(pt)
                    if y1 == y2 == pt[1] and min(x1, x2) < pt[0] < max(x1, x2):
                        js.add(pt)
        return sorted(js)

    # ---------- field placement ----------
    def _fields_xy(self, p):
        """Return [(name, x, y, angle, justify, hide)] for Reference/Value."""
        bx1, by1, bx2, by2 = p.bbox()
        lbl = p.lbl
        if lbl == 'auto':
            pins = p.all_pins()
            if len(pins) == 2 and pins[0].x == pins[1].x:
                lbl = 'right'
            elif len(pins) == 2 and pins[0].y == pins[1].y:
                lbl = 'top'
            else:
                lbl = 'right' if (bx2 - bx1) <= (by2 - by1) + 0.01 and (bx2 - bx1) < 8 else 'top'
        if isinstance(lbl, tuple):
            (rx, ry, rj), (vx, vy, vj) = lbl
            return [('Reference', p.x + rx, p.y + ry, rj), ('Value', p.x + vx, p.y + vy, vj)]
        cy = (by1 + by2) / 2
        cx = (bx1 + bx2) / 2
        if lbl == 'right':
            return [('Reference', bx2 + 1.0, cy - 1.27, 'left'), ('Value', bx2 + 1.0, cy + 1.27, 'left')]
        if lbl == 'left':
            return [('Reference', bx1 - 1.0, cy - 1.27, 'right'), ('Value', bx1 - 1.0, cy + 1.27, 'right')]
        if lbl == 'top':
            return [('Reference', cx, by1 - 3.6, 'center'), ('Value', cx, by1 - 1.6, 'center')]
        if lbl == 'bottom':
            return [('Reference', cx, by2 + 1.8, 'center'), ('Value', cx, by2 + 3.8, 'center')]
        if lbl == 'topleft':
            return [('Reference', bx1, by1 - 3.6, 'left'), ('Value', bx1, by1 - 1.6, 'left')]
        if lbl == 'botleft':
            return [('Reference', bx1, by2 + 1.8, 'left'), ('Value', bx1, by2 + 3.8, 'left')]
        raise ValueError(lbl)

    # ---------- serialization ----------
    @staticmethod
    def _eff(size=1.27, justify=None, hide=False, bold=False):
        e = [Sym('effects'), [Sym('font'), [Sym('size'), size, size]] + ([[Sym('bold'), Sym('yes')]] if bold else [])]
        if justify and justify != 'center':
            e.append([Sym('justify')] + [Sym(j) for j in justify.split()])
        if hide:
            e.append([Sym('hide'), Sym('yes')])
        return e

    def _num(self, v):
        v = round(v, 4)
        s = ('%.4f' % v).rstrip('0').rstrip('.')
        return Sym('0' if s in ('-0', '') else s)

    def _symbol_inst(self, p):
        n = self._num
        node = [Sym('symbol'), [Sym('lib_id'), p.lib_id], [Sym('at'), n(p.x), n(p.y), n(p.rot)]] + ([[Sym('mirror'), Sym(p.mirror)]] if getattr(p, 'mirror', None) else []) + [
                [Sym('unit'), 1], [Sym('body_style'), 1], [Sym('exclude_from_sim'), Sym('no')],
                [Sym('in_bom'), Sym('no' if getattr(p, 'is_power', False) else 'yes')],
                [Sym('on_board'), Sym('no' if getattr(p, 'is_power', False) else 'yes')],
                [Sym('in_pos_files'), Sym('yes')], [Sym('dnp'), Sym('no')], [Sym('uuid'), p.uuid]]
        lib_props = {pr[1]: pr for pr in find(p.info.node, 'property')}
        if getattr(p, 'is_power', False):
            # keep library-relative field placement, value shown
            for name in ('Reference', 'Value', 'Footprint', 'Datasheet', 'Description'):
                lp = lib_props.get(name)
                if lp is None:
                    continue
                at = first(lp, 'at')
                rx, ry = rot(float(at[1]), float(at[2]), p.rot)
                val = p.ref if name == 'Reference' else (p.value if name == 'Value' else lp[2])
                if name == 'Value' and p.rot in (90, 270):
                    w = len(str(p.value)) * 1.27 * 0.82
                    off = 2.54 + 0.8 + w / 2
                    rx, ry = (-off if p.rot == 90 else off), 0
                hide = name != 'Value' or p.lib_id in ('power:GND', 'power:PWR_FLAG', 'power:GNDPWR')
                if name == 'Value' and not hide:
                    p.text_pos = (p.x + rx, p.y - ry, str(p.value))
                node.append([Sym('property'), name, val, [Sym('at'), n(p.x + rx), n(p.y - ry), 90 if p.rot in (90, 270) else 0],
                             [Sym('show_name'), Sym('no')], [Sym('do_not_autoplace'), Sym('no')],
                             self._eff(hide=hide)])
        else:
            fx = {}
            for name, x, y, j in self._fields_xy(p):
                s_ = p.ref if name == 'Reference' else str(p.value)
                w = len(s_) * 1.27 * 0.82
                if j == 'left':
                    x += w / 2
                elif j == 'right':
                    x -= w / 2
                fx[name] = (name, x, y, 'center')
            p.field_pos = fx
            fang = 90 if p.rot in (90, 270) else 0
            props = [('Reference', p.ref), ('Value', p.value), ('Footprint', p.fp or (lib_props.get('Footprint') or [0, 0, ''])[2]),
                     ('Datasheet', (lib_props.get('Datasheet') or [0, 0, ''])[2]),
                     ('Description', (lib_props.get('Description') or [0, 0, ''])[2])]
            for k, v in p.fields.items():
                props.append((k, v))
            for name, val in props:
                if name in fx:
                    _, x, y, j = fx[name]
                    node.append([Sym('property'), name, val, [Sym('at'), n(x), n(y), fang],
                                 [Sym('show_name'), Sym('no')], [Sym('do_not_autoplace'), Sym('no')], self._eff(justify=j)])
                else:
                    node.append([Sym('property'), name, val, [Sym('at'), n(p.x), n(p.y), 0], [Sym('hide'), Sym('yes')],
                                 [Sym('show_name'), Sym('no')], [Sym('do_not_autoplace'), Sym('no')], self._eff(hide=True)])
        for num in p.info.pins:
            node.append([Sym('pin'), num, [Sym('uuid'), U()]])
        node.append([Sym('instances'), [Sym('project'), self.project,
                     [Sym('path'), '/' + self.root, [Sym('reference'), p.ref], [Sym('unit'), 1]]]])
        return node

    def save(self, path):
        n = self._num
        out = [Sym('kicad_sch'), [Sym('version'), Sym('20260306')], [Sym('generator'), 'eeschema'],
               [Sym('generator_version'), '10.0'], [Sym('uuid'), self.root], [Sym('paper'), self.paper]]
        tb = [Sym('title_block'), [Sym('title'), self.title], [Sym('date'), self.date], [Sym('rev'), self.rev],
              [Sym('company'), self.company]]
        for i, c in enumerate(self.comments, 1):
            tb.append([Sym('comment'), i, c])
        out.append(tb)
        libs = [Sym('lib_symbols')]
        used = sorted({p.lib_id for p in self.parts + self.power})
        for lid in used:
            libs.append(self.lib(lid).node)
        out.append(libs)
        for (x, y) in self.junctions():
            out.append([Sym('junction'), [Sym('at'), n(x), n(y)], [Sym('diameter'), 0], [Sym('color'), 0, 0, 0, 0], [Sym('uuid'), U()]])
        for (x, y) in self.ncs:
            out.append([Sym('no_connect'), [Sym('at'), n(x), n(y)], [Sym('uuid'), U()]])
        for x1, y1, x2, y2, _ in self.wires:
            out.append([Sym('wire'), [Sym('pts'), [Sym('xy'), n(x1), n(y1)], [Sym('xy'), n(x2), n(y2)]],
                        [Sym('stroke'), [Sym('width'), 0], [Sym('type'), Sym('default')]], [Sym('uuid'), U()]])
        for x1, y1, x2, y2, title in self.boxes:
            out.append([Sym('rectangle'), [Sym('start'), n(x1), n(y1)], [Sym('end'), n(x2), n(y2)],
                        [Sym('stroke'), [Sym('width'), 0.3], [Sym('type'), Sym('dash')], [Sym('color'), 0, 0, 132, 1]],
                        [Sym('fill'), [Sym('type'), Sym('none')]], [Sym('uuid'), U()]])
            out.append([Sym('text'), title, [Sym('exclude_from_sim'), Sym('no')], [Sym('at'), n(x1 + 1.5), n(y1 + 3.5), 0],
                        self._eff(2.54, 'left', bold=True), [Sym('uuid'), U()]])
        for x, y, s, size, bold in self.texts:
            out.append([Sym('text'), s, [Sym('exclude_from_sim'), Sym('no')], [Sym('at'), n(x), n(y), 0],
                        self._eff(size, 'left top', bold=bold), [Sym('uuid'), U()]])
        for name, x, y, ang, shape in self.glabels:
            just = 'left' if ang in (0, 270) else 'right'
            if ang == 270:
                just = 'right'
            if ang == 90:
                just = 'left'
            out.append([Sym('global_label'), name, [Sym('shape'), Sym(shape)], [Sym('at'), n(x), n(y), ang],
                        [Sym('fields_autoplaced'), Sym('yes')], self._eff(justify=just), [Sym('uuid'), U()],
                        [Sym('property'), 'Intersheetrefs', '${INTERSHEET_REFS}', [Sym('at'), n(x), n(y), 0],
                         [Sym('hide'), Sym('yes')], [Sym('show_name'), Sym('no')], [Sym('do_not_autoplace'), Sym('no')],
                         self._eff(justify=just, hide=True)]])
        for p in self.parts + self.power:
            out.append(self._symbol_inst(p))
        out.append([Sym('sheet_instances'), [Sym('path'), '/', [Sym('page'), '1']]])
        out.append([Sym('embedded_fonts'), Sym('no')])
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write(dump(out) + '\n')
