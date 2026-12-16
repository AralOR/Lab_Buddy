import json, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
import numpy as np
import router as R   # pads + geometry (no routing on import)
d = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "routes.json"))
fig, ax = plt.subplots(figsize=(24, 13), dpi=80)
for pd in R.pads:
    col = "#d4a000" if pd["layers"] == [0, 1] else ("#c06060" if pd["layers"] == [0] else "#6060c0")
    ax.add_patch(Polygon(pd["poly"], closed=True, fc=col, ec="none", alpha=0.7))
for n, l, p0, p1, w in d["tracks"]:
    ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color="red" if l == 0 else "blue", lw=w * 9, alpha=0.6, solid_capstyle="round")
for n, p in d["vias"]:
    ax.add_patch(plt.Circle(p, 0.3, fc="k"))
for f in d["fails"]:
    pd = [p for p in R.pads if p["ref"] == f[1] and p["num"] == f[2]][0]
    ax.add_patch(plt.Circle(pd["c"], 1.0, fc="none", ec="lime", lw=3))
    ax.text(pd["c"][0], pd["c"][1] - 1.2, f[0], color="green", fontsize=9)
ax.set_xlim(R.OX, R.OX + R.BW); ax.set_ylim(R.OY + R.BH, R.OY); ax.set_aspect("equal")
plt.tight_layout(); plt.savefig(sys.argv[2] if len(sys.argv) > 2 else "/tmp/routes.png")
