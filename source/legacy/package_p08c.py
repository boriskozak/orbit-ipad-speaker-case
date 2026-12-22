"""Hash-verified complete checkpoint and ordinary ZIP parts for Drive's upload limit."""
from pathlib import Path
import json,zipfile,hashlib,shutil
P=Path(__file__).resolve().parent
summary=json.loads((P/'Reports/P08C-summary.json').read_text());assert summary['native_warnings']==0
case=json.loads((P/'case-manifest.json').read_text());gauges=json.loads((P/'Reports/p08-gauge-manifest.json').read_text());names=[*case,*gauges]
files=[]
for directory in ['Parts','Assembly-STL']:
 files.extend(P/directory/(n+'.stl') for n in names)
files.extend(P/'STEP'/(n+'-faceted.step') for n in names)
files.extend(P.glob('*.py'));files.extend([P/'case-manifest.json',P/'parameters-P08.json',P/'Orbit-P08C-Print-Guide.md'])
for folder in ['Plates','Slicer-Profiles']:
 files.extend(f for f in (P/folder).glob('*') if f.is_file())
for folder in ['Frozen','Reference/P07H-Modified-Inputs','Reference/Flat-grilles','Reference/P07H-Plates']:
 files.extend(f for f in (P/folder).rglob('*') if f.is_file())
for pattern in ['*-speaker-installed.stl','*-keepout-installed.stl','measured-*.stl','*-cable-clearance.stl','*-M3x20-installed.stl','*-nut-installed.stl','*-grille-M3x6-*.stl','*-grille-nut-*.stl']:
 files.extend((P/'Reference').glob(pattern))
files.extend([P/'Reference/ipad-installed.stl',P/'Reference/Concept-1-source.png'])
files.extend((P/'Renders').glob('Orbit-P08C-*'))
for n in ['P08C-summary.json','P08C-pass-fail.json','P08C-plate-times.csv','P08C-geometry-checks.json','P08C-part-dimensions.json','P08C-part-dimensions.csv','native-bambu-audit.json','gcode-feature-audit.json','measured-fit-candidate.json','pillow-grilles.json','p08-gauge-manifest.json','p08-new-plate-checks.json','step-checks.json']:
 files.append(P/'Reports'/n)
for folder in sorted((P/'Sliced').iterdir()):
 if not folder.is_dir():continue
 files.extend([folder/(folder.name+'.3mf'),folder/'result.json',folder/'command.json'])
files=sorted(set(files));assert all(f.exists() for f in files)
hashes={str(f.relative_to(P)):hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
h=P/'Reports/P08C-file-sha256.json';h.write_text(json.dumps(hashes,indent=2));files.append(h)
dest=P.parent/'Orbit-P08C-Sliced-Checkpoint.zip';root='Orbit-P08C-Sliced-Checkpoint/'
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,6) as z:
 for f in files:z.write(f,root+str(f.relative_to(P)))
with zipfile.ZipFile(dest) as z:
 assert z.testzip() is None
 for n,digest in hashes.items():assert hashlib.sha256(z.read(root+n)).hexdigest()==digest
 groups={'Core':[],'STEP':[],'Sliced-01-07':[],'Sliced-08-14':[]}
 for n in z.namelist():
  rel=n[len(root):]
  if rel.startswith('STEP/'):key='STEP'
  elif rel.startswith('Sliced/'):key='Sliced-01-07' if int(rel.split('/')[1][:2])<=7 else 'Sliced-08-14'
  else:key='Core'
  groups[key].append(n)
 outputs=[]
 for key,entries in groups.items():
  out=P.parent/f'Orbit-P08C-{key}.zip'
  with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,6) as zz:
   for n in entries:zz.writestr(n,z.read(n))
  assert out.stat().st_size<100*1024*1024
  with zipfile.ZipFile(out) as zz:
   assert zz.testzip() is None
   for n in entries:assert hashlib.sha256(zz.read(n)).digest()==hashlib.sha256(z.read(n)).digest()
  outputs.append({'file':str(out),'bytes':out.stat().st_size,'md5':hashlib.md5(out.read_bytes()).hexdigest()})
 assert sorted(n for v in groups.values() for n in v)==sorted(z.namelist())
test=P.parent/'Orbit-P08C-01-Fit-First.3mf';shutil.copyfile(P/'Sliced/01-fit-first/01-fit-first.3mf',test)
receipt={'full_zip':str(dest),'bytes':dest.stat().st_size,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'file_count':len(files),'drive_packages':outputs,'first_plate':str(test)}
(P/'Reports/P08C-package-verification.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt,indent=2))
