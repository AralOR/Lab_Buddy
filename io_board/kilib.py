"""KiCad 7 symbol library access: load, flatten 'extends', list pins."""
import copy
import os
from sexpr import parse, find, findall, Sym

SYMDIR = "/usr/share/kicad/symbols"
_cache = {}


def _lib(name):
    if name not in _cache:
        with open(os.path.join(SYMDIR, name + ".kicad_sym"), encoding="utf-8") as f:
            _cache[name] = parse(f.read())
    return _cache[name]


def _raw(lib, name):
    for s in findall(_lib(lib), "symbol"):
        if s[1] == name:
            return s
    raise KeyError(f"{lib}:{name}")


def load_symbol(lib_id):
    """Return a self-contained symbol definition named 'lib:name' (extends flattened)."""
    lib, name = lib_id.split(":")
    s = copy.deepcopy(_raw(lib, name))
    ext = find(s, "extends")
    if ext:
        parent = copy.deepcopy(_raw(lib, ext[1]))
        props = {p[1]: p for p in findall(s, "property")}
        out = [Sym("symbol"), lib_id]
        for x in parent[2:]:
            if isinstance(x, list) and x[0] == "property" and x[1] in props:
                out.append(props.pop(x[1]))
            elif isinstance(x, list) and x[0] == "symbol":
                sub = copy.deepcopy(x)
                sub[1] = sub[1].replace(ext[1], name, 1)
                out.append(sub)
            else:
                out.append(x)
        for p in props.values():
            out.insert(2, p)
        s = out
    s[1] = lib_id
    # sub-unit names keep the bare symbol name (KiCad convention)
    return s


def pins(sym):
    """List of dicts: number, name, x, y, angle, length, etype (library coords, Y up)."""
    res = []

    def walk(e):
        for x in e:
            if isinstance(x, list):
                if x and x[0] == "pin":
                    at = find(x, "at")
                    ln = find(x, "length")
                    nm = find(x, "name")
                    nu = find(x, "number")
                    hidden = any(isinstance(y, Sym) and y == "hide" for y in x)
                    res.append(dict(etype=str(x[1]), number=nu[1], name=nm[1], x=float(at[1]), y=float(at[2]),
                                    angle=int(float(at[3])) if len(at) > 3 else 0, length=float(ln[1]),
                                    hidden=hidden))
                else:
                    walk(x)
    walk(sym)
    return res


def bbox(sym):
    """Rough bounding box of graphics + pins in library coords."""
    xs, ys = [], []

    def walk(e):
        for x in e:
            if isinstance(x, list):
                if x and x[0] in ("rectangle",):
                    s, en = find(x, "start"), find(x, "end")
                    xs.extend([float(s[1]), float(en[1])]); ys.extend([float(s[2]), float(en[2])])
                elif x and x[0] == "polyline":
                    for p in findall(find(x, "pts"), "xy"):
                        xs.append(float(p[1])); ys.append(float(p[2]))
                elif x and x[0] == "circle":
                    c, r = find(x, "center"), find(x, "radius")
                    xs.extend([float(c[1]) - float(r[1]), float(c[1]) + float(r[1])])
                    ys.extend([float(c[2]) - float(r[1]), float(c[2]) + float(r[1])])
                elif x and x[0] == "pin":
                    at = find(x, "at"); xs.append(float(at[1])); ys.append(float(at[2]))
                elif x and x[0] != "property":
                    walk(x)
    walk(sym)
    if not xs:
        return (-2.54, -2.54, 2.54, 2.54)
    return (min(xs), min(ys), max(xs), max(ys))


if __name__ == "__main__":
    for lid in ["Interface_Expansion:PCA9555PW", "74xGxx:74LVC1G07", "Connector:Conn_ARM_JTAG_SWD_10",
                "Connector_Generic_MountingPin:Conn_01x04_MountingPin", "Jumper:SolderJumper_3_Bridged12",
                "Device:Polyfuse", "power:PWR_FLAG", "Mechanical:MountingHole"]:
        s = load_symbol(lid)
        print(lid, bbox(s))
        for p in pins(s):
            print("   ", p["number"], p["name"], p["etype"], p["x"], p["y"], p["angle"], "hidden" if p["hidden"] else "")
