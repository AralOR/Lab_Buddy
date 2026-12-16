"""
Negotiated-congestion (PathFinder-style) router.
Pads/edges are hard obstacles; tracks/vias are soft (entering another net's region is penalised).
In every round the conflicting nets are ripped up and rerouted with an increased penalty and history cost.
"""
import ctypes
import json
import math
import sys
import time
import numpy as np
from scipy import ndimage
import router as R

lib = ctypes.CDLL("./libastar.so")
u8p = np.ctypeslib.ndpointer(dtype=np.uint8, flags="C_CONTIGUOUS")
u16p = np.ctypeslib.ndpointer(dtype=np.uint16, flags="C_CONTIGUOUS")
i32p = np.ctypeslib.ndpointer(dtype=np.int32, flags="C_CONTIGUOUS")
lib.astar.argtypes = [ctypes.c_int] * 3 + [u8p, u8p, u8p, u8p, u16p] + [ctypes.c_int] * 8 + [i32p, ctypes.c_int]
lib.astar.restype = ctypes.c_int

W, H, L, RES = R.W, R.H, R.L, R.RES
HWS, K = R.HWS, len(R.HWS)
pads = R.pads
VIA_COST, BEND, PREF = 450, 6, 4


class Board:
    def __init__(self):
        self.hard = [np.zeros((L, H, W), bool) for _ in HWS]          # edge + NPTH
        self.padnet = [np.full((L, H, W), -1, np.int32) for _ in HWS]
        self.soft = [np.zeros((L, H, W), np.int16) for _ in HWS]
        self.hist = [np.zeros((L, H, W), np.float32) for _ in HWS]
        self.holefix = np.zeros((H, W), bool)
        self.holecnt = np.zeros((H, W), np.int16)
        self.netid = {}
        for k, hw in enumerate(HWS):
            n = int(math.ceil((R.EDGE + hw + R.MARGIN) / RES))
            h = self.hard[k]
            h[:, :n, :] = True; h[:, H - n:, :] = True; h[:, :, :n] = True; h[:, :, W - n:] = True
        for pd in pads:
            if pd["npth"]:
                hx, hy, hr = pd["hole"]
                w = R.win(hx - hr - R.RMAX, hy - hr - R.RMAX, hx + hr + R.RMAX, hy + hr + R.RMAX)
                dd = R.seg_dist(*w, (hx, hy), (hx, hy)) - hr
                for k, hw in enumerate(HWS):
                    m = dd <= R.HOLE_CLR + hw + R.MARGIN
                    for l in range(L):
                        self.hard[k][l, w[2]:w[3], w[0]:w[1]] |= m
                continue
            nid = self.nid(pd["net"]) if pd["net"] else -3
            i0, i1, j0, j1 = pd["win"]
            for l in pd["layers"]:
                for k, hw in enumerate(HWS):
                    m = pd["dist"] <= R.CLR + hw + R.MARGIN
                    sub = self.padnet[k][l, j0:j1, i0:i1]
                    sub[m & (sub == -1)] = nid
                    sub[m & (sub != -1) & (sub != nid)] = -2
            if pd["hole"]:
                hx, hy, hr = pd["hole"]
                w = R.win(hx - hr - 1, hy - hr - 1, hx + hr + 1, hy + hr + 1)
                dd = R.seg_dist(*w, (hx, hy), (hx, hy))
                self.holefix[w[2]:w[3], w[0]:w[1]] |= dd <= hr + R.HOLE_CLR + R.VIA_DRILL / 2 + 0.05

    def nid(self, n):
        if n not in self.netid:
            self.netid[n] = len(self.netid) + 1
        return self.netid[n]


class Net:
    def __init__(self, name, nid, cls, idx):
        self.name, self.nid, self.cls, self.idx = name, nid, cls, idx
        self.stamps = []        # (k, layer, (i0,i1,j0,j1), mask)
        self.holes = []         # ((i0,i1,j0,j1), mask)
        self.tracks, self.vias = [], []
        self.cells = []         # (cls_k, flat path cells)
        self.fail = []
        self.own = np.zeros((H, W), bool)
        for i in idx:
            i0, i1, j0, j1 = pads[i]["win"]
            self.own[j0:j1, i0:i1] |= pads[i]["inside"]


def pad_cells(i):
    pd = pads[i]; i0, i1, j0, j1 = pd["win"]
    jj, ii = np.nonzero(pd["inside"])
    return np.concatenate([(l * H + (jj + j0)) * W + (ii + i0) for l in pd["layers"]])


def rip(b, net):
    for k, l, (i0, i1, j0, j1), m in net.stamps:
        b.soft[k][l, j0:j1, i0:i1] -= m
    for (i0, i1, j0, j1), m in net.holes:
        b.holecnt[j0:j1, i0:i1] -= m
    net.stamps, net.holes, net.tracks, net.vias, net.cells, net.fail = [], [], [], [], [], []


def search(b, net, cls, src, dst, pen):
    hw = R.WIDTH[cls] / 2
    k = R.KIDX[hw]
    pn = b.padnet[k]
    blocked = b.hard[k] | ((pn != -1) & (pn != net.nid))
    ok = (~blocked).astype(np.uint8)
    extra = np.minimum(pen * b.soft[k].astype(np.float32) + b.hist[k], 30000).astype(np.uint16)
    both = (~blocked[0]) & (~blocked[1]) & (b.soft[k][0] == 0) & (b.soft[k][1] == 0)
    r_extra = (R.VIA_D / 2 - hw + R.MARGIN) / RES
    vok = ndimage.binary_erosion(both, structure=R.disk(r_extra)) & ~b.holefix & (b.holecnt == 0) & ~net.own
    s = np.zeros(L * H * W, np.uint8); s[src] = 1
    d = np.zeros(L * H * W, np.uint8); d[dst] = 1
    okf = ok.ravel()
    s &= okf; d &= okf
    if not s.any() or not d.any():
        return None, k
    rem = dst % (H * W); ty, tx = rem // W, rem % W
    out = np.zeros(300000, np.int32)
    n = lib.astar(W, H, L, okf, np.ascontiguousarray(vok.astype(np.uint8).ravel()), s, d,
                  np.ascontiguousarray(extra.ravel()), int(tx.min()), int(ty.min()), int(tx.max()), int(ty.max()),
                  VIA_COST, BEND, PREF, 8_000_000, out, len(out))
    if n <= 0:
        return None, k
    return out[:n][::-1].copy(), k


def stamp_union(net, cls, geo, vias):
    """return the net's copper (tracks + vias) as a window mask for every class."""
    w = R.WIDTH[cls]
    items = []
    for layer, pts in geo:
        for a in range(len(pts) - 1):
            items.append((layer, pts[a], pts[a + 1], w / 2))
    for v in vias:
        for l in range(L):
            items.append((l, v, v, R.VIA_D / 2))
    return items


def commit(b, net, items, holes):
    # combined mask per layer
    for l in range(L):
        its = [it for it in items if it[0] == l]
        if not its:
            continue
        xs = [p[0] for it in its for p in (it[1], it[2])]; ys = [p[1] for it in its for p in (it[1], it[2])]
        w = R.win(min(xs) - R.RMAX, min(ys) - R.RMAX, max(xs) + R.RMAX, max(ys) + R.RMAX)
        dmin = None
        for _, p0, p1, r in its:
            dd = R.seg_dist(*w, p0, p1) - r
            dmin = dd if dmin is None else np.minimum(dmin, dd)
        i0, i1, j0, j1 = w
        for k, hw in enumerate(HWS):
            m = (dmin <= R.CLR + hw + R.MARGIN)
            b.soft[k][l, j0:j1, i0:i1] += m
            net.stamps.append((k, l, w, m.astype(np.int16)))
    for (vx, vy) in holes:
        w2 = R.win(vx - 1.5, vy - 1.5, vx + 1.5, vy + 1.5)
        d2 = R.seg_dist(*w2, (vx, vy), (vx, vy))
        m = (d2 <= R.VIA_DRILL + R.HOLE_CLR + 0.05).astype(np.int16)
        b.holecnt[w2[2]:w2[3], w2[0]:w2[1]] += m
        net.holes.append((w2, m))


def route_net(b, net, pen):
    rip(b, net)
    idx = net.idx
    cen = np.array([pads[i]["c"] for i in idx])
    start = int(np.argmin(((cen - cen.mean(0)) ** 2).sum(1)))
    done = {start}
    tree = [pad_cells(idx[start])]
    items, holes = [], []
    while len(done) < len(idx):
        rest = [a for a in range(len(idx)) if a not in done]
        dmin = [min(np.hypot(*(cen[a] - cen[c])) for c in done) for a in rest]
        a = rest[int(np.argmin(dmin))]
        done.add(a)
        src = pad_cells(idx[a]); dst = np.concatenate(tree)
        cls = net.cls
        path, k = search(b, net, cls, src, dst, pen)
        if path is None and cls != "sig":
            cls = "sig"
            path, k = search(b, net, cls, src, dst, pen)
        if path is None:
            net.fail.append((pads[idx[a]]["ref"], pads[idx[a]]["num"]))
            continue
        geo, vias = R.path_to_geom(path)
        its = stamp_union(net, cls, geo, vias)
        items += its; holes += vias
        for layer, pts in geo:
            for q in range(len(pts) - 1):
                net.tracks.append((layer, pts[q], pts[q + 1], R.WIDTH[cls]))
        net.vias += vias
        net.cells.append((k, path))
        tree += [path.astype(np.int64), src]
    commit(b, net, items, holes)


def conflicts(b, net):
    c = 0
    for k, path in net.cells:
        l = path // (H * W); rem = path % (H * W)
        c += int((b.soft[k].reshape(L, -1)[l, rem] > 1).sum())
    return c


def conflict_cells(b, net):
    out = []
    for k, path in net.cells:
        l = path // (H * W); rem = path % (H * W)
        m = b.soft[k].reshape(L, -1)[l, rem] > 1
        for li, r in zip(l[m], rem[m]):
            out.append((k, int(li), int(r // W), int(r % W)))
    return out


def blockers(net, cells, order):
    """other nets whose own region covers these cells"""
    res = set()
    for m in order:
        if m is net:
            continue
        for k, l, (i0, i1, j0, j1), msk in m.stamps:
            for (kk, ll, y, x) in cells:
                if kk == k and ll == l and j0 <= y < j1 and i0 <= x < i1 and msk[y - j0, x - i0]:
                    res.add(m.name)
                    break
    return res


def main(seed=0, outname="routes2.json"):
    t0 = time.time()
    b = Board()
    nets = {}
    for i, pd in enumerate(pads):
        if pd["net"] and not pd["npth"]:
            nets.setdefault(pd["net"], []).append(i)
    order = []
    pw = [n for n in ["F3V3", "P3V3", "F5V", "P5V"] if n in nets]

    def span(n):
        c = np.array([pads[i]["c"] for i in nets[n]])
        return (c.max(0) - c.min(0)).sum()
    sig = sorted([n for n in nets if n not in R.PWR_NETS and n != "GND" and len(nets[n]) > 1],
                 key=lambda n: (len(nets[n]), span(n)))
    if seed:
        rs = np.random.default_rng(seed)
        # shuffle the order of signal nets of similar length
        sig = sorted(sig, key=lambda n: (len(nets[n]), span(n) * (1 + 0.35 * rs.random())))
    for name in pw + sig + ["GND"]:
        cls = "pwr" if name in R.PWR_NETS else ("gnd" if name == "GND" else "sig")
        order.append(Net(name, b.nid(name), cls, nets[name]))
    pen = 30.0
    todo = list(order)
    for it in range(80):
        for net in todo:
            route_net(b, net, pen)
        conf = {n.name: conflicts(b, n) for n in order}
        bad = [n for n in order if conf[n.name] > 0]
        fails = [(n.name, f) for n in order for f in n.fail]
        print(f"round {it + 1:2d}: rerouted {len(todo):3d}, conflicting nets {len(bad):3d}, "
              f"unconnected {len(fails)}, penalty {pen:.0f}  ({time.time() - t0:.0f} s)", flush=True)
        if not bad and not fails:
            break
        extra = set()
        for n in bad:
            cc = conflict_cells(b, n)
            for (k, l, y, x) in cc:
                b.hist[k][l, max(0, y - 3):y + 4, max(0, x - 3):x + 4] += 10.0
            extra |= blockers(n, cc, order)
        pen = min(pen * 1.35, 2000)
        rng = np.random.default_rng(it + 1000 * seed)
        others = [n for n in order if n.name in extra and n not in bad]
        todo = sorted(bad, key=lambda n: -conf[n.name]) + others + [n for n in order if n.fail and n not in bad]
        if it > 10:
            rng.shuffle(todo)
    out = dict(tracks=[], vias=[], fails=[])
    for n in order:
        for l, p0, p1, w in n.tracks:
            out["tracks"].append((n.name, l, p0, p1, w))
        for v in n.vias:
            out["vias"].append((n.name, v))
        for f in n.fail:
            out["fails"].append((n.name,) + tuple(f))
    out["conflicts"] = {n.name: conflicts(b, n) for n in order if conflicts(b, n)}
    json.dump(out, open(outname, "w"), default=float)
    print("done:", len(out["tracks"]), "tracks,", len(out["vias"]), "vias, conflicts", out["conflicts"],
          "unconnected", out["fails"])


if __name__ == "__main__":
    sd = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    main(sd, sys.argv[2] if len(sys.argv) > 2 else "routes2.json")
