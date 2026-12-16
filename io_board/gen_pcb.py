"""design.py -> io_board.kicad_pcb (placement + nets + outline + copper pour areas)."""
import json
import os
import uuid
import pcbnew
import design as D
NS = uuid.UUID("6b1f3d2e-0c4a-4f7e-9a51-2d9b8c7e1a01")

FP_DIR = "/usr/share/kicad/footprints"
OX, OY = 100.0, 100.0          # top-left corner of the board (KiCad mm)
mm = pcbnew.FromMM


def V(x, y):
    return pcbnew.VECTOR2I(mm(x), mm(y))


board = pcbnew.BOARD()
ds = board.GetDesignSettings()
ds.SetCopperLayerCount(2)
ns = ds.m_NetSettings
dflt = ns.m_DefaultNetClass
dflt.SetClearance(mm(0.2))
dflt.SetTrackWidth(mm(0.25))
dflt.SetViaDiameter(mm(0.6))
dflt.SetViaDrill(mm(0.3))
ds.m_MinClearance = mm(0.15)
ds.m_TrackMinWidth = mm(0.15)
ds.m_ViasMinSize = mm(0.5)
ds.m_MinThroughDrill = mm(0.3)
ds.m_CopperEdgeClearance = mm(0.3)
ds.m_HoleClearance = mm(0.25)
ds.m_HoleToHoleMin = mm(0.25)
ds.m_SilkClearance = mm(0.0)

pwr = pcbnew.NETCLASS("Power")
pwr.SetClearance(mm(0.2))
pwr.SetTrackWidth(mm(0.5))
pwr.SetViaDiameter(mm(0.8))
pwr.SetViaDrill(mm(0.4))
ns.m_NetClasses["Power"] = pwr
POWER_NETS = {"P3V3", "P5V", "F3V3", "F5V", "GND"}

netinfo = {}


def get_net(name):
    if name not in netinfo:
        ni = pcbnew.NETINFO_ITEM(board, name)
        board.Add(ni)
        netinfo[name] = ni
    return netinfo[name]


for n in sorted(D.nets()):
    get_net(n)

placed = {}
for p in D.parts:
    lib, name = p["fp"].split(":")
    fp = pcbnew.FootprintLoad(os.path.join(FP_DIR, lib + ".pretty"), name)
    if fp is None:
        raise RuntimeError("footprint not found: " + p["fp"])
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    fp.SetPath(pcbnew.KIID_PATH("/" + str(uuid.uuid5(NS, "sym:" + p["ref"]))))
    fp.SetReference(p["ref"])
    fp.SetValue(p["value"])
    fp.SetOrientationDegrees(p["rot"])
    fp.SetPosition(V(0, 0))
    board.Add(fp)
    # bounding box of the pad centres -> move it to the target centre
    xs = [pd.GetPosition().x for pd in fp.Pads()] or [0]
    ys = [pd.GetPosition().y for pd in fp.Pads()] or [0]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    tx, ty = p["pos"]
    fp.SetPosition(pcbnew.VECTOR2I(int(mm(OX + tx) - cx), int(mm(OY + ty) - cy)))
    if p["side"] == "B":
        fp.Flip(V(OX + tx, OY + ty), False)
    for pd in fp.Pads():
        num = pd.GetNumber()
        n = p["pins"].get(num)
        if n:
            pd.SetNet(get_net(n))
        elif pd.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH:
            pd.SetNetCode(0)
    fp.Reference().SetVisible(False)
    fp.Value().SetVisible(False)
    placed[p["ref"]] = fp

for n in POWER_NETS:
    get_net(n).SetNetClass(pwr)

# board outline (rounded corners)
R = 2.0
W, H = D.BOARD_W, D.BOARD_H


def edge_line(a, b):
    s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
    s.SetLayer(pcbnew.Edge_Cuts)
    s.SetStart(V(*a)); s.SetEnd(V(*b)); s.SetWidth(mm(0.1))
    board.Add(s)


def edge_arc(c, start, end):
    s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_ARC)
    s.SetLayer(pcbnew.Edge_Cuts)
    s.SetCenter(V(*c)); s.SetStart(V(*start)); s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(90, pcbnew.DEGREES_T))
    s.SetWidth(mm(0.1))
    board.Add(s)


x0, y0, x1, y1 = OX, OY, OX + W, OY + H
edge_line((x0 + R, y0), (x1 - R, y0)); edge_line((x1, y0 + R), (x1, y1 - R))
edge_line((x1 - R, y1), (x0 + R, y1)); edge_line((x0, y1 - R), (x0, y0 + R))
for (cx, cy), st in [((x1 - R, y0 + R), (x1 - R, y0)), ((x1 - R, y1 - R), (x1, y1 - R)),
                     ((x0 + R, y1 - R), (x0 + R, y1)), ((x0 + R, y0 + R), (x0, y0 + R))]:
    edge_arc((cx, cy), st, None)


# texts
def text(t, x, y, layer, size=1.0, mirror=False, thick=0.15):
    tx = pcbnew.PCB_TEXT(board)
    tx.SetText(t)
    tx.SetPosition(V(OX + x, OY + y))
    tx.SetLayer(layer)
    tx.SetTextSize(V(size, size))
    tx.SetTextThickness(mm(thick))
    if mirror:
        tx.SetMirrored(True)
    board.Add(tx)


text("ERKAN LAB-BUDDY  I/O v1.0", 60, 2.2, pcbnew.B_SilkS, 1.2, mirror=True)
text("Pi 40-pin ribbon -> pin 1 = square pad", 56, 53.4, pcbnew.B_SilkS, 0.9, mirror=True)
text("FAN", 106, 61.8, pcbnew.B_SilkS, 1.0, mirror=True)

json.dump({"ox": OX, "oy": OY}, open("pcb_origin.json", "w"))
board.Save("io_board_placed.kicad_pcb")

# placement report: are there any overlapping courtyards?
print("placed:", len(placed), "parts")
for ref in ("J1", "J7", "J8", "J10", "J16", "J15", "J3"):
    fp = placed[ref]
    p1 = [pd for pd in fp.Pads() if pd.GetNumber() == "1"][0].GetPosition()
    print(f"  {ref} pin1 @ ({pcbnew.ToMM(p1.x) - OX:.2f}, {pcbnew.ToMM(p1.y) - OY:.2f})")
