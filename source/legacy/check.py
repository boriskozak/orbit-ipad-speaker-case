from design import *
import itertools,hashlib,time
case={}
for st in ['body-manufacturing','handle','details']:case.update(json.loads((P/'Reports'/f'{st}.json').read_text()))
(P/'case-manifest.json').write_text(json.dumps(case,indent=2))
parts={n:load(P/'Assembly-STL'/f'{n}.stl').simplify(.03) for n in case}
boxes={n:tm(a).bounds for n,a in parts.items()}
hits=[]
for (an,a),(bn,b) in itertools.combinations(parts.items(),2):
 if np.any(np.minimum(boxes[an][1],boxes[bn][1])-np.maximum(boxes[an][0],boxes[bn][0])<.01):continue
 v=(a^b).volume()
 if v>.5:hits.append({'a':an,'b':bn,'overlap_mm3':round(v,3)});print('OVERLAP',an,bn,v,flush=True)
allbody=union([a for n,a in parts.items() if n.startswith('bean_')])
keepcheck=[]
for side,label in [(-1,'left'),(1,'right')]:
 k=load(P/'Reference'/f'{label}-keepout-installed.stl')
 pins=union([speaker(cyl(2,1.8,(x,y,6.9)),side) for x,y in [(-14,-2),(14,-2),(0,20)]])
 v=((allbody-pins)^k).volume();keepcheck.append({'side':label,'body_intrusion_mm3_excluding_original_contact_pins':v})
 print('KEEPOUT',label,v,flush=True)
 # Published nominal shape, plus right knob placeholder, inserted laterally before the centre and cartridge.
 sp=speaker(cqload(P/'Frozen/Reference/speaker-body.brep'),side)
 if side==1:sp=sp+face(cyl(13,18,(0,-29.5,39)),1)
 obstacle=parts['bean_'+label]
 record=[]
 for d in range(0,181,6):
  v=(obstacle^sp.translate((-side*d,0,8))).volume()
  if v>.5:record.append([d,round(v,3)])
 keepcheck[-1]['nominal_speaker_lateral_sweep_mm_step']=6;keepcheck[-1]['sweep_collisions']=record
 keepcheck[-1]['insertion_lift_mm']=8
 keepcheck[-1]['final_lowering_collisions']=[[dz,round((obstacle^sp.translate((0,0,dz))).volume(),3)] for dz in range(9) if (obstacle^sp.translate((0,0,dz))).volume()>.5]
 print('SPEAKER INSERT',label,record[:8],flush=True)
# Actual tablet envelope plus a straight removal sweep with the latch open.
ipad=load(P/'Reference/ipad-installed.stl');opened=load(P/'Reference/ipad-latch-open.stl')
obstacle=union([a for n,a in parts.items() if n!='ipad_swing_latch'])+opened
sweep=[];direction=np.array([0,np.cos(np.deg2rad(65)),np.sin(np.deg2rad(65))])
for d in range(0,241,6):
 v=(obstacle^ipad.translate(direction*d)).volume()
 if v>.5:sweep.append([d,round(v,3)])
print('IPAD SWEEP',sweep[:12],flush=True)
closed=[]
for n,a in parts.items():
 v=(a^ipad).volume()
 if v>.5:closed.append([n,round(v,3)])
print('IPAD CLOSED',closed,flush=True)
low=np.min([b[0] for b in boxes.values()],0);hi=np.max([b[1] for b in boxes.values()],0)
weight=sum(d['solid_PLA_g'] for d in case.values());print('TOTAL',weight,'g','ENVELOPE',hi-low,flush=True)
# Radiator path, not acoustic certification.
radchecks=[]
for side,label in [(-1,'left'),(1,'right')]:
 r=speaker(cqload(P/'Frozen/Reference/radiator-access.brep'),side)
 bad=[]
 for n,a in parts.items():
  if n.startswith('battery_') or '_shim_' in n or '_clamp_' in n:continue
  v=(a^r).volume()
  if v>.5:bad.append([n,round(v,3)])
 radchecks.append({'side':label,'overlaps':bad});print('RADIATOR',label,bad,flush=True)
# Original gauge assets must remain byte-identical.
frozen=[]
for f in (P/'Fit-first').glob('*'):
 src=P/'Frozen/Fit-first'/f.name
 if src.is_file():frozen.append({'file':f.name,'unchanged':hashlib.sha256(f.read_bytes()).digest()==hashlib.sha256(src.read_bytes()).digest()})
result={'part_count':len(case),'printed_PLA_volume_mass_g':weight,'estimated_complete_mass_g':{'wifi':weight+645+230+487+80,'cellular':weight+645+230+498+80},'bounds_mm':[low.tolist(),hi.tolist()],'W_D_H_mm':(hi-low).tolist(),'all_parts_under240':all(max(d['print_bounds_mm'])<=240 for d in case.values()),'pair_collisions_over0_5mm3':hits,'speaker_clearance':keepcheck,'ipad_closed_collisions':closed,'ipad_removal_sample_step_mm':6,'ipad_removal_collisions':sweep,'radiator_path':radchecks,'original_gauges':frozen,'status':'CAD candidate. Published-shaped proxy is not a scan; physical fit/strength/acoustics and child safety unverified.'}
(P/'Reports/assembly-checks.json').write_text(json.dumps(result,indent=2))
