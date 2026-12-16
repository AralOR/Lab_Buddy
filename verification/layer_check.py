"""Layer-by-layer overhang / floating island check (on the STLs in print orientation).
Usage: python3 verification/layer_check.py case_left case_right sled_pi5 sled_switch io_panel"""
import sys, numpy as np, trimesh
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
import os
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"
LH = 0.2
def to_case(name, p, cb, pb):
    x,y,z = p
    if name in ("case_right_lower","case_right_upper","case_right"):
        return (-(z - (pb[0][2] + cb[1][0])), y - (pb[0][1]-cb[0][1]), x - (pb[0][0]-cb[0][2]))
    if name in ("case_left_lower","case_left_upper","case_left","io_panel"):
        return (z - (pb[0][2]-cb[0][0]), y - (pb[0][1]-cb[0][1]), -(x - (pb[0][0]+cb[1][2])))
    if name in ("sled_switch","hub_bay","sled_pi5"):
        return (x - (pb[0][0]-cb[0][0]), -(z - (pb[0][2]+cb[1][1])), y - (pb[0][1]-cb[0][2]))
    return (x - (pb[0][0]-cb[0][0]), y - (pb[0][1]-cb[0][1]), z - (pb[0][2]-cb[0][2]))
def layer_polys(mesh, zs):
    secs = mesh.section_multiplane(plane_origin=[0,0,0], plane_normal=[0,0,1], heights=zs)
    out = []
    for s in secs:
        if s is None: out.append(Polygon()); continue
        polys = [p for p in s.polygons_full if p.is_valid]
        out.append(unary_union(polys).buffer(0) if polys else Polygon())
    return out
names = sys.argv[1:]
for name in names:
    pm = trimesh.load(B+"stl_parts/"+name+".stl"); cm = trimesh.load(B+"preview/"+name+".stl")
    pb, cb = pm.bounds, cm.bounds
    zs = np.arange(0.1, pb[1][2], LH) + 1e-3   # if the section plane lands exactly on the top of a cylinder the section comes out corrupted
    L = layer_polys(pm, zs)
    allow = LH*np.tan(np.radians(50))
    issues = []
    for k in range(1, len(L)):
        cur, prev = L[k], L[k-1]
        if cur.is_empty: continue
        geoms = list(cur.geoms) if isinstance(cur, MultiPolygon) else [cur]
        for g in geoms:
            if not g.intersects(prev.buffer(0.05)):
                issues.append(("FLOAT", zs[k], g.area, g.centroid.coords[0], g.bounds))
        oh = cur.difference(prev.buffer(allow))
        if oh.is_empty: continue
        og = list(oh.geoms) if hasattr(oh, "geoms") else [oh]
        for g in og:
            if g.area > 3.0:
                issues.append(("OVH", zs[k], g.area, g.centroid.coords[0], g.bounds))
    print(f"\n##### {name}: {len(L)} layers, {len(issues)} issue polys")
    # aggregate: group by rounded case position
    agg = {}
    for t, z, a, c, bd in issues:
        cp = to_case(name, (c[0], c[1], z), cb, pb)
        key = (t, round(cp[0]/5)*5, round(cp[1]/5)*5, round(cp[2]/5)*5)
        w = min(bd[2]-bd[0], bd[3]-bd[1]); L_ = max(bd[2]-bd[0], bd[3]-bd[1])
        e = agg.setdefault(key, [0, 0, 0, 0, z]); e[0]+=a; e[1]+=1; e[2]=max(e[2],L_); e[3]=max(e[3],w)
    for k,v in sorted(agg.items(), key=lambda kv:-kv[1][0])[:25]:
        print(f"{k[0]:5s} case(X,Y,Z)~({k[1]:5d},{k[2]:5d},{k[3]:5d})  area {v[0]:7.1f} layers {v[1]:3d}  maxlen {v[2]:6.1f} maxwidth {v[3]:5.1f}  print_z {v[4]:.1f}")
