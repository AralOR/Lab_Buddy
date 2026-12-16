#!/usr/bin/env python3
"""
ERKAN LAB-BUDDY v15.2 (formerly Retro Pi Mac)  -  classic Macintosh-style Raspberry Pi 5 case (parametric)
Includes the carry handle (top recess) and a folding ZipGrid wing on each side.

What goes inside (products from conrad.de):
  * Raspberry Pi 5 + Active Cooler -> "Pi sled" pulled out from the rear (PCIe/HAT mount at the front)
  * TP-Link TL-SG108 V4 (8 port)   -> "switch sled" pulled out from the rear (ports at the rear)
  * TP-Link UH700 (7 port USB 3.0) -> ports face outward through the "floppy slot" at the front
  * HAMTYSAN 10.1" HDMI touchscreen (235 x 143 x 7.3)               -> landscape, slides sideways into the channel of the left half
  * Joy-it 30 mm 5 V fan (with adapter) -> rear top, blows outward
  * I/O board (io_board/)          -> I2C/SPI/UART/SWD/1-Wire/PWM/I2S + MUX through the panel on the left side

Usage:
    pip install manifold3d trimesh numpy matplotlib scipy networkx lxml
    python3 build.py            -> stl_parts/ (in print orientation), single_plate_420x420.3mf/.stl,
                                   plate_1/2 (split), feet_plate.3mf, handle_plate.3mf, zipgrid_wing_plate.3mf,
                                   preview/ (in assembly position)

Coordinates (assembly): X = width (right +), Y = depth (front 0, rear D), Z = height.
The case is in 2 parts (left/right half); it is printed with the side walls on the bed (no support needed).
"""
import os
import math
import numpy as np
from manifold3d import Manifold as M, CrossSection as CS, FillRule
import trimesh

# =====================================================================
#  PARAMETERS (mm)  -  change these to match your own parts
# =====================================================================
W, D, H = 270.0, 200.0, 280.0      # case outer dimensions: width, depth, height
T = 1.6                            # wall thickness (0.4 mm x 4 lines = fully solid wall; was 1.8 in v10)
GROOVE_D = 0.6                     # decorative groove depth (leave at least 1.0 mm of wall at the bottom)
TAB_T = 2.5                        # overlap tongue thickness
XIN = 6.0                          # length of the left/right tongue embedded in its own part
CH = 3.0                           # side edge chamfer (45 degrees, for support-free printing)
R_FB, R_FT, R_BT, R_BB = 6.0, 10.0, 18.0, 6.0   # side profile corner radii
ZS = 91.0                          # height of the decorative horizontal groove (~9.5 mm below the display recess)

# --- Display: HAMTYSAN 10.1" HDMI touchscreen (model HCIK101V.CC, 1024 x 600, used in landscape) ---
# Seller/manufacturer data: module 235 x 143 x 7.3 mm (glass + LCD, same thickness at the edge), active area 222.72 x 125.28.
# No rear cover: steel back surface + driver board. HDMI (full size) and micro USB (power + touch) are on the edge of the
# board and face outward from one SIDE edge of the display. The board position is not in the drawing -> wide clear zone on the PORT_SIDE edge.
PANEL_W, PANEL_H = 235.0, 143.0    # module (landscape: width x height)  <- measure when the display arrives
PANEL_T = 20.0                     # module front -> rearmost point of the rear board/components (conservative)
GLASS_T = 7.3                      # module thickness (the edge held in the channel)  <- measure
GLASS_FIT = 0.3                    # channel clearance (if it rattles, add a 0.5 mm felt strip to the lip)
BODY_IN = 6.0                      # minimum distance from the top/bottom edge to the rear board/components (assumption)
BODY_T = GLASS_T                   # flat rear face of the module
VIEW_W, VIEW_H = 228.0, 131.0      # front window: active area 222.72 x 125.28 + ~2.7 mm offset allowance on each side
SCREEN_ZC = 180.0                  # display centre height
REC_D = 6.0                        # display recess depth (45 degree slope)
REC_M = 3.0                        # flat margin between the window and the slope
PANEL_LIP = 3.5                    # how far the lip holding the module from behind overlaps inward from the edge (< BODY_IN - 2)
PORT_SIDE = -1                     # side edge with the connectors: -1 left (Pi side), +1 right
PORT_CORNER = 10.0                 # on that edge, stops/lip at the corners only: the middle 123 mm is the connector zone
PORT_REACH = 14.5                  # how far 90 degree plugs protrude outward from that edge (15.9 mm available to the side wall)
CL = 0.5                           # general clearance
assert PANEL_LIP < BODY_IN - 2.0
assert PANEL_W / 2 + PORT_REACH < W / 2 - 1.6

# --- USB hub: TP-Link UH700 (165 x 65.5 x 17.5, 7 ports on the front long edge, Micro-B + DC at the rear) ---
HUB_W, HUB_D, HUB_H = 165.0, 65.5, 17.5  # front face width, depth, height
HUB_X = 40.0                             # "floppy slot" centre (X)
HUB_Z0 = 40.0                            # underside of the hub (top of the floor ribs)
HUB_ZC = HUB_Z0 + HUB_H / 2              # port row centre (assumed at mid-height of the hub)

# --- Name on the front face (engraved) ---
NAME_TEXT = "Erkan"                # set to "" for no text
NAME_CAP_H = 13.0                  # capital letter height (mm)
NAME_X, NAME_Z = -95.0, HUB_ZC       # text centre (left side, level with the floppy slot)
NAME_DEPTH = 0.6                   # engraving depth
NAME_FONT = "DejaVu Serif"         # font shipped with matplotlib

# --- Raspberry Pi 5 sled ---
PI_X = -98.0                       # Pi centre X (in the left half; GPIO faces the left side wall)
PI_STANDOFF = 5.0
PI_SCREW_D = 2.2                   # for M2.5 self-tapping screws

# --- TP-Link TL-SG108 V4 sled (158 x 101 x 25, 8 ports + power at the rear) ---
SW_W, SW_D, SW_H = 158.0, 101.0, 25.0
SW_X = 29.0                        # switch centre X (spans both halves)

# --- Pi sled front extension: PCIe/HAT mount (65x56 board, 58x49 holes) ---
SLED_Y0 = 40.0                     # front end of the sled
HAT_HOLES_Y = (47.5, 105.5)

# --- I/O panel (left side): from io_board/panel_geom.json ---
IO_YC, IO_ZC = 120.0, 138.0        # position of the board centre on the side wall
IO_OVER = 7.0                      # how far the panel overlaps beyond the window
IO_PT = 2.0                        # panel thickness (protrudes outward from the side surface)
IO_GAP = 2.5                       # board front face - panel inner face (SMD parts <= 1.45 mm)
IO_TXT_H = 2.8                     # label capital letter height (shrunk down to 2.2 if necessary)
IO_EXTRA = {"J8": 1.0}             # extra cutout allowance for the cable socket (mm, on every side)
IO_LABELS = {"J1": "GPIO 40", "J7": "UART0", "J9": "1-Wire", "J16": "I2C", "J17": "SPI0",
             "J18": "SPI1/I2S", "J19": "UART2", "J20": "SWD", "J21": "1W/PWM"}   # short name on the panel

# --- case fan: Noctua NF-A6x15 5V PWM (60 x 60 x 15, hole spacing 50) ---
FAN_S, FAN_T, FAN_PITCH = 60.0, 15.0, 50.0
FAN_X, FAN_Z = -80.0, 195.0

# --- Fasteners ---
INSERT_D = 4.0     # M3 heat-set insert hole (use 2.8 for a self-tapping M3)
INSERT_L = 8.0
CLR_D = 3.4        # M3 clearance hole
HEAD_D = 6.5       # M3 screw head counterbore

SEG = 48
OUT_STL2 = "stl_parts"               # all parts in print orientation
OUT_PREV = "preview"


# =====================================================================
#  Helper functions
# =====================================================================
def box(x0, x1, y0, y1, z0, z1):
    return M.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def rrect(w, h, r, cx=0.0, cy=0.0, seg=SEG):
    r = max(0.0, min(r, w / 2 - 1e-3, h / 2 - 1e-3))
    if r < 0.05:
        return CS.square([w, h], True).translate([cx, cy])
    c = CS.circle(r, seg)
    pts = [(-w / 2 + r, -h / 2 + r), (w / 2 - r, -h / 2 + r),
           (w / 2 - r, h / 2 - r), (-w / 2 + r, h / 2 - r)]
    return CS.batch_hull([c.translate([cx + px, cy + py]) for px, py in pts])


def poly(pts):
    """Polygon cross-section regardless of winding direction."""
    return CS([np.array(pts, dtype=float)], FillRule.NonZero)


def prism_x(cs_yz, x0, x1):          # (Y,Z) cross-section along X
    return M.extrude(cs_yz, x1 - x0).transform([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]])


def prism_y(cs_xz, y0, y1):          # (X,Z) cross-section along Y
    return M.extrude(cs_xz, y1 - y0).transform([[1, 0, 0, 0], [0, 0, -1, y1], [0, 1, 0, 0]])


def prism_z(cs_xy, z0, z1):          # (X,Y) cross-section along Z
    return M.extrude(cs_xy, z1 - z0).translate([0, 0, z0])


def cyl(axis, c, a0, a1, r, seg=32):
    m = M.cylinder(a1 - a0, r, r, seg)
    if axis == "z":
        return m.translate([c[0], c[1], a0])
    if axis == "y":
        return m.rotate([-90, 0, 0]).translate([c[0], a0, c[1]])
    return m.rotate([0, 90, 0]).translate([a0, c[0], c[1]])


def union(parts):
    parts = [p for p in parts if p is not None and not p.is_empty()]
    if not parts:
        return M()
    out = parts[0]
    for p in parts[1:]:
        out = out + p
    return out


def slab_x(x0, x1):
    return box(x0, x1, -50, D + 50, -50, H + 50)


def slab_y(y0, y1):
    return box(-W, W, y0, y1, -50, H + 50)


def slab_z(z0, z1):
    return box(-W, W, -50, D + 50, z0, z1)


def wedge_block(x0, x1, ya, yb, za, zb, wall, side):
    """Block attached to a wall + a 45 degree support wedge for printing.
    wall: the wall the block is attached to ('front','back','floor','top'),
    side: +1 right part (wedge toward +X), -1 left part (wedge toward -X)."""
    blk = box(x0, x1, ya, yb, za, zb)
    if wall in ("front", "back"):
        p = yb - ya
        y = ya if wall == "front" else yb - 0.01
        strip = box(x0 - (p if side < 0 else 0), x1 + (p if side > 0 else 0), y, y + 0.01, za, zb)
    else:
        p = zb - za
        z = za if wall == "floor" else zb - 0.01
        strip = box(x0 - (p if side < 0 else 0), x1 + (p if side > 0 else 0), ya, yb, z, z + 0.01)
    return M.batch_hull([blk, strip])


# =====================================================================
#  Main case geometry
# =====================================================================
def side_profile():
    cs = [CS.circle(R_FB, 64).translate([R_FB, R_FB]),
          CS.circle(R_FT, 64).translate([R_FT, H - R_FT]),
          CS.circle(R_BT, 64).translate([D - R_BT, H - R_BT]),
          CS.circle(R_BB, 64).translate([D - R_BB, R_BB])]
    return CS.batch_hull(cs)


PROF = side_profile()


def outer_body():
    return M.batch_hull([prism_x(PROF.offset(-CH), -W / 2, W / 2),
                         prism_x(PROF, -W / 2 + CH, W / 2 - CH)])


def inner(t):
    k = max(t, CH + 0.41421 * t)     # if the chamfer plane only cuts the offset corner
    return M.batch_hull([prism_x(PROF.offset(-k), -W / 2 + t, W / 2 - t),
                         prism_x(PROF.offset(-t), -W / 2 + k, W / 2 - k)])


BX = VIEW_W / 2 + REC_M
BZ = VIEW_H / 2 + REC_M
RB = 5.0


def recess(t=0.0, front=-5.0):
    e = REC_D - front
    o1, o2 = 1.41421 * t, 0.41421 * t
    a = prism_y(rrect(2 * (BX + e + o1), 2 * (BZ + e + o1), RB + e + o1, 0, SCREEN_ZC), front - 0.01, front)
    b = prism_y(rrect(2 * (BX + o2), 2 * (BZ + o2), RB + o2, 0, SCREEN_ZC), REC_D + t, REC_D + t + 0.01)
    return M.batch_hull([a, b])


# Folding carry handle (v15): a shallow tray on top; when folded the U-shaped handle lies recessed in the tray, when raised it
# stands upright above the centre of gravity (Y ~87). Hinge axis along X (Y HANDLE_PY, Z HANDLE_PZ); M3 x 16 into the heat-set inserts at both ends of the tray.
# The X ends of the tray are vertical on the inside (the knuckle bears against them) and flare at 45 degrees on the outside: support-free because the case is printed with X vertical.
PK_Y0, PK_Y1 = 79.0, 161.0        # tray (void) Y range: 11 mm finger clearance behind the handle
PK_DEPTH = 13.5                   # tray depth (top face of the floor at H - 13.5)
PK_XV = 64.0                      # half-width of the tray void (vertical end faces)
PK_XB = PK_XV + 8.0               # outer half-width of the end wall at floor level (flares upward at 45 degrees)
HANDLE_PY, HANDLE_PZ = 87.0, H - 6.5    # hinge axis
HANDLE_T, HANDLE_AW, HANDLE_L, HANDLE_BW = 12.0, 8.0, 55.0, 16.0   # handle thickness (Z when folded), arm thickness (X), arm length, grip bar width
HANDLE_GAP = 0.4                     # arm - tray end clearance
HANDLE_X1 = PK_XV - HANDLE_GAP          # outer face of the arm
HANDLE_X0 = HANDLE_X1 - HANDLE_AW          # inner face of the arm (grip span 2 x HANDLE_X0)
HANDLE_BUSH = (6.0, 3.4, HANDLE_AW + 0.6)   # printed bushing: outer diameter, inner diameter, length (arm + 0.6 axial clearance)


def _pk_layer(z, y0, y1, t=0.0, r=4.0):
    """thin layer at height z; X end sloped at 45 degrees (support-free because X is vertical when printing)."""
    xh = PK_XB + (z - (H - PK_DEPTH)) + 1.41421 * t
    return prism_z(rrect(2 * xh, (y1 - y0) + 2 * t, min(r + t, (y1 - y0) / 2 + t - 0.01), 0, (y0 + y1) / 2), z, z + 0.01)


def pocket(t=0.0):
    """outer envelope of the tray (void + end walls): the inner cavity stays a distance t away from it."""
    return M.batch_hull([_pk_layer(H - PK_DEPTH - t, PK_Y0, PK_Y1, t), _pk_layer(H + 5.0, PK_Y0, PK_Y1, t)])


def pocket_void():
    """the actual void of the tray: box with vertical ends + 1 mm chamfer on the top edge."""
    yc, w = (PK_Y0 + PK_Y1) / 2, PK_Y1 - PK_Y0
    tray = prism_z(rrect(2 * PK_XV, w, 2.0, 0, yc), H - PK_DEPTH, H - 1.0 + 0.01)     # corner R2: clear while the knuckle rotates
    cham = M.batch_hull([prism_z(rrect(2 * PK_XV, w, 2.0, 0, yc), H - 1.0, H - 0.99),
                         prism_z(rrect(2 * PK_XV + 4, w + 4, 4.0, 0, yc), H + 1.0, H + 1.01)])
    return tray + cham


def cavity(t):
    return inner(t) - recess(t) - pocket(t)


print("computing case...")
O = outer_body()
R0 = recess(0)
P0 = pocket_void()
CAV = cavity(T)
SHELL = O - R0 - P0 - CAV
# v15: the top wall is 2.8 mm around the handle tray (verification/handle_fem.py). X ends at 45 degrees (X is vertical when printing).
TOP_T, TOP_ZONE = 2.8, (110.0, 50.0, 175.0)
TOP_SLAB = M.batch_hull([box(-TOP_ZONE[0], TOP_ZONE[0], TOP_ZONE[1], TOP_ZONE[2], H - TOP_T, H + 1),
                         box(-TOP_ZONE[0] - (TOP_T - T), TOP_ZONE[0] + (TOP_T - T), TOP_ZONE[1], TOP_ZONE[2], H - T, H + 1)]) ^ O
SHELL = SHELL + (TOP_SLAB - P0)

# display window
VIEW = prism_y(rrect(VIEW_W, VIEW_H, 2, 0, SCREEN_ZC), -10, REC_D + T + 1)

# decorative grooves (one of them hides the split line)
def vgroove(slab_fn, c, extra=None):
    """Groove with a 45 degree V section (0.2 mm steps): needs no bridge even on the face that lies on the bed."""
    parts = []
    n = int(round(GROOVE_D / 0.2))
    for i in range(n):
        hw = GROOVE_D - 0.2 * i                       # half-width: GROOVE_D at the surface, 0.2 at the bottom
        reg = (O - inner(0.2 * (i + 1))) ^ slab_fn(c - hw, c + hw)
        parts.append(reg if extra is None else reg ^ extra)
    return union(parts)


GROOVES = union([
    vgroove(slab_z, ZS),                                                        # decorative horizontal line
    vgroove(slab_y, 40.0),                                                      # "front frame" dividing line
    vgroove(slab_z, 12.0, box(-(W / 2 - CH - 1), W / 2 - CH - 1, -1, 1.5, -10, H + 10)),   # front lower line
])

# floppy slot (hub ports) and badge
SLOT_W, SLOT_H = HUB_W - 4.0, 14.0
SLOT = union([
    prism_y(rrect(SLOT_W + 10, SLOT_H + 10, 3, HUB_X, HUB_ZC), -1, T / 2),
    prism_y(rrect(SLOT_W, SLOT_H, 2, HUB_X, HUB_ZC), -1, T + 1),
])
def text_cs(txt, cap_h, cx, cy, font=None):
    """Returns the text as a cross-section in the (X,Z) plane; centre (cx, cy)."""
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    fp = FontProperties(family=font or NAME_FONT, weight="bold")

    def raw(t):
        polys = [np.asarray(p, float) for p in TextPath((0, 0), t, size=10, prop=fp).to_polygons() if len(p) >= 3]
        return CS(polys, FillRule.EvenOdd)

    e = raw("E").bounds()                       # scale for the capital letter height
    k = cap_h / (e[3] - e[1])
    cs = raw(txt).scale([k, k])
    b = cs.bounds()
    return cs.translate([cx - (b[0] + b[2]) / 2, cy - (b[1] + b[3]) / 2])


if NAME_TEXT:
    BADGE = prism_y(text_cs(NAME_TEXT, NAME_CAP_H, NAME_X, NAME_Z), -1, NAME_DEPTH)
else:
    BADGE = prism_y(rrect(22, 22, 4, -98, 30), -1, 0.8)

# rear I/O bays
BAY_Z = 37.0        # tallest part inside (the switch) is 31.5 mm
# the switch bay cuts through both halves: in each part one end of the bay stays open at the split line,
# the other end is at the bottom when printing -> no bridge needed
BAY_SW = box(SW_X - 82.0, SW_X + 82.0, D - R_BB - 1, D + 1, T - 0.3, BAY_Z)   # sled base +-81.5
# Pi bay (left): the corners of the edge that ends up on top when printing (+X) are chamfered at 45 degrees
# v14: +X edge widened by 2 mm (PI_X+40): 90 degree plugs fitted to the Pi's side ports pass through together with the sled
BAY_PI = prism_y(poly([(PI_X + 32, T - 0.3), (PI_X - 30.5, T - 0.3), (PI_X - 30.5, BAY_Z), (PI_X + 32, BAY_Z),
                       (PI_X + 40, BAY_Z - 8), (PI_X + 40, T + 8)]), D - R_BB - 1, D + 1)
# v15.2: so that the USB-C angle adapter / angled plug head (protrudes ~10-12 mm from the port, +-6 mm below/above the plug axis)
# passes through together with the sled, the +X edge was opened up to PI_X+42 (edge of the sled's rear panel) at plug height.
# This edge ends up on top when printing: 45 degree side faces + 12 mm flat ceiling (short bridge). A 3 mm wall remains to the switch bay.
USBC_ZC = T + 3.0 + PI_STANDOFF + 3.2          # Pi USB-C port axis (board_z + 3.2)
BAY_PI = BAY_PI + prism_y(poly([(PI_X + 30, T - 0.3), (PI_X + 42 - (USBC_ZC - 6 - (T - 0.3)), T - 0.3), (PI_X + 42, USBC_ZC - 6),
                                (PI_X + 42, USBC_ZC + 6), (PI_X + 38, USBC_ZC + 10), (PI_X + 30, USBC_ZC + 10)]), D - R_BB - 1, D + 1)
# right rear corner slot for the switch's power plug (open at the floor: the cable is seated into the slot from below). When printing, the top side (-X)
# is a 45 degree roof -> no bridge. If the switch's DC inlet is on the right, the cable comes here from the right of the switch sled.
SW_DC_SLOT = prism_y(poly([(128.0, -1.0), (121.0, -1.0), (114.5, 5.5), (121.0, 12.0), (128.0, 12.0)]), D - 10.0, D + 1)

EMB_W = 0.3               # embed allowance into the wall
# --- I/O panel: window in the left side wall + 4 insert bosses on the inside; the panel is screwed on from outside ---
import json as _json
_IOG = _json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "io_board", "panel_geom.json")))
IO_BW, IO_BH = _IOG["board_w"], _IOG["board_h"]
XO = -W / 2               # left outer face


def io_yz(bx, by):
    """board coordinate (KiCad, seen from outside) -> (Y, Z) on the side wall"""
    return IO_YC + IO_BW / 2 - bx, IO_ZC + IO_BH / 2 - by


IO_WIN_W, IO_WIN_H = IO_BW + 2.0, IO_BH + 2.0                     # the board passes through the window
IO_PL_W, IO_PL_H = IO_WIN_W + 2 * IO_OVER, IO_WIN_H + 2 * IO_OVER
IO_CUT = prism_x(rrect(IO_WIN_W, IO_WIN_H, 2.0, IO_YC, IO_ZC), XO - 1, XO + T + 1)
IO_SCREWS = [(IO_YC + sy * (IO_PL_W / 2 - 3.5), IO_ZC + sz * (IO_PL_H / 2 - 3.5)) for sy in (-1, 1) for sz in (-1, 1)]
IO_BOSSES = union([cyl("x", (y, z), XO + T - EMB_W, XO + T + 8.0, 4.0) for y, z in IO_SCREWS]) - \
    prism_x(rrect(IO_WIN_W, IO_WIN_H, 2.0, IO_YC, IO_ZC), XO - 5, XO + 20)
IO_BOSS_HOLES = union([cyl("x", (y, z), XO - 1, XO + INSERT_L + 0.5, INSERT_D / 2) for y, z in IO_SCREWS])

# --- power button hole (12 mm panel button, rear left; for the Pi 5's external power button connection) ---
PWR_X, PWR_Z, PWR_D = -100.0, 66.0, 12.2
PWR_HOLE = prism_y(CS.batch_hull([CS.circle(PWR_D / 2, 64).translate([PWR_X, PWR_Z]),
                                  CS.circle(0.3, 12).translate([PWR_X + PWR_D / 2 * 1.414 - 0.3, PWR_Z])]),
                   D - T - 1, D + 1)        # teardrop shape: so the top side is not a bridge when printing

# ventilation: front-lower intakes (floor + sides), under the sleds; exhaust = rear fan + handle recess
# All floor slots are long in X: when the case is printed lying on its side the slots stand vertical, so there is no bridge.
vents = []


def floor_rows(ys, segs):
    for y in ys:
        for x0, x1 in segs:
            vents.append(prism_z(rrect(x1 - x0, 3, 1.5, (x0 + x1) / 2, y), -1, T + 1))


# slots are at most ~30 mm long: so the 3 mm bars between them are not long thin columns when printing
HUB_SEGS = [(14, 42), (48, 76), (82, 110), (114, 128)]
HUB_SEGS_F = [(14, 42), (48, 64)]                   # X>64: above the right front foot pod (v13) -> these slots were moved forward
floor_rows([44, 50, 56], HUB_SEGS_F)                                    # under the hub (between the ribs)
floor_rows([14, 20, 26, 32], HUB_SEGS_F)                                # under the hub, front section (replacing the area covered by the foot pod)
floor_rows(np.arange(44, 87, 6), [(-64, -44), (-40, -22)])              # between the Pi sled and the seam
floor_rows([74, 80, 86], HUB_SEGS)                                      # behind the hub
floor_rows(np.arange(60, 109, 6), [(-122, -105), (-103, -88), (-86, -74)])   # under the front (HAT) section of the Pi sled
# No slots are cut under the rear section of the sleds: because the rear bays (BAY_*) cut through the rear wall,
# the rear strip of the floor is joined to the case only by the unslotted floor (so it is not a thin free plate when printing).
for z in np.arange(18, 85, 6):                     # side walls, front-lower (air intake)
    for xs_ in (-W / 2 - 1, W / 2 - T - 1):
        vents.append(prism_x(rrect(26, 3, 1.5, 22.0, z), xs_, xs_ + T + 2))
for y in np.arange(PK_Y0 + 5, PK_Y1 - 4, 6):        # floor of the handle tray (hot air exhaust)
    for x0, x1 in [(-48, -34), (-30, -20), (20, 30), (34, 48)]:
        vents.append(prism_z(rrect(x1 - x0, 3, 1.5, (x0 + x1) / 2, y), H - PK_DEPTH - T - 1, H - PK_DEPTH + 1))
# fan grille (rear wall, horizontal slots) + 4 fan screws
FAN_TIES = (-10.0, 10.0)                           # vertical ties: bars are unsupported for at most ~18 mm
for dz in np.arange(-25.5, 25.6, 6.5):             # 4 mm slot / 2.5 mm bar
    half = (28.0 ** 2 - dz ** 2) ** 0.5 - 2.0
    if half <= 4:
        continue
    edges = [-half] + [e for t in FAN_TIES if -half + 4 < t < half - 4 for e in (t - 1.25, t + 1.25)] + [half]
    for a, b in zip(edges[0::2], edges[1::2]):
        if b - a > 3:
            vents.append(prism_y(rrect(b - a, 4, 2.0, FAN_X + (a + b) / 2, FAN_Z + dz), D - T - 1, D + 1))
for sx in (-1, 1):
    for sz in (-1, 1):
        vents.append(cyl("y", (FAN_X + sx * FAN_PITCH / 2, FAN_Z + sz * FAN_PITCH / 2), D - T - 1, D + 1, 1.8))
VENTS = union(vents)

SHELL = SHELL - VIEW - GROOVES - SLOT - BADGE - BAY_PI - VENTS

# =====================================================================
#  Internal details
# =====================================================================
print("internal details...")
# --- display channel (the module slides in from the side; U section on 4 edges, corners only on the connector edge) ---
# front: inner face of the front wall (PF) + a strip filling in behind the sloped recess wall -> a flat seating
#     surface along the glass edge; rear: a lip PANEL_LIP wide (presses on the glass only, does not touch the module body).
PF = REC_D + T                      # front seating plane (inner face of the recess floor)
PY0 = PF + 0.1                      # glass front face
PG1 = PY0 + GLASS_T + GLASS_FIT     # front face of the lip (glass rear face + clearance)
PG2 = PG1 + 2.4                     # rear face of the lip
PY1 = PY0 + PANEL_T                 # rearmost point of the display (rear standoffs)
PZ0 = SCREEN_ZC - PANEL_H / 2 - CL
PZ1 = SCREEN_ZC + PANEL_H / 2 + CL
PX1 = PANEL_W / 2 + CL
XI = W / 2 - T + 0.5
SH = 2.4                            # bottom/top shelf thickness
STRIP = 2.0                         # front strip thickness (Y)
def _side_rails(sd, full):
    """sd=+1 right, -1 left edge. full=False: connector edge -> stop and rear lip at the corners only."""
    zr = [(PZ0 - SH, PZ1 + SH)] if full else [(PZ0 - SH, PZ0 + PORT_CORNER), (PZ1 - PORT_CORNER, PZ1 + SH)]
    out = []
    for z0, z1 in zr:
        xa, xb = sorted((sd * (PX1 - CL - PANEL_LIP), sd * XI))
        out.append(box(xa, xb, PG1, PG2, z0, z1))                                   # rear lip
    xa, xb = sorted((sd * (BX - 1.0), sd * XI))
    out.append(box(xa, xb, PF - STRIP, PF, PZ0 - SH, PZ1 + SH))                     # front strip (seats the glass/module toward the front)
    xa, xb = sorted((sd * PX1, sd * XI))
    for z0, z1 in ([(SCREEN_ZC - 20, SCREEN_ZC + 20)] if full else zr):
        out.append(box(xa, xb, PF - STRIP, PG2, z0, z1))                            # edge stop
    return out


SCREEN_RAILS = union([
    # bottom and top edge: shelf + front strip + rear lip
    box(-XI, XI, T - 0.5, PG2, PZ0 - SH, PZ0),
    box(-XI, XI, PF - STRIP, PF, PZ0 - SH, SCREEN_ZC - BZ + 1.0),
    box(-XI, XI, PG1, PG2, PZ0 - SH, PZ0 + CL + PANEL_LIP),
    box(-XI, XI, T - 0.5, PG2, PZ1, PZ1 + SH),
    box(-XI, XI, PF - STRIP, PF, SCREEN_ZC + BZ - 1.0, PZ1 + SH),
    box(-XI, XI, PG1, PG2, PZ1 - CL - PANEL_LIP, PZ1 + SH),
] + _side_rails(+1, PORT_SIDE != +1) + _side_rails(-1, PORT_SIDE != -1))

# --- vertical split (X=0) overlap tongue: extends from the right part to the left ---
FIT = 0.25                       # overlap tongue clearance
EMB = 0.3                        # embed allowance into the wall (so no coincident faces remain)


def cav2d_x(t):
    """Inner cavity cross-section (Y,Z) near X=0 - the case offset inward by t."""
    zc = SCREEN_ZC
    e0 = BZ + REC_D + 5 + 1.41421 * t
    e1 = BZ + 0.41421 * t
    rec = poly([(-5, zc - e0), (REC_D + t, zc - e1), (REC_D + t, zc + e1), (-5, zc + e0)])
    pk = poly([(PK_Y0 - t, H - PK_DEPTH - t), (PK_Y1 + t, H - PK_DEPTH - t),
               (PK_Y1 + t, H + 10), (PK_Y0 - t, H + 10)])
    slab = poly([(TOP_ZONE[1] - t + T, H - t - (TOP_T - T)), (TOP_ZONE[2] + t - T, H - t - (TOP_T - T)),
                 (TOP_ZONE[2] + t - T, H + 10), (TOP_ZONE[1] - t + T, H + 10)])        # thick top wall
    return PROF.offset(-t) - rec - pk - slab


def cav2d_z(t):
    """Inner cavity cross-section (X,Y) near ZS."""
    k = max(t, CH + 0.41421 * t)
    return CS.batch_hull([CS.square([W - 2 * t, D - 2 * k]).translate([-(W / 2 - t), k]),
                          CS.square([W - 2 * k, D - 2 * t]).translate([-(W / 2 - k), t])])


XTAB = prism_x(cav2d_x(T + FIT) - cav2d_x(T + TAB_T), -15, 0.5) + \
       prism_x(cav2d_x(T - EMB) - cav2d_x(T + TAB_T), 0.5, XIN)
STEP = 0.2
for k in range(1, int(round(TAB_T / STEP)) - 1):   # 45 degree support (0.2 mm steps)
    XTAB = XTAB + prism_x(cav2d_x(T - EMB) - cav2d_x(T + TAB_T - k * STEP), XIN + (k - 1) * STEP, XIN + k * STEP)
XTAB = XTAB - box(-30, 30, T - 1, PY1 + 4, PZ0 - SH - 4, PZ1 + 10)     # except the display zone
XTAB = XTAB - box(-16, XIN + 3, 86, D + 1, -1, 10)                      # the switch sled passes along the floor
XTAB = XTAB - box(-16, XIN + 3, -1, 6, HUB_Z0 - 3, HUB_Z0 + HUB_H + 3)    # the hub rests against the front wall

XBOLTS_FLOOR = [18.0, 45.0, 80.0]   # between the hub ribs and the switch sled
XBOLTS_BACK = [72.0, 130.0, 250.0]
XBOLT_TOP_Y = (PK_Y0 + PK_Y1) / 2
XZT = H - PK_DEPTH - T          # underside of the tray floor (the screw is fitted from the tray)
XB_E = 0.05                     # the bolt blocks are embedded this far into the overlap tongue
xblocks, xholes_ins, xholes_clr = [], [], []
for y in XBOLTS_FLOOR:
    xblocks.append(box(-15, 0, y - 5, y + 5, T + FIT + XB_E, T + 10) +             # XB_E: embedded into the tongue, no shared face remains
                   M.batch_hull([box(0, 0.01, y - 5, y + 5, T + FIT + XB_E, T + 10),
                                 box(0, 10 + EMB, y - 5, y + 5, T - EMB, T - EMB + 0.01)]))
    xholes_ins.append(cyl("z", (-7.5, y), T - 0.1, T + INSERT_L + 1, INSERT_D / 2))
    xholes_clr.append(cyl("z", (-7.5, y), -10, T + 0.5, CLR_D / 2))
for z in XBOLTS_BACK:
    xblocks.append(box(-15, 0, D - T - 10, D - T - FIT - XB_E, z - 5, z + 5) +
                   M.batch_hull([box(0, 0.01, D - T - 10, D - T - FIT - XB_E, z - 5, z + 5),
                                 box(0, 10 + EMB, D - T + EMB - 0.01, D - T + EMB, z - 5, z + 5)]))
    xholes_ins.append(cyl("y", (-7.5, z), D - T - INSERT_L - 1, D - T + 0.1, INSERT_D / 2))
    xholes_clr.append(cyl("y", (-7.5, z), D - T - 0.5, D + 5, CLR_D / 2))
xblocks.append(box(-15, 0, XBOLT_TOP_Y - 5, XBOLT_TOP_Y + 5, XZT - 10, XZT - FIT - XB_E) +
               M.batch_hull([box(0, 0.01, XBOLT_TOP_Y - 5, XBOLT_TOP_Y + 5, XZT - 10, XZT - FIT - XB_E),
                             box(0, 10 + EMB, XBOLT_TOP_Y - 5, XBOLT_TOP_Y + 5, XZT + EMB - 0.01, XZT + EMB)]))
xholes_ins.append(cyl("z", (-7.5, XBOLT_TOP_Y), XZT - INSERT_L - 1, XZT + 0.1, INSERT_D / 2))
xholes_clr.append(cyl("z", (-7.5, XBOLT_TOP_Y), XZT - 0.5, H + 5, CLR_D / 2))
XBLOCKS = union(xblocks)
XHOLES_INS = union(xholes_ins)
XHOLES_CLR = union(xholes_clr)

# --- sled screw rail (inside the rear wall, above the I/O bays) ---
RIDGES = union([
    box(-W / 2 + T - 0.5, -16, D - T - 8, D - T + 0.5, BAY_Z + 1, BAY_Z + 11),
    box(16, W / 2 - T + 0.5, D - T - 8, D - T + 0.5, BAY_Z + 1, BAY_Z + 11),
])
FLANGE_SCREW_Z = BAY_Z + 6
SW_SCREWS_X = [SW_X - 66, SW_X + 66]
PI_SCREWS_X = [PI_X - 28, PI_X + 36]
SLED_SCREWS_X = SW_SCREWS_X + PI_SCREWS_X
RIDGE_HOLES = union([cyl("y", (x, FLANGE_SCREW_Z), D - T - 7, D + 1, INSERT_D / 2) for x in SLED_SCREWS_X])

# --- feet (two runners/rails) ---
def runner(y0, y1):
    return M.batch_hull([box(-W / 2 + 12, W / 2 - 12, y0, y1, -4, 0.5),
                         box(-W / 2 + 8, W / 2 - 8, y0, y1, -0.01, 0.5)])


def foot(x0, x1, y0, y1):
    return M.batch_hull([box(x0, x1, y0, y1, -4, 0.5), box(x0 - 4, x1 + 4, y0, y1, -0.01, 0.5)])


# --- feet (v13): an identically shaped rounded foot pod at all four corners; the front ones carry 2 folding legs ---
# The folding legs raise the front of the case -> the display tilts back: all closed 0, short leg 6, long leg 12 degrees.
# The foot pods are printed separately (upside down: the face that seats on the case is on the bed) and sit flush on the floor. The insert
# pads stay hidden in the pod's top pocket. Because the case is printed lying on its side (right half: +X on the bed, left half: -X on the bed)
# the X face of the pads that faces the bed flares at 45 degrees (no support needed); the pod pocket covers this slope too.
FOOT_H = 16.0                       # from the desk to the underside of the floor
PAD_H = 7.0                         # insert pads that the rear foot pods screw into (hidden in the pod pocket)
PAD_HF = 5.3                        # front foot pod pads are shorter: leaves material for the leg pocket above (the insert hole goes 1 mm into the floor)
PAD_W = 8.0                         # pad cross-section (insert O4 -> 2 mm of material)
POD_R, POD_C = 6.0, 1.5             # foot pod corner radius (seen from above), bottom edge chamfer
POD_Y = ((6.0, 58.0), (142.0, 194.0))   # front and rear foot pod (Y): from where the case's front/rear bottom radius ends
POD_CL = 0.3                        # pad pocket clearance

# front foot pod (hinged) X layout; the right pod is defined below, the left pod is its mirror in X
HB_KN, HB_LW, HB_LC, HB_SZ = 4.0, 13.0, 0.3, 10.0  # knuckle, leg width, side clearance, screw zone
HB_K1 = 5.0                                          # outer end knuckle (the head of the pin screw is here)
HB_XOUT = W / 2 - 11.0                               # outer face of the foot pod (the floor chamfer starts at 132)
HB_Y0, HB_Y1 = POD_Y[0]
HB_Z0 = -FOOT_H
PIN_Y, PIN_Z = 14.0, -11.2                           # pin (M3 x 45 screw) axis
LEG_TL, LEG_R = 8.0, 4.0                             # leg thickness (in the plane of rotation) = knuckle diameter, knuckle radius
LEG_TW, LEG_TAIL = 2.0, 5.5                          # heel half-thickness and length: bears against the stop in the open position
LEG_CL = 0.35                                        # pocket clearance
# (name, length, beta): beta = backward lean relative to the case; 4 degrees less than the target tilt -> the leg leans 4 degrees forward
# relative to the desk, the weight presses it against the stop (it does not close by itself). The lengths were solved to give tilts of 6.0 / 12.0.
LEGS = (("long", 41.90, 8.0), ("short", 23.48, 2.0))
HB_SCREW_Y = (22.0, 37.0)                            # front foot pod screws: clear of the pin and of the floor slots (Y>42)
RP_SCREWS = (("zm", 150.0), ("zi", 186.0))           # rear foot pod: 2 screws, diagonal


def hb_x_layout():                  # X ranges for the right foot pod (from outside inward)
    x = HB_XOUT
    k1 = (x - HB_K1, x); x -= HB_K1
    s1 = (x - HB_LW - 2 * HB_LC, x); x -= HB_LW + 2 * HB_LC
    zm = (x - HB_SZ, x); x -= HB_SZ
    s2 = (x - HB_LW - 2 * HB_LC, x); x -= HB_LW + 2 * HB_LC
    k3 = (x - HB_KN, x); x -= HB_KN
    zi = (x - HB_SZ, x); x -= HB_SZ
    return dict(k1=k1, s1=s1, zm=zm, s2=s2, k3=k3, zi=zi, x0=x, x1=HB_XOUT)


HBX = hb_x_layout()
PAD_X = {"zm": (HBX["zm"][0] + HBX["zm"][1]) / 2,                       # pad centres (right side)
         "zi": HBX["zi"][0] + 1.6 + POD_CL + PAD_W / 2}                  # leave 1.6 mm of material on the inner face


def pod_base(x0, x1, y0, y1):       # rounded-corner foot pod with a chamfered bottom edge; its top face sits flush on the floor
    w, d, cx, cy, c = x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2, POD_C
    return M.batch_hull([prism_z(rrect(w - 2 * c, d - 2 * c, POD_R - c, cx, cy), -FOOT_H, -FOOT_H + 0.01),
                         prism_z(rrect(w, d, POD_R, cx, cy), -FOOT_H + c, 0.0)])


def pad_shape(xc, y, side, g=0.0, top=0.5, h=PAD_H):
    # insert pad hanging down from the case; side=+1 right half (+X face at 45 degrees), -1 its mirror. g>0: the pocket in the foot pod
    x0, x1 = xc - PAD_W / 2, xc + PAD_W / 2
    y0, y1 = y - PAD_W / 2 - g, y + PAD_W / 2 + g
    zb = -h - g
    if side > 0:
        a = box(x0 - g, x1 + 0.414 * g, y0, y1, zb, zb + 0.01)
        b = box(x0 - g, x1 + h + 1.414 * g, y0, y1, -0.01, top)
    else:
        a = box(x0 - 0.414 * g, x1 + g, y0, y1, zb, zb + 0.01)
        b = box(x0 - h - 1.414 * g, x1 + g, y0, y1, -0.01, top)
    return M.batch_hull([a, b])


def leg_profile(Lg, grow=0.0, parts=("barrel", "plate", "tail")):
    # leg cross-section (u: along the leg, v: perpendicular), pin at the origin, u=+Y when folded
    out = []
    if "barrel" in parts:
        out.append(CS.circle(LEG_R + grow, 48))
    if "plate" in parts:
        out.append(CS.square([Lg - LEG_TL / 2, LEG_TL + 2 * grow]).translate([0, -LEG_R - grow]))
        out.append(CS.circle(LEG_TL / 2 + grow, 40).translate([Lg - LEG_TL / 2, -LEG_R + LEG_TL / 2]))
    if "tail" in parts:
        out.append(CS.square([LEG_TAIL - LEG_TW, 2 * LEG_TW + 2 * grow]).translate([-(LEG_TAIL - LEG_TW), -LEG_TW - grow]))
        out.append(CS.circle(LEG_TW + grow, 32).translate([-(LEG_TAIL - LEG_TW), 0]))
    r = out[0]
    for c in out[1:]:
        r = r + c
    return r


def leg_at(Lg, alpha, grow=0.0, parts=("barrel", "plate", "tail")):  # alpha: clockwise from the folded position (leg down)
    return leg_profile(Lg, grow, parts).rotate(-alpha).translate([PIN_Y, PIN_Z])


def screw_cut(xc, y):               # M3 x 12 from below: recessed head + clearance (up to the pad pocket)
    return (cyl("z", (xc, y), -FOOT_H - 1, 0.1, CLR_D / 2) +
            cyl("z", (xc, y), -FOOT_H - 1, -FOOT_H + 3.6, HEAD_D / 2))


def hinge_block(side=+1):
    L = HBX
    hb = pod_base(L["x0"], L["x1"], HB_Y0, HB_Y1)
    for (nm, Lg, beta), sl in zip(LEGS, (L["s1"], L["s2"])):
        ad = 90.0 - beta
        sweep = CS.circle(LEG_R + LEG_CL, 48).translate([PIN_Y, PIN_Z])   # knuckle once only (rotated copies would produce thin slivers)
        for a in list(np.arange(0.0, ad, 2.0)) + [ad]:
            sweep = sweep + leg_at(Lg, a, LEG_CL, ("plate",))
        # heel: stopped early by the clearance -> the flat front face of the heel touches the stop exactly at ad (no over-opening)
        at = ad - math.degrees(math.atan(LEG_CL / (LEG_TAIL - LEG_TW)))
        for a in list(np.arange(0.0, at, 2.0)) + [at]:
            sweep = sweep + leg_at(Lg, a, LEG_CL, ("tail",))
        hb = hb - prism_x(sweep, sl[0], sl[1])
    # pin = M3 x 45 screw: clearance (3.4) in K1 + the middle zone; in K3 and the inner zone it holds by cutting its own thread in a 2.6 hole
    hb = hb - cyl("x", (PIN_Y, PIN_Z), L["zm"][0], L["x1"] + 1, CLR_D / 2)
    hb = hb - cyl("x", (PIN_Y, PIN_Z), L["x1"] - 2.5 - 45.5, L["k3"][1] + 0.1, 1.3)
    hb = hb - cyl("x", (PIN_Y, PIN_Z), L["x1"] - 2.5, L["x1"] + 1, 3.3)          # screw head counterbore
    for nm, Lg, beta in LEGS:
        hb = hb - mag_pocket_block(Lg, L["s1"] if nm == "long" else L["s2"])
    # attachment to the floor: 4 x M3 x 12, from below; the insert pads sit in the top pocket
    for zone in ("zm", "zi"):
        for y in HB_SCREW_Y:
            hb = hb - pad_shape(PAD_X[zone], y, +1, POD_CL, 0.6, PAD_HF) - screw_cut(PAD_X[zone], y)
    return hb if side > 0 else hb.mirror([1, 0, 0])


def rear_pod(side=+1):              # rear foot pod: same outer shape as the front pod, solid inside, 2 screws
    rp = pod_base(HBX["x0"], HBX["x1"], *POD_Y[1])
    for zone, y in RP_SCREWS:
        rp = rp - pad_shape(PAD_X[zone], y, +1, POD_CL, 0.6) - screw_cut(PAD_X[zone], y)
    return rp if side > 0 else rp.mirror([1, 0, 0])


# folded-position catch: one O6 x 2 neodymium magnet in the tip of each leg and one in the ceiling of the pod's leg pocket.
# Without a magnet the leg opens under its own weight when the case is lifted; the magnet holds it folded, and it opens easily with a fingernail.
MAG_D, MAG_T = 6.0, 2.0
MAG_PD, MAG_PT = 6.3, 2.2           # pocket diameter and depth (adhesive allowance)
MAG_FROM_TIP = 6.0                  # pocket centre from the leg tip
LEG_TOP = PIN_Z - LEG_R + LEG_TL    # top face of the folded leg (Z)


def leg_rot(m, alpha):              # about the pin axis, clockwise from the folded position (leg down)
    return m.translate([0, -PIN_Y, -PIN_Z]).rotate([-alpha, 0, 0]).translate([0, PIN_Y, PIN_Z])


def mag_pocket_leg(Lg, sl):         # in the leg: pocket printed horizontally -> teardrop section, point up when printing (-X)
    xc, y = (sl[0] + sl[1]) / 2, PIN_Y + Lg - MAG_FROM_TIP
    r = MAG_PD / 2
    td = (CS.circle(r, 40) + CS.square([0.01, 0.01], True).translate([-r * 1.414, 0])).hull()
    return prism_z(td.translate([xc, y]), LEG_TOP - MAG_PT, LEG_TOP + 0.5)


def mag_pocket_block(Lg, sl):       # in the foot pod: blind hole in the leg pocket ceiling, open upward when printing
    xc, y = (sl[0] + sl[1]) / 2, PIN_Y + Lg - MAG_FROM_TIP
    z0 = LEG_TOP + LEG_CL
    return cyl("z", (xc, y), z0 - 0.5, z0 + MAG_PT, MAG_PD / 2)


def magnets(Lg, alpha, side, sl):   # verification mock-up: two magnets seated at the bottom of their pockets
    xc, y = (sl[0] + sl[1]) / 2, PIN_Y + Lg - MAG_FROM_TIP
    ml = leg_rot(cyl("z", (xc, y), LEG_TOP - MAG_PT, LEG_TOP - MAG_PT + MAG_T, MAG_D / 2), alpha)
    zt = LEG_TOP + LEG_CL + MAG_PT
    mb = cyl("z", (xc, y), zt - MAG_T, zt, MAG_D / 2)
    if side < 0:
        ml, mb = ml.mirror([1, 0, 0]), mb.mirror([1, 0, 0])
    return ml, mb


def leg_part(Lg, alpha=0.0, side=+1, sl=None):
    pr = leg_profile(Lg) - CS.circle(1.6, 32)                                     # turns with a snug fit on the M3
    m = prism_x(pr.translate([PIN_Y, PIN_Z]), sl[0] + HB_LC, sl[1] - HB_LC) - mag_pocket_leg(Lg, sl)
    if alpha:
        m = leg_rot(m, alpha)
    return m if side > 0 else m.mirror([1, 0, 0])


HB_R, HB_L = hinge_block(+1), hinge_block(-1)
RP_R, RP_L = rear_pod(+1), rear_pod(-1)
PODS = HB_R + HB_L + RP_R + RP_L
LEG_SLOT = {"long": HBX["s1"], "short": HBX["s2"]}


def leg_set(mode):                 # mode: "closed", "6" (short open), "12" (long open)
    parts = []
    for side in (+1, -1):
        for nm, Lg, beta in LEGS:
            a = 0.0
            if (mode == "12" and nm == "long") or (mode == "6" and nm == "short"):
                a = 90.0 - beta
            parts.append(leg_part(Lg, a, side, LEG_SLOT[nm]))
    return union(parts)


# foot pod pads (part of the case): 4 insert pads per front pod, 2 per rear pod
PAD_POS = [(z, y, PAD_HF, 1.0) for z in ("zm", "zi") for y in HB_SCREW_Y] + \
          [(z, y, PAD_H, 0.0) for z, y in RP_SCREWS]          # (zone, Y, pad height, Z of the top end of the insert hole)
foot_pads = []
FOOT_HOLES = []
for side in (+1, -1):
    for zone, y, h, ztop in PAD_POS:
        xc = side * PAD_X[zone]
        foot_pads.append(pad_shape(xc, y, side, h=h))
        r = INSERT_D / 2                    # teardrop section: point up when printing (-X right half, +X left half)
        td = (CS.circle(r, 32) + CS.square([0.01, 0.01], True).translate([-side * r * 1.414, 0])).hull()
        FOOT_HOLES.append(prism_z(td.translate([xc, y]), -h - 0.1, ztop))
# --- ZipGrid side wing (v15): 3 insert pads on each side along the floor edge; the hinge rail is screwed on from below with M3 x 12 countersunk screws ---
ZG_AX, ZG_AZ = 143.0, -10.0           # hinge axis (right side; the left side is its mirror in X), along Y
ZG_Y0, ZG_Y1 = 42.0, 158.0            # hinge / frame Y range (outboard, between the front and rear foot pods)
ZG_PAD_Y = (50.0, 100.0, 150.0)       # pad Y positions (clear of the right front floor slots at Y 72.5..87.5)
ZG_PAD_X0, ZG_PAD_Z0 = 127.0, -7.0    # pad: X 127..135 (flush with the side wall -> sits on the bed when printing)
ZG_SCREW_X = 131.0
ZG_ENABLE = True                      # False: without the ZipGrid pads (v14b case)
for side in ((+1, -1) if ZG_ENABLE else ()):
    for y in ZG_PAD_Y:
        xs = sorted((side * ZG_PAD_X0, side * W / 2))
        foot_pads.append(box(xs[0], xs[1], y - PAD_W / 2, y + PAD_W / 2, ZG_PAD_Z0, 0.01))   # hidden in the pocket in the rail
        r = INSERT_D / 2
        td = (CS.circle(r, 32) + CS.square([0.01, 0.01], True).translate([-side * r * 1.414, 0])).hull()
        FOOT_HOLES.append(prism_z(td.translate([side * ZG_SCREW_X, y]), ZG_PAD_Z0 - 0.1, 0.6))
FOOT_HOLES = union(FOOT_HOLES)
RUNNERS = union(foot_pads)

# --- hub: floor ribs (thin walls at constant Y) ---
# The case is printed lying on its side (right half: right wall on the bed, left half: left wall on the bed). Therefore
#  * the ribs in the right half start from the right side wall (they rise from the bed) and extend 20 mm past the seam;
#  * the two ribs in the left half are angle brackets sloped at 45 degrees: their lower edge rises from the floor at 45 degrees.
HX0, HX1 = HUB_X - HUB_W / 2 - 0.4, HUB_X + HUB_W / 2 + 0.4           # hub cavity X
HY1 = T + 0.3 + HUB_D + 0.4                                             # hub rear face + clearance
HZT = HUB_Z0 + HUB_H + 0.4                                              # hub top face + clearance
RIB_T = 1.6                                         # (a lattice/hollowed rib triggered a 'thin fragile part' warning in PrusaSlicer)
RIB_TOP = HUB_Z0 - 0.2
XW_IN = W / 2 - T + EMB                                                 # inner face of the right side wall (+embed)
LIP = 4.5


def rib_r(rear=False):
    """rib profile of the right half (X,Z): from the right wall to X=-20"""
    if rear:   # rear stop: holds the hub's rear bottom edge by 2.5 mm (stays below the Micro-B and DC plugs at the rear)
        return poly([(XW_IN, T - EMB), (XW_IN, HUB_Z0 + 2.5), (-20.0, HUB_Z0 + 2.5), (-20.0, T + 0.4),
                     (0.8, T + 0.4), (0.8, T - EMB)])
    return poly([(XW_IN, T - EMB), (XW_IN, HZT + 2.0), (HX1 - LIP, HZT + 2.0), (HX1 - LIP, HZT), (HX1, HZT),
                 (HX1, RIB_TOP), (-20.0, RIB_TOP), (-20.0, T + 0.4), (0.8, T + 0.4), (0.8, T - EMB)])


def rib_l():
    """angle-bracket profile of the left half (X,Z): lower edge at 45 degrees, end wall + top lip"""
    e = HX0 - 3.0                                   # outer face of the end wall
    x0 = e - (HZT + 2.0 - (T - EMB))                # where the 45 degree edge starts on the floor
    return poly([(x0, T - EMB), (e, HZT + 2.0), (HX0 + LIP, HZT + 2.0), (HX0 + LIP, HZT), (HX0, HZT),
                 (HX0, RIB_TOP), (-16.0, RIB_TOP), (-16.0, T - EMB)])


RIB_Y_R = (5.0, 38.0, 60.0)                         # kept clear of the side wall slots (Y 9..35)
RIB_Y_L = (12.0, 28.0)
ribs_r = [prism_y(rib_r(), y - RIB_T / 2, y + RIB_T / 2) for y in RIB_Y_R]
ribs_r.append(prism_y(rib_r(rear=True), HY1, HY1 + RIB_T))
HUB_RIBS_R = union(ribs_r) ^ (box(0.8, W, -1, D + 1, -1, H + 1) + inner(T + FIT + 0.1))   # so it does not touch the left half
HUB_RIBS_L = union([prism_y(rib_l(), y - RIB_T / 2, y + RIB_T / 2) for y in RIB_Y_L])

# =====================================================================
#  Split the case into 2 parts (left / right half)
# =====================================================================
print("building parts...")
RIGHT = box(0, W, -50, D + 50, -50, H + 50)
LEFT = box(-W, 0, -50, D + 50, -50, H + 50)
HANDLE_HOLES = union([cyl("x", (HANDLE_PY, HANDLE_PZ), s_ * PK_XV - (0.1 if s_ > 0 else INSERT_L + 0.5),
                         s_ * PK_XV + (INSERT_L + 0.5 if s_ > 0 else 0.1), INSERT_D / 2) for s_ in (1, -1)])   # hinge inserts
COMMON_CUTS = union([R0, P0, VIEW, SLOT, BADGE, BAY_PI, BAY_SW, VENTS, SW_DC_SLOT, HANDLE_HOLES])


def clean(m, min_vol=5.0):
    comps = [c for c in m.decompose() if c.volume() > min_vol]
    return M.compose(comps) if len(comps) > 1 else comps[0]


TRIM = O + RUNNERS + box(-15.5, 0.5, -1, D + 1, -1, H + 1)

pieces2 = {}
p = (SHELL ^ RIGHT) + XTAB + XBLOCKS + (RIDGES ^ RIGHT) + (RUNNERS ^ RIGHT) + (SCREEN_RAILS ^ RIGHT) + HUB_RIBS_R
pieces2["case_right"] = p - XHOLES_INS - RIDGE_HOLES - COMMON_CUTS - GROOVES - FOOT_HOLES
p = (SHELL ^ LEFT) + (RIDGES ^ LEFT) + (RUNNERS ^ LEFT) + (SCREEN_RAILS ^ LEFT) + HUB_RIBS_L + IO_BOSSES
pieces2["case_left"] = p - XHOLES_CLR - RIDGE_HOLES - COMMON_CUTS - GROOVES - IO_CUT - IO_BOSS_HOLES - PWR_HOLE - FOOT_HOLES
for k in list(pieces2):
    pieces2[k] = clean(pieces2[k] ^ TRIM)
pieces = pieces2

# =====================================================================
#  Sleds and I/O panel
# =====================================================================
FL_Z1 = FLANGE_SCREW_Z + 6

# --- Raspberry Pi 5 sled ---
pb_x0, pb_x1 = PI_X - 28, PI_X + 28                 # board X range (56 mm)
pb_y1 = D - 3.0                                      # port edge
pb_y0 = pb_y1 - 85.0
pi_holes = [(pb_x1 - 3.5, pb_y0 + 3.5), (pb_x1 - 52.5, pb_y0 + 3.5),
            (pb_x1 - 3.5, pb_y0 + 61.5), (pb_x1 - 52.5, pb_y0 + 61.5)]
pz = T + 3
pi = box(PI_X - 30, PI_X + 30, SLED_Y0, D, T, pz)                       # base (PCIe/HAT mount at the front)
pi = pi + box(PI_X - 33, PI_X + 42, D, D + 3, T, FL_Z1)                 # rear panel
hat_holes = [(PI_X + sx * 24.5, y) for sx in (-1, 1) for y in HAT_HOLES_Y]
for (x, y) in pi_holes + hat_holes:      # teardrop section: support-free when printed with the rear panel on the bed
    tear = CS.batch_hull([CS.circle(3.2, 40).translate([x, y]), CS.circle(0.3, 12).translate([x, y + 3.2 * 1.414 - 0.3])])
    pi = pi + prism_z(tear, pz - 0.5, pz + PI_STANDOFF)
pi = pi + box(PI_X - 30, PI_X - 28, SLED_Y0, D, pz - 0.5, pz + 4)         # stiffening rail
pi = pi + box(PI_X + 28, PI_X + 30, SLED_Y0, D, pz - 0.5, pz + 4)
# v15.2: so that the USB-C angle adapter (Delock 60048: +-6 mm below/above the plug axis) and the forward-pointing extension plug do not
# ride on top of the right rail, the rail was lowered by 3 mm in the adapter + plug zone. Ends at 45 degrees: no bridge when the sled is
# printed with its rear panel on the bed (Y vertical).
pi = pi - prism_x(poly([(D - 3.0 - 85.0 - 52.0, pz + 1.0), (D - 3.0 - 85.0 + 21.0, pz + 1.0),
                        (D - 3.0 - 85.0 + 25.0, pz + 5.0), (D - 3.0 - 85.0 - 56.0, pz + 5.0)]), PI_X + 27.8, PI_X + 30.5)
for (x, y) in pi_holes + hat_holes:
    pi = pi - cyl("z", (x, y), pz + 0.5, pz + PI_STANDOFF + 1, PI_SCREW_D / 2)
board_z = pz + PI_STANDOFF
pi = pi - box(pb_x0 - 1, pb_x1 + 1, D - 1, D + 4, board_z - 0.5, board_z + 19)    # port window
pi = pi - box(PI_X + 30.5, PI_X + 39.5, D - 1, D + 4, T - 1, BAY_Z - 1)           # cable slot (open at the bottom, 9 mm)
for zc in (31.4, 34.6):                                                           # 2x camera/display FFC slot
    pi = pi - box(PI_X - 22, PI_X + 2, D - 1, D + 4, zc - 0.9, zc + 0.9)
for x in PI_SCREWS_X:
    pi = pi - cyl("y", (x, FLANGE_SCREW_Z), D - 1, D + 4, CLR_D / 2)
for x in (PI_X - 15, PI_X, PI_X + 15):                                            # air slots
    pi = pi - prism_z(rrect(4, 44, 2, x, (pi_holes[0][1] + pi_holes[2][1]) / 2), T - 1, pz + 1)
    pi = pi - prism_z(rrect(4, 40, 2, x, sum(HAT_HOLES_Y) / 2), T - 1, pz + 1)
PI_SLED = pi

# --- TL-SG108 sled ---
iw = SW_W + 1.0
sy0 = D - SW_D - 1.0
sw = box(SW_X - iw / 2 - 2, SW_X + iw / 2 + 2, sy0 - 8, D, T, pz)                  # base
sw = sw + box(SW_X - iw / 2 - 2, SW_X - iw / 2, sy0 - 8, D, pz - 0.5, pz + 8)      # left rail
sw = sw + box(SW_X + iw / 2, SW_X + iw / 2 + 2, sy0 - 8, D, pz - 0.5, pz + 8)      # right rail
sw = sw + M.batch_hull([box(SW_X - iw / 2 - 2, SW_X + iw / 2 + 2, sy0 - 8, sy0 - 4, pz - 0.5, pz + 4),
                        box(SW_X - iw / 2 - 2, SW_X + iw / 2 + 2, sy0 - 8, sy0, pz - 0.5, pz)])  # front stop with a 45 degree ramp
sw = sw + box(SW_X - iw / 2 - 4, SW_X + iw / 2 + 4, D, D + 3, T, FL_Z1)           # rear panel
sw = sw - box(SW_X - iw / 2, SW_X + iw / 2, D - 1, D + 4, pz, pz + SW_H + 1.5)     # switch window
for x in SW_SCREWS_X:
    sw = sw - cyl("y", (x, FLANGE_SCREW_Z), D - 1, D + 4, CLR_D / 2)
def slot_pt(w, L, cx, cy):     # slot with 45 degree pointed ends: no bridge needed when the sled is printed with its rear panel on the bed
    return poly([(cx, cy - L / 2), (cx + w / 2, cy - L / 2 + w / 2), (cx + w / 2, cy + L / 2 - w / 2),
                 (cx, cy + L / 2), (cx - w / 2, cy + L / 2 - w / 2), (cx - w / 2, cy - L / 2 + w / 2)])
for dx in (-66, -44, -22, 0, 22, 44, 66):                     # lightening + air slots (8 mm tie in the middle)
    for sy in (-1, 1):
        sw = sw - prism_z(slot_pt(13, 40, SW_X + dx, (sy0 + D) / 2 + sy * 23), T - 1, pz + 1)
SW_SLED = sw

# --- I/O panel (plate screwed on from outside; the I/O board mounts to its inner face with 4 x M2.5) ---
XP0, XP1 = XO - IO_PT, XO                       # panel outer / inner face
plate = M.batch_hull([prism_x(rrect(IO_PL_W - 1.6, IO_PL_H - 1.6, 4.2, IO_YC, IO_ZC), XP0, XP0 + 0.01),
                      prism_x(rrect(IO_PL_W, IO_PL_H, 5.0, IO_YC, IO_ZC), XP0 + 0.8, XP1)])
cuts, marks, labels, cut_boxes, mark_boxes = [], [], [], [], []
for ref, c in _IOG["conns"].items():
    bx0, by0, bx1, by1 = c["bbox"]
    ya, za = io_yz(bx1, by1)
    yb, zb = io_yz(bx0, by0)
    e = 0.3 + IO_EXTRA.get(ref, 0.0)
    cuts.append(box(XP0 - 1, XP1 + 1, ya - e, yb + e, za - e, zb + e))
    cut_boxes.append((ya - e, yb + e, za - e, zb + e))
    labels.append([IO_LABELS.get(ref, c["label"]), (ya + yb) / 2, zb + e, ref, IO_TXT_H])
for ref, c in _IOG["conns"].items():
    # pin 1 mark: outside the cutout edge nearest to pin 1, at a point that does not touch another cutout
    bx0, by0, bx1, by1 = c["bbox"]
    e = IO_EXTRA.get(ref, 0.0)
    ya, za = io_yz(bx1, by1)
    yb, zb = io_yz(bx0, by0)
    ya, za, yb, zb = ya - e, za - e, yb + e, zb + e
    py, pz_ = io_yz(*c["pin1"])
    cands = [(abs(py - yb), 0, "left", (yb + 1.5, pz_)), (abs(py - ya), 1, "right", (ya - 1.5, pz_)),
             (abs(pz_ - zb), 2, "top", (py, zb + 1.5)), (abs(pz_ - za), 3, "bottom", (py, za - 1.5))]
    taken = "left" if ref == "J1" else "top"            # the side where the label is
    cands = sorted(c_ for c_ in cands if c_[2] != taken)
    for _, _, _, (my, mz) in cands:
        mb = (my - 0.65, my + 0.65, mz - 0.65, mz + 0.65)
        if not any(mb[0] < cb[1] + 0.4 and cb[0] < mb[1] + 0.4 and mb[2] < cb[3] + 0.4 and cb[2] < mb[3] + 0.4
                   for cb in cut_boxes):
            break
    else:
        raise SystemExit(f"could not place the pin 1 mark: {ref}")
    marks.append(CS.circle(0.75, 24).translate([my, mz]))
    mark_boxes.append(mb)


def lab_cs(t, h):
    return text_cs(t, h, 0.0, 0.0, font="DejaVu Sans").mirror([1, 0])


def lab_box(L):
    """(Y0, Y1, Z0, Z1) box of the label; all labels except J1 sit just above the cutout"""
    t, y, ztop, ref, h = L
    b = lab_cs(t, h).bounds()
    w, hh = b[2] - b[0], b[3] - b[1]
    if ref == "J1":                                     # to the left of the GPIO socket (seen from outside)
        bx0, by0, bx1, by1 = _IOG["conns"]["J1"]["bbox"]
        y0 = io_yz(bx0, 0)[0] + 0.3 + 1.5
        zc = io_yz(0, (by0 + by1) / 2)[1]
        return (y0, y0 + w, zc - hh / 2, zc + hh / 2)
    return (y - w / 2, y + w / 2, ztop + 0.8, ztop + 0.8 + hh)


def ov(a, b, g):
    return a[0] < b[1] + g and b[0] < a[1] + g and a[2] < b[3] + g and b[2] < a[3] + g


for _ in range(40):                                     # shrink overlapping labels (minimum 2.2 mm)
    bad = False
    for i in range(len(labels)):
        for j in range(i + 1, len(labels)):
            if ov(lab_box(labels[i]), lab_box(labels[j]), 1.0):
                k = i if lab_box(labels[i])[1] - lab_box(labels[i])[0] > lab_box(labels[j])[1] - lab_box(labels[j])[0] else j
                if labels[k][4] > 2.2 + 1e-6:
                    labels[k][4] = round(labels[k][4] - 0.1, 2)
                    bad = True
    if not bad:
        break
IO_LABEL_REPORT = []
txt = []
for L in labels:
    lb = lab_box(L)
    for cb in cut_boxes:
        assert not ov(lb, cb, 0.6), f"label overlaps a cutout: {L}"
    for mb in mark_boxes:
        assert not ov(lb, mb, 0.4), f"label overlaps a pin 1 mark: {L}"
    for M2 in labels:
        if M2 is not L:
            assert not ov(lb, lab_box(M2), 0.8), f"labels overlap: {L[0]} / {M2[0]}"
    assert IO_YC - IO_PL_W / 2 + 2 < lb[0] and lb[1] < IO_YC + IO_PL_W / 2 - 2 and \
        IO_ZC - IO_PL_H / 2 + 2 < lb[2] and lb[3] < IO_ZC + IO_PL_H / 2 - 2, f"label outside the panel: {L}"
    cs = lab_cs(L[0], L[4])
    b = cs.bounds()
    txt.append(cs.translate([(lb[0] + lb[1]) / 2 - (b[0] + b[2]) / 2, (lb[2] + lb[3]) / 2 - (b[1] + b[3]) / 2]))
    IO_LABEL_REPORT.append((L[3], L[0], L[4]))
# "MUX" heading: to the left of the multiplexer row, vertical
_mz = io_yz(0, sum(_IOG["conns"]["J16"]["bbox"][1::2]) / 2)[1]
_mux = text_cs("MUX", 3.0, 0.0, 0.0, font="DejaVu Sans").mirror([1, 0]).rotate(-90)
_b = _mux.bounds()
_muy = IO_YC + IO_PL_W / 2 - 4.5
txt.append(_mux.translate([_muy - (_b[0] + _b[2]) / 2, _mz - (_b[1] + _b[3]) / 2]))


def vcut(cs_list, step=0.2, n=4):
    """V-section engraving: narrows inward by 0.2 mm every 0.2 mm (45 degrees). When the panel is printed face down
    the ceilings of the letters need no bridging; thin strokes are ~0.4 mm deep, thick areas 0.8 mm deep."""
    parts = []
    for cs in cs_list:
        for k in range(n):
            c = cs.offset(-step * k)
            if c.area() < 1e-3:
                break
            parts.append(prism_x(c, XP0 - (1 if k == 0 else 0), XP0 + step * (k + 1)))
    return union(parts)
pl = plate - union(cuts) - vcut(marks) - vcut(txt)
# 4 short standoffs carrying the board (M2.5 self-tapping screws, from behind the board)
for hx, hy in _IOG["holes"]:
    y, z = io_yz(hx, hy)
    pl = pl + cyl("x", (y, z), XP1 - 0.01, XP1 + IO_GAP, 2.8)
    pl = pl - cyl("x", (y, z), XP0 + 0.6, XP1 + IO_GAP + 1, 1.1)
# 4 x M3 to the case (into the inserts)
for y, z in IO_SCREWS:
    pl = pl - cyl("x", (y, z), XP0 - 1, XP1 + 1, CLR_D / 2)
# pocket for the pins of the THT fan header on the back of the board
fy, fz = io_yz(106.0, 58.4)
pl = pl - box(XP1 - 0.6, XP1 + 1, fy - 6.5, fy + 6.5, fz - 2.5, fz + 2.5)
# pocket for the THT leads of J22 (5 V output for the Touch Display 2, on the back of the board)
ey, ez = io_yz(110.54, 12.5)
pl = pl - box(XP1 - 0.6, XP1 + 1, ey - 4.5, ey + 4.5, ez - 2.0, ez + 2.0)
IO_PANEL = pl

# =====================================================================
#  Folding carry handle (v15)
# =====================================================================
def handle(deg=0.0):
    """U handle; deg=0 folded (in the tray, grip bar at the rear), 90 = upright. Printed flat (folded pose on the bed)."""
    zb, zt = HANDLE_PZ - HANDLE_T / 2, HANDLE_PZ + HANDLE_T / 2
    by1 = HANDLE_PY + HANDLE_L + HANDLE_BW / 2
    # arm section (Y,Z): teardrop knuckle end (point down when printing, 5 mm flat base), solid up to the bar
    piv = CS.circle(HANDLE_T / 2, 64).translate([HANDLE_PY, HANDLE_PZ])
    tip = CS.square([0.01, 0.01], True).translate([HANDLE_PY, HANDLE_PZ - HANDLE_T / 2 * 1.4142])
    boss = (piv + tip).hull() - CS.square([40, 40], True).translate([HANDLE_PY, zb - 20])
    arm_cs = boss + CS.square([by1 - HANDLE_PY, HANDLE_T], False).translate([HANDLE_PY, zb])
    arms = [prism_x(arm_cs, HANDLE_X0, HANDLE_X1), prism_x(arm_cs, -HANDLE_X1, -HANDLE_X0)]
    # grip bar: bottom edges chamfered at 45 degrees (for printing), top edges rounded
    c = 2.0
    bar_cs = M.batch_hull([box(-HANDLE_X1, HANDLE_X1, by1 - HANDLE_BW + c, by1 - c, zb, zb + 0.01),
                           box(-HANDLE_X1, HANDLE_X1, by1 - HANDLE_BW, by1, zb + c, zt - 3.0)])
    top = M.batch_hull([cyl("x", (y, zt - 3.0), -HANDLE_X1, HANDLE_X1, 3.0, 32) for y in (by1 - HANDLE_BW + 3.0, by1 - 3.0)] +
                       [box(-HANDLE_X1, HANDLE_X1, by1 - HANDLE_BW, by1, zt - 3.0, zt - 2.99)])
    m = union(arms + [bar_cs, top])
    # arm-to-bar inside corner: fillet (R6 seen from above)
    yb = by1 - HANDLE_BW
    for sx in (1, -1):
        xe = sx * HANDLE_X0
        sq = box(*sorted((xe, xe - sx * 6.0)), yb - 6.0, yb + 0.01, zb, zt)
        m = m + (sq - cyl("z", (xe - sx * 6.0, yb - 6.0), zb - 1, zt + 1, 6.0, 48))
    # bushing hole: teardrop section (up when printing = +Z)
    hole = (CS.circle(HANDLE_BUSH[0] / 2 + 0.2, 48) + CS.square([0.01, 0.01], True).translate([0, (HANDLE_BUSH[0] / 2 + 0.2) * 1.4142])).hull()
    m = m - prism_x(hole.translate([HANDLE_PY, HANDLE_PZ]), -HANDLE_X1 - 1, HANDLE_X1 + 1)
    if deg:
        m = m.translate([0, -HANDLE_PY, -HANDLE_PZ]).rotate([deg, 0, 0]).translate([0, HANDLE_PY, HANDLE_PZ])
    return m


HANDLE_FL = (9.0, 0.8)                   # bushing flange (instead of a washer; sits on the bed when printing): diameter, thickness


def handle_bushing():
    """flanged bushing: turns in the arm's hole, the screw clamps it against the tray end (the arm stays free). Printed upright, flange on the bed."""
    x1 = HANDLE_X1 + HANDLE_GAP
    x0 = x1 - HANDLE_BUSH[2]
    return cyl("x", (HANDLE_PY, HANDLE_PZ), x0, x1, HANDLE_BUSH[0] / 2, 48) + \
        cyl("x", (HANDLE_PY, HANDLE_PZ), x0 - HANDLE_FL[1], x0 + 0.01, HANDLE_FL[0] / 2, 48) - \
        cyl("x", (HANDLE_PY, HANDLE_PZ), HANDLE_X0 - 5, HANDLE_X1 + 5, HANDLE_BUSH[1] / 2, 32)


HANDLE = handle(0.0)
HANDLE_BUSHING = handle_bushing()

# =====================================================================
#  ZipGrid side wing (v15)  -  folding frame + lock pin on each side
# =====================================================================
# Rail (screwed to the case, fixed half of the hinge) + frame (moving half of the hinge, lies on the desk when open).
# The ZipGrid tile (100 x 100 x 8) sits on the desk; the frame holds its front/rear edges with a lip and its inner edge with the inner rail,
# the outer edge stays free (further tiles are added with ZipGrid's own edge locks). The tongue above the tile's inner edge band
# has a single universal slot; the key adapter sits in the slot and its tip enters the tile's hole.
# Hinge: M3 threaded rod + 2 lock nuts (tightness = the friction that holds it folded/open).
# Everything is printed upside down (the top face, which faces away from the desk, on the bed): knuckles and holes have teardrop sections, no support.
ZG_KR, ZG_KG = 4.5, 0.4                       # knuckle radius, gap between knuckles
ZG_ROD_R = 1.7                                # O3.4 hole (M3 rod)
ZG_TOP = -4.0                                 # frame top face (on the bed when printing)
ZG_DESK = -FOOT_H                             # desk
ZG_RAIL_Z = (-13.0, ZG_PAD_Z0)                # rail body
ZG_RAIL_X0 = 125.0                            # rail inner edge (foot pods at X <= 124)
ZG_IN_X = (148.0, 150.5)                      # frame inner rail (>= 5 mm from the axis: clear while the rail knuckles rotate)
ZG_TX0, ZG_TY0, ZG_TS, ZG_TT = 150.8, 50.0, 100.0, 8.0   # tile: inner edge X, front edge Y, side length, thickness
ZG_X1 = 240.0                                 # frame outer end (when folded the top end is at Z = AZ + 97 = 87 < I/O panel 98)
ZG_LIP_W, ZG_LIP_Z = 3.6, -7.8                # lip: overlaps the tile edge by 3.3 mm; its underside is 0.2 mm above the tile
ZG_RAIL_W = 7.7                               # front/rear rail width (Y)
ZG_TONGUE_X1 = ZG_TX0 + 32.0                  # tongue (the tile's inner edge band)
ZG_SLOT = (9.3, 24.9, 5.0, 95.0)              # universal slot, in tile coordinates: x0, x1, y0, y1
ZG_SLOT_C = (ZG_SLOT[0] + ZG_SLOT[1]) / 2     # 17.1
# key tip types: (letter, tile hole diameter, tip diameter, hole centre from the inner edge)
ZG_TIPS = {"dense": ("D", 3.4, 3.1, 12.0), "small": ("S", 5.0, 4.7, 12.0),
           "medium": ("M", 6.8, 6.5, 15.0), "large": ("L", 9.6, 9.3, 20.0)}
ZG_KEY = (15.3, 10.0)                         # key (in the slot, X x Y); the slot is 15.6
ZG_KEY_UP = 3.2                               # height of the key above the tongue (the knob fits onto this)


def _zg_knuckle_ranges():
    n = 7
    L = (ZG_Y1 - ZG_Y0 - (n - 1) * ZG_KG) / n
    out = []
    for i in range(n):
        y0 = ZG_Y0 + i * (L + ZG_KG)
        out.append(("F" if i % 2 == 0 else "R", y0, y0 + L))
    return out


ZG_KN = _zg_knuckle_ranges()


def _zg_tear(r, tip_dir, clip=None):
    """teardrop section (X,Z) about the axis (AX, AZ); tip_dir=+1 point toward +Z. clip: cut off at that Z plane."""
    c = CS.circle(r, 48).translate([ZG_AX, ZG_AZ])
    t = CS.square([0.01, 0.01], True).translate([ZG_AX, ZG_AZ + tip_dir * r * 1.4142])
    cs = (c + t).hull()
    if clip is not None:
        cut = CS.square([4 * r, 4 * r], True).translate([ZG_AX, clip + tip_dir * 2 * r])
        cs = cs - cut
    return cs


def _zg_bore(y0, y1):
    return prism_y(_zg_tear(ZG_ROD_R, -1), y0, y1)      # up when printing (upside down) = -Z


def zg_rail():
    """fixed half of the hinge: rises up to the floor (the pads are hidden in pockets open at the top), printed upright (underside on the bed)."""
    m = box(ZG_RAIL_X0, W / 2, ZG_Y0, ZG_Y1, ZG_RAIL_Z[0], -0.3)              # 0.3 mm clearance to the floor: seats on the pads
    for kind, y0, y1 in ZG_KN:
        if kind == "R":
            kn = CS.circle(ZG_KR, 48).translate([ZG_AX, ZG_AZ]) - \
                CS.square([20, 20], True).translate([ZG_AX, ZG_RAIL_Z[0] - 10])            # flat underside (bed)
            m = m + prism_y(kn, y0, y1)
            m = m + box(W / 2 - 1.0, ZG_AX, y0, y1, ZG_RAIL_Z[0], ZG_AZ + 3.0)
    m = m - prism_y(_zg_tear(ZG_ROD_R, +1), ZG_Y0 - 1, ZG_Y1 + 1)                     # up when printing upright = +Z
    for y in ZG_PAD_Y:
        m = m - box(ZG_PAD_X0 - 0.2, W / 2 + 1, y - PAD_W / 2 - 0.25, y + PAD_W / 2 + 0.25, ZG_PAD_Z0, 1)  # pad pocket (floor = pad underside)
        m = m - cyl("z", (ZG_SCREW_X, y), ZG_RAIL_Z[0] - 1, 0, CLR_D / 2)
        m = m - M.batch_hull([cyl("z", (ZG_SCREW_X, y), ZG_RAIL_Z[0] - 1, ZG_RAIL_Z[0], 3.15 + 0.0),
                              cyl("z", (ZG_SCREW_X, y), ZG_RAIL_Z[0] + 1.45, ZG_RAIL_Z[0] + 1.46, 1.7)])   # 90 deg countersink
    if ZG_RAIL_X0 < 128.5:                                                              # leave the top of the right floor slots (X 114..128) open
        m = m - box(ZG_RAIL_X0 - 1, 128.6, 71.0, 89.0, -3.0, 1.0)
    return m


def zg_frame():
    y0, y1 = ZG_Y0, ZG_Y1
    ry0, ry1 = ZG_TY0 - 0.3, ZG_TY0 + ZG_TS + 0.3                         # tile clearance
    m = box(ZG_IN_X[0], ZG_IN_X[1], y0, y1, ZG_DESK, ZG_TOP)              # inner rail
    for a, b in ((y0, ry0), (ry1, y1)):                                   # front / rear rail (outer end corner rounded)
        m = m + prism_z(rrect(ZG_X1 - ZG_IN_X[0], b - a, 2.5, (ZG_IN_X[0] + ZG_X1) / 2, (a + b) / 2), ZG_DESK, ZG_TOP)
    for a, b in ((ry0, ZG_TY0 + ZG_LIP_W - 0.3), (ZG_TY0 + ZG_TS - ZG_LIP_W + 0.3, ry1)):   # lips
        m = m + box(ZG_IN_X[1] - 0.1, ZG_X1, a, b, ZG_LIP_Z, ZG_TOP)
    tongue = box(ZG_IN_X[1] - 0.1, ZG_TONGUE_X1, ry0, ry1, ZG_LIP_Z, ZG_TOP)
    sl = ZG_SLOT
    slot = prism_z(rrect(sl[1] - sl[0], sl[3] - sl[2], 1.0, ZG_TX0 + ZG_SLOT_C, ZG_TY0 + (sl[2] + sl[3]) / 2),
                   ZG_LIP_Z - 1, ZG_TOP + 1)
    m = m + tongue - slot
    for kind, a, b in ZG_KN:
        if kind == "F":
            m = m + prism_y(_zg_tear(ZG_KR, +1, ZG_TOP), a, b)
            m = m + box(ZG_AX, ZG_IN_X[0] + 0.5, a, b, ZG_AZ - ZG_KR, ZG_TOP)
    m = m - _zg_bore(y0 - 1, y1 + 1)
    return m


def zg_knob():
    """knob: O24 x 9, edge with 14 flutes; the rectangular socket underneath fits onto the top end of the key adapter."""
    z0, z1 = ZG_TOP, ZG_TOP + 9.0
    k = M.batch_hull([cyl("z", (0, 0), z0, z1 - 1.0, 12.0, 72), cyl("z", (0, 0), z1 - 0.01, z1, 11.0, 72)])
    for i in range(14):
        a = 2 * math.pi * i / 14
        k = k - cyl("z", (13.2 * math.cos(a), 13.2 * math.sin(a)), z0 - 1, z1 + 1, 2.0, 24)
    k = k - prism_z(rrect(ZG_KEY[0] + 0.3, ZG_KEY[1] + 0.3, 1.35), z0 - 1, z0 + ZG_KEY_UP + 0.2)
    return k


def zg_tip(kind):
    """key adapter: a key that cannot rotate in the slot (rises 3.2 mm above the tongue, the knob fits onto it) + an eccentric
    tip that enters the tile's hole. Centre (0,0) = slot axis. Printed upside down: lettered top face on the bed."""
    letter, hole_d, tip_d, hx = ZG_TIPS[kind]
    kx, ky = ZG_KEY
    zb, zt = ZG_LIP_Z, ZG_TOP + ZG_KEY_UP
    key = M.batch_hull([prism_z(rrect(kx - 0.8, ky - 0.8, 0.8), zb, zb + 0.01),
                        prism_z(rrect(kx, ky, 1.2), zb + 0.4, zt)])
    e = hx - ZG_SLOT_C                                    # offset of the tip centre relative to the key centre (+ = into the tile)
    L = 4.6
    tip = M.batch_hull([cyl("z", (e, 0), zb - L, zb - L + 0.01, tip_d / 2 - 0.5, 48),
                        cyl("z", (e, 0), zb - L + 0.5, zb + 0.01, tip_d / 2, 48)])
    sg, xa = float(np.sign(e)), float(np.sign(e)) * (kx / 2 - 3.0)                     # arrow showing the tip side
    marks = [text_cs(letter, 4.0, 0.0, 0.0, font="DejaVu Sans"),
             poly([(xa + 1.6 * sg, 0.0), (xa - 1.6 * sg, 1.9), (xa - 1.6 * sg, -1.9)])]
    cut = []
    for cs in marks:                                      # V section (45 degrees): no bridge on the face that lies on the bed
        for k in range(3):
            c = cs.offset(-0.2 * k)
            if c.area() > 1e-3:
                cut.append(prism_z(c, zt - 0.2 * (k + 1), zt + (1 if k == 0 else 0.01)))
    return key + tip - union(cut)


def zg_place(m, side):
    return m if side > 0 else m.mirror([1, 0, 0])


def zg_fold(m, side, deg):
    """fold the frame about the hinge axis (0 = open, 90 = upright against the side wall)."""
    if side < 0:
        return zg_fold(m.mirror([1, 0, 0]), +1, deg).mirror([1, 0, 0])
    return m.translate([-ZG_AX, 0, -ZG_AZ]).rotate([0, -deg, 0]).translate([ZG_AX, 0, ZG_AZ])


def zg_pin_at(kind, side, ty):
    """key + knob, located from the tile's inner edge (by the slot) and ty from its front edge; side=-1 left wing."""
    m = zg_tip(kind) + zg_knob()
    if side > 0:
        return m.translate([ZG_TX0 + ZG_SLOT_C, ZG_TY0 + ty, 0])
    return m.rotate([0, 0, 180]).translate([-(ZG_TX0 + ZG_SLOT_C), ZG_TY0 + ty, 0])   # same part, rotated 180 degrees


def zg_tile_xform(side):
    """tile STL coordinates (0..100, 0..100, 0..8; the corner where the holes are close to the edge is at the origin) -> assembly.
    Right: tile x -> +X, y -> +Y. Left: rotated 90 degrees (not mirrored): tile y -> -X, x -> +Y."""
    z = ZG_DESK
    if side > 0:
        return np.array([[1, 0, 0, ZG_TX0], [0, 1, 0, ZG_TY0], [0, 0, 1, z]], float)
    return np.array([[0, -1, 0, -ZG_TX0], [1, 0, 0, ZG_TY0], [0, 0, 1, z]], float)


ZG_RAIL = zg_rail()
ZG_FRAME = zg_frame()
ZG_KNOB = zg_knob()
ZG_TIP = {k: zg_tip(k) for k in ZG_TIPS}
ZG_PIN_Y = {"dense": (28.0, 68.0), "small": (32.0, 72.0), "medium": (30.0, 75.0), "large": (20.0, 80.0)}

# =====================================================================
#  Export
# =====================================================================
def to_trimesh(m):
    mesh = m.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3]
    f = np.asarray(mesh.tri_verts)
    return trimesh.Trimesh(vertices=v, faces=f, process=True)


def place_on_bed(m):
    b = m.bounding_box()
    return m.translate([-(b[0] + b[3]) / 2, -(b[1] + b[4]) / 2, -b[2]])


os.makedirs(OUT_PREV, exist_ok=True)
# --- adapter for small fans you already have (30 / 40 mm, 2-wire 5 V Pi case fans) ---
# Mounts inside the rear wall in place of the 60 mm fan with 4 x M3 (through the fan holes in the wall) + nuts;
# the small fan attaches to the inner face of the adapter with its own screws (M2.5 / M3 + nuts). Printed flat, no support.
FA_T = 3.0


def fan_adapter(size):
    pitch = {30: 24.0, 40: 32.0}[size]
    y0, y1 = D - T - FA_T - 0.02, D - T - 0.02
    m = prism_y(rrect(FAN_S, FAN_S, 4.0, FAN_X, FAN_Z), y0, y1)
    m = m - cyl("y", (FAN_X, FAN_Z), y0 - 1, y1 + 1, (size - 2.0) / 2)            # air opening
    for sx in (-1, 1):
        for sz in (-1, 1):
            m = m - cyl("y", (FAN_X + sx * FAN_PITCH / 2, FAN_Z + sz * FAN_PITCH / 2), y0 - 1, y1 + 1, CLR_D / 2)
            m = m - cyl("y", (FAN_X + sx * pitch / 2, FAN_Z + sz * pitch / 2), y0 - 1, y1 + 1, 1.6)
    return m


small = {"sled_pi5": PI_SLED, "sled_switch": SW_SLED, "io_panel": IO_PANEL,
         "fan_adapter_30mm": fan_adapter(30), "fan_adapter_40mm": fan_adapter(40),
         "foot_front_right": HB_R, "foot_front_left": HB_L, "foot_rear_right": RP_R, "foot_rear_left": RP_L,
         "leg_long": leg_part(LEGS[0][1], 0.0, +1, LEG_SLOT["long"]),           # print 2
         "leg_short": leg_part(LEGS[1][1], 0.0, +1, LEG_SLOT["short"]),         # print 2
         "zg_rail_right": ZG_RAIL, "zg_rail_left": zg_place(ZG_RAIL, -1),
         "zg_frame_right": ZG_FRAME, "zg_frame_left": zg_place(ZG_FRAME, -1),
         "zg_knob": ZG_KNOB,                                                    # print 4
         "handle": HANDLE, "handle_bushing": HANDLE_BUSHING}                             # bushing: print 2
for _k, _v in ZG_TIP.items():
    small[f"zg_tip_{ZG_TIPS[_k][0]}_{_k}"] = _v                                 # print 2 of each

print_orient = {
    "case_right_lower": lambda m: m.rotate([0, 90, 0]),  # right side wall on the bed
    "case_right_upper": lambda m: m.rotate([0, 90, 0]),
    "case_right": lambda m: m.rotate([0, 90, 0]),
    "case_left_lower": lambda m: m.rotate([0, -90, 0]),  # left side wall on the bed
    "case_left_upper": lambda m: m.rotate([0, -90, 0]),
    "case_left": lambda m: m.rotate([0, -90, 0]),
    "sled_pi5": lambda m: m.rotate([-90, 0, 0]),         # rear panel on the bed
    "sled_switch": lambda m: m.rotate([-90, 0, 0]),      # rear panel on the bed (avoids a long bridge)
    "io_panel": lambda m: m.rotate([0, -90, 0]),         # outer face (labelled) on the bed
    "fan_adapter_30mm": lambda m: m.rotate([-90, 0, 0]),  # flat
    "fan_adapter_40mm": lambda m: m.rotate([-90, 0, 0]),
    "foot_front_right": lambda m: m.rotate([0, 180, 0]),  # upside down: the face that seats on the case is on the bed
    "foot_front_left": lambda m: m.rotate([0, 180, 0]),
    "foot_rear_right": lambda m: m.rotate([0, 180, 0]),
    "foot_rear_left": lambda m: m.rotate([0, 180, 0]),
    "leg_long": lambda m: m.rotate([0, 90, 0]),          # on its side: pin hole vertical, cross-section in the layer plane
    "leg_short": lambda m: m.rotate([0, 90, 0]),
}
for _k in small:
    if _k.startswith("zg_"):
        print_orient[_k] = lambda m: m.rotate([0, 180, 0])   # upside down: top face on the bed (knuckles have teardrop sections)
print_orient["zg_rail_right"] = print_orient["zg_rail_left"] = lambda m: m     # upright: underside on the bed, pockets open at the top
print_orient["handle"] = lambda m: m                                           # folded pose on the bed (flat underside)
print_orient["handle_bushing"] = lambda m: m.rotate([0, -90, 0])               # upright, flange on the bed

PRINT_PARTS = {}          # parts in print orientation (for the single-plate layout)
for folder, body in ((OUT_STL2, pieces2),):
    os.makedirs(folder, exist_ok=True)
    report = []
    for name, m in list(body.items()) + list(small.items()):
        to_trimesh(m).export(os.path.join(OUT_PREV, name + ".stl"))
        pm = place_on_bed(print_orient[name](m))
        PRINT_PARTS[name] = pm
        tm = to_trimesh(pm)
        tm.export(os.path.join(folder, name + ".stl"))
        b = pm.bounding_box()
        report.append((name, (b[3] - b[0], b[4] - b[1], b[5] - b[2]), tm.is_watertight, m.volume() / 1000.0))
    print(f"\n[{folder}]  Part          print size (X x Y x Z mm)   watertight  volume(cm3)")
    for name, sz, wt, vol in report:
        print(f"{name:20s} {sz[0]:6.1f} x {sz[1]:6.1f} x {sz[2]:6.1f}      {str(wt):5s}  {vol:7.1f}")

for mode in ("closed", "6", "12"):
    to_trimesh(leg_set(mode)).export(os.path.join(OUT_PREV, f"legs_{mode}.stl"))
    mg = []
    for side in (+1, -1):
        for nm, Lg, beta in LEGS:
            a = 90.0 - beta if (mode == "12" and nm == "long") or (mode == "6" and nm == "short") else 0.0
            mg += list(magnets(Lg, a, side, LEG_SLOT[nm]))
    to_trimesh(union(mg)).export(os.path.join(OUT_PREV, f"magnets_{mode}.stl"))

to_trimesh(PODS).export(os.path.join(OUT_PREV, "foot_pods.stl"))

# separate small plate: 4 foot pods (2 rows) + 4 legs (they do not fit on the main plate)
fl = []
yy, xmax = 0.0, 0.0
for row in ((("foot_front_right", 1), ("foot_front_left", 1), ("leg_long", 2)),
            (("foot_rear_right", 1), ("foot_rear_left", 1), ("leg_short", 2))):
    xx, h = 0.0, 0.0
    for name, n in row:
        for i in range(n):
            m = PRINT_PARTS[name]
            b0 = m.bounding_box()
            m = m.translate([xx - b0[0], yy - b0[1], -b0[2]])
            fl.append((f"{name}_{i + 1}", m))
            xx += (b0[3] - b0[0]) + 8.0
            h = max(h, b0[4] - b0[1])
    xmax = max(xmax, xx - 8.0)
    yy += h + 8.0
FEET_PLATE = "feet_plate"
fsc = trimesh.Scene()
for n, mm in fl:
    fsc.add_geometry(to_trimesh(mm), node_name=n, geom_name=n)
fsc.export(FEET_PLATE + ".3mf")
print(f"[{FEET_PLATE}] {len(fl)} parts, {xmax:.0f} x {yy - 8:.0f} mm")

# folding handle plate: handle + 2 flanged bushings (it carries the case: 4 walls, 35% infill)
sl = []
xx = 0.0
for name, n in (("handle", 1), ("handle_bushing", 2)):
    for i in range(n):
        m = PRINT_PARTS[name]
        b0 = m.bounding_box()
        sl.append((f"{name}_{i + 1}", m.translate([xx - b0[0], -b0[1], -b0[2]])))
        xx += (b0[3] - b0[0]) + 6.0
ssc = trimesh.Scene()
for n, mm in sl:
    ssc.add_geometry(to_trimesh(mm), node_name=n, geom_name=n)
ssc.export("handle_plate.3mf")
print(f"[handle_plate] {len(sl)} parts, {xx - 6:.0f} mm")

# ZipGrid wing plate: 2 rails, 2 frames, 4 knobs, 2 of each tip (4 walls, 35% infill recommended)
zl = []
yy, xmax = 0.0, 0.0
tips = [k for k in PRINT_PARTS if k.startswith("zg_tip_")]
for row in ((("zg_frame_right", 1), ("zg_frame_left", 1)),
            (("zg_rail_right", 1), ("zg_rail_left", 1), ("zg_knob", 4)),
            tuple((k, 2) for k in tips)):
    xx, h = 0.0, 0.0
    for name, n in row:
        for i in range(n):
            m = PRINT_PARTS[name]
            b0 = m.bounding_box()
            m = m.translate([xx - b0[0], yy - b0[1], -b0[2]])
            zl.append((f"{name}_{i + 1}", m))
            xx += (b0[3] - b0[0]) + 6.0
            h = max(h, b0[4] - b0[1])
    xmax = max(xmax, xx - 6.0)
    yy += h + 6.0
ZG_PLATE = "zipgrid_wing_plate"
zsc = trimesh.Scene()
for n, mm in zl:
    zsc.add_geometry(to_trimesh(mm), node_name=n, geom_name=n)
zsc.export(ZG_PLATE + ".3mf")
print(f"[{ZG_PLATE}] {len(zl)} parts, {xmax:.0f} x {yy - 6:.0f} mm")
# preview (assembly position): open / folded wing, hinge rails
for nm, mm in (("zg_wings_open", zg_place(ZG_FRAME, 1) + zg_place(ZG_FRAME, -1)),
               ("zg_wings_folded", zg_fold(ZG_FRAME, 1, 90) + zg_fold(zg_place(ZG_FRAME, -1), -1, 90)),
               ("zg_rails", ZG_RAIL + zg_place(ZG_RAIL, -1))):
    to_trimesh(mm).export(os.path.join(OUT_PREV, nm + ".stl"))
to_trimesh(handle(90.0)).export(os.path.join(OUT_PREV, "handle_raised.stl"))
to_trimesh(HANDLE_BUSHING + HANDLE_BUSHING.mirror([1, 0, 0])).export(os.path.join(OUT_PREV, "handle_bushings.stl"))
for _k in ZG_TIPS:                                   # lock pins (in assembly position): knob and key tip separately
    for _s, _sn in ((1, "right"), (-1, "left")):
        kn = union([(ZG_KNOB.translate([ZG_TX0 + ZG_SLOT_C, ZG_TY0 + ty, 0]) if _s > 0 else
                     ZG_KNOB.rotate([0, 0, 180]).translate([-(ZG_TX0 + ZG_SLOT_C), ZG_TY0 + ty, 0])) for ty in ZG_PIN_Y[_k]])
        tp = union([zg_pin_at(_k, _s, ty) - kn for ty in ZG_PIN_Y[_k]])
        to_trimesh(kn).export(os.path.join(OUT_PREV, f"zg_pin_knob_{_k}_{_sn}.stl"))
        to_trimesh(tp).export(os.path.join(OUT_PREV, f"zg_pin_tip_{_k}_{_sn}.stl"))

# =====================================================================
#  Single-plate layout (2-part case + all small parts)
# =====================================================================
PLATE_X, PLATE_Y = 420.0, 420.0     # printer bed (mm)
GAP = 8.0                           # gap between parts (enough for a 3 mm brim)
BRIM = 3.0


def at_origin(name, rot):
    m = PRINT_PARTS[name].rotate([0, 0, rot])
    b = m.bounding_box()
    return m.translate([-b[0], -b[1], -b[2]])


layout = []
x = 0.0
for name in ("case_left", "case_right"):                   # halves side by side (the 200 mm edge along X)
    m = at_origin(name, 90)
    layout.append((name, m.translate([x, 0, 0])))
    x += m.bounding_box()[3] + GAP
y0 = max(mm.bounding_box()[4] for _, mm in layout) + GAP
x = 0.0
for name, rot in (("sled_switch", 0), ("sled_pi5", 0), ("io_panel", 90)):      # small parts in a strip at the back
    m = at_origin(name, rot)
    layout.append((name, m.translate([x, y0, 0])))
    x += m.bounding_box()[3] + GAP

allb = [mm.bounding_box() for _, mm in layout]
bx0, by0 = min(b[0] for b in allb), min(b[1] for b in allb)
bx1, by1 = max(b[3] for b in allb), max(b[4] for b in allb)
bz1 = max(b[5] for b in allb)
dx, dy = PLATE_X / 2 - (bx0 + bx1) / 2, PLATE_Y / 2 - (by0 + by1) / 2
layout = [(n, mm.translate([dx, dy, 0])) for n, mm in layout]
need_x, need_y = bx1 - bx0 + 2 * BRIM, by1 - by0 + 2 * BRIM
assert need_x <= PLATE_X and need_y <= PLATE_Y, "parts do not fit on the bed"

PLATE_NAME = f"single_plate_{int(PLATE_X)}x{int(PLATE_Y)}"
scene = trimesh.Scene()
for n, mm in layout:
    scene.add_geometry(to_trimesh(mm), node_name=n, geom_name=n)
scene.export(PLATE_NAME + ".3mf")
trimesh.util.concatenate([to_trimesh(mm) for _, mm in layout]).export(PLATE_NAME + ".stl")
# v15: the single plate is ~954 g -> little margin on a 1 kg spool. The same layout split into two plates:
for pn, names in (("plate_1_case_halves", ("case_left", "case_right")),
                  ("plate_2_sleds_panel", ("sled_switch", "sled_pi5", "io_panel"))):
    sc = trimesh.Scene()
    for n, mm in layout:
        if n in names:
            sc.add_geometry(to_trimesh(mm), node_name=n, geom_name=n)
    sc.export(pn + ".3mf")
print(f"\n[{PLATE_NAME}] {len(layout)} parts; footprint {need_x:.0f} x {need_y:.0f} mm "
      f"(including brim), tallest part {bz1:.0f} mm")
