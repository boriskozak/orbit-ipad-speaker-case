"""Repair ONLY the fit cuff and the source test plate. Case meshes stay unchanged."""
from pathlib import Path
import hashlib,json,zipfile,xml.etree.ElementTree as E
import numpy as np,trimesh,manifold3d as mf
ROOT=Path(__file__).resolve().parent;P=ROOT/'Orbit-P08C-Sliced-Checkpoint';OUT=ROOT/'R1';OUT.mkdir(exist_ok=True)
before={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (P/'Assembly-STL').glob('*.stl') if not p.name.startswith('fit_')}
cap=trimesh.load_mesh(P/'Parts/cream_knob_cap.stl')
a=mf.Manifold(mf.Mesh(np.asarray(cap.vertices,np.float32),np.asarray(cap.faces,np.uint32)))
# Retain the complete original open sleeve, above the closed cap's Z=9.4003 ceiling.
# This preserves the bore, friction ribs and insertion mouth without scaling.
cut_z=9.8
g=a.trim_by_plane((0,0,1),cut_z)
m=g.to_mesh();t=trimesh.Trimesh(np.asarray(m.vert_properties)[:,:3],np.asarray(m.tri_verts),process=True)
t.apply_translation(-t.bounds[0]);assert t.is_watertight and t.is_volume and len(t.split())==1
target=OUT/'fit_knob_bore_R1.stl';t.export(target)
# Confirm there are no triangles capping the axis or 10mm-radius interior.
samples=[]
for dx,dy in [(0,0),(5,0),(-5,0),(0,5),(0,-5),(10,0),(-10,0),(0,10),(0,-10)]:
 x,y=t.bounds.mean(0)[:2]+[dx,dy];tri=t.triangles;v=tri[:,1]-tri[:,0];w=tri[:,2]-tri[:,0];o=tri[:,0];det=v[:,0]*w[:,1]-w[:,0]*v[:,1];ok=abs(det)>1e-10
 u=np.zeros(len(tri));q=u.copy();u[ok]=((x-o[ok,0])*w[ok,1]-(y-o[ok,1])*w[ok,0])/det[ok];q[ok]=(v[ok,0]*(y-o[ok,1])-v[ok,1]*(x-o[ok,0]))/det[ok]
 hit=ok&(u>=-1e-8)&(q>=-1e-8)&(u+q<=1+1e-8)
 assert not hit.any(),(dx,dy,'capped bore')
 samples.append([dx,dy])
src=P/'Plates/01-fit-first.3mf';N='{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}';E.register_namespace('',N[1:-1])
with zipfile.ZipFile(src) as z: data={n:z.read(n) for n in z.namelist()}
root=E.fromstring(data['3D/3dmodel.model']);obj=next(o for o in root.findall('.//'+N+'object') if o.get('name')=='fit_knob_bore');oldmesh=E.tostring(obj.find(N+'mesh'))
obj.set('name','fit_knob_bore_R1');obj.remove(obj.find(N+'mesh'));mesh=E.SubElement(obj,N+'mesh');vs=E.SubElement(mesh,N+'vertices');fs=E.SubElement(mesh,N+'triangles')
for v in t.vertices:E.SubElement(vs,N+'vertex',dict(zip('xyz',[format(float(q),'.7f') for q in v])))
for f in t.faces:E.SubElement(fs,N+'triangle',dict(zip(['v1','v2','v3'],map(str,f))))
data['3D/3dmodel.model']=E.tostring(root,encoding='utf-8',xml_declaration=True)
config=E.fromstring(data['Metadata/model_settings.config'])
for el in config.iter('metadata'):
 if el.get('key')=='name' and el.get('value')=='fit_knob_bore':el.set('value','fit_knob_bore_R1')
data['Metadata/model_settings.config']=E.tostring(config,encoding='utf-8',xml_declaration=True)
source=OUT/'01-fit-first-R1-source.3mf'
with zipfile.ZipFile(source,'w',zipfile.ZIP_DEFLATED,6) as z:
 for n,b in data.items():z.writestr(n,b)
# The other eight object geometries and all placements are unchanged.
with zipfile.ZipFile(src) as z:old=E.fromstring(z.read('3D/3dmodel.model'))
oldobs={o.get('id'):o for o in old.findall('.//'+N+'object')};newobs={o.get('id'):o for o in root.findall('.//'+N+'object')}
for oid,o in oldobs.items():
 if o.get('name')!='fit_knob_bore':assert E.tostring(o)==E.tostring(newobs[oid])
assert E.tostring(old.find(N+'build'))==E.tostring(root.find(N+'build'))
after={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (P/'Assembly-STL').glob('*.stl') if not p.name.startswith('fit_')};assert before==after
report={'change':'Only corrected knob test cuff; full closed cap, case, K1C and full-print plates unchanged','crop_Z_from_original_print_cap_mm':cut_z,'size_mm':t.extents.tolist(),'volume_mm3':t.volume,'watertight':t.is_watertight,'open_bore_ray_tests_XY_offsets_mm':samples,'other_eight_gauge_objects_unchanged':True,'all_source_plate_placements_unchanged':True,'case_mesh_hashes_unchanged':before,'gauge_STL_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'physical_fit':'Unverified; print and test on actual factory knob'}
(OUT/'gauge-R1-checks.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='case_mesh_hashes_unchanged'},indent=2))
# Export the same printable cuff as an independently imported faceted STEP.
import sys
sys.path.insert(0,str(P));import export_step
export_step.D=OUT
report['STEP']=export_step.faceted_step('fit_knob_bore_R1',g.translate(-np.array(g.bounding_box()[:3])))
(OUT/'gauge-R1-checks.json').write_text(json.dumps(report,indent=2))
