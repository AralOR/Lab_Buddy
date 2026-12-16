"""Folding carry handle check (v15). Usage: python3 verification/handle_check.py"""
import os, math, numpy as np
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)
src = open('build.py').read().split('# =====================================================================\n#  Export')[0]
__file__ = os.path.join(BASE, 'build.py')
exec(src)
def v(a, b): return (a ^ b).volume()
bad = 0
def rep(name, ok, extra=""):
    global bad
    print(f"{name:66s} {'OK' if ok else 'ISSUE'} {extra}")
    bad += (not ok)

body = pieces2["case_right"] + pieces2["case_left"]
bushings = HANDLE_BUSHING + HANDLE_BUSHING.mirror([1, 0, 0])
# screw (at both ends): head O5.5 x 3, seats on the bushing flange (the flange replaces a washer)
W_T, HEAD_L, SCR_L = HANDLE_FL[1], 3.0, 16.0
x_in = HANDLE_X1 + HANDLE_GAP - HANDLE_BUSH[2]                      # inner end of the bushing body (the flange is inboard of this)
screws = []
for s_ in (1, -1):
    hd = cyl("x", (HANDLE_PY, HANDLE_PZ), x_in - W_T - HEAD_L, x_in - W_T, 2.75) if s_ > 0 else \
        cyl("x", (HANDLE_PY, HANDLE_PZ), -x_in + W_T, -x_in + W_T + HEAD_L, 2.75)
    screws.append(hd)
screws = union(screws)
tip_x = x_in - W_T + SCR_L
fixed = body + bushings + screws

# 1) folded
rep("folded: handle does not touch the case / bushings / screws", v(HANDLE, fixed) < 0.01, f"{v(HANDLE, fixed):.3f} mm3")
zt = HANDLE.bounding_box()[5]
rep(f"folded: handle is below the top surface (recessed), {H - zt:.1f} mm", 0 < H - zt <= 1.0)
b = HANDLE.bounding_box()
rep(f"folded: clearances in the tray front {b[1] - PK_Y0:.1f} / rear (finger clearance) {PK_Y1 - b[4]:.1f} / side {PK_XV - b[3]:.1f} mm",
    b[1] - PK_Y0 >= 1.0 and PK_Y1 - b[4] >= 10.0 and PK_XV - b[3] >= 0.3)
# 2) sweep
worst, stop = 0.0, None
for a in np.arange(0, 90.01, 2.5):
    x = v(handle(a), fixed)
    worst = max(worst, x)
for a in np.arange(90, 140, 1.0):
    if v(handle(a), body) > 0.5:
        stop = a; break
rep("touches nothing while being raised 0..90 degrees (2.5 deg steps)", worst < 0.01, f"worst {worst:.3f} mm3")
rep(f"natural forward stop: bears on the front edge of the tray at ~{stop:.0f} degrees", stop is not None and 92 <= stop <= 125)
# 3) upright
d = handle(90)
bb = d.bounding_box()
bar_bottom = HANDLE_PZ + HANDLE_L - HANDLE_BW / 2
rep(f"upright: underside of the grip bar is {bar_bottom - H:.1f} mm above the top surface (finger clearance)", bar_bottom - H >= 35)
rep(f"upright: grip span {2 * HANDLE_X0:.0f} mm (4 fingers + glove >= 100)", 2 * HANDLE_X0 >= 100)
# centre of gravity: same estimate as assembly_check (Y 87, Z 106)
cgy, cgz = 87.0, 106.0
tilt = math.degrees(math.atan2(cgy - HANDLE_PY, HANDLE_PZ - cgz))
rep(f"tilt when hanging {tilt:+.1f} degrees (hinge Y {HANDLE_PY:.0f}, centre of gravity Y {cgy:.0f})", abs(tilt) < 2)
# 4) hinge hardware
rep(f"bushing in the arm's hole: radial clearance 0.2 mm, axial clearance {HANDLE_BUSH[2] - HANDLE_AW - HANDLE_GAP:.1f} mm (the arm is not clamped)",
    HANDLE_BUSH[2] - HANDLE_AW - HANDLE_GAP > 0.1 and v(bushings, HANDLE) < 0.01)
rep("bushing bears on the tray end (contact when pushed 0.05 mm)", v(HANDLE_BUSHING.translate([0.05, 0, 0]), body) > 0.0)
ins_end = PK_XV + INSERT_L + 0.5
rep(f"M3x16 tip X {tip_x:.1f} < end of the insert hole {ins_end:.1f}; thread engagement {tip_x - PK_XV:.1f} mm", tip_x <= ins_end - 0.3 and tip_x - PK_XV >= 5.0)
ring = cyl("x", (HANDLE_PY, HANDLE_PZ), PK_XV + 0.01, PK_XV + INSERT_L + 0.5, INSERT_D / 2 + 1.5) - cyl("x", (HANDLE_PY, HANDLE_PZ), PK_XV, ins_end + 1, INSERT_D / 2)
fill = v(ring, body) / ring.volume()
rep(f"material around the insert >= 1.5 mm (fill {100 * fill:.0f} %)", fill > 0.98)
rep("screw head does not touch the tray floor or the handle", v(screws, body) < 0.01 and v(screws, HANDLE) < 0.01)
# 5) underside of the tray floor: the screw joining the halves is fitted from the tray
rep(f"top joining screw is in the tray (X -7.5, Y {XBOLT_TOP_Y:.0f}), the folded handle does not cover it",
    v(cyl("z", (-7.5, XBOLT_TOP_Y), XZT, H + 5, 3.0), HANDLE) < 0.01)
print("TOTAL ISSUES:", bad)
