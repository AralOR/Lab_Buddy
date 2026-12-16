import os
R = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(R, '..', '..'))
__file__ = os.path.abspath('build.py')
src = open('build.py').read().split('# =====================================================================\n#  Export')[0]
exec(src)
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as P, Rectangle as Rc
body = pieces2['case_left'] + pieces2['case_right']
def polys_x(x):   # YZ section
    cs = body.rotate([0, -90, 0]).slice(x)
    return [[(p[1], -p[0]) for p in poly] for poly in cs.to_polygons()]
def polys_z(z):   # XY section
    cs = body.slice(z)
    return [[(p[0], p[1]) for p in poly] for poly in cs.to_polygons()]
bw, bh = PANEL_W / 2 - BODY_IN, PANEL_H / 2 - BODY_IN
fig, axs = plt.subplots(1, 3, figsize=(15, 6.2), dpi=120, gridspec_kw=dict(width_ratios=[1, 1, 1.1]))
def draw(ax, polys):
    for pg in polys:
        ax.add_patch(P(pg, closed=True, fc='#e4dcc4', ec='#6b6350', lw=0.8))
for ax, (zlo, zhi), ttl in ((axs[0], (SCREEN_ZC - PANEL_H/2 - 10, SCREEN_ZC - PANEL_H/2 + 18), 'Bottom edge (section at X = 60)'),
                            (axs[1], (SCREEN_ZC + PANEL_H/2 - 18, SCREEN_ZC + PANEL_H/2 + 10), 'Top edge (section at X = 60)')):
    draw(ax, polys_x(60.0))
    ax.add_patch(Rc((PY0, SCREEN_ZC - PANEL_H/2), GLASS_T, PANEL_H, fc='#1b2a4a', ec='none'))
    ax.add_patch(Rc((PY0 + GLASS_T, SCREEN_ZC - bh), PANEL_T - GLASS_T, 2 * bh, fc='#9aa7b8', ec='none', alpha=0.6))
    ax.set_xlim(-3, 30); ax.set_ylim(zlo, zhi); ax.set_aspect('equal'); ax.grid(alpha=0.2)
    ax.set_xlabel('Y (mm, front = 0)'); ax.set_ylabel('Z (mm)'); ax.set_title(ttl, fontsize=11)
draw(axs[2], polys_z(SCREEN_ZC))
axs[2].add_patch(Rc((PANEL_W/2 - 30, PY0), 30, GLASS_T, fc='#1b2a4a', ec='none'))
axs[2].add_patch(Rc((bw - 21, PY0 + GLASS_T), 21, PANEL_T - GLASS_T, fc='#9aa7b8', ec='none', alpha=0.6))
axs[2].set_xlim(100, 137); axs[2].set_ylim(-3, 30); axs[2].set_aspect('equal'); axs[2].grid(alpha=0.2)
axs[2].set_xlabel('X (mm)'); axs[2].set_ylabel('Y (mm, front = 0)'); axs[2].set_title('Right edge (section at Z = 180, from above);\nleft edge is clear for the connectors', fontsize=10)
axs[0].annotate(f'module {GLASS_T} mm', xy=(PY0 + 3, SCREEN_ZC - PANEL_H/2 + 14), xytext=(14, SCREEN_ZC - PANEL_H/2 + 15), fontsize=8, arrowprops=dict(arrowstyle='->', lw=0.6))
axs[0].annotate(f'rear lip ({PANEL_LIP} mm)', xy=(PG1 + 1.5, SCREEN_ZC - PANEL_H/2 + 3), xytext=(16, SCREEN_ZC - PANEL_H/2 + 4), fontsize=8, arrowprops=dict(arrowstyle='->', lw=0.6))
axs[0].annotate('front strip', xy=(PF - 1.2, SCREEN_ZC - PANEL_H/2 + 2), xytext=(0, SCREEN_ZC - PANEL_H/2 - 7), fontsize=8, arrowprops=dict(arrowstyle='->', lw=0.6))
axs[0].annotate('rear board zone (no contact)', xy=(PY0 + GLASS_T + 3, SCREEN_ZC - bh + 2), xytext=(18, SCREEN_ZC - bh + 7), fontsize=8, arrowprops=dict(arrowstyle='->', lw=0.6))
axs[2].annotate('edge stop', xy=(PX1 + 2, PF), xytext=(118, -1.5), fontsize=8, arrowprops=dict(arrowstyle='->', lw=0.6))
fig.suptitle('HAMTYSAN 10.1" channel — the module is held by its edge only (dark blue: module, grey: board zone at the rear)', fontsize=11)
plt.tight_layout(); plt.savefig(os.path.join(R, '..', '..', 'renders', 'display_channel.png'))
print('ok')
