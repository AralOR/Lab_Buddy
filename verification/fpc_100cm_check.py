"""Usage: python verification/fpc_100cm_check.py (from the project folder).
What happens with a 100 cm FPC instead of 50 cm: route + folded slack, collision check, render."""
import os,sys,math,time
import numpy as np
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(BASE)
src=open('verification/assembly_check.py',encoding='utf-8').read().split("for nm, inn, out, dia, have in C:")[0]
g={'__file__':os.path.join(BASE,'verification','assembly_check.py'),'__name__':'x'}
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src,'ac','exec'),g)
M=g['M']; box=g['box']; OBST=g['OBST']; C=g['C']; tube=g['tube']; pl=g['pl']
def vol(a,b): return (a^b).volume()
FW, FT = 13.0, 0.5          # ribbon width, thickness (incl. textile layer), conservative
R_BEND = 3.0                # inner bend radius of each fold (no sharp crease)
route = C[1][1]
L_route = pl(route)
L_cable = 1000.0
slack = L_cable - L_route
print(f"route {L_route:.0f} mm, 100 cm cable -> slack {slack:.0f} mm")
# --- the route with the 50 cm cable as it is today (for reference) ---
other = [tube(c[1], c[3]) for i,c in enumerate(C) if i!=1]
others = other[0]
for o in other[1:]: others = others + o
def ribbon_seg(p0,p1,nrm):
    """flat ribbon between p0 and p1, thickness along nrm (unit), width perpendicular to both"""
    p0=np.array(p0,float); p1=np.array(p1,float); d=p1-p0; L=np.linalg.norm(d); d/=L
    nrm=np.array(nrm,float); wv=np.cross(d,nrm)
    b=M.cube([L,FW,FT],center=True)
    Rm=np.column_stack([d,wv,nrm]); c=(p0+p1)/2
    T=np.hstack([Rm,c.reshape(3,1)])
    return b.transform(T.tolist())
def accordion(x_c, y0, z_lo, N, Lf):
    """N vertical layers of length Lf stacked rearward (+Y) from y0, bends of radius R_BEND, centred on x_c"""
    parts=[]; pts=[]
    pitch = 2*R_BEND + FT
    for i in range(N):
        y = y0 + FT/2 + i*pitch
        a,b = (z_lo, z_lo+Lf) if i%2==0 else (z_lo+Lf, z_lo)
        parts.append(ribbon_seg((x_c,y,a),(x_c,y,b),(0,1,0))); pts += [(x_c,y,a),(x_c,y,b)]
        if i<N-1:  # semicircular bend at z=b
            zc = b + (R_BEND+FT/2)*(1 if b>a else -1); yc = y + pitch/2
            arc=[]
            for k in range(13):
                t=math.pi*k/12
                arc.append((x_c, yc - (pitch/2)*math.cos(t), b + (1 if b>a else -1)*(pitch/2)*math.sin(t)))
            for p,q in zip(arc[:-1],arc[1:]):
                pp,qq=np.array(p),np.array(q); dd=qq-pp; nn=np.cross(dd,[1,0,0]); nn/=np.linalg.norm(nn)
                parts.append(ribbon_seg(p,q,nn))
            pts += arc
    u=parts[0]
    for p in parts[1:]: u=u+p
    length = N*Lf + (N-1)*math.pi*(pitch/2)
    return u, pts, length
results=[]
best=None
for N in (4,5,6):
    Lf = (slack - (N-1)*math.pi*(R_BEND+FT/2)) / N
    for x_c in np.arange(-110,-20,5.0):
        for z_lo in np.arange(55,120,5.0):
            if z_lo+Lf+R_BEND*2 > 270: continue
            y0 = 28.5     # just behind the display body (dbody rear face y=27.7)
            acc, pts, length = accordion(x_c,y0,z_lo,N,Lf)
            hit = vol(acc, OBST); hc = vol(acc, others)
            clear = vol(acc, M.cube([1,1,1])) # dummy
            if hit<0.05 and hc<0.05:
                # clearance check: grow by 2 mm (box hull test via offset of bundle bbox)
                bb=acc.bounding_box()
                env=box(bb[0]-2,bb[3]+2,bb[1],bb[4]+2,bb[2]-2,bb[5]+2)
                h2=vol(env,OBST); h2c=vol(env,others)
                results.append((N,x_c,z_lo,Lf,length,h2,h2c,bb))
                key=(h2+h2c>0.01, abs(x_c+65), N!=5, z_lo)
                if best is None or key < bestkey: best=(N,x_c,z_lo,Lf,length,h2,h2c,bb); bestkey=key
print(len(results),"collision-free placements found")
N,x_c,z_lo,Lf,length,h2,h2c,bb=best
print(f"chosen: {N} layers x {Lf:.0f} mm, x={x_c}, z {z_lo}-{z_lo+Lf:.0f}, bundle {bb[3]-bb[0]:.1f} x {bb[4]-bb[1]:.1f} x {bb[5]-bb[2]:.1f} mm, ribbon length in fold {length:.0f} mm")
print(f"2 mm clearance envelope: case/devices {h2:.2f} mm3, other cables {h2c:.2f} mm3")
acc, pts, length = accordion(x_c,28.5,z_lo,N,Lf)
# full path = route to the fold, fold, then rest of the route to the display
r = route
total = L_route + length
print(f"total ribbon used {total:.0f} mm of 1000 (route {L_route:.0f} + fold {length:.0f})")
# sled insertion: the Pi sled is moved 70 mm rearward and back; the bundle must stay out of the sled's swept volume
ps=g['PI_SLED']; sweep=ps
for dy in range(10,80,10): sweep=sweep+ps.translate([0,dy,0])
print("bundle vs Pi sled swept volume (sled 0-70 mm out):", round(vol(acc,sweep),3),"mm3")
# fan airflow: keep away from the fan (rear wall)
print("distance bundle -> fan (Y):", round(g['fan'].bounding_box()[1]-bb[4],1),"mm")
import pickle
tmx=g['trimesh']
def tm(m):
    mm=m.to_mesh(); return tmx.Trimesh(mm.vert_properties[:,:3],mm.tri_verts)
os.makedirs(os.path.join(BASE, "preview", "fpc"),exist_ok=True)
out=os.path.join(BASE, "preview", "fpc")
tm(acc).export(out+"/fold.stl"); tm(tube(route,3.0)).export(out+"/route.stl")
for k in ('glass','dbody','dports','PI_SLED','SW_SLED','hub','IO_PANEL','fan','pidum','sw'):
    tm(g[k]).export(out+f"/{k}.stl")
tm(g['L']).export(out+"/case_left.stl"); tm(g['R']).export(out+"/case_right.stl")
for i,c in enumerate(C):
    if i!=1: tm(tube(c[1],c[3])).export(out+f"/cable_{i}.stl")
print("bb",[round(x,1) for x in bb])
