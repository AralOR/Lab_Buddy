import os, trimesh
R = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(R, '..', '..'))
__file__ = os.path.abspath('build.py')
src = open('build.py').read().split('# =====================================================================\n#  Export')[0]
exec(src)
def tm(m):
    mm = m.to_mesh(); return trimesh.Trimesh(mm.vert_properties[:, :3], mm.tri_verts)
cut = box(-300, 300, -50, 300, -50, 92)
tm(pieces2['case_left'] ^ cut).export(os.path.join(R, 'cut_left.stl'))
tm(pieces2['case_right'] ^ cut).export(os.path.join(R, 'cut_right.stl'))
cut2 = box(-300, 300, -50, 300, -50, 300) - box(-300, 300, 60, 300, 150, 300)   # rear-top quarter open
tm(pieces2['case_left'] ^ cut2).export(os.path.join(R, 'cut3_left.stl'))
tm(pieces2['case_right'] ^ cut2).export(os.path.join(R, 'cut3_right.stl'))
tm(IO_PANEL ^ box(-300, 300, -50, 300, -50, 300)).export(os.path.join(R, 'io_only.stl'))
ck = box(-300, 300, -50, 300, -50, 72)
tm(pieces2['case_left'] ^ ck).export(os.path.join(R, 'cut_cable_left.stl'))
tm(pieces2['case_right'] ^ ck).export(os.path.join(R, 'cut_cable_right.stl'))
print('ok')
