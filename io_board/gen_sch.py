"""design.py -> KiCad 7 schematic (io_board.kicad_sch). Connections are made with labels (a net label on every pin)."""
import math
import uuid
import design as D
from kilib import load_symbol, pins as sym_pins
from sexpr import Sym, dump

G = 1.27


def snap(v):
    return round(v / G) * G


NS = uuid.UUID("6b1f3d2e-0c4a-4f7e-9a51-2d9b8c7e1a01")
_cnt = [0]


def U(key=None):
    if key is None:
        _cnt[0] += 1
        key = "auto:%d" % _cnt[0]
    return str(uuid.uuid5(NS, key))


def SYM_UUID(ref):
    return U("sym:" + ref)


ROOT = U("root")

# schematic placement: ref -> (x, y, rot)
POS = {"J1": (60, 105, 0)}
# power
POS.update({"F1": (120, 40, 90), "F2": (120, 55, 90), "C1": (150, 40, 0), "C2": (165, 40, 0)})
# expander
POS.update({"U1": (125, 150, 0), "C3": (150, 112, 0), "JP1": (90, 172, 0), "JP2": (90, 185, 0), "JP3": (90, 198, 0)})
# expander series resistors
for i in range(15):
    POS[f"RX{i + 1}"] = (195, 30 + i * 7.62, 90)
# port series resistors
ser = [r for r, *_ in D.ser]
for i, r in enumerate(ser):
    POS[r] = (250, 30 + i * 7.62, 90)
# pull-up resistors / jumpers
POS.update({"RPU1": (195, 160, 90), "JP4": (175, 160, 0), "RPU2": (195, 172, 90), "JP5": (175, 172, 0),
            "RPU3": (195, 184, 90), "JP6": (175, 184, 0), "JP7": (195, 198, 0)})
# fan
POS.update({"U2": (125, 240, 0), "C4": (100, 250, 0), "RT1": (160, 215, 90), "RT2": (160, 202, 90),
            "J15": (175, 240, 0), "J22": (205, 240, 0)})   # J22: Touch Display 2 power output
# connectors
col = [("J3", 22), ("J4", 40), ("J5", 58), ("J6", 76), ("J7", 94), ("J9", 116), ("J14", 132), ("J12", 148),
       ("J10", 168), ("J11", 198), ("J13", 224)]
for r, y in col:
    POS[r] = (320, y, 0)
POS["J8"] = (385, 32, 0)
for i, r in enumerate(["J16", "J17", "J18", "J19", "J20", "J21"]):
    POS[r] = (385, 72 + i * 30, 0)
for i in range(4):
    POS[f"H{i + 1}"] = (300 + i * 10, 282, 0)

FLAG_POS = {n: (30, 205 + i * 12) for i, n in enumerate(D.PWR_FLAGS)}


def rot_pt(px, py, ang):
    a = math.radians(ang)
    return px * math.cos(a) - py * math.sin(a), px * math.sin(a) + py * math.cos(a)


def eff(just=None, hide=False):
    e = [Sym("effects"), [Sym("font"), [Sym("size"), 1.27, 1.27]]]
    if just:
        e.append([Sym("justify")] + [Sym(j) for j in just])
    if hide:
        e.append(Sym("hide"))
    return e


lib_syms = {}
items = []
labels = []
noconn = []


def place(lib_id, ref, value, fp, x, y, rot, pinmap, extra=None, in_bom=True, on_board=True):
    if lib_id not in lib_syms:
        lib_syms[lib_id] = load_symbol(lib_id)
    sym = lib_syms[lib_id]
    x, y = snap(x), snap(y)
    props = [
        [Sym("property"), "Reference", ref, [Sym("at"), x + 2.54, y - 1.27, 0], eff(["left"])],
        [Sym("property"), "Value", value, [Sym("at"), x + 2.54, y + 1.27, 0], eff(["left"])],
        [Sym("property"), "Footprint", fp, [Sym("at"), x, y, 0], eff(hide=True)],
        [Sym("property"), "Datasheet", "~", [Sym("at"), x, y, 0], eff(hide=True)],
    ]
    for k, v in (extra or {}).items():
        props.append([Sym("property"), k, v, [Sym("at"), x, y, 0], eff(hide=True)])
    plist = sym_pins(sym)
    e = [Sym("symbol"), [Sym("lib_id"), lib_id], [Sym("at"), x, y, rot], [Sym("unit"), 1],
         [Sym("in_bom"), Sym("yes" if in_bom else "no")], [Sym("on_board"), Sym("yes" if on_board else "no")],
         [Sym("dnp"), Sym("no")], [Sym("uuid"), SYM_UUID(ref)]] + props
    done_pos = set()
    for p in plist:
        e.append([Sym("pin"), p["number"], [Sym("uuid"), U()]])
    e.append([Sym("instances"), [Sym("project"), "io_board",
                                 [Sym("path"), "/" + ROOT, [Sym("reference"), ref], [Sym("unit"), 1]]]])
    items.append(e)
    # labels
    for p in plist:
        if p["etype"] == "no_connect" and p["hidden"]:
            continue
        rx, ry = rot_pt(p["x"], p["y"], rot)
        cx, cy = round(x + rx, 3), round(y - ry, 3)
        key = (cx, cy)
        if key in done_pos:
            continue
        done_pos.add(key)
        net = pinmap.get(p["number"], "__missing__")
        if net == "__missing__":
            raise KeyError(f"{ref} pin {p['number']} is missing from the pin dictionary")
        if net is None:
            if p["etype"] != "no_connect":
                noconn.append([Sym("no_connect"), [Sym("at"), cx, cy], [Sym("uuid"), U()]])
            continue
        out = (p["angle"] + rot + 180) % 360        # direction in which the label extends
        if out == 0:
            la, j = 0, ["left", "bottom"]
        elif out == 180:
            la, j = 180, ["right", "bottom"]
        elif out == 90:          # up (schematic Y points down -> +Y is up in the library)
            la, j = 90, ["left", "bottom"]
        else:
            la, j = 270, ["right", "bottom"]
        labels.append([Sym("label"), net, [Sym("at"), cx, cy, la], [Sym("fields_autoplaced")], eff(j),
                       [Sym("uuid"), U()]])


for p in D.parts:
    x, y, r = POS[p["ref"]]
    pm = dict(p["pins"])
    extra = {"MPN": p["mpn"]} if p["mpn"] else {}
    if p["note"]:
        extra["Note"] = p["note"]
    place(p["sym"], p["ref"], p["value"], p["fp"], x, y, r, pm, extra)

for i, (net, (x, y)) in enumerate(FLAG_POS.items()):
    place("power:PWR_FLAG", f"#FLG0{i + 1}", "PWR_FLAG", "", x, y, 0, {"1": net}, in_bom=False, on_board=False)

texts = []


def note(txt, x, y, size=1.27):
    texts.append([Sym("text"), txt, [Sym("at"), snap(x), snap(y), 0],
                  [Sym("effects"), [Sym("font"), [Sym("size"), size, size]], [Sym("justify"), Sym("left"), Sym("bottom")]],
                  [Sym("uuid"), U()]])


note("ERKAN LAB-BUDDY - I/O BOARD  (Raspberry Pi 5, via 40-pin ribbon cable)", 20, 12, 2.5)
gp = [
    "GPIO assignment:",
    "2/3 I2C1 (Qwiic x2, 2.54, MUX, TCA9555 @0x27)",
    "22/23 I2C3: dtoverlay=i2c3-pi5,pins_22_23",
    "7-11 SPI0, 24 CS2, 25 CS3 (MUX)",
    "18-21 SPI1 (dtoverlay=spi1-1cs) / I2S0",
    "14-17 UART0 + CTS/RTS (FTDI)",
    "4/5 UART2: dtoverlay=uart2-pi5 (UART MUX)",
    "6 SWCLK, 27 SWDIO (OpenOCD linuxgpiod)",
    "12 PWM0 ch0, 26 1-Wire: dtoverlay=w1-gpio,gpiopin=26",
    "13 case fan: dtoverlay=pwm-gpio-fan,fan_gpio=13",
    "J22: Touch Display 2 power cable (5V, 5V, GND) - from the F2 2 A PTC",
    "All signals are 3.3 V; not 5 V tolerant.",
]
for i, t in enumerate(gp):
    note(t, 20, 262 + i * 3.0 - 30)

sch = [Sym("kicad_sch"), [Sym("version"), 20230121], [Sym("generator"), Sym("eeschema")], [Sym("uuid"), ROOT],
       [Sym("paper"), "A3"],
       [Sym("title_block"), [Sym("title"), "Erkan Lab-Buddy - I/O board"], [Sym("date"), "2026-12-08"],
        [Sym("rev"), "1.1"], [Sym("comment"), 1, "Raspberry Pi 5 GPIO -> I2C/SPI/UART/SWD/1-Wire/PWM/I2S + MUX ports"]],
       [Sym("lib_symbols")] + list(lib_syms.values())]
sch += items + labels + noconn + texts
sch.append([Sym("sheet_instances"), [Sym("path"), "/", [Sym("page"), "1"]]])

with open("io_board.kicad_sch", "w", encoding="utf-8") as f:
    f.write(dump(sch) + "\n")
print("schematic written:", len(items), "symbols,", len(labels), "labels,", len(noconn), "NC")
