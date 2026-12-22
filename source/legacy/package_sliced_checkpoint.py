"""Package current geometry, actual Bambu slices and reproducible reports."""
from pathlib import Path
import json,hashlib,zipfile,shutil
P=Path(__file__).resolve().parent;ROOT='Orbit-P07H-Finished-Holder-Checkpoint'
summary=json.loads((P/'Reports/sliced-summary.json').read_text())
assert summary['plate_count']==16 and summary['native_slicer_warnings']==0
files={}
def add(f,d=None):
    if f.is_file():files[d or str(f.relative_to(P))]=f
for f in P.glob('*.py'):
    if f.name not in ['sliced_report.py','report.py','package_checkpoint.py','print_trials.py','render_surface.py','surface.py','surface_finish.py','compare_surface.py']:add(f)
for n in ['case-manifest.json','requirements.txt','Orbit-P07H-Checkpoint.md']:add(P/n)
add(P/'Orbit-P07-Sliced-Checkpoint.md','Reference/P07-before-GH/Orbit-P07-Sliced-Checkpoint.md')
add(P/'Orbit-P07G-Geometry-Checkpoint.md','Reference/P07-before-GH/Orbit-P07G-Geometry-Checkpoint.md')
for folder in ['Assembly-STL','Parts','Plates','Fit-first','Frozen','Reference']:
    for f in (P/folder).rglob('*'):
        if '__pycache__' not in str(f):add(f)
for n in ['S05-outer.stl','S05-inner.stl','S05-shell.stl','S05-notes.json']:add(P/'Surface'/n)
for f in (P/'STEP').glob('*.step'):
    if not f.name.startswith('P07-S04'):add(f)
plan=json.loads((P/'Slicer-Profiles/slice-plan.json').read_text())
for f in (P/'Slicer-Profiles').glob('*.json'):
    if f.name in set(plan.values())|{'slice-plan.json','P1S-0.6.json','PLA-mint.json','PLA-plum.json','PLA-dark.json','PLA-cream.json'}:add(f)
for f in (P/'Renders').glob('Orbit-P07H-*.png'):add(f)
for f in (P/'Renders').glob('Orbit-P07-Tall-*.png'):add(f,'Reference/Previous-renders/'+f.name)
add(P/'Renders/Orbit-P07-S04-Comparison.png','Reference/Previous-renders/Orbit-P07-S04-Comparison.png')
add(P/'Renders/Orbit-P07G-Three-quarter.png','Reference/Previous-renders/Orbit-P07G-Three-quarter.png')
reportnames=['assembly-checks.json','body-manufacturing.json','handle.json','details.json','joint-coupons.json',
    'handle-joints.json','plate-checks.json','parts-list.csv','release-file-checks.json','step-audit.json','step-checks.json',
    'clip-clearance-fix.json','frozen-keepout-final.json','frozen-exterior-hashes.json','measured-envelope-diagnostic.json',
    'native-bambu-audit.json','gcode-feature-audit.json','sliced-summary.json','sliced-plate-times.csv',
    'every-part-dimensions.csv','final-plate-part-dimensions.json','final-gates.json',
    'bambu-baseline-results.json','bambu-baseline-material-audit.json',
    'domed-grilles.json','holder-finish-checks.json']
for n in reportnames:add(P/'Reports'/n)
for source in sorted((P/'Plates').glob('*.3mf')):
    n=source.stem
    add(P/'Sliced'/n/(n+'.3mf'))
    add(P/'Sliced'/n/'result.json')
    add(P/'Sliced'/n/'command.json')
# Optional runner source only; never include application binaries, user profiles or X credentials.
for n in ['slice_with_display.py','slice_batch.py','xorg-headless.conf']:add(P.parent/'tools-bambu'/n,'Tools/'+n)
hashes={n:hashlib.sha256(f.read_bytes()).hexdigest() for n,f in files.items()}
manifest=P/'Reports/sliced-checkpoint-sha256.json';manifest.write_text(json.dumps(hashes,indent=2));add(manifest)
out=P.parent/(ROOT+'.zip')
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,6) as z:
    for name,f in sorted(files.items()):z.write(f,ROOT+'/'+name)
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    for name,h in hashes.items():assert hashlib.sha256(z.read(ROOT+'/'+name)).hexdigest()==h
    entries=z.infolist()
    # Partition into ordinary self-contained ZIPs below Drive connector's100MiB cap.
    bins=[]
    for info in sorted(entries,key=lambda x:x.compress_size,reverse=True):
        chosen=next((b for b in bins if b['size']+info.compress_size<94_000_000),None)
        if chosen is None:chosen={'size':0,'files':[]};bins.append(chosen)
        chosen['size']+=info.compress_size;chosen['files'].append(info.filename)
    pieces=[];union={}
    for i,b in enumerate(bins,1):
        dest=P.parent/f'{ROOT}-Drive-{i}of{len(bins)}.zip'
        with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,6) as zz:
            for name in sorted(b['files']):zz.writestr(name,z.read(name))
            zz.writestr(ROOT+'/EXTRACT-ALL-DRIVE-PARTS.txt',f'Extract all{len(bins)} Drive ZIPs into the same directory. Each is an ordinary ZIP containing a non-overlapping subset of the complete Library checkpoint. No special split-archive software is required.\n')
        assert dest.stat().st_size<104857600
        with zipfile.ZipFile(dest) as zz:
            assert zz.testzip() is None
            for name in b['files']:
                assert name not in union
                union[name]=hashlib.sha256(zz.read(name)).hexdigest()
        pieces.append({'path':str(dest),'bytes':dest.stat().st_size,'md5':hashlib.md5(dest.read_bytes()).hexdigest()})
    assert len(union)==len(entries)
    for name,h in union.items():assert h==hashlib.sha256(z.read(name)).hexdigest()
receipt={'zip':str(out),'bytes':out.stat().st_size,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),
    'files':len(files),'zip_crc_and_source_hashes_passed':True,'drive_pieces':pieces,'drive_union_exact_full_zip':True}
(P/'Reports/sliced-checkpoint-package-verification.json').write_text(json.dumps(receipt,indent=2))
print(json.dumps(receipt,indent=2),flush=True)
