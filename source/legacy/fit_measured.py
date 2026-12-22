"""P08: measured envelope, internal clearances and existing clamp adjustment.
Body, handle, cradle, pod mounting holes and printed foot shapes remain fixed.
Physical interface coordinates remain named assumptions, not measured facts.
"""
from design import *
import hashlib,shutil
SRC=P.parent/'Orbit-P07H-Finished-Holder'
case=json.loads((P/'case-manifest.json').read_text());parts={n:load(P/'Assembly-STL'/f'{n}.stl') for n in case}
inputs=P/'Reference/P07H-Modified-Inputs';inputs.mkdir(exist_ok=True)
changed_names=['left_battery_front_clip','right_battery_front_clip','battery_bay_left','battery_bay_right','battery_cable_bay_lid','cream_knob_cap','left_clamp_foot_1','left_clamp_foot_2','right_clamp_foot_1','right_clamp_foot_2']
for name in changed_names:
 dst=inputs/(name+'.stl')
 if not dst.exists():shutil.copyfile(SRC/'Assembly-STL'/(name+'.stl'),dst)
 parts[name]=load(dst)
before={n:hashlib.sha256((P/'Assembly-STL'/f'{n}.stl').read_bytes()).hexdigest() for n in case}
nom=cqload(P/'Frozen/Reference/speaker-body.brep').simplify(.04);t=tm(nom);bb=t.bounds
anchor=np.array([0,bb[:,1].mean(),bb[0,2]])
body=nom.translate(-anchor).scale(np.array([130,120,120])/t.extents).translate(anchor)
clear=body.minkowski_sum(M.sphere(5,32))
R=trimesh.transformations.rotation_matrix(np.deg2rad(20),[1,0,0])[:3,:3];up=R[:,2]
CLAMP_RAISE=13.5
params={'speaker_WDH_mm':[130,120,120],'body_margin_mm':5,'knob_diameter_mm':26,'knob_protrusion_mm':18,
 'knob_face_V_mm':-29.5,'knob_cap_forward_adjustment_mm':4.5,'radiator_WH_mm':[80,65],
 'interface_margin_mm':8,'clamp_raise_from_P07_mm':CLAMP_RAISE,'clamp_screw':'4x M3x20 jackscrews through nuts in the fixed bridge; no nuts in the feet',
 'driver_diameter_mm':51,'driver_face_V_mm':20,'cable_bundle_radius_mm':6,
 'status':'130x120x120 accepted measurement; detailed surface/knob/radiator/cable positions are conservative named proxies, not scanned or physically verified.'}
keep={s:speaker(clear,s) for s in [-1,1]};hardware={s:speaker(body,s) for s in [-1,1]}
proposed={};transforms={};clamps=[]
for side,label in [(-1,'left'),(1,'right')]:
 # Cut only removable battery components; preserve body sockets and fastener axes.
 n=label+'_battery_front_clip';base=parts[n]^box((600,500,11),(0,80,20))
 top=parts[n]^box((600,500,3),(0,80,83.3))
 pts=[(side*123.8,55,23.5),(side*110,36,23.5),(side*110,36,83.3),(side*107,55,83.3)]
 route=union([capsule(a,b,1.2 if i==2 else 1.8) for i,(a,b) in enumerate(zip(pts[:-1],pts[1:]))])
 proposed[n]=union([base,top,route])-keep[side]-cyl(1.7,10,(side*107,55,79))
 # Local relief on the new clip only; leave the existing body socket untouched.
 hit=proposed[n]^parts['bean_'+label]
 if hit.volume()>.01:
  hb=tm(hit).bounds;proposed[n]=proposed[n]-box(hb[1]-hb[0]+.4,hb.mean(0))
 assert len(proposed[n].decompose())==1,(n,'disconnected revised clip')
 transforms[n]=trimesh.transformations.rotation_matrix(np.pi/2,[0,1,0])
 for i in [1,2]:
  fn=f'{label}_clamp_foot_{i}';proposed[fn]=parts[fn].translate(up*CLAMP_RAISE)
  # Existing screw axis and printed foot shape; only adjustment position changes.
  transforms[fn]=trimesh.transformations.rotation_matrix(np.deg2rad(-20),[1,0,0])
  local=parts[fn].translate((-side*181,-85,-34)).rotate((-20,0,0)).translate((0,0,12))
  b=tm(local).bounds;xx=b[:,0].mean();yy=b[:,1].mean();tip=b[0,2]+CLAMP_RAISE+1.4
  screw=speaker(cyl(1.5,20,(xx,yy,tip))+cyl(2.75,3,(xx,yy,tip+20)),side)
  nut=speaker(hexhole(5.5,2.4,(xx,yy,134.3))-cyl(1.3,4,(xx,yy,134)),side)
  # Screw intentionally runs through its existing mount hole; check hardware intrusion.
  clamps.append({'part':fn,'raise_mm':CLAMP_RAISE,'speaker_overlap_mm3':(proposed[fn]^hardware[side]).volume(),
   'screw_speaker_overlap_mm3':(screw^hardware[side]).volume(),'screw_tip_local_Z_mm':tip,
   'screw_head_bearing_local_Z_mm':tip+20,'mount_hole_local_XY_mm':[xx,yy],
   'nut_speaker_overlap_mm3':(nut^hardware[side]).volume(),'nut_thickness_mm':2.4,'bridge_nut_pocket_Z_mm':[134,137],'full_nut_engagement':True,'padding_thickness_mm':2,
   'foot_foam_recess_diameter_depth_mm':[13.6,1.2],'foot_blind_hole_floor_thickness_mm':.2,'screw_foot_overlap_mm3':(screw^proposed[fn]).volume(),'mechanism':'Bridge nut drives jackscrew; tip bears on blind foot seat. Foot underside recess is for foam, not a nut. Light anti-rattle contact only; physical pad/seat test required.',
   'M3_clearance_hole_mm':3.4,'captured_nut_AF_mm':5.8})
  tm(screw).export(P/'Reference'/f'{fn}-M3x20-installed.stl');tm(nut).export(P/'Reference'/f'{fn}-nut-installed.stl')
  assert clamps[-1]['speaker_overlap_mm3']<.5 and clamps[-1]['screw_speaker_overlap_mm3']<.5,clamps[-1]
 for n in ['battery_bay_'+label]:proposed[n]=parts[n]-keep[side];transforms[n]=None
proposed['battery_cable_bay_lid']=parts['battery_cable_bay_lid']-keep[-1]-keep[1]
transforms['battery_cable_bay_lid']=trimesh.transformations.rotation_matrix(np.pi,[1,0,0])
proposed['cream_knob_cap']=parts['cream_knob_cap'].translate(N*params['knob_cap_forward_adjustment_mm'])
transforms['cream_knob_cap']=trimesh.transformations.rotation_matrix(np.deg2rad(115),[1,0,0])
current={**parts,**proposed};hits=[]
for n,a in proposed.items():
 for other,b in current.items():
  if other==n:continue
  v=(a^b).volume()
  if v>.5:hits.append([n,other,v])
print('PROPOSED PART COLLISIONS',hits,flush=True)
report={'parameters':params,'clamp_checks':clamps,'part_collisions_over0_5mm3':hits,'body_checks':[],'cable_checks':[]}
for side,label in [(-1,'left'),(1,'right')]:
 measured=hardware[side];bodyhit=(current['bean_'+label]^measured).volume()
 unexpected=[]
 for n,a in current.items():
  if n.startswith(label+'_base_shim_'):continue # intended rigid base contacts; small tessellation contact residues
  v=(a^measured).volume()
  if v>.5:unexpected.append([n,v])
 report['body_checks'].append({'side':label,'fixed_body_vs_measured_mm3':bodyhit,'unexpected_actual_body_overlaps':unexpected})
 print(label,'measured hardware overlaps',unexpected,flush=True)
 # Cable route from rear-bottom exit to the existing side portal; radius6mm bundle.
 exitpt=np.array([side*181,129,54.]);pts=[exitpt,[side*181,144,54],[side*148,144,51],[side*125,134,51],[side*104,134,51],[side*80,134,52]]
 cable=union([capsule(a,b,6) for a,b in zip(pts[:-1],pts[1:])]);ch=[]
 for n,a in current.items():
  v=(a^cable).volume()
  if v>.5:ch.append([n,v])
 report['cable_checks'].append({'side':label,'assumed_bundle_radius_mm':6,'assumed_route_points_mm':[list(map(float,q)) for q in pts],'overlaps':ch,
 'status':'Polyline clearance envelope only; actual flexible bends, connector size and cable exit unverified.'})
 tm(cable).export(P/'Reference'/f'{label}-cable-clearance.stl')
 print(label,'cable collisions',ch,flush=True)
(P/'Reports/measured-fit-candidate.json').write_text(json.dumps(report,indent=2))
assert not hits,'Fixed parts conflict: do not commit'
assert all(not q['unexpected_actual_body_overlaps'] for q in report['body_checks']),'Measured body conflict: do not commit'
assert all(not q['overlaps'] for q in report['cable_checks']),'Cable path conflict: do not commit'
# Commit only after candidate checks pass; frozen baseline remains in the previous checkpoint.
for n,a in proposed.items():export(n,a,case[n]['color'],transforms[n],case[n].get('group'))
case.update(manifest);(P/'case-manifest.json').write_text(json.dumps(case,indent=2))
for stage in ['body-manufacturing','details']:
 path=P/'Reports'/f'{stage}.json';d=json.loads(path.read_text());d.update({n:v for n,v in manifest.items() if n in d});path.write_text(json.dumps(d,indent=2))
for side,label in [(-1,'left'),(1,'right')]:
 tm(hardware[side]).export(P/'Reference'/f'{label}-speaker-installed.stl');tm(keep[side]).export(P/'Reference'/f'{label}-keepout-installed.stl')
tm(body).export(P/'Reference/measured-speaker-local.stl');tm(clear).export(P/'Reference/measured-clearance-local.stl')
(P/'parameters-P08.json').write_text(json.dumps(params,indent=2))
report['unchanged_fixed_meshes']={n:before[n]==hashlib.sha256((P/'Assembly-STL'/f'{n}.stl').read_bytes()).hexdigest() for n in case if n not in proposed}
assert all(report['unchanged_fixed_meshes'].values())
(P/'Reports/measured-fit-candidate.json').write_text(json.dumps(report,indent=2))
print('MEASURED ENVELOPE CORRECTION CHECKPOINT COMPLETE',flush=True)
