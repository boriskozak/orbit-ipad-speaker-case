"""P07G: deform only the perforated grille fields; preserve original rims/snaps."""
from design import *
import hashlib,shutil
RISE=8.0
base=P/'Reference/Flat-grilles';base.mkdir(exist_ok=True)
case=json.loads((P/'case-manifest.json').read_text())
hashes={n:hashlib.sha256((P/'Assembly-STL'/f'{n}.stl').read_bytes()).hexdigest() for n in case}
reports=[]
R=trimesh.transformations.rotation_matrix(np.deg2rad(65),[1,0,0])[:3,:3]
for side,label in [(-1,'left'),(1,'right')]:
    name=label+'_grille';original=base/(name+'.stl')
    if not original.exists():shutil.copyfile(P/'Assembly-STL'/(name+'.stl'),original)
    m=trimesh.load_mesh(original);before=m.vertices.copy()
    local=(before-np.array([side*SX,ORIGIN[1],ORIGIN[2]]))@R
    rho2=((local[:,0]-side*10)/53.5)**2+((local[:,1]-52)/58.5)**2
    active=(rho2<1)&(local[:,2]>65.19)
    rise=np.zeros(len(local));rise[active]=RISE*(1-rho2[active])**2
    m.vertices=before+rise[:,None]*R[:,2]
    assert np.array_equal(m.vertices[~active],before[~active])
    assert m.is_watertight and m.is_winding_consistent and m.volume>0
    solid=M(mf.Mesh(np.asarray(m.vertices,np.float32),np.asarray(m.faces,np.uint32)))
    assert solid.status()==mf.Error.NoError and len(solid.decompose())==1
    m.export(P/'Assembly-STL'/f'{name}.stl')
    pr=m.copy();pr.apply_transform(trimesh.transformations.rotation_matrix(np.deg2rad(-65),[1,0,0]));pr.apply_translation(-pr.bounds[0])
    assert max(pr.extents)<=240;pr.export(P/'Parts'/f'{name}.stl')
    case[name].update(print_bounds_mm=pr.extents.tolist(),solid_PLA_g=m.volume*.00124,volume_cm3=m.volume/1000)
    hits=[]
    for other in case:
        if other==name:continue
        ov=(solid^load(P/'Assembly-STL'/f'{other}.stl')).volume()
        if ov>.5:hits.append({'part':other,'overlap_mm3':ov})
    k=load(P/'Reference'/f'{label}-keepout-installed.stl');kv=(solid^k).volume()
    assert not hits and kv<.5,(name,hits,kv)
    reports.append({'part':name,'nominal_center_rise_mm':RISE,'max_vertex_displacement_mm':float(max(rise)),
        'protected_rim_and_snap_vertices_unchanged':True,'protected_vertices':int((~active).sum()),
        'positive_watertight_single_solid':True,'unchanged_hole_topology':True,'print_dimensions_mm':pr.extents.tolist(),
        'solid_PLA_g':case[name]['solid_PLA_g'],'collision_over0_5mm3':hits,'frozen_keepout_overlap_mm3':kv})
unchanged={n:hashes[n]==hashlib.sha256((P/'Assembly-STL'/f'{n}.stl').read_bytes()).hexdigest() for n in case if not n.endswith('_grille')}
assert all(unchanged.values())
(P/'case-manifest.json').write_text(json.dumps(case,indent=2))
details=json.loads((P/'Reports/details.json').read_text())
for label in ['left','right']:details[label+'_grille']=case[label+'_grille']
(P/'Reports/details.json').write_text(json.dumps(details,indent=2))
(P/'Reports/domed-grilles.json').write_text(json.dumps({'grilles':reports,'all_other_assembly_parts_byte_unchanged':unchanged},indent=2))
print(json.dumps(reports,indent=2),flush=True)
