import os, json
R = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(R, '..', '..'))
__file__ = os.path.abspath('build.py')
src = open('build.py').read().split('# =====================================================================\n#  Export')[0]
exec(src)
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle
U = lambda y: -(y - IO_YC); V = lambda z: z - IO_ZC
fig, ax = plt.subplots(figsize=(13, 8.2), dpi=130)
ax.add_patch(FancyBboxPatch((-IO_PL_W/2, -IO_PL_H/2), IO_PL_W, IO_PL_H, boxstyle="round,pad=0,rounding_size=5", fc='#e8e0c8', ec='#6b6350', lw=1.5))
ax.add_patch(Rectangle((-IO_BW/2, -IO_BH/2), IO_BW, IO_BH, fill=False, ec='#2e7d32', lw=0.8, ls='--'))
for y, z in IO_SCREWS: ax.add_patch(Circle((U(y), V(z)), CLR_D/2, fc='white', ec='#6b6350'))
color = {'J16':'#c62828','J17':'#c62828','J18':'#c62828','J19':'#c62828','J20':'#c62828','J21':'#c62828'}
for (ref, c), cb in zip(_IOG['conns'].items(), cut_boxes):
    y0, y1, z0, z1 = cb
    ax.add_patch(Rectangle((U(y1), V(z0)), y1 - y0, z1 - z0, fc='#263238', ec='black'))
    ax.text(U((y0+y1)/2), V((z0+z1)/2), ref, color='white', ha='center', va='center', fontsize=7, fontweight='bold')
for L in labels:
    lb = lab_box(L)
    ax.text(U((lb[0]+lb[1])/2), V((lb[2]+lb[3])/2), L[0], ha='center', va='center', fontsize=8.5, fontweight='bold', color=color.get(L[3], '#3e2723'))
for mb in mark_boxes:
    ax.add_patch(Circle((U((mb[0]+mb[1])/2), V((mb[2]+mb[3])/2)), 0.75, fc='#ff6f00', ec='none'))
ax.text(U(_muy), V(_mz), 'MUX', rotation=90, ha='center', va='center', fontsize=10, fontweight='bold', color='#c62828')
ax.set_xlim(-IO_PL_W/2 - 3, IO_PL_W/2 + 3); ax.set_ylim(-IO_PL_H/2 - 3, IO_PL_H/2 + 3); ax.set_aspect('equal')
ax.set_title('Left side I/O panel — seen from outside (scale 1:1 mm; orange dot = pin 1; dashed green = board)', fontsize=10)
ax.set_xlabel('mm (rear of the case on the left, front on the right)'); ax.grid(alpha=0.15)
ax.annotate('front of the case →', xy=(IO_PL_W/2 - 22, -IO_PL_H/2 - 2.2), fontsize=8, color='#555')
plt.tight_layout(); plt.savefig(os.path.join(R, 'io_panel_map.png'))
print('ok')
