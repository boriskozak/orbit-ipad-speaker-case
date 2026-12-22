"""Current assembly, real-interface proxies and fixed-part integrity checks."""
from design import *
import hashlib,itertools,csv
case=json.loads((P/'case-manifest.json').read_text());parts={n:load(P/'Assembly-STL'/f'{n}.stl') for n in case}
bounds={n:tm(a).bounds for n,a in parts.items()}
def overlaps(a,b):return np.all(np.minimum(a[1],b[1])-np.maximum(a[0],b[0])>1e-5)
hits=[]
for n,m in itertools.combinations(parts,2):
 if overlaps(bounds[n],bounds[m]):
  v=(parts[n]^parts[m]).volume()
  if v>.5:hits.append([n,m,v])
assert not hits,hits
baseline=P.parent/'Orbit-P07H-Finished-Holder'
fixed=[n for n in case if n.startswith(('bean_','handle_','saddle_')) or n=='ipad_swing_latch']
integrity={n:hashlib.sha256((P/'Assembly-STL'/f'{n}.stl').read_bytes()).hexdigest()==hashlib.sha256((baseline/'Assembly-STL'/f'{n}.stl').read_bytes()).hexdigest() for n in fixed};assert all(integrity.values())
lo=np.min([b[0] for b in bounds.values()],0);hi=np.max([b[1] for b in bounds.values()],0)
interfaces=[]
rad=cqload(P/'Frozen/Reference/radiator-access.brep').translate((0,1.73,0))
for side,label in [(-1,'left'),(1,'right')]:
 body=load(P/'Reference'/f'{label}-speaker-installed.stl');cable=load(P/'Reference'/f'{label}-cable-clearance.stl');radiator=speaker(rad,side)
 for kind,a in [('measured shaped speaker',body),('12 mm assumed cable corridor',cable),('radiator clearance placeholder',radiator)]:
  hh=[]
  for n,b in parts.items():
   if kind=='measured shaped speaker' and n.startswith(label+'_base_shim_'):continue
   if overlaps(tm(a).bounds,bounds[n]):
    v=(a^b).volume()
    if v>.5:hh.append([n,v])
  interfaces.append({'side':label,'check':kind,'unexpected_overlaps_mm3':hh});assert not hh,(label,kind,hh)
 # Fully modeled screws and nuts must clear printed parts, except intended threads.
 for f in list((P/'Reference').glob(label+'*-M3x20-installed.stl'))+list((P/'Reference').glob(label+'*-nut-installed.stl'))+list((P/'Reference').glob(label+'-grille-M3x6-*.stl'))+list((P/'Reference').glob(label+'-grille-nut-*.stl')):
  a=load(f);hh=[]
  for n,b in parts.items():
   if overlaps(tm(a).bounds,bounds[n]):
    v=(a^b).volume()
    if v>.5:hh.append([n,v])
  interfaces.append({'hardware':f.name,'printed_part_overlaps_mm3':hh});assert not hh,(f.name,hh)
 tablet=load(P/'Reference/ipad-installed.stl')
 for d in [0,6,30,60,120,180,240]:
  a=tablet.translate(V*d);hh=[]
  for n,b in parts.items():
   if n=='ipad_swing_latch':continue # latch rotates open before sliding tablet
   if overlaps(tm(a).bounds,bounds[n]) and (a^b).volume()>.5:hh.append(n)
  assert not hh,('ipad upward removal',d,hh)
rows=[]
for n in [*case,*json.loads((P/'Reports/p08-gauge-manifest.json').read_text())]:
 m=trimesh.load_mesh(P/'Parts'/f'{n}.stl');assert m.is_watertight and max(m.extents)<=240.001,(n,m.is_watertight,m.extents.tolist())
 rows.append({'part':n,'X_mm':float(m.extents[0]),'Y_mm':float(m.extents[1]),'Z_mm':float(m.extents[2]),'max_axis_mm':float(max(m.extents)),'watertight':True})
report={'W_D_H_mm':(hi-lo).tolist(),'bounds_mm':[lo.tolist(),hi.tolist()],'max_part_axis_mm':max(r['max_axis_mm'] for r in rows),'printed_CAD_solid_g':sum(a.volume()*.00124 for a in parts.values()),'pair_collisions_over0_5mm3':hits,'fixed_parts_byte_unchanged':integrity,'interface_checks':interfaces,'ipad_upward_removal_latch_open':'Clear at sampled positions 0, 6, 30, 60, 120, 180, 240 mm','physical_fit_verified':False}
(P/'Reports/P08C-geometry-checks.json').write_text(json.dumps(report,indent=2));(P/'Reports/P08C-part-dimensions.json').write_text(json.dumps(rows,indent=2))
with (P/'Reports/P08C-part-dimensions.csv').open('w') as f:w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
print(json.dumps({k:v for k,v in report.items() if k not in ['fixed_parts_byte_unchanged','interface_checks']},indent=2))
