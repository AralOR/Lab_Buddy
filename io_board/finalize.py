"""routes2.json -> io_board.kicad_pcb: tracks, vias, GND pour, stitching vias, DRC report."""
import json
import re
import sys
import numpy as np
import pcbnew

mm = pcbnew.FromMM
LAY = [pcbnew.F_Cu, pcbnew.B_Cu]
org = json.load(open("pcb_origin.json"))
OX, OY = org["ox"], org["oy"]
import design as D


def V(x, y):
    return pcbnew.VECTOR2I(int(round(mm(x))), int(round(mm(y))))


board = pcbnew.LoadBoard("io_board_placed.kicad_pcb")
nets = {n: board.FindNet(n) for n in D.nets()}
r = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "routes2.json"))
for n, l, p0, p1, w in r["tracks"]:
    if abs(p0[0] - p1[0]) < 1e-6 and abs(p0[1] - p1[1]) < 1e-6:
        continue
    t = pcbnew.PCB_TRACK(board)
    t.SetStart(V(*p0)); t.SetEnd(V(*p1)); t.SetWidth(mm(w)); t.SetLayer(LAY[int(l)]); t.SetNet(nets[n])
    board.Add(t)
for n, p in r["vias"]:
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(V(*p)); v.SetWidth(mm(0.6)); v.SetDrill(mm(0.3))
    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetNet(nets[n])
    board.Add(v)

# GND pour (both layers)
gnd = nets["GND"]
ins = 0.5
for layer in LAY:
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(gnd)
    o = z.Outline()
    o.NewOutline()
    for x, y in [(ins, ins), (D.BOARD_W - ins, ins), (D.BOARD_W - ins, D.BOARD_H - ins), (ins, D.BOARD_H - ins)]:
        o.Append(int(mm(OX + x)), int(mm(OY + y)))
    z.SetLocalClearance(mm(0.3))
    z.SetMinThickness(mm(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL)
    z.SetThermalReliefGap(mm(0.3))
    z.SetThermalReliefSpokeWidth(mm(0.4))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    z.SetZoneName("GND_" + pcbnew.LayerName(layer))
    board.Add(z)

filler = pcbnew.ZONE_FILLER(board)
filler.Fill(board.Zones())
board.Save("io_board.kicad_pcb")

pcbnew.WriteDRCReport(board, "drc.rpt", pcbnew.EDA_UNITS_MILLIMETRES, True)
txt = open("drc.rpt").read()
print(re.findall(r"\*\* Found \d+ [^\n]*", txt))
kinds = re.findall(r"^\[(\w+)\]", txt, re.M)
from collections import Counter
print(Counter(kinds).most_common())
