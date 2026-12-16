"""
Erkan Lab-Buddy - I/O board: single source of truth (parts, connections, placement).

The board is screwed behind the window in the left side panel, with the connectors facing outwards.
Coordinates: KiCad board coordinates (mm); seen from the front face (from outside), the
top-left corner is (0,0), x to the right, y downwards.  The board is 120 x 64 mm.

Raspberry Pi 5 GPIO assignment (BCM number -> function):
  2,3   I2C1 (SDA1,SCL1)          -> Qwiic x2, 2.54 mm I2C, I2C MUX port, TCA9555 (0x27)
  22,23 I2C3 (dtoverlay=i2c3-pi5,pins_22_23) -> Qwiic, I2C MUX port (SC/SD)
  7-11  SPI0 (CE1,CE0,MISO,MOSI,SCLK), 24 CS2, 25 CS3 (gpio CS) -> SPI0 + SPI0 MUX
  18-21 SPI1 (CE0,MISO,MOSI,SCLK) = I2S0 (BCLK,LRCLK,DIN,DOUT)   -> SPI1/I2S + MUX
  14-17 UART0 (TX,RX,CTS,RTS)      -> FTDI 6-pin
  4,5   UART2 (dtoverlay=uart2-pi5) -> UART MUX port
  6,27  SWCLK, SWDIO (OpenOCD linuxgpiod) -> Cortex-10 SWD + SWD MUX
  12    PWM0 channel 0             -> PWM (servo) + 1W/PWM MUX
  26    1-Wire (dtoverlay=w1-gpio,gpiopin=26)
  13    case fan PWM (dtoverlay=pwm-gpio-fan,fan_gpio=13) -> 74LVC1G07 open-drain
"""

BOARD_W, BOARD_H = 120.0, 64.0
HOLES = [(3.5, 3.5), (BOARD_W - 3.5, 3.5), (3.5, BOARD_H - 3.5), (BOARD_W - 3.5, BOARD_H - 3.5)]

# Raspberry Pi 40-pin header: pin -> net
PI_PINS = {
    1: "P3V3", 2: "P5V", 3: "G2", 4: "P5V", 5: "G3", 6: "GND", 7: "G4", 8: "G14", 9: "GND", 10: "G15",
    11: "G17", 12: "G18", 13: "G27", 14: "GND", 15: "G22", 16: "G23", 17: "P3V3", 18: "G24", 19: "G10",
    20: "GND", 21: "G9", 22: "G25", 23: "G11", 24: "G8", 25: "GND", 26: "G7", 27: "G0", 28: "G1", 29: "G5",
    30: "GND", 31: "G6", 32: "G12", 33: "G13", 34: "GND", 35: "G19", 36: "G16", 37: "G26", 38: "G20",
    39: "GND", 40: "G21",
}

FP_R = "Resistor_SMD:R_0603_1608Metric"
FP_C = "Capacitor_SMD:C_0603_1608Metric"
FP_C8 = "Capacitor_SMD:C_0805_2012Metric"
FP_PTC = "Fuse:Fuse_1206_3216Metric"
FP_JP2 = "Jumper:SolderJumper-2_P1.3mm_Bridged_RoundedPad1.0x1.5mm"
FP_JP2O = "Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm"
FP_JP3 = "Jumper:SolderJumper-3_P1.3mm_Bridged12_RoundedPad1.0x1.5mm"
FP_QWIIC = "Connector_JST:JST_SH_BM04B-SRSS-TB_1x04-1MP_P1.00mm_Vertical"
FP_BOX = "Connector_IDC:IDC-Header_2x05_P2.54mm_Vertical"


def FP_H(n):
    return f"Connector_PinHeader_2.54mm:PinHeader_1x{n:02d}_P2.54mm_Vertical"


parts = []


def part(ref, sym, value, fp, pins, pos=None, rot=0, side="F", mpn="", panel=None, note=""):
    parts.append(dict(ref=ref, sym=sym, value=value, fp=fp, pins=pins, pos=pos, rot=rot, side=side,
                      mpn=mpn, panel=panel, note=note))


# --------------------------------------------------------------------------
#  Pi connection: 2x20 "stacking" header. Female socket on the front face (GPIO 40 on the panel),
#  long pins stick out at the back -> the female IDC of the 40-pin ribbon cable from the Pi plugs in here.
# --------------------------------------------------------------------------
part("J1", "Connector_Generic:Conn_02x20_Odd_Even", "Pi GPIO 2x20 stacking",
     "Connector_PinSocket_2.54mm:PinSocket_2x20_P2.54mm_Vertical", {str(k): v for k, v in PI_PINS.items()},
     pos=(56.0, 57.4), rot=90, mpn="2x20 stacking header, 8.5 mm socket, >=10 mm pins (e.g. Adafruit 1979)",
     panel=dict(label="GPIO 40  (Pi pin 1 = mark)"))

# --------------------------------------------------------------------------
#  Power: fused 3V3 and 5V
# --------------------------------------------------------------------------
part("F1", "Device:Polyfuse", "0.5A", FP_PTC, {"1": "P3V3", "2": "F3V3"}, pos=(85.0, 52.6), rot=0,
     mpn="Bourns MF-NSMF050-2 (0.5 A hold)")
part("F2", "Device:Polyfuse", "2A", FP_PTC, {"1": "P5V", "2": "F5V"}, pos=(89.8, 52.6), rot=0,
     mpn="Bourns MF-NSMF200-2 (2.0 A hold; display ~1 A + fan + servo)")
part("C1", "Device:C", "10u", FP_C8, {"1": "F3V3", "2": "GND"}, pos=(94.2, 52.6), rot=0, mpn="10 uF 16 V X5R 0805")
part("C2", "Device:C", "10u", FP_C8, {"1": "F5V", "2": "GND"}, pos=(98.2, 52.6), rot=0, mpn="10 uF 16 V X5R 0805")

# --------------------------------------------------------------------------
#  TCA9555 I2C expander (I2C1, address 0x27): MUX select/EN lines, DUT reset/boot, spare IO
# --------------------------------------------------------------------------
u1 = {"24": "P3V3", "12": "GND", "22": "G3", "23": "G2", "1": None,
      "21": "A0", "2": "A1", "3": "A2",
      # port 0 (left-hand pins) -> to the left: J13 CTRL and the leftmost MUX ports
      "4": "EN_I2C", "5": "EN_SPI0", "6": "DUT_RST", "7": "DUT_BOOT", "8": "EXP4", "9": "EXP5",
      "10": "EXP6", "11": "EXP7",
      # port 1 (right-hand pins) -> upwards: MUX ports; the bottom one is the tachometer
      "13": "TACH_IN", "14": "EN_UART", "15": "EN_SPI1", "16": "EN_SWD", "17": "EN_1WPWM",
      "18": "SEL2", "19": "SEL1", "20": "SEL0"}
part("U1", "Interface_Expansion:PCA9555PW", "TCA9555PWR", "Package_SO:TSSOP-24_4.4x7.8mm_P0.65mm", u1,
     pos=(108.0, 47.2), rot=0, mpn="TI TCA9555PWR")
part("C3", "Device:C", "100n", FP_C, {"1": "P3V3", "2": "GND"}, pos=(114.6, 46.0), rot=90, mpn="100 nF X7R 0603")
for i, (x) in enumerate([112.8, 102.0, 107.4]):
    part(f"JP{i + 1}", "Jumper:SolderJumper_3_Bridged12", f"A{i}", FP_JP3, {"1": "P3V3", "2": f"A{i}", "3": "GND"},
         pos=(x, 41.4), rot=0, note="address: 1-2 = 1 (default 0x27), 2-3 = 0")

# --------------------------------------------------------------------------
#  Series protection resistors (Pi pin -> port)
# --------------------------------------------------------------------------
ser = [  # ref, from, to, value, pos
    ("RU1", "G14", "U0_TX", "100", (40.0, 13.2)), ("RU2", "G15", "U0_RX", "100", (42.4, 13.2)),
    ("RU3", "G16", "U0_CTS", "100", (44.8, 13.2)), ("RU4", "G17", "U0_RTS", "100", (47.2, 13.2)),
    ("RW1", "G6", "SWCLK", "33", (58.0, 13.2)), ("RW2", "G27", "SWDIO", "33", (60.4, 13.2)),
    ("RP1", "G12", "PWM0", "100", (88.4, 13.2)),
    ("RS1", "G11", "S0_SCLK", "33", (24.0, 42.4)), ("RS2", "G10", "S0_MOSI", "33", (26.25, 42.4)),
    ("RS3", "G9", "S0_MISO", "33", (28.5, 42.4)), ("RS4", "G8", "S0_CE0", "33", (35.25, 42.4)),
    ("RS5", "G7", "S0_CE1", "33", (37.5, 42.4)), ("RS6", "G24", "S0_CS2", "33", (39.75, 42.4)),
    ("RS7", "G25", "S0_CS3", "33", (42.0, 42.4)),
    ("RS8", "G21", "S1_SCLK", "33", (53.5, 42.4)), ("RS9", "G20", "S1_MOSI", "33", (55.75, 42.4)),
    ("RS10", "G19", "S1_MISO", "33", (58.0, 42.4)), ("RS11", "G18", "S1_CE0", "33", (60.25, 42.4)),
    ("RU5", "G4", "U2_TX", "100", (62.5, 42.4)), ("RU6", "G5", "U2_RX", "100", (64.75, 42.4)),
]
for ref, a, b, val, pos in ser:
    part(ref, "Device:R", val, FP_R, {"1": a, "2": b}, pos=pos, rot=90, mpn=f"{val} R 1% 0603")

# --------------------------------------------------------------------------
#  Pull-up resistors (with a cuttable solder jumper)
# --------------------------------------------------------------------------
part("RPU1", "Device:R", "4k7", FP_R, {"1": "SDA3_PU", "2": "G22"}, pos=(26.0, 13.2), rot=90, mpn="4.7 k 0603")
part("RPU2", "Device:R", "4k7", FP_R, {"1": "SCL3_PU", "2": "G23"}, pos=(28.4, 13.2), rot=90, mpn="4.7 k 0603")
part("JP4", "Jumper:SolderJumper_2_Bridged", "I2C3 SDA PU", FP_JP2, {"1": "P3V3", "2": "SDA3_PU"},
     pos=(31.6, 12.6), rot=90, note="cut = no I2C3 SDA pull-up resistor")
part("JP5", "Jumper:SolderJumper_2_Bridged", "I2C3 SCL PU", FP_JP2, {"1": "P3V3", "2": "SCL3_PU"},
     pos=(34.6, 12.6), rot=90, note="cut = no I2C3 SCL pull-up resistor")
part("RPU3", "Device:R", "4k7", FP_R, {"1": "W1_PU", "2": "G26"}, pos=(78.4, 13.2), rot=90, mpn="4.7 k 0603")
part("JP6", "Jumper:SolderJumper_2_Bridged", "1W PU", FP_JP2, {"1": "P3V3", "2": "W1_PU"},
     pos=(81.0, 12.6), rot=90, note="cut = no 1-Wire pull-up resistor")
part("JP7", "Jumper:SolderJumper_2_Open", "VTref=3V3", FP_JP2O, {"1": "F3V3", "2": "VTREF"},
     pos=(66.6, 13.6), rot=90, note="solder = SWD pin 1 supplies 3.3 V to the target (default open)")

# --------------------------------------------------------------------------
#  Case fan: 74LVC1G07 open-drain buffer (safe for the 5 V PWM input), tachometer -> TCA9555
# --------------------------------------------------------------------------
part("U2", "74xGxx:74LVC1G07", "74LVC1G07", "Package_TO_SOT_SMD:SOT-23-5",
     {"1": None, "2": "G13", "3": "GND", "4": "FAN_PWM", "5": "P3V3"}, pos=(96.0, 58.8), rot=0,
     mpn="SN74LVC1G07DBVR")
part("C4", "Device:C", "100n", FP_C, {"1": "P3V3", "2": "GND"}, pos=(96.0, 62.0), rot=0, mpn="100 nF X7R 0603")
part("RT1", "Device:R", "1k", FP_R, {"1": "FAN_TACH", "2": "TACH_IN"}, pos=(110.8, 54.2), rot=0, mpn="1 k 0603")
part("RT2", "Device:R", "10k", FP_R, {"1": "TACH_IN", "2": "P3V3"}, pos=(114.2, 54.2), rot=0, mpn="10 k 0603")
part("J15", "Connector_Generic:Conn_01x04", "FAN (4 pin PWM)",
     "Connector:FanPinHeader_1x04_P2.54mm_Vertical", {"1": "GND", "2": "F5V", "3": "FAN_TACH", "4": "FAN_PWM"},
     pos=(106.0, 58.4), rot=0, side="B", mpn="4 pin PC fan header (Molex 47053-1000)")

# --------------------------------------------------------------------------
#  Touch Display 2 power output (BACK face of the board, facing into the case). The 3-way end of the power
#  cable supplied in the display's box is made to plug onto pins 2-4-6 of the Pi; J22 has the same pinout:
#  1 = 5V (red), 2 = 5V, 3 = GND (black). The display is fed from here because the ribbon cable occupies the Pi's 40 pins.
# --------------------------------------------------------------------------
part("J22", "Connector_Generic:Conn_01x03", "DISPLAY 5V", FP_H(3), {"1": "F5V", "2": "F5V", "3": "GND"},
     pos=(110.54, 12.5), rot=90, side="B", mpn="1x3 pin header 2.54 (Touch Display 2 power cable)")

# --------------------------------------------------------------------------
#  Front panel connectors
# --------------------------------------------------------------------------
QW = "Connector_Generic_MountingPin:Conn_01x04_MountingPin"
part("J3", QW, "Qwiic I2C1", FP_QWIIC, {"1": "GND", "2": "F3V3", "3": "G2", "4": "G3", "MP": None},
     pos=(10.6, 7.2), rot=0, mpn="JST BM04B-SRSS-TB", panel=dict(label="I2C1"))
part("J4", QW, "Qwiic I2C1", FP_QWIIC, {"1": "GND", "2": "F3V3", "3": "G2", "4": "G3", "MP": None},
     pos=(20.4, 7.2), rot=0, mpn="JST BM04B-SRSS-TB", panel=dict(label="I2C1"))
part("J5", QW, "Qwiic I2C3", FP_QWIIC, {"1": "GND", "2": "F3V3", "3": "G22", "4": "G23", "MP": None},
     pos=(30.2, 7.2), rot=0, mpn="JST BM04B-SRSS-TB", panel=dict(label="I2C3"))
part("J7", "Connector_Generic:Conn_01x06", "UART0 FTDI", FP_H(6),
     {"1": "GND", "2": "U0_CTS", "3": "F3V3", "4": "U0_TX", "5": "U0_RX", "6": "U0_RTS"},
     pos=(45.0, 7.2), rot=90, mpn="1x6 pin header 2.54", panel=dict(label="UART0 FTDI"))
part("J8", "Connector:Conn_ARM_JTAG_SWD_10", "SWD Cortex-10", "Connector_PinHeader_1.27mm:PinHeader_2x05_P1.27mm_Vertical_SMD",
     {"1": "VTREF", "2": "SWDIO", "3": "GND", "4": "SWCLK", "5": "GND", "6": None, "7": None, "8": None,
      "9": "GND", "10": "DUT_RST"},
     pos=(61.5, 7.2), rot=90, mpn="Samtec FTSH-105-01-L-DV-K (keyed)", panel=dict(label="SWD"))
part("J9", "Connector_Generic:Conn_01x03", "1-Wire", FP_H(3), {"1": "GND", "2": "G26", "3": "F3V3"},
     pos=(76.0, 7.2), rot=90, mpn="1x3 pin header 2.54", panel=dict(label="1-WIRE"))
part("J14", "Connector_Generic:Conn_01x03", "PWM servo", FP_H(3), {"1": "GND", "2": "F5V", "3": "PWM0"},
     pos=(87.5, 7.2), rot=90, mpn="1x3 pin header 2.54", panel=dict(label="PWM"))
part("J12", "Connector_Generic:Conn_01x04", "PWR", FP_H(4), {"1": "GND", "2": "F3V3", "3": "F5V", "4": "GND"},
     pos=(101.0, 7.2), rot=90, mpn="1x4 pin header 2.54", panel=dict(label="PWR"))

part("J6", "Connector_Generic:Conn_01x04", "I2C1", FP_H(4), {"1": "GND", "2": "F3V3", "3": "G2", "4": "G3"},
     pos=(13.0, 47.0), rot=90, mpn="1x4 pin header 2.54", panel=dict(label="I2C1"))
part("J10", "Connector_Generic:Conn_01x08", "SPI0", FP_H(8),
     {"1": "GND", "2": "F3V3", "3": "S0_SCLK", "4": "S0_MOSI", "5": "S0_MISO", "6": "S0_CE0", "7": "S0_CE1",
      "8": "S0_CS2"}, pos=(35.0, 47.0), rot=90, mpn="1x8 pin header 2.54", panel=dict(label="SPI0"))
part("J11", "Connector_Generic:Conn_01x06", "SPI1 / I2S", FP_H(6),
     {"1": "GND", "2": "F3V3", "3": "S1_SCLK", "4": "S1_MOSI", "5": "S1_MISO", "6": "S1_CE0"},
     pos=(58.0, 47.0), rot=90, mpn="1x6 pin header 2.54", panel=dict(label="SPI1 / I2S"))
part("J13", "Connector_Generic:Conn_01x08", "CTRL", FP_H(8),
     {"1": "GND", "2": "F3V3", "3": "DUT_RST", "4": "DUT_BOOT", "5": "EXP4", "6": "EXP5", "7": "EXP6",
      "8": "EXP7"}, pos=(81.0, 47.0), rot=90, mpn="1x8 pin header 2.54", panel=dict(label="CTRL"))

# MUX ports: 1 F3V3, 2 GND, 3 SA, 4 SB, 5 SC, 6 SD, 7 SEL0, 8 SEL1, 9 SEL2, 10 EN
MUX = [("J16", "I2C MUX", ("G2", "G3", "G22", "G23"), "EN_I2C", 13.0),
       ("J17", "SPI0 MUX", ("S0_SCLK", "S0_MOSI", "S0_MISO", "S0_CS3"), "EN_SPI0", 31.5),
       ("J18", "SPI1/I2S MUX", ("S1_SCLK", "S1_MOSI", "S1_MISO", "S1_CE0"), "EN_SPI1", 50.0),
       ("J19", "UART MUX", ("U2_TX", "U2_RX", "DUT_RST", "DUT_BOOT"), "EN_UART", 68.5),
       ("J20", "SWD MUX", ("SWCLK", "SWDIO", "DUT_RST", "DUT_BOOT"), "EN_SWD", 87.0),
       ("J21", "1W/PWM MUX", ("G26", "PWM0", None, None), "EN_1WPWM", 105.5)]
for ref, lab, sig, en, x in MUX:
    pins = {"1": "F3V3", "2": "GND", "3": sig[0], "4": sig[1], "5": sig[2], "6": sig[3],
            "7": "SEL0", "8": "SEL1", "9": "SEL2", "10": en}
    part(ref, "Connector_Generic:Conn_02x05_Odd_Even", lab, FP_BOX, pins, pos=(x, 29.0), rot=0,
         mpn="2x5 box header 2.54 (keyed)", panel=dict(label=lab))

for i, (x, y) in enumerate(HOLES):
    part(f"H{i + 1}", "Mechanical:MountingHole", "M2.5", "MountingHole:MountingHole_2.7mm_M2.5", {},
         pos=(x, y), rot=0)

# Power flags for ERC (schematic only)
PWR_FLAGS = ["P3V3", "P5V", "GND", "F3V3", "F5V", "VTREF"]

# Pi-side GPIOs and port descriptions (README / panel)
PORT_DOC = {
    "J3/J4": "Qwiic I2C1 (GND, 3V3, SDA=GPIO2, SCL=GPIO3)",
    "J5": "Qwiic I2C3 (GPIO22/23, 4.7k pull-ups on the board)",
    "J6": "I2C1 2.54 mm: GND, 3V3, SDA, SCL",
    "J7": "UART0 FTDI: GND, CTS, 3V3, TX, RX, RTS",
    "J8": "SWD Cortex-10: 1 VTref, 2 SWDIO, 4 SWCLK, 10 nRESET, 3/5/9 GND",
    "J9": "1-Wire: GND, DQ (GPIO26, 4.7k pull-up), 3V3",
    "J10": "SPI0: GND, 3V3, SCLK, MOSI, MISO, CE0, CE1, CS2(GPIO24)",
    "J11": "SPI1/I2S: GND, 3V3, SCLK/DOUT(21), MOSI/DIN(20), MISO/LRCLK(19), CE0/BCLK(18)",
    "J12": "PWR: GND, 3V3 (0.5 A fuse), 5V (2 A fuse, shared with the display), GND",
    "J22": "DISPLAY 5V (back of the board): 5V, 5V, GND -> Touch Display 2 power cable",
    "J13": "CTRL: GND, 3V3, DUT_RST, DUT_BOOT, EXP4..EXP7 (TCA9555)",
    "J14": "PWM servo: GND, 5V, PWM0 (GPIO12)",
    "J16-J21": "MUX: 1 3V3, 2 GND, 3-6 signals, 7-9 SEL0..2, 10 EN (TCA9555)",
}


def nets():
    out = {}
    for p in parts:
        for pin, n in p["pins"].items():
            if n:
                out.setdefault(n, []).append((p["ref"], pin))
    return out


if __name__ == "__main__":
    ns = nets()
    print(len(parts), "parts,", len(ns), "nets")
    for n, m in sorted(ns.items()):
        if len(m) < 2:
            print("SINGLE-CONNECTION NET:", n, m)
