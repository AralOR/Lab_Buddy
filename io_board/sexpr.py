"""Minimal KiCad S-expression parser / serializer."""
import re

_TOK = re.compile(r'\s*(\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+)')


class Sym(str):
    """Unquoted atom."""


def parse(text):
    pos, stack, cur = 0, [], []
    n = len(text)
    while pos < n:
        m = _TOK.match(text, pos)
        if not m:
            if text[pos:].strip() == "":
                break
            raise ValueError("parse error at %d" % pos)
        tok = m.group(1)
        pos = m.end()
        if tok == "(":
            stack.append(cur)
            cur = []
        elif tok == ")":
            done = cur
            cur = stack.pop()
            cur.append(done)
        elif tok.startswith('"'):
            cur.append(bytes(tok[1:-1], "utf-8").decode("unicode_escape") if "\\" in tok else tok[1:-1])
        else:
            cur.append(Sym(tok))
    return cur[0] if len(cur) == 1 else cur


def q(s):
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"') + '"'


def dump(e, ind=0):
    if isinstance(e, list):
        if not e:
            return "()"
        simple = all(not isinstance(x, list) for x in e)
        if simple and len(e) < 12:
            return "(" + " ".join(dump(x) for x in e) + ")"
        head = []
        rest = []
        for i, x in enumerate(e):
            if isinstance(x, list):
                rest = e[i:]
                break
            head.append(dump(x))
        pad = "  " * (ind + 1)
        return "(" + " ".join(head) + "\n" + "\n".join(pad + dump(x, ind + 1) for x in rest) + "\n" + "  " * ind + ")"
    if isinstance(e, Sym):
        return str(e)
    if isinstance(e, bool):
        return "yes" if e else "no"
    if isinstance(e, (int, float)):
        if isinstance(e, float):
            s = ("%.4f" % e).rstrip("0").rstrip(".")
            return s if s not in ("-0", "") else "0"
        return str(e)
    return q(e)


def find(e, key):
    for x in e:
        if isinstance(x, list) and x and x[0] == key:
            return x
    return None


def findall(e, key):
    return [x for x in e if isinstance(x, list) and x and x[0] == key]
