"""Persist P08A geometry and renders before changing the grilles."""
from pathlib import Path
import json,zipfile,hashlib
P=Path(__file__).resolve().parent
case=json.loads((P/'case-manifest.json').read_text());r=json.loads((P/'Reports/measured-fit-candidate.json').read_text())
assert not r['part_collisions_over0_5mm3'] and all(not x['unexpected_actual_body_overlaps'] for x in r['body_checks'])
notes='''# Orbit P08A — measured-envelope fit checkpoint

This is the fit-correction checkpoint, before the requested new pillow grilles and final re-slicing. Do not use older sliced plates with these changed internal parts.

- Speaker proxy now uses Boris's accepted130×120×120mm dimensions, with5mm body clearance. Its detailed rounded surface is an assumption; knob/radiator/cable coordinates remain unmeasured.
- Outer body remains533.08×201.82×299.51mm. Body, handle, fuller holder and pod mounting holes are unchanged. A6mm vertical lift clears the sampled lateral speaker insertion path. The old8mm lift does not clear this larger proxy.
- Removable battery clips have internal routed supports; bay corners and lid are relieved. These changes clear the larger model without widening the case. The central battery allocation stays unchanged.
- Existing clamp feet use their existing axes, adjusted13.5mm upward. Use4 M3×16 screws in place of4 M3×30 screws. Foot shapes and mount holes are unchanged. CAD screw shafts do not intersect the speaker; real padded contact/retention still needs the gauge/trial.
- Cream cap moves4.5mm forward along its existing axis to clear the enlarged front-face proxy. The26mm factory knob diameter,18mm protrusion and lateral position remain named placeholders. This is not final knob-fit proof.
- A12mm-diameter cable corridor from each assumed rear-bottom exit to the side bay portal is clear of printed parts. Flexible bends, actual cable packing and connector access remain physical checks.
- Assembly collision tests pass against the larger shaped model. Small base-contact regions are intentional.5mm keepout is not a measured speaker surface.
- Renders show the current fit-corrected geometry with the earlier8mm domes. The requested larger pillow grilles are next. This checkpoint is not the final print release; old plate times/weights are not re-certified here.

Included: scripts, parameters, current assembly/print STL, current faceted STEP, reference proxies, JSON checks, front and three-quarter CAD renders, section PNG/PDF. The previous P07H full sliced checkpoint is retained separately. No usage meter is exposed.
'''
import re
notes=re.sub(r'(?<=[a-z])(?=\d)',' ',notes);notes=re.sub(r'(?<=\d)(?=(?:mm|g)\b)',' ',notes)
(P/'Orbit-P08A-Fit-Checkpoint.md').write_text(notes)
files=[]
for n in ['fit_measured.py','section_fit.py','design.py','mesh_common.py','export_step.py','render_final.py','checkpoint_fit.py','parameters-P08.json','case-manifest.json','Orbit-P08A-Fit-Checkpoint.md']:files.append(P/n)
for folder in ['Assembly-STL','Parts','STEP']:
 files.extend(f for f in (P/folder).glob('*') if f.is_file())
files.extend((P/'Renders').glob('Orbit-P08A-*'))
for n in ['measured-fit-candidate.json','body-manufacturing.json','details.json','step-checks.json']:files.append(P/'Reports'/n)
for pattern in ['*-speaker-installed.stl','*-keepout-installed.stl','measured-*.stl','*-cable-clearance.stl','*-M3x16-installed.stl']:
 files.extend((P/'Reference').glob(pattern))
files.extend([P/'Frozen/Reference/speaker-body.brep',P/'Reference/ipad-installed.stl'])
hashes={str(f.relative_to(P)):hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
(P/'Reports/P08A-sha256.json').write_text(json.dumps(hashes,indent=2));files.append(P/'Reports/P08A-sha256.json')
dest=P.parent/'Orbit-P08A-Fit-Checkpoint.zip'
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,6) as z:
 for f in files:z.write(f,'Orbit-P08A-Fit-Checkpoint/'+str(f.relative_to(P)))
with zipfile.ZipFile(dest) as z:
 assert z.testzip() is None
 for n,h in hashes.items():assert hashlib.sha256(z.read('Orbit-P08A-Fit-Checkpoint/'+n)).hexdigest()==h
print(json.dumps({'file':str(dest),'bytes':dest.stat().st_size,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'files':len(files)},indent=2))
