"""Geometry checkpoint with real renders; explicitly not a print release."""
from pathlib import Path
import json,hashlib,zipfile,trimesh,numpy as np
P=Path(__file__).resolve().parent
case=json.loads((P/'case-manifest.json').read_text());parts={n:trimesh.load_mesh(P/'Assembly-STL'/f'{n}.stl') for n in case}
lo=np.min([m.bounds[0] for m in parts.values()],0);hi=np.max([m.bounds[1] for m in parts.values()],0)
maxpart=max(max(trimesh.load_mesh(P/'Parts'/f'{n}.stl').extents) for n in case)
baseline=P.parent/'Orbit-P07H-Finished-Holder'
fixed=[n for n in case if n.startswith(('bean_','handle_','saddle_')) or n=='ipad_swing_latch']
hashesfixed={n:hashlib.sha256((P/'Assembly-STL'/f'{n}.stl').read_bytes()).hexdigest()==hashlib.sha256((baseline/'Assembly-STL'/f'{n}.stl').read_bytes()).hexdigest() for n in fixed}
assert all(hashesfixed.values()) and maxpart<=240 and hi[2]-lo[2]<=300
geometry={'W_D_H_mm':(hi-lo).tolist(),'bounds_mm':[lo.tolist(),hi.tolist()],'depth_delta_from_P07H_mm':float((hi-lo)[1]-201.82472229003906),'max_printed_part_axis_mm':float(maxpart),'fixed_parts_byte_unchanged':hashesfixed,'CAD_solid_PLA_g':sum(m.volume*.00124 for m in parts.values()),'native_print_release':False}
(P/'Reports/P08B-geometry.json').write_text(json.dumps(geometry,indent=2))
notes=f'''# Orbit P08B — pillow grille / measured speaker checkpoint

NOT PRINT-READY. This preserves the geometry and CAD renders while slicer checks are in progress. Arranged source plates are not approved toolpaths.

## Geometry
- Overall {geometry['W_D_H_mm'][0]:.2f} × {geometry['W_D_H_mm'][1]:.2f} × {geometry['W_D_H_mm'][2]:.2f} mm (W × D × H). Depth delta from P07H: {geometry['depth_delta_from_P07H_mm']:+.2f} mm.
- Body, 299.5 mm arch, fuller holder and pod mounting remain byte-identical to P07H.
- Speaker shaped proxy uses accepted 130 × 120 × 120 mm measurements plus 5 mm margin. It is not a scan; interface coordinates are still named assumptions.
- New grilles: 24 mm outward pillow rise, 1.8 mm holes on a 2.6 mm triangular pitch, 0.8 mm webs, 1.35 mm axial thickness. Nominal pattern open area 43.5%; whole field about 37.7% before paw relief. Acoustic performance untested.
- Separate plum frame and dark insert. Frame preserves body snap roots. Three M3×6 button-head screws and M3 nuts per side attach the dark insert. Right grille has 0.8 mm clearance relief beneath the fixed cat's paws.
- All printed parts at most {maxpart:.2f} mm on any axis, before slicer brim/support.

## Fit and hardware corrections
- Existing clamp axes stay fixed; feet are adjusted 13.5 mm upward.
- IMPORTANT: use FOUR M3×20 clamp screws. These supersede the provisional P08A M3×16 choice. The 16 mm screws did not reach the captured nuts fully; 20 mm reaches the nuts and clears the modeled speaker. Use 2 mm padding beneath each clamp foot to cover the protruding captive nut. Full nut thickness is 2.4 mm; printed pocket depth is 1.2 mm.
- Six M3×6 button-head screws plus six M3 nuts are added for the two replaceable dark mesh inserts.
- The battery bay corners, lid and removable clips have internal relief for the larger speaker. Battery allocation is unchanged.
- Driver, knob, radiator and cable interfaces are not physically proven. The measured body dimensions are accepted; the detailed surface and interfaces are modeled assumptions. The knob cap is 4.5 mm farther forward on the same axis.

## Current release checks
- CAD speaker/body overlap: pass against the enlarged shaped model, including corrected clamp screws and nuts.
- CAD grille/other-part collision: pass; paw relief included.
- Radiator rear path: no printed-part interference in the 80 × 65 mm placeholder plus 8 mm margin.
- 12 mm cable-bundle corridors: clear in CAD. Actual flexible routing/plug access remains a physical check.
- Source part size: pass ≤240 mm. Native frame plate support-path conflict was cleared by spacing the two frames farther apart.
- Slicer floating-region warnings remain on the right mesh and grille swatch. Do not print these candidates yet.
- STOP: the planning total is 51.53 hours for the case, 53.78 hours including the gauge plate. This mixes completed new bean/grille/gauge slices with old times for the remaining plates. It is not a complete current sliced total, but it is already over the about-48-hour gate. Further optimization needs review under the standing stop rule.
- Finished model mass is NOT certified for the complete new plate set. The 1165.5 g CAD solid-volume figure is not the actual sliced plastic mass. Do not claim the finished-weight gate passes from that number.

## Gauge plan
Plate 01 has 130/131/132 mm inside-diameter width rings, a 120 mm depth/height silhouette with 1 mm allowance, a same-curvature mesh swatch, a knob bore cuff and a 100 mm reference bar. Test widest straight-line width, side profile, knob grip and mesh printing before committing to full shells. These gauges do not prove whole-case strength, child safety, exact radiator placement or cable packing.

## Included
Current STL, faceted STEP, scripts, source plates, profiles, parameters, checks, front and three-quarter CAD renders and speaker sections. Native trial slices are excluded to prevent accidental printing. Usage balance is not exposed.
'''
(P/'Orbit-P08B-Checkpoint.md').write_text(notes)
files=[]
for folder in ['Assembly-STL','Parts','STEP','Plates','Slicer-Profiles']:
 files.extend(f for f in (P/folder).glob('*') if f.is_file())
files.extend(P.glob('*.py'));files.extend([P/'case-manifest.json',P/'parameters-P08.json',P/'Orbit-P08B-Checkpoint.md'])
files.extend(f for f in (P/'Renders').glob('Orbit-P08B-*') if f.is_file())
for n in ['P08B-geometry.json','P08B-print-gate-status.json','measured-fit-candidate.json','pillow-grilles.json','p08-gauge-manifest.json','p08-new-plate-checks.json','step-checks.json']:files.append(P/'Reports'/n)
for folder in ['Reference/P07H-Modified-Inputs','Reference/Flat-grilles','Reference/P07H-Plates','Frozen/Reference']:
 files.extend(f for f in (P/folder).glob('*') if f.is_file())
for pattern in ['*-speaker-installed.stl','*-keepout-installed.stl','measured-*.stl','*-cable-clearance.stl','*-M3x20-installed.stl','*-nut-installed.stl','*-grille-M3x6-*.stl']:
 files.extend((P/'Reference').glob(pattern))
files.extend([P/'Reference/ipad-installed.stl',P/'Reference/Concept-1-source.png'])
files=sorted(set(files));hashes={str(f.relative_to(P)):hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
man=P/'Reports/P08B-sha256.json';man.write_text(json.dumps(hashes,indent=2));files.append(man)
dest=P.parent/'Orbit-P08B-Checkpoint.zip'
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,6) as z:
 for f in files:z.write(f,'Orbit-P08B-Checkpoint/'+str(f.relative_to(P)))
with zipfile.ZipFile(dest) as z:
 assert z.testzip() is None
 for n,h in hashes.items():assert hashlib.sha256(z.read('Orbit-P08B-Checkpoint/'+n)).hexdigest()==h
print(json.dumps({'zip':str(dest),'bytes':dest.stat().st_size,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'geometry':geometry},indent=2))
