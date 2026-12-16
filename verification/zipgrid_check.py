"""ZipGrid side wing assembly check (v15). Usage: python3 verification/zipgrid_check.py"""
import os, sys, math, numpy as np, trimesh
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)
src = open('build.py').read().split('# =====================================================================\n#  Export')[0]
__file__ = os.path.join(BASE, 'build.py')
exec(src)
from manifold3d import Mesh
ZGSRC = os.environ.get("ZG_SRC", "zipgrid_src/02_TEK_TEK_STL")  # set ZG_SRC to your ZipGrid STL folder

def tm2m(t):
    return M(Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))
def v(a, b): return (a ^ b).volume()
def to_trimesh(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3], faces=np.asarray(mesh.tri_verts), process=True)
bad = 0
def rep(name, ok, extra=""):
    global bad
    print(f"{name:62s} {'OK' if ok else 'ISSUE'} {extra}")
    bad += (not ok)

body = pieces2["case_right"] + pieces2["case_left"]
rails = {s: zg_place(ZG_RAIL, s) for s in (+1, -1)}
frames = {s: zg_place(ZG_FRAME, s) for s in (+1, -1)}
legs = {m: leg_set(m) for m in ("closed", "6", "12")}
io_keep = box(-W / 2 - 16, -W / 2, IO_YC - IO_PL_W / 2, IO_YC + IO_PL_W / 2, IO_ZC - IO_PL_H / 2, IO_ZC + IO_PL_H / 2)

# 1) case pads and rail
for s in (+1, -1):
    sd = "right" if s > 0 else "left"
    rep(f"[{sd}] rail <-> case", v(rails[s], body) < 0.01, f"{v(rails[s], body):.3f} mm3")
    rep(f"[{sd}] rail <-> foot pods + legs (3 modes)", max(v(rails[s], PODS + legs[m]) for m in legs) < 0.01)
    con = v(rails[s].translate([0, 0, 0.05]), RUNNERS)
    rep(f"[{sd}] rail top face seats on the 3 pads (contact volume when raised 0.05 mm)", con > 0.5, f"{con:.2f} mm3")
    zmin = rails[s].bounding_box()[2]
    rep(f"[{sd}] rail is above the desk (flat mode)", zmin - ZG_DESK >= 1.0, f"{zmin - ZG_DESK:.1f} mm")
    # screw: 3 mm of rail under the countersink + 7 mm of pad; is the tip of the M3 x 10 at the end of the insert hole
    tip_z = ZG_RAIL_Z[0] + 12.0                     # M3 x 12 countersunk (DIN 7991): top face of the head at the underside of the rail
    rep(f"[{sd}] M3x12 countersunk tip Z {tip_z:.1f} < end of the insert hole 0.6, {tip_z - ZG_PAD_Z0:.1f} mm in the insert", tip_z <= 0.6 - 0.3)
    head = M.batch_hull([cyl("z", (ZG_SCREW_X, 100), ZG_RAIL_Z[0], ZG_RAIL_Z[0] + 0.01, 3.0),
                         cyl("z", (ZG_SCREW_X, 100), ZG_RAIL_Z[0] + 1.5, ZG_RAIL_Z[0] + 1.51, 1.5)])
    rep(f"[{sd}] countersunk head is recessed in the rail (head <-> rail)", v(zg_place(head, s), rails[s]) < 0.01)

# pads: against the floor slots and the parts inside
for s in (+1, -1):
    sd = "right" if s > 0 else "left"
    for y in ZG_PAD_Y:
        xs = sorted((s * ZG_PAD_X0, s * W / 2))
        pad = box(xs[0], xs[1], y - PAD_W / 2, y + PAD_W / 2, ZG_PAD_Z0, 0.01)
        rep(f"[{sd}] pad Y{y:.0f} <-> floor slots / foot pods", v(pad, VENTS) < 0.01 and v(pad, PODS) < 0.01)
# does floor remain above the insert holes (no hole may open to the inside)
hole_top = 0.6
rep("insert holes do not break through the floor (>= 1.0 mm above)", T - hole_top >= 1.0 - 1e-6, f"{T - hole_top:.1f} mm")

# 2) frame open / folded / sweep
for s in (+1, -1):
    sd = "right" if s > 0 else "left"
    fr = frames[s]
    fixed = body + rails[s] + PODS + legs["closed"]
    rep(f"[{sd}] frame open <-> case/rail/foot pods", v(fr, fixed) < 0.01, f"{v(fr, fixed):.3f}")
    worst, wa = 0.0, None
    for a in np.arange(0, 90.01, 2.5):
        x = v(zg_fold(fr, s, a), fixed + io_keep)
        if x > worst: worst, wa = x, a
    rep(f"[{sd}] no collision while the frame folds 0..90 degrees (2.5 deg steps)", worst < 0.01, f"worst {worst:.3f} mm3 @ {wa}")
    over = v(zg_fold(fr, s, 125), body + rails[s])
    rep(f"[{sd}] (test sensitivity) hits the wall if forced to 125 degrees", over > 1.0, f"{over:.0f} mm3")
    fold = zg_fold(fr, s, 90)
    b = fold.bounding_box()
    gap_wall = (b[0] - W / 2) if s > 0 else (-W / 2 - b[3])
    rep(f"[{sd}] folded: clearance to the side wall", gap_wall >= 1.5, f"{gap_wall:.1f} mm")
    rep(f"[{sd}] folded: top end Z {b[5]:.1f} < I/O panel {IO_ZC - IO_PL_H / 2:.0f}", b[5] < IO_ZC - IO_PL_H / 2 - 5)
    vent_y1 = 22.0 + 13.0
    rep(f"[{sd}] folded: side air intakes (Y <= {vent_y1:.0f}) are clear", b[1] > vent_y1 + 3, f"frame Y {b[1]:.0f}..{b[4]:.0f}")
    # knuckle gaps: the frame and rail knuckles do not touch each other, common rod axis
    zmin = fr.bounding_box()[2]
    rep(f"[{sd}] frame sits on the desk (bottom Z = desk)", abs(zmin - ZG_DESK) < 1e-6)

# in the tilted modes (legs open): the rail and the folded wing do not touch the desk. The case pivots about the rear bottom edge of the rear foot pod.
piv_y = max(b[4] for b in [RP_R.bounding_box()]) - POD_C
for tilt in (6.0, 12.0):
    for s in (+1, -1):
        mm = rails[s] + zg_fold(frames[s], s, 90)
        t = to_trimesh(mm)
        yz = t.vertices[:, 1:3] - [piv_y, ZG_DESK]
        a = math.radians(tilt)
        zt = ZG_DESK + yz[:, 1] * math.cos(a) - yz[:, 0] * math.sin(a)      # the front rises
        rep(f"[{'right' if s > 0 else 'left'}] tilted {tilt:.0f} degrees: rail + folded wing are above the desk", zt.min() - ZG_DESK > 3.0,
            f"lowest {zt.min() - ZG_DESK:.1f} mm")

# 3) tiles
types = ["dense", "small", "medium", "large", "handle_small", "zipper_small"]
grid = {"dense": "dense", "small": "small", "medium": "medium", "large": "large", "handle_small": "small", "zipper_small": "small"}
tiles = {}
for t in types:
    tiles[t] = trimesh.load(os.path.join(ZGSRC, f"tile_{t}.stl"))
for s in (+1, -1):
    sd = "right" if s > 0 else "left"
    X = zg_tile_xform(s)
    fr = frames[s]
    for t in types:
        tm = tiles[t].copy(); A = np.eye(4); A[:3] = X; tm.apply_transform(A)
        tile = tm2m(tm)
        x = v(tile, fr)
        cap = v(tile.translate([0, 0, 0.25]), fr)                # does it touch the lip/tongue when lifted 0.25 mm (held upward)
        side_x = v(tile.translate([-s * 0.35, 0, 0]), fr)        # inward: bears against the inner rail
        yy = v(tile.translate([0, 0.35, 0]), fr) > 0 and v(tile.translate([0, -0.35, 0]), fr) > 0
        rep(f"[{sd}] tile {t:13s}: seats freely / held upward+inward+front-rear", x < 0.01 and cap > 0 and side_x > 0 and yy,
            f"collision {x:.3f}, upward {cap:.1f}, inward {side_x:.1f}")
        # lock pin
        if True:
            g = grid[t]
            kind = g
            ys = ZG_PIN_Y[kind]
            for ty in ys:
                pin = zg_pin_at(kind, s, ty)
                tip_only = zg_place(ZG_TIP[kind], 1)
                x_tile = v(pin, tile)
                x_frame = v(pin, fr)
                # in the tip hole: even with the tip enlarged by 0.1 mm it does not touch the tile; pushed outward by 0.35 mm the pin bears on the tile and the tongue
                grow = v(pin.translate([s * 0.1, 0, 0]), tile) + v(pin.translate([-s * 0.1, 0, 0]), tile)
                push = v(pin.translate([s * 0.4, 0, 0]), tile)
                slot_hold = v(pin.translate([s * 0.4, 0, 0]), fr) > 0 and v(pin.translate([-s * 0.4, 0, 0]), fr) > 0
                rep(f"[{sd}]   pin {kind:6s} y{ty:4.0f}: enters the hole, locked in X in the slot", x_tile < 0.01 and x_frame < 0.01 and push > 0 and slot_hold,
                    f"tile {x_tile:.3f} frame {x_frame:.3f} +-0.1:{grow:.2f}")
print("TOTAL ISSUES:", bad)
