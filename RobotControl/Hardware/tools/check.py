"""Verify a generated schematic: netlist vs. intent, ERC, and drawing cleanliness."""
import subprocess, json, os, tempfile
import xml.etree.ElementTree as ET

KCLI = r"C:/Program Files/KiCad/10.0/bin/kicad-cli.exe"
CW = 1.27 * 0.82   # approx char width for 1.27 mm font


def netlist(sch_path):
    out = os.path.join(tempfile.gettempdir(), 'gen_net.xml')
    subprocess.run([KCLI, 'sch', 'export', 'netlist', '--format', 'kicadxml', '-o', out, sch_path],
                   check=True, capture_output=True)
    r = ET.parse(out).getroot()
    nets = {}
    for n in r.iter('net'):
        nets[n.get('name')] = {(x.get('ref'), x.get('pin')) for x in n.iter('node')}
    return nets


def check_nets(sch, path):
    errs = []
    nets = netlist(path)
    where = {}
    for name, nodes in nets.items():
        for k in nodes:
            where[k] = name
    groups = {}
    for k, net in sch.expect.items():
        if net is not None:
            groups.setdefault(net, set()).add(k)
    # undeclared pins
    for p in sch.parts:
        for num in p.info.pins:
            if (p.ref, num) not in sch.expect:
                errs.append(f'pin not declared: {p.ref}.{num} ({p.info.pins[num][0]["name"]})')
    for net, keys in groups.items():
        kn = {where.get(k, '<none>') for k in keys}
        if len(kn) != 1:
            errs.append(f'net {net} split into {sorted(kn)}: ' +
                        ', '.join(f'{k[0]}.{k[1]}->{where.get(k)}' for k in sorted(keys)))
            continue
        kname = kn.pop()
        extra = nets.get(kname, set()) - keys
        extra = {e for e in extra if not e[0].startswith('#')}
        if extra:
            errs.append(f'net {net} ({kname}) has unexpected pins {sorted(extra)}')
        if not net.startswith('_') and kname.lstrip('/') != net and len(keys) > 0:
            errs.append(f'net {net} named {kname} in kicad')
    for k, net in sch.expect.items():
        if net is None:
            kn = where.get(k)
            if kn and len([e for e in nets[kn] if not e[0].startswith('#')]) > 1:
                errs.append(f'NC pin {k} is connected to {kn}')
    return errs


def erc(path):
    out = os.path.join(tempfile.gettempdir(), 'gen_erc.json')
    subprocess.run([KCLI, 'sch', 'erc', '--format', 'json', '--severity-all', '-o', out, path],
                   capture_output=True)
    d = json.load(open(out, encoding='utf-8'))
    res = []
    for sh in d.get('sheets', []):
        for v in sh.get('violations', []):
            items = '; '.join(i.get('description', '') for i in v.get('items', []))
            res.append(f"[{v.get('severity')}] {v.get('type')}: {v.get('description')} | {items}")
    return res


def _seg_box_hit(x1, y1, x2, y2, b, eps=0.05):
    bx1, by1, bx2, by2 = b[0] + eps, b[1] + eps, b[2] - eps, b[3] - eps
    if x1 == x2:
        return bx1 < x1 < bx2 and max(min(y1, y2), by1) < min(max(y1, y2), by2)
    return by1 < y1 < by2 and max(min(x1, x2), bx1) < min(max(x1, x2), bx2)


def _box_overlap(a, b, eps=0.05):
    return a[0] < b[2] - eps and b[0] < a[2] - eps and a[1] < b[3] - eps and b[1] < a[3] - eps


def text_box(x, y, s, just, size=1.27):
    w = len(s) * CW * size / 1.27
    h = size
    if just == 'left':
        return (x, y - h / 2, x + w, y + h / 2)
    if just == 'right':
        return (x - w, y - h / 2, x, y + h / 2)
    return (x - w / 2, y - h / 2, x + w / 2, y + h / 2)


def glabel_box(name, x, y, ang):
    w = len(name) * CW + 2.6
    h = 2.0
    if ang == 0:
        return (x, y - h / 2, x + w, y + h / 2)
    if ang == 180:
        return (x - w, y - h / 2, x, y + h / 2)
    if ang == 90:
        return (x - h / 2, y - w, x + h / 2, y)
    return (x - h / 2, y, x + h / 2, y + w)


def check_geom(sch):
    errs = []
    W = sch.wires
    js = set(sch.junctions())
    # 1. wire crossings
    for i in range(len(W)):
        a = W[i]
        for j in range(i + 1, len(W)):
            b = W[j]
            av, bv = a[0] == a[2], b[0] == b[2]
            if av != bv:
                v, h = (a, b) if av else (b, a)
                x, y = v[0], h[1]
                if min(h[0], h[2]) <= x <= max(h[0], h[2]) and min(v[1], v[3]) <= y <= max(v[1], v[3]):
                    endpoint = (x, y) in ((v[0], v[1]), (v[2], v[3]), (h[0], h[1]), (h[2], h[3]))
                    if a[4] != b[4]:
                        errs.append(f'wire cross {a[4]} x {b[4]} at {(x, y)}')
                    elif not endpoint and (x, y) not in js:
                        errs.append(f'same-net crossing without junction {a[4]} at {(x, y)}')
            else:
                if av and a[0] == b[0]:
                    lo, hi = max(min(a[1], a[3]), min(b[1], b[3])), min(max(a[1], a[3]), max(b[1], b[3]))
                    if lo < hi or (lo == hi and a[4] != b[4]):
                        errs.append(f'wire overlap {a[4]} / {b[4]} at x={a[0]} y={lo}..{hi}')
                elif not av and a[1] == b[1]:
                    lo, hi = max(min(a[0], a[2]), min(b[0], b[2])), min(max(a[0], a[2]), max(b[0], b[2]))
                    if lo < hi or (lo == hi and a[4] != b[4]):
                        errs.append(f'wire overlap {a[4]} / {b[4]} at y={a[1]} x={lo}..{hi}')
    # 2. wires through bodies
    for p in sch.parts + sch.power:
        b = p.bbox()
        for w in W:
            if _seg_box_hit(*w[:4], b):
                errs.append(f'wire {w[4]} through body of {p.ref}')
    # 3. text / label overlaps
    boxes = []
    for p in sch.parts:
        boxes.append((f'body {p.ref}', p.bbox()))
        for name, x, y, j in p.field_pos.values():
            s = p.ref if name == 'Reference' else str(p.value)
            boxes.append((f'{name} {p.ref}', text_box(x, y, s, j)))
    for p in sch.power:
        boxes.append((f'pwr {p.ref}:{p.value}', p.bbox()))
        if getattr(p, 'text_pos', None):
            x, y, sv = p.text_pos
            boxes.append((f'pwrtext {p.ref}:{p.value}', text_box(x, y, sv, 'center')))
    for name, x, y, ang, _ in sch.glabels:
        boxes.append((f'glabel {name}@{x},{y}', glabel_box(name, x, y, ang)))
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            if boxes[i][0].startswith('body') and boxes[j][0].startswith('body'):
                pass
            ni, nj = boxes[i][0], boxes[j][0]
            if ni.split()[0] in ('pwr', 'pwrtext') and nj.split()[0] in ('pwr', 'pwrtext') and ni.split()[1] == nj.split()[1]:
                continue
            if _box_overlap(boxes[i][1], boxes[j][1], 0.15):
                errs.append(f'overlap: {boxes[i][0]} / {boxes[j][0]}')
    for nm, b in boxes:
        if nm.startswith('body'):
            continue
        for w in W:
            if nm.startswith('glabel') and w[4] == nm.split()[1].split('@')[0]:
                continue
            if nm.startswith('pwr') and w[4] == nm.split(':', 1)[1] and not nm.startswith('pwrtext'):
                continue
            if _seg_box_hit(*w[:4], b, 0.15):
                errs.append(f'wire {w[4]} through {nm}')
    # 4. everything inside its box? (reported by design script)
    return errs
