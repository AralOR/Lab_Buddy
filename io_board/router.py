"""
Simple but DRC-safe grid router (2 layers).
  io_board_placed.kicad_pcb  ->  io_board.kicad_pcb  (tracks, vias, GND pour areas)
Core search: libastar.so (astar.c).  Verification: KiCad's own DRC (WriteDRCReport).
"""
import ctypes
import json
import math
import sys
import time
import numpy as np
import pcbnew
from scipy import ndimage
from matplotlib.path import Path

RES = 0.1                    # grid (mm)
CLR = 0.2                    # copper-to-copper clearance (netclass)
MARGIN = 0.08                # safety margin for grid error
EDGE = 0.3                   # clearance to the board edge
VIA_D, VIA_DRILL = 0.6, 0.3
HOLE_CLR = 0.25
WIDTH = {"sig": 0.25, "gnd": 0.4, "pwr": 0.5}
PWR_NETS = {"P3V3", "P5V", "F3V3", "F5V"}
LAYERS = [pcbnew.F_Cu, pcbnew.B_Cu]

org = json.load(open("pcb_origin.json"))
OX, OY = org["ox"], org["oy"]
import design as D
BW, BH = D.BOARD_W, D.BOARD_H
W, H, L = int(round(BW / RES)), int(round(BH / RES)), 2
XS = OX + (np.arange(W) + 0.5) * RES
YS = OY + (np.arange(H) + 0.5) * RES
HWS = sorted({w / 2 for w in WIDTH.values()})          # half-width classes
KIDX = {hw: i for i, hw in enumerate(HWS)}
mm = pcbnew.FromMM
toMM = pcbnew.ToMM

lib = ctypes.CDLL("./libastar.so")
u8p = np.ctypeslib.ndpointer(dtype=np.uint8, flags="C_CONTIGUOUS")
i32p = np.ctypeslib.ndpointer(dtype=np.int32, flags="C_CONTIGUOUS")
lib.astar.argtypes = [ctypes.c_int] * 3 + [u8p, u8p, u8p, u8p] + [ctypes.c_int] * 8 + [i32p, ctypes.c_int]
lib.astar.restype = ctypes.c_int


def V(x, y):
    return pcbnew.VECTOR2I(int(round(mm(x))), int(round(mm(y))))


# ---------------------------------------------------------------------------
board = pcbnew.LoadBoard("io_board_placed.kicad_pcb")
pads = []
for fp in board.GetFootprints():
    for p in fp.Pads():
        ls = [i for i, l in enumerate(LAYERS) if p.IsOnLayer(l)]
        poly = p.GetEffectivePolygon()
        pts = []
        o = poly.Outline(0)
        for k in range(o.PointCount()):
            q = o.CPoint(k)
            pts.append((toMM(q.x), toMM(q.y)))
        hole = None
        if p.GetDrillSize().x > 0:
            hole = (toMM(p.GetPosition().x), toMM(p.GetPosition().y), toMM(p.GetDrillSize().x) / 2)
        pads.append(dict(ref=fp.GetReference(), num=p.GetNumber(), net=p.GetNetname(), layers=ls,
                         poly=np.array(pts), hole=hole,
                         c=(toMM(p.GetPosition().x), toMM(p.GetPosition().y)),
                         npth=p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH))


def win(x0, y0, x1, y1):
    i0 = max(0, int(math.floor((x0 - OX) / RES)) - 1); i1 = min(W, int(math.ceil((x1 - OX) / RES)) + 1)
    j0 = max(0, int(math.floor((y0 - OY) / RES)) - 1); j1 = min(H, int(math.ceil((y1 - OY) / RES)) + 1)
    return i0, i1, j0, j1


RMAX = CLR + max(HWS) + MARGIN + 0.3


def pad_geom(pd):
    """window, inside mask and distance (mm) array for a pad."""
    x0, y0 = pd["poly"].min(0); x1, y1 = pd["poly"].max(0)
    i0, i1, j0, j1 = win(x0 - RMAX, y0 - RMAX, x1 + RMAX, y1 + RMAX)
    gx, gy = np.meshgrid(XS[i0:i1], YS[j0:j1])
    inside = Path(pd["poly"]).contains_points(np.c_[gx.ravel(), gy.ravel()]).reshape(gx.shape)
    if not inside.any():               # very small pad: add the centre cell
        ci = int((pd["c"][0] - OX) / RES) - i0; cj = int((pd["c"][1] - OY) / RES) - j0
        inside[cj, ci] = True
    dist = ndimage.distance_transform_edt(~inside) * RES
    dist = np.where(inside, 0.0, np.maximum(dist - 0.71 * RES, 0.0))
    return (i0, i1, j0, j1), inside, dist


for pd in pads:
    pd["win"], pd["inside"], pd["dist"] = pad_geom(pd)


def seg_dist(i0, i1, j0, j1, a, b):
    gx, gy = np.meshgrid(XS[i0:i1], YS[j0:j1])
    ax, ay = a; bx, by = b
    vx, vy = bx - ax, by - ay
    ll = vx * vx + vy * vy
    if ll < 1e-12:
        return np.hypot(gx - ax, gy - ay)
    t = np.clip(((gx - ax) * vx + (gy - ay) * vy) / ll, 0, 1)
    return np.hypot(gx - (ax + t * vx), gy - (ay + t * vy))


class State:
    def __init__(self):
        self.occ = [np.full((L, H, W), -1, np.int32) for _ in HWS]
        self.holekeep = np.zeros((H, W), bool)
        self.core = {}         # net -> list of flat idx arrays
        self.tracks = []       # (net, layer, (x0,y0), (x1,y1), width)
        self.vias = []         # (net, (x,y))
        self.netid = {}

    def nid(self, n):
        if n not in self.netid:
            self.netid[n] = len(self.netid) + 1
        return self.netid[n]

    def stamp(self, net, layer, w, dist):
        i0, i1, j0, j1 = w
        for k, hw in enumerate(HWS):
            m = dist <= (CLR + hw + MARGIN)
            sub = self.occ[k][layer, j0:j1, i0:i1]
            if net is None:
                sub[m] = -2
                continue
            free = m & (sub == -1)
            conf = m & (sub != -1) & (sub != net)
            sub[free] = net
            sub[conf] = -2

    def add_core(self, net, flat):
        self.core.setdefault(net, []).append(np.asarray(flat, np.int64))


def init_state():
    s = State()
    # board edge
    for k, hw in enumerate(HWS):
        d = EDGE + hw + MARGIN
        n = int(math.ceil(d / RES))
        s.occ[k][:, :n, :] = -2; s.occ[k][:, H - n:, :] = -2
        s.occ[k][:, :, :n] = -2; s.occ[k][:, :, W - n:] = -2
    for pd in pads:
        nid = s.nid(pd["net"]) if pd["net"] else None
        if pd["npth"]:
            hx, hy, hr = pd["hole"]
            w = win(hx - hr - RMAX, hy - hr - RMAX, hx + hr + RMAX, hy + hr + RMAX)
            dd = seg_dist(*w, (hx, hy), (hx, hy)) - hr - (HOLE_CLR - CLR)
            for l in range(L):
                s.stamp(None, l, w, dd)
            continue
        for l in pd["layers"]:
            s.stamp(nid, l, pd["win"], pd["dist"])
            if nid:
                i0, i1, j0, j1 = pd["win"]
                jj, ii = np.nonzero(pd["inside"])
                s.add_core(nid, (l * H + (jj + j0)) * W + (ii + i0))
        if pd["hole"]:
            hx, hy, hr = pd["hole"]
            w = win(hx - hr - 1, hy - hr - 1, hx + hr + 1, hy + hr + 1)
            dd = seg_dist(*w, (hx, hy), (hx, hy))
            s.holekeep[w[2]:w[3], w[0]:w[1]] |= dd <= hr + HOLE_CLR + VIA_DRILL / 2 + 0.05
    return s


def disk(r_cells):
    r = int(math.ceil(r_cells))
    y, x = np.ogrid[-r:r + 1, -r:r + 1]
    return x * x + y * y <= r_cells * r_cells + 1e-9


VIA_COST, BEND, PREF = 450, 6, 3


def route_conn(s, net, cls, src_flat, dst_flat, own_pad_mask):
    hw = WIDTH[cls] / 2
    k = KIDX[hw]
    occ = s.occ[k]
    ok = ((occ == -1) | (occ == net)).astype(np.uint8)
    both = (ok[0] & ok[1]).astype(bool)
    r_extra = (VIA_D / 2 - hw + MARGIN) / RES
    vok = ndimage.binary_erosion(both, structure=disk(r_extra)) & ~s.holekeep & ~own_pad_mask
    vok = vok.astype(np.uint8)
    src = np.zeros(L * H * W, np.uint8); src[src_flat] = 1
    dst = np.zeros(L * H * W, np.uint8); dst[dst_flat] = 1
    src &= ok.ravel(); dst &= ok.ravel()
    if not src.any() or not dst.any():
        return None
    rem = dst_flat % (H * W)
    ty, tx = rem // W, rem % W
    out = np.zeros(200000, np.int32)
    n = lib.astar(W, H, L, ok.ravel(), vok.ravel(), src, dst, int(tx.min()), int(ty.min()), int(tx.max()),
                  int(ty.max()), VIA_COST, BEND, PREF, 6_000_000, out, len(out))
    if n <= 0:
        return None
    return out[:n][::-1]          # source -> target


def path_to_geom(path):
    """cell path -> [(layer, [(x,y),...])], vias [(x,y)]"""
    l = path // (H * W); rem = path % (H * W); y = rem // W; x = rem % W
    runs, vias = [], []
    cur = [(l[0], x[0], y[0])]
    for a in range(1, len(path)):
        if l[a] != l[a - 1]:
            vias.append((XS[x[a]], YS[y[a]]))
            runs.append(cur); cur = []
        cur.append((l[a], x[a], y[a]))
    runs.append(cur)
    geo = []
    for r in runs:
        pts = [(r[0][1], r[0][2])]
        for a in range(1, len(r)):
            pts.append((r[a][1], r[a][2]))
        # drop collinear points
        keep = [pts[0]]
        for a in range(1, len(pts) - 1):
            d1 = (pts[a][0] - keep[-1][0], pts[a][1] - keep[-1][1])
            d2 = (pts[a + 1][0] - pts[a][0], pts[a + 1][1] - pts[a][1])
            if d1[0] * d2[1] - d1[1] * d2[0] != 0 or (d1[0] * d2[0] + d1[1] * d2[1]) < 0:
                keep.append(pts[a])
        if len(pts) > 1:
            keep.append(pts[-1])
        geo.append((r[0][0], [(XS[i], YS[j]) for i, j in keep]))
    return geo, vias


def commit(s, net, cls, geo, vias, path):
    w = WIDTH[cls]
    for layer, pts in geo:
        for a in range(len(pts) - 1):
            p0, p1 = pts[a], pts[a + 1]
            ww = win(min(p0[0], p1[0]) - RMAX, min(p0[1], p1[1]) - RMAX, max(p0[0], p1[0]) + RMAX,
                     max(p0[1], p1[1]) + RMAX)
            dd = seg_dist(*ww, p0, p1) - w / 2
            s.stamp(net, layer, ww, dd)
            s.tracks.append((net, layer, p0, p1, w))
    for (vx, vy) in vias:
        ww = win(vx - RMAX, vy - RMAX, vx + RMAX, vy + RMAX)
        dd = seg_dist(*ww, (vx, vy), (vx, vy)) - VIA_D / 2
        for l in range(L):
            s.stamp(net, l, ww, dd)
        s.vias.append((net, (vx, vy)))
        w2 = win(vx - 1.5, vy - 1.5, vx + 1.5, vy + 1.5)
        d2 = seg_dist(*w2, (vx, vy), (vx, vy))
        s.holekeep[w2[2]:w2[3], w2[0]:w2[1]] |= d2 <= VIA_DRILL / 2 + HOLE_CLR + VIA_DRILL / 2 + 0.05
    s.add_core(net, path)


def net_order(prio=()):
    nets = {}
    for i, pd in enumerate(pads):
        if pd["net"] and not pd["npth"]:
            nets.setdefault(pd["net"], []).append(i)
    nets = {n: v for n, v in nets.items() if len(v) >= 2}

    def span(n):
        c = np.array([pads[i]["c"] for i in nets[n]])
        return (c.max(0) - c.min(0)).sum()
    pw = [n for n in ["F3V3", "P3V3", "F5V", "P5V"] if n in nets]
    sig = sorted([n for n in nets if n not in PWR_NETS and n != "GND"], key=lambda n: (len(nets[n]), span(n)))
    order = list(prio) + [n for n in pw + sig + ["GND"] if n not in prio]
    return order, nets


def run(prio=()):
    s = init_state()
    order, nets = net_order(prio)
    fails = []
    for name in order:
        nid = s.nid(name)
        cls = "pwr" if name in PWR_NETS else ("gnd" if name == "GND" else "sig")
        idx = sorted(nets[name], key=lambda i: (pads[i]["c"][0], pads[i]["c"][1]))
        own = np.zeros((H, W), bool)
        for i in idx:
            i0, i1, j0, j1 = pads[i]["win"]
            own[j0:j1, i0:i1] |= pads[i]["inside"]
        # tree: grow it starting from the nearest pad
        cen = np.array([pads[i]["c"] for i in idx])
        start = int(np.argmin(((cen - cen.mean(0)) ** 2).sum(1)))
        done = {start}
        tree = [s.core[nid][0]] if False else []

        def pad_cells(i):
            pd = pads[i]; i0, i1, j0, j1 = pd["win"]
            jj, ii = np.nonzero(pd["inside"])
            return np.concatenate([(l * H + (jj + j0)) * W + (ii + i0) for l in pd["layers"]])
        tree = [pad_cells(idx[start])]
        while len(done) < len(idx):
            rest = [a for a in range(len(idx)) if a not in done]
            dmin = [min(np.hypot(*(cen[a] - cen[b])) for b in done) for a in rest]
            a = rest[int(np.argmin(dmin))]
            src = pad_cells(idx[a])
            dst = np.concatenate(tree)
            path = route_conn(s, nid, cls, src, dst, own)
            used = cls
            if path is None and cls != "sig":
                path = route_conn(s, nid, "sig", src, dst, own); used = "sig"
            done.add(a)
            if path is None:
                fails.append((name, pads[idx[a]]["ref"], pads[idx[a]]["num"]))
                continue
            geo, vias = path_to_geom(path)
            commit(s, nid, used, geo, vias, path)
            tree.append(path.astype(np.int64)); tree.append(src)
    return s, fails


if __name__ == "__main__" and True:
    t0 = time.time()
    best = None
    prio = []
    for it in range(8):
        s, fails = run(prio)
        print(f"pass {it + 1}: {len(s.tracks)} tracks, {len(s.vias)} vias, {len(fails)} failed  ({time.time() - t0:.0f} s)")
        if best is None or len(fails) < len(best[1]):
            best = (s, fails)
        if not fails:
            break
        for f in fails:
            if f[0] not in prio:
                prio.insert(0, f[0])
    s, fails = best
    for f in fails:
        print("  NOT CONNECTED:", f)
    inv = {v: k for k, v in s.netid.items()}
    json.dump(dict(tracks=[(inv[n], l, p0, p1, w) for n, l, p0, p1, w in s.tracks],
                   vias=[(inv[n], p) for n, p in s.vias], fails=fails),
              open("routes.json", "w"), default=float)
    np.save("occ_sig.npy", s.occ[KIDX[0.125]])
    print("routes.json written")
