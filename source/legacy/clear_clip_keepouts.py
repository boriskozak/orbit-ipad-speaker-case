"""Trim only the removable battery clips to the frozen keepouts."""
from design import *
import hashlib,shutil
allcase=json.loads((P/'case-manifest.json').read_text())
before={n:hashlib.sha256((P/'Assembly-STL'/f'{n}.stl').read_bytes()).hexdigest() for n in allcase}
archive=P/'Reference/Clips-before-clearance';archive.mkdir(exist_ok=True)
results=[]
for side,label in [(-1,'left'),(1,'right')]:
 n=label+'_battery_front_clip';src=P/'Assembly-STL'/f'{n}.stl'
 if not (archive/src.name).exists():shutil.copy2(src,archive/src.name)
 a=load(src);k=load(P/'Reference'/f'{label}-keepout-installed.stl');beforev=(a^k).volume();fixed=a-k
 export(n,fixed,'mint',trimesh.transformations.rotation_matrix(np.pi/2,[0,1,0]))
 assert len(fixed.decompose())==1 and (fixed^k).volume()<.01
 results.append({'part':n,'before_overlap_mm3':beforev,'after_overlap_mm3':(fixed^k).volume(),'remaining_PLA_g':fixed.volume()*.00124})
body=json.loads((P/'Reports/body-manufacturing.json').read_text());body.update(manifest);(P/'Reports/body-manufacturing.json').write_text(json.dumps(body,indent=2))
allcase.update(manifest);(P/'case-manifest.json').write_text(json.dumps(allcase,indent=2))
unchanged={n:before[n]==hashlib.sha256((P/'Assembly-STL'/f'{n}.stl').read_bytes()).hexdigest() for n in allcase if n not in manifest}
assert all(unchanged.values())
(P/'Reports/clip-clearance-fix.json').write_text(json.dumps({'clips':results,'all_other_assembly_STLs_byte_unchanged':unchanged},indent=2))
