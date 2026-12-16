"""v15.2 verification: hardware mock-ups, collisions, assembly motions, bolts, cable routes.
Usage: python3 verification/assembly_check.py   (from the project folder)
It must end with "TOTAL ISSUES: 0"."""
import sys, os, math, numpy as np
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)
src = open('build.py').read().split('# =====================================================================\n#  Export')[0]
__file__ = os.path.join(BASE, 'build.py')
exec(src)

L, R = pieces2['case_left'], pieces2['case_right']
body = L + R
def v(a, b): return (a ^ b).volume()

# ---------------- hardware mock-ups (in assembly position) ----------------
# HAMTYSAN 10.1" (HCIK101V.CC): module 235 x 143 x 7.3 + driver board at the rear (position not in the drawing -> conservative:
# the whole rear face except the top/bottom BODY_IN margins is solid down to depth PANEL_T) + 90 degree HDMI and micro USB plugs
# on the connector edge (PORT_REACH outward from the edge, along the part of the edge between the corner stops).
_bw, _bh = PANEL_W/2 - BODY_IN, PANEL_H/2 - BODY_IN
glass = box(-PANEL_W/2, PANEL_W/2, PY0, PY0+GLASS_T, SCREEN_ZC-PANEL_H/2, SCREEN_ZC+PANEL_H/2)   # module (in the channel)
dbody = box(-PANEL_W/2 + PANEL_LIP + 1.0, PANEL_W/2 - BODY_IN, PY0+GLASS_T-0.01, PY1, SCREEN_ZC-_bh, SCREEN_ZC+_bh)   # board + components
_px0 = PORT_SIDE * PANEL_W/2
_pz = PANEL_H/2 - PORT_CORNER - CL - 0.5
dbody = dbody + box(*sorted((_px0, _px0 - PORT_SIDE * (PANEL_LIP + 1.5))), PY0+GLASS_T-0.01, PY1, SCREEN_ZC-_pz, SCREEN_ZC+_pz)  # board up to the edge
dports = box(*sorted((_px0, _px0 + PORT_SIDE * PORT_REACH)), PY0+GLASS_T-1.0, PY0+GLASS_T+25.0, SCREEN_ZC-_pz, SCREEN_ZC+_pz)
panel = glass + dbody + dports
sw = box(SW_X-SW_W/2, SW_X+SW_W/2, D-SW_D-0.5, D-0.5, pz, pz+SW_H)                       # TL-SG108
hub = box(HUB_X-HUB_W/2, HUB_X+HUB_W/2, T+0.3, T+0.3+HUB_D, HUB_Z0, HUB_Z0+HUB_H)        # UH700
hub_plugs = box(HUB_X-40, HUB_X+40, T+0.3+HUB_D, T+0.3+HUB_D+22, HUB_Z0+3, HUB_Z0+HUB_H-3)  # rear plugs (Micro-B + DC)
hub_front_plugs = box(HUB_X-HUB_W/2+8, HUB_X+HUB_W/2-8, -45, T+0.3, HUB_ZC-3.5, HUB_ZC+3.5)  # USB-A plugs (front)
pidum = box(pb_x0, pb_x1, pb_y0, pb_y1, board_z, board_z+1.6) + \
        box(pb_x0+2, pb_x1-2, pb_y1-21, pb_y1+2.5, board_z+1.6, board_z+17) + \
        box(pb_x0+8, pb_x1-4, pb_y0+12, pb_y0+62, board_z+1.6, board_z+16)                  # board + port block + Active Cooler
pi_gpio = box(pb_x0+1, pb_x0+6, pb_y0+7.1, pb_y0+57.9, board_z+1.6, board_z+10.1)
pi_idc = box(pb_x0-0.5, pb_x0+7.5, pb_y0+3, pb_y0+62, board_z+10.1, board_z+19)          # 40p IDC plug
# Plugs on the side edge of the Pi 5 (+X edge of the board; the ports overhang the edge by ~1.2 mm):
#  USB-C (v15.2): Delock 60048 angle adapter (25 x 12 x 9 mm; protrudes ~10 mm from the port, +-6 mm below/above the plug axis),
#  its female end faces FORWARD. The male plug of the straight 5 A extension (InLine 35776: plug moulding 29.6 x 11.9 x 7.2 mm, cable dia. 4.5-5)
#  goes into it on edge: 30 mm moulding (13.2 x 9 mm conservative section) + 14 mm strain relief. It cannot be fitted facing rearward: plug + strain relief would hit the HDMI1 plug head (21.5 mm from the port axis).
#  HDMI1: the 90 degree upward micro HDMI plug head of the FPC cable.
_pf = pb_x1 + 1.2
_uy, _uz = pb_y0 + 11.2, board_z + 3.2
usbc_adp = box(_pf, _pf + 10.2, _uy - 20.0, _uy + 7.5, _uz - 6.2, _uz + 6.2)
usbc_plug = box(_pf + 0.5, _pf + 9.5, _uy - 50.0, _uy - 19.9, _uz - 6.6, _uz + 6.6)
usbc_sr = cyl('y', (_pf + 5.0, _uz), _uy - 64.0, _uy - 49.9, 3.8)
usbc_head = usbc_adp + usbc_plug + usbc_sr
hdmi_head = box(_pf, _pf + 7.5, pb_y0 + 39.2 - 6.5, pb_y0 + 39.2 + 6.5, board_z - 0.6, board_z + 19.4)
pi_heads = usbc_head + hdmi_head
hat = box(PI_X-28, PI_X+28, 44, 109, pz+PI_STANDOFF, pz+PI_STANDOFF+1.6) + \
      box(PI_X-11, PI_X+11, 46, 106, pz+PI_STANDOFF+1.6, pz+PI_STANDOFF+5)                  # M.2 HAT+ + SSD
fan = box(FAN_X-FAN_S/2, FAN_X+FAN_S/2, D-T-FAN_T-0.05, D-T-0.05, FAN_Z-FAN_S/2, FAN_Z+FAN_S/2)
# I/O board (front face toward the panel: -X)
XB0 = XP1 + IO_GAP                         # board front face
iob = box(XB0, XB0+1.6, IO_YC-IO_BW/2, IO_YC+IO_BW/2, IO_ZC-IO_BH/2, IO_ZC+IO_BH/2)
conns = []
for ref, c in _IOG['conns'].items():
    bx0, by0, bx1, by1 = c['bbox']
    ya, za = io_yz(bx1, by1); yb, zb = io_yz(bx0, by0)
    conns.append(box(XB0 - c['height'], XB0, ya + 0.05, yb - 0.05, za + 0.05, zb - 0.05))
io_front = union(conns)
j1y0, j1z = io_yz(81.87, 57.42)[0], io_yz(0, 57.42)[1]
j1y1 = io_yz(30.07, 0)[0]
io_back = box(XB0+1.6, XB0+1.6+10, j1y0, j1y1, j1z-2.6, j1z+2.6) + \
          box(XB0+1.6+3.5, XB0+1.6+3.5+9, j1y0-1, j1y1+1, j1z-4.5, j1z+4.5)               # stacking tail + IDC plug
fy, fzz = io_yz(106.0, 58.4)
io_back = io_back + box(XB0+1.6, XB0+1.6+12, fy-5.5, fy+5.5, fzz-3.5, fzz+3.5) + \
          box(XB0+1.6+11.5, XB0+1.6+22, fy-5.5, fy+5.5, fzz-3, fzz+3)                       # fan header + plug
ey, ez = io_yz(110.54, 12.5)                                                            # J22 display 5V
io_back = io_back + box(XB0+1.6, XB0+1.6+8.5, ey-4.0, ey+4.0, ez-1.3, ez+1.3) + \
          box(XB0+1.6+8.5, XB0+1.6+22, ey-4.2, ey+4.2, ez-1.5, ez+1.5)                     # header + 3-way plug/cable
ioboard = iob + io_front + io_back
IOASM = IO_PANEL + ioboard

objs = {'left': L, 'right': R, 'pi_sled': PI_SLED, 'sw_sled': SW_SLED, 'io_panel': IO_PANEL}
names = list(objs); bad = 0
for i in range(len(names)):
    for j in range(i+1, len(names)):
        x = v(objs[names[i]], objs[names[j]])
        if x > 0.01: print('COLLISION', names[i], names[j], round(x, 2)); bad += 1
allp = union(list(objs.values()))
hw = {'display': panel, 'switch': sw, 'hub': hub, 'hub_rear_plugs': hub_plugs, 'hub_front_plugs': hub_front_plugs,
      'pi': pidum, 'pi_gpio': pi_gpio, 'pi_idc': pi_idc, 'm2_hat': hat, 'fan': fan,
      'io_board': iob, 'io_back': io_back, 'pi_side_plugs': pi_heads}
for k, d in hw.items():
    x = v(d, allp)
    if x > 0.01: print('HARDWARE-CASE COLLISION', k, round(x, 2)); bad += 1
hk = list(hw)
for i in range(len(hk)):
    for j in range(i+1, len(hk)):
        x = v(hw[hk[i]], hw[hk[j]])
        if x > 0.01: print('HARDWARE-HARDWARE COLLISION', hk[i], hk[j], round(x, 2)); bad += 1
# the front-face connectors must pass through the panel cutouts only
x = v(io_front, allp)
print('I/O connectors, intersection volume with panel/case:', round(x, 3)); bad += x > 0.01
# access to the connector top faces from outside the panel (clear through the depth of the cutout)
reach = []
for ref, c in _IOG['conns'].items():
    bx0, by0, bx1, by1 = c['bbox']
    ya, za = io_yz(bx1, by1); yb, zb = io_yz(bx0, by0)
    tube = box(XP0 - 30, XB0 - 0.01, ya + 0.1, yb - 0.1, za + 0.1, zb - 0.1)
    if v(tube, allp) > 0.01: reach.append(ref)
    reach_top = XB0 - c['height']
    print(f"  {ref:4s} {c['label'][:14]:14s} top face is {XP0 - reach_top:+5.1f} mm outside the panel's outer face")
print('Direct access to all connectors from outside:', 'OK' if not reach else reach); bad += bool(reach)

def sweep(mov, fixed, vec, steps):
    out = []
    for s in steps:
        x = v(mov.translate([vec[0]*s, vec[1]*s, vec[2]*s]), fixed)
        if x > 0.05: out.append((round(float(s), 1), round(x, 1)))
    return out

HUBA = hub + hub_plugs
tests = {
 'hub slides into the right half from the left (+X)': sweep(HUBA, R, (-1, 0, 0), np.arange(0, 175, 1.0)),
 'display slides into the left half': sweep(panel, L + fan, (1, 0, 0), np.arange(0.2, 140, 1.0)),
 'right half (+hub) joins onto the left half': sweep(R + HUBA, L + panel + fan, (1, 0, 0), np.arange(0.2, 40, 0.4)),
 'switch sled is pushed in (first)': sweep(SW_SLED + sw, body + HUBA, (0, 1, 0), np.arange(0.2, 125, 1.0)),
 'Pi sled (+Pi, IDC, HAT, side plugs) is pushed in': sweep(PI_SLED + pidum + pi_idc + hat + pi_heads, body + HUBA + fan + SW_SLED + sw,
                                                     (0, 1, 0), np.arange(0.2, 175, 1.0)),
 'I/O panel + board is fitted from the side': sweep(IOASM, body + PI_SLED + pidum + pi_idc + hat + fan, (-1, 0, 0), np.arange(0.2, 40, 0.4)),
}
for k, r in tests.items():
    print(f"{k:40s} {'OK' if not r else r[:6]}")
    bad += bool(r)
# is the hub held in place? (shifted 1 mm in each direction it must touch the case; -Y front wall, +Z lip/top)
holds = {}
for nm, d in (('-X', (-1, 0, 0)), ('+X', (1, 0, 0)), ('-Y', (0, -1, 0)), ('+Y', (0, 1, 0)), ('-Z', (0, 0, -1)), ('+Z', (0, 0, 1))):
    holds[nm] = round(v(hub.translate([d[0]*1.0, d[1]*1.0, d[2]*1.0]), body), 2)
print('hub shifted 1 mm -> contact volume with the case:', holds, '(+Z: lip at the ends only)')
# ---------------- display (HAMTYSAN 10.1") ----------------
# shifted 1 mm in each direction the module must touch the case (the channel holds the module in every direction)
gh = {}
for nm, d in (('-X', (-1, 0, 0)), ('+X', (1, 0, 0)), ('-Y', (0, -1, 0)), ('+Y', (0, 1, 0)), ('-Z', (0, 0, -1)), ('+Z', (0, 0, 1))):
    gh[nm] = round(v(glass.translate([d[0], d[1], d[2]]), body), 1)
print('display module shifted 1 mm -> contact volume with the case:', gh)
bad += any(x < 1.0 for x in gh.values())
# the lip/strip/stops touch the module edge only: a 1 mm margin around the rear board zone and the connector zone is clear
grow = box(-PANEL_W/2 + PANEL_LIP + 0.5, PANEL_W/2 - BODY_IN + 1, PY0+GLASS_T+0.05, PY1, SCREEN_ZC-_bh-1, SCREEN_ZC+_bh+1) + \
       box(*sorted((_px0, _px0 - PORT_SIDE * (PANEL_LIP + 2.5))), PY0+GLASS_T+0.05, PY1, SCREEN_ZC-_pz-1, SCREEN_ZC+_pz+1)
x = v(grow, body); print('1 mm clearance around the display rear board zone:', 'OK' if x < 0.01 else f'TOUCHING {x:.1f} mm3'); bad += x >= 0.01
x = v(dports, body); print(f'connector edge: {PORT_REACH} mm outward, along {2*_pz:.0f} mm the 90 degree plug zone is clear:',
                           'OK' if x < 0.01 else f'TOUCHING {x:.1f} mm3'); bad += x >= 0.01
# front seating and rear lip contact areas (along the glass edge)
gout = box(-PANEL_W/2, PANEL_W/2, 0, 1, SCREEN_ZC-PANEL_H/2, SCREEN_ZC+PANEL_H/2)
fa = v(gout.scale([1, 0.2, 1]).translate([0, PF - 0.2, 0]), body) / 0.2
ra = v(gout.scale([1, 0.2, 1]).translate([0, PG1, 0]), body) / 0.2
print(f'module front seating area {fa:.0f} mm2, rear lip area {ra:.0f} mm2')
bad += fa < 1200 or ra < 1000
# the window must not cut into the active area (222.72 x 125.28): even if the active area is offset +-1.5 (X) / +-1.5 (Z) relative to the module centre
AW, AH = 222.72 / 2, 125.28 / 2
offs = [(sx * 1.5, sz * 1.5) for sx in (-1, 0, 1) for sz in (-1, 0, 1)]
hid = [(ox, oz) for ox, oz in offs
       if v(box(ox - AW, ox + AW, -20, PY0 - 0.01, SCREEN_ZC + oz - AH, SCREEN_ZC + oz + AH), body) > 0.01]
print('active area fully visible through the window (including offset):', 'OK' if not hid else hid); bad += bool(hid)
print(f'window margin: horizontal {VIEW_W/2-AW:.1f} mm, vertical {VIEW_H/2-AH:.1f} mm (each side); front seating margin of the module: '
      f'horizontal {(PANEL_W-VIEW_W)/2:.1f} mm, vertical {(PANEL_H-VIEW_H)/2:.1f} mm')

# fan grille: open fraction of the impeller area
ring = cyl('y', (FAN_X, FAN_Z), D - T - 0.5, D + 0.5, 28.5) - cyl('y', (FAN_X, FAN_Z), D - T - 0.5, D + 0.5, 10)
wall = box(FAN_X - 32, FAN_X + 32, D - T, D, FAN_Z - 32, FAN_Z + 32) ^ ring
openf = 1 - v(wall, body) / wall.volume()
print(f'fan grille open area ratio (Ø20-57 ring): {openf*100:.0f} %')
# fan screw holes: there is a hole in the case, aligned with the fan holes
for sx in (-1, 1):
    for sz in (-1, 1):
        hp = cyl('y', (FAN_X + sx*25, FAN_Z + sz*25), D - T - 0.2, D + 0.2, 1.6)
        if v(hp, body) > 0.01: print('FAN SCREW HOLE BLOCKED', sx, sz); bad += 1
# air intake/exhaust areas
def area_open(m_cut):
    return m_cut.volume()
print('ventilation cutout volume (info):', round(VENTS.volume() / 1000, 1), 'cm3')

# ---------------- bolts ----------------
def seg_cyl(p0, p1, r):
    p0, p1 = np.array(p0, float), np.array(p1, float); d = p1 - p0; ax = np.argmax(np.abs(d))
    lo, hi = min(p0[ax], p1[ax]), max(p0[ax], p1[ax])
    if ax == 2: return cyl("z", (p0[0], p0[1]), lo, hi, r)
    if ax == 1: return cyl("y", (p0[0], p0[2]), lo, hi, r)
    return cyl("x", (p0[1], p0[2]), lo, hi, r)
bolts = []
for y in XBOLTS_FLOOR: bolts.append((f"X floor y={y}", (-7.5, y, 0), (-7.5, y, 10), (-7.5, y, T+FIT), (-7.5, y, T+FIT+5.7)))
for z in XBOLTS_BACK: bolts.append((f"X rear z={z}", (-7.5, D, z), (-7.5, D-10, z), (-7.5, D-T-FIT, z), (-7.5, D-T-FIT-5.7, z)))
bolts.append(("X top", (-7.5, XBOLT_TOP_Y, H-PK_DEPTH), (-7.5, XBOLT_TOP_Y, H-PK_DEPTH-10), (-7.5, XBOLT_TOP_Y, XZT-FIT), (-7.5, XBOLT_TOP_Y, XZT-FIT-5.7)))
for x in SLED_SCREWS_X: bolts.append((f"sled x={x}", (x, D+3, FLANGE_SCREW_Z), (x, D-7, FLANGE_SCREW_Z), (x, D, FLANGE_SCREW_Z), (x, D-5.7, FLANGE_SCREW_Z)))
for (y, z) in IO_SCREWS: bolts.append((f"I/O panel y={y:.0f} z={z:.0f}", (XP0, y, z), (XP0+10, y, z), (XO, y, z), (XO+7.5, y, z)))
okb = True
everything = allp
for name, head, tip, i0, i1 in bolts:
    h = np.array(head, float); t = np.array(tip, float); dd = (t-h)/np.linalg.norm(t-h)
    passage = v(seg_cyl(head, tip, 1.25), everything)
    wl = v(seg_cyl(i0, i1, 3.0) - seg_cyl(i0, i1, 2.15), everything) / (math.pi*(9-2.15**2)*np.linalg.norm(np.array(i1)-np.array(i0)))
    seat = v(seg_cyl(h + dd*0.05, h + dd*1.0, 2.7) - seg_cyl(h + dd*0.05, h + dd*1.0, 1.9), everything)
    hs = v(seg_cyl(h - dd*2.5, h - dd*0.05, 2.7), everything)
    tz = v(seg_cyl(t - dd*0.5, t + dd*0.5, 1.25), everything)
    ok = passage < 0.01 and wl > 0.9 and seat > 1 and hs < 0.01 and tz < 0.01
    okb &= ok
    if not ok: print('BOLT ISSUE', name, round(passage, 3), round(wl, 2), round(seat, 2), round(hs, 3), round(tz, 3))
print(f'{len(bolts)} bolts:', 'ALL OK' if okb else 'ISSUES FOUND'); bad += (not okb)
# I/O board standoffs: M2.5 self-tapping (hole 2.2, standoff Ø5.6), from behind the board
for hx, hy in _IOG['holes']:
    y, z = io_yz(hx, hy)
    m = v(cyl('x', (y, z), XP1, XB0, 2.6) - cyl('x', (y, z), XP1, XB0, 1.2), IO_PANEL) / (math.pi*(2.6**2-1.2**2)*IO_GAP)
    hole = v(cyl('x', (y, z), XP0+0.7, XB0, 1.05), IO_PANEL)
    if m < 0.95 or hole > 0.01: print('BOARD STANDOFF ISSUE', hx, hy, m, hole); bad += 1

# ---------------- cable routes (approximate lengths) + collision with case/devices + exit slots ----------------
def pl(pts): return sum(np.linalg.norm(np.subtract(pts[i+1], pts[i])) for i in range(len(pts)-1))
def tube(pts, d):
    sp = M.sphere(d / 2, 16)
    return union([M.batch_hull([sp.translate(list(pts[i])), sp.translate(list(pts[i+1]))]) for i in range(len(pts) - 1)])
NX = PI_X + 35.0                                   # centre (X) of the bottom-open cable slot in the rear panel of the Pi sled
pu3 = (PI_X + 6, D + 3, board_z + 8)               # Pi USB 3 (blue) - approximate
pu2 = (PI_X - 12, D + 3, board_z + 8)              # Pi USB 2 - approximate
sw_l = (SW_X - SW_W/2 + 12, D - SW_D - 0.5 - 10, pz + 12)   # if the switch DC inlet is on the left (outlet of the 90 degree adapter)
sw_r = (SW_X + SW_W/2 - 12, D - SW_D - 0.5 - 10, pz + 12)   # ... if it is on the right
scr_p = (PORT_SIDE * (PANEL_W/2 + 8), PY0 + GLASS_T + 22, SCREEN_ZC)     # cable exit of the display's 90 degree plugs
# (name, inner route [inside the case, collision check], outer route [outside the case], diameter mm, available cable mm)
C = [
 ('Pi USB-C -> angle adapter + straight 5 A extension (0.5 m)', [(_pf + 5.0, _uy - 64.0, _uz), (_pf + 5.0, _uy - 77.0, _uz + 0.5),
     (_pf + 5.0, _uy - 86.0, _uz + 8.0), (_pf + 5.0, _uy - 78.0, _uz + 15.5), (_pf + 5.0, _uy - 62.0, _uz + 10.5),
     (_pf + 5.5, _uy + 9.0, _uz + 10.2), (_pf + 11.3, _uy + 19.0, _uz + 6.0), (-57.5, 170, 7.0),
     (NX, 190, 5.0), (NX, D + 0.5, 5.0)], [(NX, D + 40, 5.0)], 5.0, 500),
 ('HDMI1 -> display, FPC 0.5 m', [(_pf + 3.75, pb_y0 + 39.2, board_z + 21.5), (-65, pb_y0 + 39.2, 70), (-65, 36, 70), (-65, 36, SCREEN_ZC - 5),
     scr_p], [], 3.0, 500),
 ('Display micro USB (90 degree, 1 m) -> Pi USB 2', [scr_p, (-122, 32, SCREEN_ZC - 20), (-122, 32, 40), (-63, 36, 8), (-60, 58, 3.6),
     (-60, 190, 3.6), (NX, D + 0.5, 5.0)], [(NX, D + 25, 5.0), (pu2[0], D + 25, pu2[2]), pu2], 3.5, 1000),
 ('UH700 Micro-B (1 m, from the box) -> Pi USB 3', [(HUB_X, T+0.3+HUB_D+22.5, HUB_ZC), (HUB_X, 93, 38), (-57, 93, 38), (-57, 165, 22),
     (-63, 190, 10), (NX, D + 0.5, 9.0)], [(NX, D + 25, 9.0), (pu3[0], D + 25, pu3[2]), pu3], 5.5, 1000),
 ('UH700 12 V (power adapter cable ~1.5 m)', [(HUB_X + 30, T+0.3+HUB_D+22.5, HUB_ZC), (HUB_X + 30, 95, 40), (-56, 95, 40), (-56, 165, 27),
     (-63, 190, 14), (NX, D + 0.5, 13.0)], [(NX, D + 60, 13.0)], 3.5, 1500),
 ('Switch DC (inlet on left; power adapter ~1.5 m)', [sw_l, (sw_l[0], 84, 6.0), (-56, 86, 3.6), (-56, 190, 3.6), (NX, D + 0.5, 17.0)],
     [(NX, D + 60, 17.0)], 3.5, 1500),
 ('Switch DC (inlet on right, L adapter; power adapter ~1.5 m)', [(sw_r[0] - 65.0, D - SW_D - 16.0, pz + 12.0), (sw_r[0] - 79.0, D - SW_D - 17.0, pz + 9.0), (sw_r[0] - 82.0, D - SW_D - 23.0, 8.0),
     (sw_r[0] - 74.0, D - SW_D - 26.0, 4.5), (100, 73, 4.5), (121, 80, 4.5), (121, 190, 5.0), (122, D + 0.5, 6.0)],
     [(122, D + 60, 6.0)], 3.5, 1500),
 ('Joy-it fan (10 cm) + 2 x 30 cm Dupont -> J15', [(FAN_X-14, D-T-FAN_T-3, FAN_Z-14), (-100, D-T-FAN_T-6, FAN_Z-30), (-100, fy, fzz),
     (XB0+1.6+22, fy, fzz)], [], 2.5, 400),
 ('40p ribbon Pi -> J1 (15 cm)', [(pb_x0+3.5, pb_y0+32, board_z+19), (pb_x0+3.5, pb_y0+32, board_z+40), (XB0+1.6+12.5+10, j1y0/2+j1y1/2, j1z-20),
     (XB0+1.6+12.5+10, (j1y0+j1y1)/2, j1z), (XB0+1.6+12.5, (j1y0+j1y1)/2, j1z)], [], 1.0, 150),
]
OBST = body + PI_SLED + SW_SLED + IO_PANEL + iob + io_back + hub + hub_plugs + sw + pidum + pi_idc + hat + fan + glass + dbody + pi_heads
for nm, inn, out, dia, have in C:
    lng = pl(inn + out)
    t = tube(inn[1:-1] if len(inn) > 3 else inn, dia) if len(inn) >= 2 else None
    hit = v(tube(inn, dia) - box(-W, W, -50, D + 50, -50, H + 50).translate([0, 0, 0]) if False else tube(inn, dia), OBST)
    # the start/end connectors themselves: the first and last 6 mm are excluded (touching the plug body is natural)
    ends = M.sphere(6.0, 16).translate(list(inn[0])) + M.sphere(6.0, 16).translate(list(inn[-1]))
    hit = v(tube(inn, dia) - ends, OBST)
    ok = lng * 1.25 < have and hit < 1.0
    print(f"cable {nm:44s} route ~{lng:5.0f} mm / {have} mm, case/device collision {hit:5.1f} mm3 -> {'OK' if ok else 'ISSUE'}")
    bad += not ok
# exit slots: the cross-section of the cable bundle must be less than 50% of the free cross-section
def free_area(x0, x1, z0, z1, y0, y1):
    slab = box(x0, x1, y0, y1, z0, z1)
    return (slab - (body + PI_SLED + SW_SLED)).volume() / (y1 - y0)
for nm, (x0, x1), ys, names in (('Pi sled cable slot', (NX - 6, NX + 6), ((D - 2, D - 1), (D + 1, D + 2)),
                                 ('Pi USB-C', 'Display micro', 'UH700 Micro', 'UH700 12', 'Switch DC (inlet on left')),
                                ('right rear switch DC slot', (112, 130), ((D - 2, D - 1),), ('Switch DC (inlet on right',))):
    fa = min(free_area(x0, x1, -1, 40, *y) for y in ys)
    ca = sum(math.pi / 4 * c[3] ** 2 for c in C if c[0].startswith(names))
    print(f'{nm}: free cross-section {fa:.0f} mm2, cables passing through {ca:.0f} mm2 ({100 * ca / fa:.0f}%)', '-> OK' if ca < 0.5 * fa else '-> TIGHT')
    bad += ca >= 0.5 * fa
# the Pi's side plugs and cables: with the sled installed they do not touch the switch sled or the switch (also checked above via 'pi_side_plugs')
print(f"Pi side plugs <-> switch sled + switch: {v(pi_heads, SW_SLED + sw):.3f} mm3, rear wall (while the sled is pushed in): see above")
# v15.2: the loop zone of the USB-C extension (in front of the strain relief; the cable turns up and back and runs rearward over the plug) must be clear
_loop = box(_pf + 1.5, _pf + 8.5, 36.0, _uy - 64.0, 5.0, 31.0)
x = v(_loop, body + PI_SLED + SW_SLED + sw + hub + hub_plugs + hat + pidum + glass + dbody + dports)
print(f"USB-C loop zone (Y 36-{_uy - 64.0:.0f}, Z 5-31) case/device: {x:.2f} mm3 ->", 'OK' if x < 0.5 else 'ISSUE'); bad += x >= 0.5
# if the loop is too tight the cable is laid over the front section of the sled (HAT mount) or into the space in front of the switch: both must be clear
for _nm, _z in (('above the sled front section', box(-108.0, _pf + 8.5, 42.0, _uy - 20.0, 15.0, 33.0)), ('in front of the switch', box(_pf + 8.5, -22.0, 36.0, 88.0, 5.0, 31.0))):
    x = v(_z, body + PI_SLED + SW_SLED + sw + hub + hub_plugs + hat + pidum + pi_idc + glass + dbody + dports)
    print(f"USB-C cable allowance, {_nm}: {x:.2f} mm3 ->", 'OK' if x < 0.5 else 'ISSUE'); bad += x >= 0.5
# largest protrusion that can pass through the Pi bay opening (for +-6.2 mm about the plug axis), in 0.5 mm steps
_ok = 0.0
for _d in np.arange(9.0, 14.1, 0.5):
    _b = box(_pf, _pf + _d, D - 8.0, D + 1.0, _uz - 6.2, _uz + 6.2)
    if v(_b, body) < 0.01: _ok = _d
print(f"Pi bay opening: a plug head protruding {_ok:.1f} mm from the port (12.4 mm tall) passes; the adapter is 10.2 mm ->", 'OK' if _ok >= 11.0 else 'ISSUE'); bad += _ok < 11.0
# the switch's power plug: Delock 80794 L adapter (30 x 24 x 11 mm) + body of the power adapter's plug (dia. 11, 35 mm). According to the TP-Link manual
# the inlet is at the right end of the switch's rear panel = on the right in the case when seen from the front; the plug turns toward the middle (left).
def dc_env(x, sgn):
    face = D - SW_D - 0.5; zc_ = pz + 12.0
    return box(x - 5.5, x + 5.5, face - 21.0, face, zc_ - 5.5, zc_ + 5.5) + \
           box(*sorted((x - sgn * 5.5, x + sgn * 30.0)), face - 21.0, face - 10.0, zc_ - 5.5, zc_ + 5.5) + \
           box(*sorted((x + sgn * 30.0, x + sgn * 65.0)), face - 21.0, face - 10.0, zc_ - 5.5, zc_ + 5.5)
_st = body + HUBA + fan + PI_SLED + pidum + pi_idc + hat + pi_heads + glass + dbody
for nm_, x_, sg_, must in (('on right (expected), plug to the left', sw_r[0], -1, True), ('on left, plug to the right', sw_l[0], 1, False)):
    e_ = dc_env(x_, sg_); s_ = v(e_, _st); r_ = sweep(SW_SLED + sw + e_, body + HUBA, (0, 1, 0), np.arange(0.2, 125, 1.0))
    ok_ = s_ < 0.05 and not r_
    print(f"switch DC L adapter, inlet {nm_}: in place {s_:.2f} mm3, while the sled is pushed in {'no contact' if not r_ else r_[:2]} ->",
          'OK' if ok_ else ('ISSUE' if must else 'TIGHT (plug body must be at most 10 mm in diameter)'))
    bad += (not ok_) and must

# ---------------- feet: 4 foot pods (the front ones hinged) + folding legs ----------------
blocks = HB_R + HB_L
rears = RP_R + RP_L
x = v(PODS, body); print('foot pods are not embedded in the case (contact only):', 'OK' if x < 0.01 else round(x, 2)); bad += x >= 0.01
# are the pads hidden inside the foot pods: every part of the case below the floor must lie within the outer volume of a pod
shells = union([pod_base(s * HBX['x0'], s * HBX['x1'], *py) if s > 0 else pod_base(-HBX['x1'], -HBX['x0'], *py)
                for s in (1, -1) for py in POD_Y])
if ZG_ENABLE:   # the ZipGrid pads are hidden in the pockets of the hinge rail (rail X 125..135, Y 42..158, up to the floor)
    shells = shells + union([zg_place(box(ZG_RAIL_X0, W / 2, ZG_Y0, ZG_Y1, ZG_RAIL_Z[0], 0.0), s) for s in (1, -1)])
below = body ^ box(-W, W, -10, D + 10, -FOOT_H - 1, -0.05)
x = (below - shells).volume(); print(f'case material below the floor outside the foot pods: {x:.3f} mm3 ->', 'OK (pads hidden)' if x < 0.01 else 'VISIBLE')
bad += x >= 0.01
# does the top face of the foot pod sit flush on the floor (contact area between the floor underside and the pod)
for nm, py in zip(('front', 'rear'), POD_Y):
    top = pod_base(HBX['x0'], HBX['x1'], *py) ^ box(-W, W, -10, D + 10, -0.05, 0.0)
    flat = body ^ box(HBX['x0'], HBX['x1'], py[0], py[1], 0.0, 0.05)
    print(f'{nm} foot pod top face: {top.volume() / 0.05:.0f} mm2, floor above it {flat.volume() / 0.05:.0f} mm2')
# the floor ventilation slots are not blocked by the foot pods
fp = union([box(s * HBX['x0'], s * HBX['x1'], py[0], py[1], -1, T + 1) if s > 0 else box(-HBX['x1'], -HBX['x0'], py[0], py[1], -1, T + 1)
            for s in (1, -1) for py in POD_Y])
x = v(VENTS ^ box(-W, W, -10, D + 10, -1, T + 1), fp)
print(f'floor slots covered by the foot pods: {x:.3f} mm3 ->', 'OK' if x < 0.01 else 'BLOCKED'); bad += x >= 0.01
for mode in ('closed', '6', '12'):
    ls = leg_set(mode)
    x1, x2 = v(ls, body), v(ls, PODS)
    print(f'legs {mode:6s}: case {x1:.3f}, foot pods {x2:.3f} mm3 ->', 'OK' if max(x1, x2) < 0.01 else 'COLLISION'); bad += max(x1, x2) >= 0.01
# stops at both ends: cannot rotate upward past the folded position or forward past the open position
for (nm, Lg, beta), sl in zip(LEGS, (HBX['s1'], HBX['s2'])):
    over = v(leg_part(Lg, 90.0 - beta + 1.0, +1, sl), HB_R)
    under = v(leg_part(Lg, -3.0, +1, sl), HB_R)
    print(f'leg {nm}: 1 degree past the open position -> pod contact {over:.1f} mm3, 3 degrees above the folded position -> {under:.1f} mm3')
    bad += over < 0.1 or under < 0.1        # >0: bearing on the stop within 1 degree (hard contact)
# fold-retaining magnets: do they seat in their pockets, do they face each other when folded, do they touch anything when open
for (nm, Lg, beta), sl in zip(LEGS, (HBX['s1'], HBX['s2'])):
    for side, blk in ((+1, HB_R), (-1, HB_L)):
        ml, mb = magnets(Lg, 0.0, side, sl)
        leg0 = leg_part(Lg, 0.0, side, sl)
        e1, e2, e3 = v(ml, leg0), v(mb, blk), v(ml, mb)
        bl, bb = ml.bounding_box(), mb.bounding_box()
        gap = bb[2] - bl[5]
        off = math.hypot((bl[0] + bl[3]) / 2 - (bb[0] + bb[3]) / 2, (bl[1] + bl[4]) / 2 - (bb[1] + bb[4]) / 2)
        mo, _ = magnets(Lg, 90.0 - beta, side, sl)
        e4 = v(mo, blk) + v(mo, body)
        ok = max(e1, e2, e3, e4) < 0.01 and 0.2 < gap < 1.0 and off < 0.01
        if side > 0:
            print(f'magnet {nm}: in pocket {e1:.3f}/{e2:.3f} mm3, gap when folded {gap:.2f} mm, axis offset {off:.2f} mm, '
                  f'contact when open {e4:.3f} mm3 ->', 'OK' if ok else 'ISSUE')
        bad += not ok
# tilt: the case rests on the rear edge of the rear feet and on the leg tips; find the desk plane from the geometry
def mesh_pts(m):
    mm = m.to_mesh(); return np.asarray(mm.vert_properties)[:, :3]
# the pads inside the foot pods cannot reach the desk -> removed from the case
rest_pts = np.vstack([mesh_pts(body - shells), mesh_pts(blocks), mesh_pts(sw), mesh_pts(pidum), mesh_pts(hub), mesh_pts(PI_SLED), mesh_pts(SW_SLED)])
def low(pts, th):
    t = math.radians(th); return np.min(pts[:, 2] * math.cos(t) - pts[:, 1] * math.sin(t))
lvl = -FOOT_H
print(f'flat: all legs closed, height above the desk: floor {FOOT_H:.0f} mm, underside of the sleds {FOOT_H + T:.1f} mm')
for mode in ('6', '12'):
    lp = mesh_pts(leg_set(mode)); back = mesh_pts(rears)
    lo, hi = 0.0, 30.0
    for _ in range(60):                      # the angle at which leg tip height = rear foot height
        mid = (lo + hi) / 2
        if low(lp, mid) < low(back, mid): lo = mid
        else: hi = mid
    th = (lo + hi) / 2
    gap = low(rest_pts, th) - low(back, th)
    print(f'tilt mode {mode:2s}: display {th:4.1f} degrees back; next lowest point {gap:4.1f} mm above the desk ->', 'OK' if gap > 2 else 'TOUCHING')
    bad += gap <= 2
# tipping: centre of mass estimate (kg; mm)
masses = [(0.81, (0, 100, 140)), (0.45, (0, 16, SCREEN_ZC)), (0.20, (HUB_X, 35, HUB_ZC)), (0.30, (SW_X, 150, 17)),
          (0.12, (PI_X, 150, 18)), (0.05, (-130, 120, 138)), (0.10, (0, 150, 25)), (0.10, (0, 100, 100)), (0.05, (0, 30, -10))]
mt = sum(m for m, _ in masses); com = np.sum([m * np.array(p) for m, p in masses], axis=0) / mt
t = math.radians(12.5)
yb, zb = POD_Y[1][1] - POD_C, -FOOT_H                     # rear contact edge (bottom rear edge of the rear foot pod)
arm = (com[1] - yb) * math.cos(t) + (com[2] - zb) * math.sin(t)        # (-) = in front of the contact
h_touch = (SCREEN_ZC - zb) * math.cos(t) - (0 - yb) * math.sin(t) * 0  # height of the touch point (approximate)
f_tip = mt * 9.81 * (-arm) / (h_touch * 1.0)
print(f'mass ~{mt:.1f} kg, centre of gravity Y {com[1]:.0f} Z {com[2]:.0f}; at 12 degrees it is {-arm:.0f} mm in front of the rear contact; '
      f'does not tip over unless the display is pushed with ~{f_tip:.0f} N (≈{f_tip/9.81:.1f} kg)')
bad += arm >= 0 or f_tip < 5
print('TOTAL ISSUES:', bad)

# save the mock-ups for preview
import trimesh
def tm(m):
    mm = m.to_mesh(); return trimesh.Trimesh(mm.vert_properties[:, :3], mm.tri_verts)
os.makedirs('preview', exist_ok=True)
for i, (nm, inn, out, dia, have) in enumerate(C):
    tm(tube(inn + out, max(dia, 3.0))).export(f'preview/cable_{i}.stl')
for k, d in (('dummy_display', glass + dbody), ('dummy_display_plugs', dports), ('dummy_pi_plugs', pi_heads), ('dummy_switch', sw), ('dummy_hub', hub), ('dummy_pi', pidum + pi_gpio), ('dummy_hat', hat),
             ('dummy_fan', fan), ('dummy_io_board', ioboard), ('io_panel', IO_PANEL), ('foot_blocks', PODS)):
    tm(d).export(f'preview/{k}.stl')
