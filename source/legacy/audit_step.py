"""Repair cavity representation if needed; compare every STEP record with simplified source."""
from export_step import *
case=json.loads((P/'case-manifest.json').read_text());coupons=json.loads((P/'Reports/joint-coupons.json').read_text())
old={r['name']:r for r in json.loads((P/'Reports/step-checks.json').read_text())}
report=[]
for n in [*case,*coupons]:
 a=load(P/'Assembly-STL'/f'{n}.stl');t=tm(a.simplify(.08));r=old.get(n)
 # Cavity repair is specifically required when independently imported volume disagrees.
 if not r or not r['occt_valid'] or abs(r['volume_cm3']*1000-t.volume)>max(1,t.volume*.003):
  print('REPAIR CAVITY',n,flush=True);r=faceted_step(n,a)
 r['source_simplified_volume_cm3']=t.volume/1000
 r['volume_error_percent']=abs(r['volume_cm3']*1000-t.volume)/t.volume*100
 r['original_mesh_volume_cm3']=a.volume()/1000
 r['mesh_simplification_volume_delta_percent']=(t.volume-a.volume())/a.volume()*100
 assert r['volume_error_percent']<.3 and r['occt_valid'],n
 report.append(r)
 (P/'Reports/step-audit.json').write_text(json.dumps(report,indent=2))
(P/'Reports/step-checks.json').write_text(json.dumps(report,indent=2))
print('STEP AUDIT COMPLETE',len(report),flush=True)
