"""Preserve validated P07H placements; update changed meshes and P08 job names."""
from mesh_common import *
import xml.etree.ElementTree as E,zipfile,shutil
N='{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}';E.register_namespace('',N[1:-1])
baseline=P.parent/'Orbit-P07H-Finished-Holder'
case=json.loads((P/'case-manifest.json').read_text())
mapping={
'01-plum-bean-left':'02-plum-bean-left','02-plum-bean-right-cream-paws':'03-plum-bean-right-cream-paws','03-plum-bean-center':'04-plum-bean-center',
'04-mint-saddle-left-clips':'05-mint-saddle-left-clips','05-mint-saddle-right-fittings':'06-mint-saddle-right-fittings','06-mint-handle-left-crown':'07-mint-handle-left-crown','07-mint-handle-right-sleeves':'08-mint-handle-right-sleeves',
'08-mint-battery-bay':'09-mint-battery-bay','09-mint-battery-lid-bridge':'10-mint-battery-lid-bridge','11-dark-cat-cream-eyes':'13-dark-cat-cream-eyes','12-cream-nameplate-knob':'14-cream-nameplate-knob'}
if not (P/'Reference/P07H-Plates').exists():shutil.move(P/'Plates',P/'Reference/P07H-Plates')
if not (P/'Reference/P07H-Sliced').exists():shutil.move(P/'Sliced',P/'Reference/P07H-Sliced')
(P/'Plates').mkdir(exist_ok=True);(P/'Sliced').mkdir(exist_ok=True)
changed={'left_battery_front_clip','right_battery_front_clip','battery_bay_left','battery_bay_right','battery_cable_bay_lid','cream_knob_cap','left_clamp_foot_1','left_clamp_foot_2','right_clamp_foot_1','right_clamp_foot_2'}
def meshxml(mesh,m):
 mesh.clear();vs=E.SubElement(mesh,N+'vertices');fs=E.SubElement(mesh,N+'triangles')
 for v in m.vertices:E.SubElement(vs,N+'vertex',dict(zip('xyz',[f'{x:.6f}' for x in v])))
 for f in m.faces:E.SubElement(fs,N+'triangle',dict(zip(['v1','v2','v3'],map(str,f))))
for old,new in mapping.items():
 with zipfile.ZipFile(baseline/'Plates'/f'{old}.3mf') as z:data={n:z.read(n) for n in z.namelist()}
 root=E.fromstring(data['3D/3dmodel.model'])
 for o in root.findall(N+'resources/'+N+'object'):
  name=o.get('name')
  if name not in changed:continue
  m=trimesh.load_mesh(P/'Parts'/f'{name}.stl')
  if name=='battery_bay_left':m.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[0,0,1]));m.apply_translation(-m.bounds[0])
  meshxml(o.find(N+'mesh'),m)
 for x in root.findall(N+'metadata'):
  if x.get('name')=='Title':x.text='Orbit P08 '+new+' | arranged source | P1S 0.6 mm'
 data['3D/3dmodel.model']=E.tostring(root,encoding='utf-8',xml_declaration=True)
 with zipfile.ZipFile(P/'Plates'/f'{new}.3mf','w',zipfile.ZIP_DEFLATED,6) as z:
  for n,b in data.items():z.writestr(n,b)
 scene=trimesh.load(P/'Plates'/f'{new}.3mf',force='scene');assert scene.bounds[0].min()>-.001 and scene.bounds[1,:2].max()<=250.001
 print(new,flush=True)
profiles=P/'Slicer-Profiles'
for base,dest,updates in [
 ('Orbit-tree1-0.30.json','P08-shell-0.32.json',{'layer_height':'0.32','sparse_infill_density':'8%','support_base_pattern_spacing':'3.5','support_top_z_distance':'0.32','support_bottom_z_distance':'0.32'}),
 ('Orbit-onmodel-0.30.json','P08-mint-0.32.json',{'layer_height':'0.32','sparse_infill_density':'8%','support_base_pattern_spacing':'3.5','support_top_z_distance':'0.32','support_bottom_z_distance':'0.32'}),
 ('Orbit-flat-0.30.json','P08-flat-0.32.json',{'layer_height':'0.32','sparse_infill_density':'8%'}),
 ('Orbit-flat-0.30.json','P08-mesh-0.24.json',{'layer_height':'0.24','initial_layer_print_height':'0.24','enable_support':'0','brim_width':'12','wall_loops':'2','sparse_infill_density':'0%','outer_wall_speed':['60','60'],'inner_wall_speed':['80','80'],'bridge_speed':['25','25']}),
 ('Orbit-onmodel-0.30.json','P08-frame-0.30.json',{'sparse_infill_density':'8%'})]:
 d=json.loads((profiles/base).read_text());d.update(updates);d['name']=dest.removesuffix('.json');(profiles/dest).write_text(json.dumps(d,indent=2))
plan={}
for n in mapping.values():
 if 'bean' in n:prof='P08-shell-0.32.json'
 elif any(w in n for w in ['saddle','battery-bay']):prof='P08-mint-0.32.json'
 elif 'lid' in n:prof='P08-flat-0.32.json'
 else:prof='Orbit-onmodel-0.30.json'
 plan[n]=prof
plan.update({'01-fit-first':'P08-mesh-0.24.json','11-plum-grille-frames':'P08-frame-0.30.json','12-dark-pillow-mesh':'P08-mesh-0.24.json'})
(profiles/'slice-plan.json').write_text(json.dumps(plan,indent=2))
