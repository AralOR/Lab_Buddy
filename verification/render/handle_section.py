"""Side section of the folding carry handle (renders/handle_section.png).
Usage: python3 verification/render/handle_section.py   (from anywhere)"""
import os, sys
import numpy as np, trimesh
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.geometry import Polygon
from shapely.ops import unary_union

ROOT = os.environ.get("LB_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
MARKER = "# =====================================================================\n#  Export"
src = open("build.py").read().split(MARKER)[0]
__file__ = os.path.join(ROOT, "build.py")
exec(src)

XS = (HANDLE_X0 + HANDLE_X1) / 2                      # middle of one handle arm


def section(m):
    """(Y, Z) regions of a manifold cut by the plane X = XS (even-odd fill of the cut loops)."""
    mm = m.to_mesh()
    sec = trimesh.Trimesh(mm.vert_properties[:, :3], mm.tri_verts).section(plane_origin=[XS, 0, 0], plane_normal=[1, 0, 0])
    if sec is None:
        return []
    polys = [Polygon(l[:, 1:3]) for l in sec.discrete if len(l) >= 4]
    polys = sorted((p.buffer(0) for p in polys if p.is_valid or p.buffer(0).area > 0), key=lambda p: -p.area)
    out = None
    for p in polys:
        out = p if out is None else out.symmetric_difference(p)
    if out is None:
        return []
    return list(out.geoms) if hasattr(out, "geoms") else [out]


def draw(ax, regs, fc, ec, lw=0.8, ls="-", z=2):
    for g in regs:
        if g.area < 0.05:
            continue
        y, zz = g.exterior.xy
        ax.fill(y, zz, facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls, zorder=z)
        for h in g.interiors:
            y, zz = h.xy
            ax.fill(y, zz, facecolor="white", edgecolor=ec, linewidth=lw, zorder=z + 0.1)


body = pieces2["case_left"] + pieces2["case_right"]
fig, ax = plt.subplots(figsize=(11.5, 6.5), dpi=100)
draw(ax, section(body), "#d9cfb1", "#4a4334")
draw(ax, section(handle(0.0)), "#b9aa84", "#3b3528", z=3)
up = section(handle(90.0))
for g in up:
    y, zz = g.exterior.xy
    ax.plot(y, zz, color="#e4572e", lw=1.6, ls="--", zorder=4)
ax.add_patch(plt.Circle((HANDLE_PY, HANDLE_PZ), HANDLE_BUSH[0] / 2, fc="#555", ec="#e4572e", lw=1.4, zorder=5))
ax.plot([HANDLE_PY - 2.2, HANDLE_PY + 2.2], [HANDLE_PZ, HANDLE_PZ], color="#e4572e", lw=1.2, zorder=6)
ax.plot([HANDLE_PY, HANDLE_PY], [HANDLE_PZ - 2.2, HANDLE_PZ + 2.2], color="#e4572e", lw=1.2, zorder=6)

bar_low = HANDLE_PZ + HANDLE_L - HANDLE_BW / 2            # underside of the grip bar when raised
ar = dict(arrowstyle="->", lw=0.9, color="#222")
ax.annotate("", xy=(99, bar_low), xytext=(99, H), arrowprops=dict(arrowstyle="<->", lw=0.9, color="#222"))
ax.plot([93, 100], [bar_low, bar_low], color="#222", lw=0.7, ls=":")
ax.text(101.5, (H + bar_low) / 2, f"{bar_low - H:.1f} mm finger clearance\n(between the arms,\nunder the grip bar)", fontsize=9, va="center")
ax.annotate("handle raised (dashed);\ngrip bar on top", xy=(HANDLE_PY + HANDLE_T / 2 + 0.3, 328), xytext=(110, 331), fontsize=9.5, color="#c8401f",
            arrowprops=dict(arrowstyle="->", lw=0.9, color="#c8401f"))
ax.annotate(f"hinge axis (Y {HANDLE_PY:.0f}, Z {HANDLE_PZ:.1f})\nM3×16 + flanged bushing", xy=(HANDLE_PY - 0.5, HANDLE_PZ + 0.5), xytext=(36, 301), fontsize=9.5, arrowprops=ar)
ax.annotate(f"tray {PK_DEPTH:.1f} mm deep", xy=(100, H - PK_DEPTH - 0.6), xytext=(70, 250), fontsize=9.5, arrowprops=ar)
ax.annotate("handle folded: 0.5 mm below the top surface, inside the tray", xy=(130, 270), xytext=(104, 246), fontsize=9.5, arrowprops=ar)
ax.annotate(f"{PK_Y1 - (HANDLE_PY + HANDLE_L + HANDLE_BW / 2 - 0.0):.0f} mm finger gap", xy=(156, 272.5), xytext=(141, 290.5), fontsize=9.5, arrowprops=ar)
ax.plot([150, 175], [H, H], color="#888", lw=0.6, ls=":")
ax.text(155, H + 1.0, f"top surface Z {H:.0f}", fontsize=7.5, color="#555")
ax.set_xlim(30, 175); ax.set_ylim(242, 342); ax.set_aspect("equal")
ax.set_xlabel("Y (mm, front = 0)"); ax.set_ylabel("Z (mm)")
ax.set_title(f"Folding carry handle, side section (X = {XS:.1f} mm, middle of the arm)", fontsize=12)
plt.tight_layout()
plt.savefig(os.path.join(ROOT, "renders", "handle_section.png"))
print("renders/handle_section.png")
