"""Load KiCad symbols (flattening 'extends') and expose pin geometry."""
import copy, os
from sexp import parse, find, first, Sym

KICAD_SYM = r"C:/Program Files/KiCad/10.0/share/kicad/symbols"
_cache = {}
EXTRA = {}   # lib nickname -> path (project libs)


def _lib(name):
    if name not in _cache:
        path = EXTRA.get(name) or os.path.join(KICAD_SYM, name + '.kicad_sym')
        _cache[name] = {s[1]: s for s in find(parse(open(path, encoding='utf-8').read()), 'symbol')}
    return _cache[name]


def load(lib_id):
    lib, name = lib_id.split(':')
    syms = _lib(lib)
    s = copy.deepcopy(syms[name])
    ext = first(s, 'extends')
    if ext:
        parent = copy.deepcopy(load(lib + ':' + ext[1]))
        pname = parent[1].split(':')[1]
        # child props override parent props
        child_props = {p[1]: p for p in find(s, 'property')}
        new = [Sym('symbol'), lib_id]
        for x in parent[2:]:
            if isinstance(x, list) and x[0] == 'property' and x[1] in child_props:
                new.append(child_props.pop(x[1]))
            elif isinstance(x, list) and x[0] == 'symbol':
                x[1] = x[1].replace(pname, name, 1)
                new.append(x)
            else:
                new.append(x)
        # insert remaining child props after last property
        idx = max(i for i, x in enumerate(new) if isinstance(x, list) and x[0] == 'property')
        for p in child_props.values():
            idx += 1; new.insert(idx, p)
        return new
    s[1] = lib_id
    for sub in find(s, 'symbol'):
        pass
    return s


class SymInfo:
    def __init__(self, lib_id):
        self.lib_id = lib_id
        self.node = load(lib_id)
        self.pins = {}      # number -> dict
        self.power = bool(first(self.node, 'power'))
        xs, ys = [], []
        for sub in find(self.node, 'symbol'):
            unit = int(sub[1].rsplit('_', 2)[-2])
            for p in find(sub, 'pin'):
                at = first(p, 'at'); ln = float(first(p, 'length')[1])
                num = first(p, 'number')[1]; nm = first(p, 'name')[1]
                hidden = any(isinstance(z, Sym) and z == 'hide' for z in p) or bool(first(p, 'hide'))
                self.pins.setdefault(num, []).append(dict(num=num, name=nm, x=float(at[1]), y=float(at[2]),
                    rot=int(float(at[3])) if len(at) > 3 else 0, len=ln, etype=str(p[1]), unit=unit, hidden=hidden))
            for g in sub[2:]:
                if not isinstance(g, list): continue
                if g[0] == 'rectangle':
                    s_, e_ = first(g, 'start'), first(g, 'end')
                    xs += [float(s_[1]), float(e_[1])]; ys += [float(s_[2]), float(e_[2])]
                elif g[0] in ('polyline',):
                    for xy in find(first(g, 'pts'), 'xy'):
                        xs.append(float(xy[1])); ys.append(float(xy[2]))
                elif g[0] == 'circle':
                    c = first(g, 'center'); r = float(first(g, 'radius')[1])
                    xs += [float(c[1]) - r, float(c[1]) + r]; ys += [float(c[2]) - r, float(c[2]) + r]
                elif g[0] == 'arc':
                    for k in ('start', 'mid', 'end'):
                        v = first(g, k); xs.append(float(v[1])); ys.append(float(v[2]))
        self.body = (min(xs), min(ys), max(xs), max(ys)) if xs else (0, 0, 0, 0)

    def pin_by_name(self, name):
        return [p for v in self.pins.values() for p in v if p['name'] == name]
