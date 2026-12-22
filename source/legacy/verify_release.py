"""File/mesh verification, not certification of the physical product."""
from design import *
import hashlib,zipfile
from PIL import Image
case=json.loads((P/'case-manifest.json').read_text());coupons=json.loads((P/'Reports/joint-coupons.json').read_text());records=[]
for n,d in {**case,**coupons}.items():
 a=trimesh.load_mesh(P/'Assembly-STL'/f'{n}.stl');b=trimesh.load_mesh(P/'Parts'/f'{n}.stl')
 assert a.is_watertight and b.is_watertight and a.volume>0 and b.volume>0,n
 assert max(b.extents)<=240.001,n
 assert abs(a.volume-b.volume)/a.volume<.0001,n
 records.append({'part':n,'watertight':True,'positive_volume':True,'print_bounds_mm':b.extents.tolist(),'triangles':len(b.faces)})
groups=[]
for names in [['bean_right','paw_inlays'],['cat_dark','cat_eyes'],['nameplate_cream','nameplate_text']]:
 a=union([load(P/'Assembly-STL'/f'{n}.stl') for n in names]);cs=[c for c in a.decompose() if c.volume()>.01];assert len(cs)==1,names
 groups.append({'parts':names,'union_connected':True})
checks=json.loads((P/'Reports/assembly-checks.json').read_text())
assert not checks['pair_collisions_over0_5mm3'] and not checks['ipad_removal_collisions']
# Include the battery in this independent radiator-corridor check, rather than assuming it is far away.
rad=[]
for side,label in [(-1,'left'),(1,'right')]:
 a=speaker(cqload(P/'Frozen/Reference/radiator-access.brep'),side)
 hits=[]
 for n in case:
  v=(a^load(P/'Assembly-STL'/f'{n}.stl')).volume()
  if v>.5:hits.append([n,v])
 assert not hits,(label,hits)
 rad.append({'side':label,'all_assembly_parts_tested':True,'overlaps_over0_5mm3':hits})
step=json.loads((P/'Reports/step-audit.json').read_text());assert len(step)==len(case)+len(coupons)
assert all(r['occt_valid'] and r['volume_error_percent']<.3 for r in step)
plates=list((P/'Plates').glob('*.3mf'));assert len(plates)==16
for f in plates:
 with zipfile.ZipFile(f) as z:assert z.testzip() is None
for n in ['Front','Three-quarter']:
 with Image.open(P/'Renders'/f'Orbit-P07H-{n}.png') as im:im.verify()
assert all(r['unchanged'] for r in checks['original_gauges'])
result={'parts':records,'color_groups':groups,'radiator_all_parts':rad,'step_files':len(step),'step_validity_and_volume':True,'3mf_integrity_count':len(plates),'images_readable':True,'original_fit_files_unchanged':True,'status':'Mesh/STEP digital checks passed; see sliced-checkpoint report for actual slicer validation. Physical fit/load/acoustic checks remain outstanding.'}
(P/'Reports/release-file-checks.json').write_text(json.dumps(result,indent=2))
print('RELEASE FILE CHECKS COMPLETE',len(records),'parts',len(plates),'plates',flush=True)
