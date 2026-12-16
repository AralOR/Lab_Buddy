"""Folding carry handle: plate FEM (Kirchhoff, Morley element) for the top wall of the case (v15).
The handle carries the case through the hinge screws at both ends of the tray. The tray (13.5 mm deep box + 45 degree end wedges) is very stiff:
it is modelled as a thick region of the plate; the load is distributed over the top footprint of the end wedges. The top wall is simply supported at its edges;
the stiffness of the side/front/rear walls and of the box behaviour of the case is neglected (conservative).
Because the case is printed lying on its side (X vertical), stress in the X direction is INTER-LAYER (weak), stress in the Y direction is IN-LAYER.
Usage: python3 verification/handle_fem.py [top_thickness_mm] [--png]"""
import os, sys, numpy as np
from skfem import MeshTri, Basis, ElementTriMorley, BilinearForm, LinearForm, asm, condense, solve
from skfem.helpers import dd, ddot

T_SKIN = 1.6
T_TOP = float(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else 2.8
PNG = [] if "--png" in sys.argv else None
TOP_ZONE = (110.0, 50.0, 175.0)            # |x| <= 110, 50 <= y <= 175 (build.py TOP_ZONE)
TRAY = (86.0, 77.4, 162.6)                 # tray box + top footprint of the end wedges: |x| <= 86
T_TRAY = 10.0                              # equivalent plate thickness of the box (rigid region)
LOADX = (64.0, 86.0)                       # load: end wall + wedge footprint, |x| within this range
E, NU = 2000.0, 0.38
F = 2.2 * 9.81 * 3.0                       # 3 g sudden lift / jolt
X0, X1, Y0, Y1 = -133.0, 133.0, 8.0, 186.0  # flat portion of the top wall

h = 1.5
xs = np.linspace(X0, X1, int((X1 - X0) / h) + 1); ys = np.linspace(Y0, Y1, int((Y1 - Y0) / h) + 1)
m = MeshTri.init_tensor(xs, ys)


def thick(x, y):
    t = np.full_like(x, T_SKIN)
    t = np.where((np.abs(x) <= TOP_ZONE[0]) & (y >= TOP_ZONE[1]) & (y <= TOP_ZONE[2]), T_TOP, t)
    return np.where((np.abs(x) <= TRAY[0]) & (y >= TRAY[1]) & (y <= TRAY[2]), T_TRAY, t)


def onload(x, y, sides):
    on = np.zeros_like(x, bool)
    for s in sides:
        on |= (s * x >= LOADX[0]) & (s * x <= LOADX[1]) & (y >= TRAY[1]) & (y <= TRAY[2])
    return on


def run(sides, name):
    ib = Basis(m, ElementTriMorley())

    @BilinearForm
    def a(u, v, w):
        t = thick(w.x[0], w.x[1]); Dm = E * t**3 / (12 * (1 - NU**2))
        Mu = dd(u); tr = Mu[0, 0] + Mu[1, 1]
        return Dm * ((1 - NU) * ddot(Mu, dd(v)) + NU * tr * (dd(v)[0, 0] + dd(v)[1, 1]))

    area = len(sides) * (LOADX[1] - LOADX[0]) * (TRAY[2] - TRAY[1])
    q = F / area

    @LinearForm
    def l(v, w):
        return q * onload(w.x[0], w.x[1], sides) * v

    K = asm(a, ib); f = asm(l, ib)
    xb, yb = m.p
    outer = np.nonzero((np.abs(xb - X0) < 1e-6) | (np.abs(xb - X1) < 1e-6) | (np.abs(yb - Y0) < 1e-6) | (np.abs(yb - Y1) < 1e-6))[0]
    w = solve(*condense(K, f, D=ib.nodal_dofs[0, outer]))
    H_ = ib.interpolate(w).hess
    kxx, kyy, kxy = H_[0, 0].mean(1), H_[1, 1].mean(1), H_[0, 1].mean(1)
    cx, cy = m.p[:, m.t].mean(axis=1)
    t = thick(cx, cy); Dm = E * t**3 / (12 * (1 - NU**2))
    sx = 6 * np.abs(Dm * (kxx + NU * kyy)) / t**2
    sy = 6 * np.abs(Dm * (kyy + NU * kxx)) / t**2
    skin = t < T_TRAY - 0.1
    p = lambda a_: np.percentile(a_[skin], 99.5)
    if PNG is not None:
        PNG.append((name, np.where(skin, sx, np.nan), np.where(skin, sy, np.nan)))
    print(f"{name:22s} top={T_TOP:.1f} mm | top wall: sX (inter-layer) {p(sx):5.1f} MPa, sY (in-layer) {p(sy):5.1f} MPa"
          f" | deflection {np.abs(w[ib.nodal_dofs[0]]).max():.2f} mm")


print(f"load {F:.0f} N (2.2 kg x 3 g), element {h} mm, {m.t.shape[1]} triangles")
run((1, -1), "from both hinges")
run((1,), "from one hinge only")

if PNG is not None:
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt, matplotlib.tri as mtri
    tri = mtri.Triangulation(m.p[0], m.p[1], m.t.T)
    fig, ax = plt.subplots(2, 2, figsize=(12, 7.2), constrained_layout=True)
    for i, (nm, sx, sy) in enumerate(PNG):
        for j, (val, lab) in enumerate(((sx, "X direction = inter-layer"), (sy, "Y direction = in-layer"))):
            a_ = ax[i, j]
            tp = a_.tripcolor(tri, facecolors=np.clip(np.nan_to_num(val, nan=0.0), 0, 20), cmap="inferno", vmin=0, vmax=20)
            a_.add_patch(plt.Rectangle((-TRAY[0], TRAY[1]), 2 * TRAY[0], TRAY[2] - TRAY[1], fc="#d6cdb2", ec="k", lw=0.6))
            a_.text(0, (TRAY[1] + TRAY[2]) / 2, "handle tray (rigid box)", ha="center", va="center", fontsize=9)
            a_.set_aspect("equal"); a_.set_xlim(-135, 135); a_.set_ylim(186, 8)
            a_.set_title(f"{nm}, {lab}: max {np.nanpercentile(val, 99.5):.0f} MPa", fontsize=11)
            a_.set_xlabel("X (mm)"); a_.set_ylabel("Y (mm, front at top)")
    fig.colorbar(tp, ax=ax, shrink=0.8, label="surface stress (MPa), 65 N (2.2 kg x 3 g)")
    fig.suptitle(f"Folding handle: top wall of the case ({T_TOP:.1f} mm around the tray, 1.6 mm elsewhere), plate FEM (conservative)", fontsize=12)
    fig.savefig(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "renders", "handle_stress.png"), dpi=110)
    print("renders/handle_stress.png")
