"""Minimal S-expression parser/serializer for KiCad files."""
import re

_tok = re.compile(r'\s*(\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+)', re.S)
BS = chr(92)


class Sym(str):
    """Bare (unquoted) atom."""


def _unq(t):
    return t[1:-1].replace(BS + '"', '"').replace(BS + BS, BS)


def parse(text):
    stack, cur = [], []
    for m in _tok.finditer(text):
        t = m.group(1)
        if t == '(':
            stack.append(cur)
            cur = []
        elif t == ')':
            done = cur
            cur = stack.pop()
            cur.append(done)
        elif t.startswith('"'):
            cur.append(_unq(t))
        else:
            cur.append(Sym(t))
    return cur[0]


def q(s):
    return '"' + str(s).replace(BS, BS + BS).replace('"', BS + '"').replace('\n', BS + 'n') + '"'


def dump(node, ind=0):
    if not isinstance(node, list):
        if isinstance(node, Sym):
            return node
        if isinstance(node, bool):
            return 'yes' if node else 'no'
        if isinstance(node, (int, float)):
            s = ('%.4f' % node).rstrip('0').rstrip('.')
            return '0' if s in ('-0', '') else s
        return q(node)
    if all(not isinstance(x, list) for x in node):
        return '(' + ' '.join(dump(x) for x in node) + ')'
    pad = '\t' * (ind + 1)
    out = '(' + ' '.join(dump(x) for x in node if not isinstance(x, list))
    for x in node:
        if isinstance(x, list):
            out += '\n' + pad + dump(x, ind + 1)
    return out + '\n' + '\t' * ind + ')'


def find(node, key):
    return [x for x in node if isinstance(x, list) and x and x[0] == key]


def first(node, key):
    r = find(node, key)
    return r[0] if r else None
