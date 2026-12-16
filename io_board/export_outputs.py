"""Production outputs: Gerber+drill (zip), JLCPCB BOM/CPL, panel geometry (for the case), images."""
import csv
import json
import os
import shutil
import subprocess
import zipfile
from collections import OrderedDict
import pcbnew
import design as D

org = json.load(open("pcb_origin.json"))
OX, OY = org["ox"], org["oy"]
toMM = pcbnew.ToMM
PCB = "io_board.kicad_pcb"
OUT = "production"
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT + "/gerber")


def run(*a):
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(" ".join(a) + "\n" + r.stdout + r.stderr)
    return r.stdout


run("kicad-cli", "pcb", "export", "gerbers", "--layers",
    "F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts",
    "--subtract-soldermask", "-o", OUT + "/gerber/", PCB)
run("kicad-cli", "pcb", "export", "drill", "--format", "excellon", "--drill-origin", "absolute",
    "--excellon-units", "mm", "--generate-map", "--map-format", "gerberx2", "-o", OUT + "/gerber/", PCB)
with zipfile.ZipFile(OUT + "/io_board_gerber_JLCPCB.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(os.listdir(OUT + "/gerber")):
        z.write(os.path.join(OUT, "gerber", f), f)

# CPL (JLCPCB format)
board = pcbnew.LoadBoard(PCB)
fps = {f.GetReference(): f for f in board.GetFootprints()}
with open(OUT + "/io_board_CPL_JLCPCB.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    for p in D.parts:
        if p["ref"].startswith("H"):
            continue
        fp = fps[p["ref"]]
        pos = fp.GetPosition()
        w.writerow([p["ref"], "%.3fmm" % (toMM(pos.x) - OX), "%.3fmm" % (D.BOARD_H - (toMM(pos.y) - OY)),
                    "Top" if fp.GetLayer() == pcbnew.F_Cu else "Bottom", "%.1f" % fp.GetOrientationDegrees()])

# BOM (grouped by value + footprint)
groups = OrderedDict()
for p in D.parts:
    if p["ref"].startswith("H"):
        continue
    key = (p["value"], p["fp"].split(":")[1], p["mpn"])
    groups.setdefault(key, []).append(p["ref"])
# LCSC part numbers (for JLCPCB assembly; from the lcsc.com / jlcpcb.com part pages on 15 Dec 2026).
# B = JLCPCB "basic", E = "extended" (loading fee per part type).
LCSC = {"TCA9555PWR": ("C465732", "E"), "74LVC1G07": ("C7829", "E"), "0.5A": ("C75464", "E"), "2A": ("C89656", "E"),
        "10u": ("C15850", "B"), "100n": ("C14663", "B"), "100": ("C22775", "B"), "33": ("C23140", "B"),
        "4k7": ("C23162", "B"), "1k": ("C21190", "B"), "10k": ("C25804", "B")}
QWIIC = ("C160390", "E")      # JST BM04B-SRSS-TB; if out of stock, the SH-series equivalent C2904986 (DEALON 1.0-4PS, 6 mm body)
def bom_rows():
    for (val, fpn, mpn), refs in groups.items():
        if "SolderJumper" in fpn:
            side, lc = "solder jumper (no part)", ("", "")
        elif "JST_SH" in fpn:
            side, lc = "SMD (JLC assembly)", QWIIC
        elif "Pin" in fpn or "IDC" in fpn or "Fan" in fpn:
            side, lc = "hand-soldered (THT / connector)", ("", "")
        else:
            side, lc = "SMD (JLC assembly)", LCSC.get(val, ("", ""))
        yield val, refs, fpn, mpn, side, lc
with open(OUT + "/io_board_BOM.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Comment", "Designator", "Footprint", "Qty", "MPN / suggestion", "Assembly", "LCSC Part #", "JLC type"])
    for val, refs, fpn, mpn, side, lc in bom_rows():
        w.writerow([val, ",".join(refs), fpn, len(refs), mpn, side, lc[0], lc[1]])
# Plain pair of files to upload to JLCPCB: only the SMD parts to be assembled (those with an LCSC number)
smd_refs = set()
with open(OUT + "/io_board_BOM_JLCPCB_SMD.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
    for val, refs, fpn, mpn, side, lc in bom_rows():
        if lc[0]:
            w.writerow([mpn or val, ",".join(refs), fpn, lc[0]]); smd_refs.update(refs)
rows = list(csv.reader(open(OUT + "/io_board_CPL_JLCPCB.csv")))
with open(OUT + "/io_board_CPL_JLCPCB_SMD.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(rows[0])
    for r in rows[1:]:
        if r[0] in smd_refs: w.writerow(r)

# panel geometry: connectors facing the front face
panel = dict(board_w=D.BOARD_W, board_h=D.BOARD_H, holes=D.HOLES, conns={})
for p in D.parts:
    if not p["panel"]:
        continue
    fp = fps[p["ref"]]
    fp.BuildCourtyardCaches()
    cy = fp.GetCourtyard(pcbnew.F_CrtYd)
    if cy.OutlineCount():
        bb = cy.BBox()
        x0, y0 = toMM(bb.GetX()) - OX, toMM(bb.GetY()) - OY
        x1, y1 = x0 + toMM(bb.GetWidth()), y0 + toMM(bb.GetHeight())
    else:
        xs = [toMM(pd.GetPosition().x) - OX for pd in fp.Pads()]
        ys = [toMM(pd.GetPosition().y) - OY for pd in fp.Pads()]
        x0, x1, y0, y1 = min(xs) - 1.5, max(xs) + 1.5, min(ys) - 1.5, max(ys) + 1.5
    p1 = [pd for pd in fp.Pads() if pd.GetNumber() == "1"][0].GetPosition()
    fpn = p["fp"].split(":")[1]
    h = 4.25 if "JST_SH" in fpn else (9.0 if "IDC" in fpn else (8.5 if "PinSocket" in fpn else (4.4 if "1.27" in fpn else 8.5)))
    panel["conns"][p["ref"]] = dict(label=p["panel"]["label"], bbox=[x0, y0, x1, y1],
                                    pin1=[toMM(p1.x) - OX, toMM(p1.y) - OY], height=h, fp=fpn)
json.dump(panel, open("panel_geom.json", "w"), indent=1)

# images
for side, layers in (("front", "F.Cu,F.Silkscreen,F.Mask,Edge.Cuts"), ("back", "B.Cu,B.Silkscreen,B.Mask,Edge.Cuts")):
    args = ["kicad-cli", "pcb", "export", "svg", "--layers", layers, "--page-size-mode", "2",
            "--exclude-drawing-sheet", "-o", f"/tmp/io_{side}.svg", PCB]
    run(*args)
    run("rsvg-convert", "-w", "1800", "-b", "white", f"/tmp/io_{side}.svg", "-o", f"{OUT}/io_board_{side}.png")
run("kicad-cli", "sch", "export", "pdf", "-o", OUT + "/io_board_schematic.pdf", "io_board.kicad_sch")
print("outputs:", sorted(os.listdir(OUT)))
print("panel connector count:", len(panel["conns"]))
