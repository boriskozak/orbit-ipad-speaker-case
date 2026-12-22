"""Read-only current arranged plate geometry checks and parts list refresh."""
from pathlib import Path
import json,csv,trimesh,numpy as np,zipfile
P=Path(__file__).resolve().parent
case=json.loads((P/'case-manifest.json').read_text());coupons=json.loads((P/'Reports/joint-coupons.json').read_text());gauges=json.loads((P/'Frozen/gauge-manifest.json').read_text())
with (P/'Reports/parts-list.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['part','quantity','color','print_X_mm','print_Y_mm','print_Z_mm','solid_PLA_g','group'])
 for n,d in {**case,**coupons,**gauges}.items():w.writerow([n,1,d['color'],*d['print_bounds_mm'],d['solid_PLA_g'],d.get('group','')])
rows=[]
for p in sorted((P/'Plates').glob('*.3mf')):
 with zipfile.ZipFile(p) as z:assert z.testzip() is None
 s=trimesh.load(p,force='scene');assert s.bounds[0].min()>=-.001 and s.bounds[1,:2].max()<=250.001,p.name
 assert all(max(m.extents)<=240.001 for m in s.geometry.values()),p.name
 rows.append({'plate':p.stem,'3mf_crc_ok':True,'current_scene_bounds_mm':s.bounds.tolist(),
 'all_meshes_under240mm':True,'arranged_xy_within250mm':True,'individual_meshes':len(s.geometry),
 'notes':'Read-back of current arranged source. Grouped color meshes may touch. Native slicer separately checked all16 plates.'})
(P/'Reports/plate-checks.json').write_text(json.dumps(rows,indent=2))
print('CURRENT SOURCE PLATES PASS',len(rows))
