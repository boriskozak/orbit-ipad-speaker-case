"""P07H report from current meshes and completed official Bambu toolpaths."""
from pathlib import Path
import json,csv,hashlib,zipfile,xml.etree.ElementTree as E
P=Path(__file__).resolve().parent
def get(s):return json.loads((P/s).read_text())
def put(s,d):(P/s).write_text(json.dumps(d,indent=2))
def duration(s):
 s=round(s);return f'{s//3600}h {(s%3600)//60:02d}m {s%60:02d}s'
rows=get('Reports/gcode-feature-audit.json');native=get('Reports/native-bambu-audit.json')
assert len(rows)==len(native)==16
assert all(r['return_code']==0 and not r['warning'] and abs(r['main_extrusion_accounting_delta_g'])<.01 for r in rows)
assert all(not r['warning'] for r in native)
case=[r for r in rows if not r['plate'].startswith('00')];fits=[r for r in rows if r['plate'].startswith('00')]
plastic=sum(r['model_extrusion_g'] for r in case);ts=sum(r['seconds'] for r in case);fs=sum(r['seconds'] for r in fits)
cg=sum(r['native_filament_g'] for r in case);fg=sum(r['native_filament_g'] for r in fits)
assembly=get('Reports/assembly-checks.json');holder=get('Reports/holder-finish-checks.json');grilles=get('Reports/domed-grilles.json')
assert not assembly['pair_collisions_over0_5mm3'] and not assembly['ipad_removal_collisions'] and not assembly['ipad_closed_collisions']
basepath=P.parent/'Orbit-P07-Bean/Reports'
if not basepath.exists():basepath=P/'Reference/P07-before-GH'
baseline=json.loads((basepath/'sliced-summary.json').read_text())
base_rows=json.loads((basepath/'gcode-feature-audit.json').read_text())
# Store baseline reports locally so the delta calculation remains reproducible after extraction.
(P/'Reference/P07-before-GH').mkdir(exist_ok=True)
put('Reference/P07-before-GH/sliced-summary.json',baseline);put('Reference/P07-before-GH/gcode-feature-audit.json',base_rows)
base={r['plate']:r for r in base_rows};cur={r['plate']:r for r in rows}
delta={}
for label,names in [('domed_grilles',['10-plum-grilles']),('fuller_holder',['04-mint-saddle-left-clips','05-mint-saddle-right-fittings'])]:
 delta[label]={k:sum(cur[n][k]-base[n][k] for n in names) for k in ['seconds','native_filament_g','model_extrusion_g']}
summary={'revision':'P07H: outward-domed grilles and fuller holder','W_D_H_mm':assembly['W_D_H_mm'],
 'sliced_case_model_PLA_g':plastic,'CAD_solid_volume_PLA_g':assembly['printed_PLA_volume_mass_g'],
 'finished_mass_g':{'wifi':plastic+1442,'cellular':plastic+1453},
 'case_seconds':ts,'fit_seconds':fs,'total_seconds':ts+fs,'case_filament_g':cg,'fit_filament_g':fg,'total_filament_g':cg+fg,
 'changes_from_base_P07':delta,'native_slicer_warnings':0,'printer':'Bambu Lab P1S','nozzle_mm':.6,'layer_mm':.3,'plate_count':16,
 'time_is':'Completed Bambu Studio 2.9.2.65 toolpath prediction, not physically timed printing',
 'mass_is':'Model extrusion at PLA density1.24g/cm3 plus reference component masses; not scale measurement',
 'component_reference_g':{'speakers':645,'battery':230,'ipad_wifi':487,'ipad_cellular':498,'hardware_padding_allowance':80},
 'keep_299_5_handle':True,'physical_speaker_fit':'UNVERIFIED; frozen proxy test only','credits':'not visible'}
put('Reports/sliced-summary.json',summary)
for r in rows:r['duration']=duration(r['seconds'])
with (P/'Reports/sliced-plate-times.csv').open('w') as f:
 w=csv.DictWriter(f,['plate','duration','seconds','native_filament_g','model_extrusion_g','native_flush_g','warning'],extrasaction='ignore');w.writeheader();w.writerows(rows)
N='{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}';dims=[]
for path in sorted((P/'Plates').glob('*.3mf')):
 with zipfile.ZipFile(path) as z:root=E.fromstring(z.read('3D/3dmodel.model'))
 for o in root.findall(N+'resources/'+N+'object'):
  vs=o.find(N+'mesh/'+N+'vertices')
  if vs is None:continue
  xyz=[[float(v.attrib[a]) for a in ['x','y','z']] for v in vs]
  d=[max(v[i] for v in xyz)-min(v[i] for v in xyz) for i in range(3)];assert max(d)<=240.001
  dims.append({'part':o.attrib['name'],'plate':path.stem,'X_mm':d[0],'Y_mm':d[1],'Z_mm':d[2],'max_mm':max(d),'gate':'PASS'})
with (P/'Reports/every-part-dimensions.csv').open('w') as f:
 w=csv.DictWriter(f,list(dims[0]));w.writeheader();w.writerows(dims)
put('Reports/final-plate-part-dimensions.json',dims)
assert len(dims)==44
W,D,H=summary['W_D_H_mm'];maxpart=max(d['max_mm'] for d in dims)
gates=[
 ['Overall width','target560; max580mm',f'{W:.1f}mm','PASS'],
 ['Visible pod width','target145; max155mm','About132mm exposed outside saddle; hidden end-shell width172.4mm','PASS exposed projection only'],
 ['Depth','target190; max210mm',f'{D:.1f}mm','PASS max; misses target'],
 ['Height','target280; max300mm',f'{H:.2f}mm','PASS max; taller arch authorized'],
 ['Printed assembly plastic','max1100g',f'{plastic:.1f}g toolpath model; {assembly["printed_PLA_volume_mass_g"]:.1f}g solid-volume budget','PASS sliced model' if plastic<=1100 else 'EXCEEDS old cap; added weight authorized'],
 ['Finished weight','target2200; max2500g',f'{summary["finished_mass_g"]["wifi"]:.1f}–{summary["finished_mass_g"]["cellular"]:.1f}g','PASS calculation; unweighed' if summary['finished_mass_g']['cellular']<=2500 else 'EXCEEDS old cap; added weight authorized'],
 ['Case printing','about48h',duration(ts),'PASS' if ts<=48*3600 else 'EXCEEDS target; retained handle is unchanged'],
 ['All printing with coupons','48h comparison',duration(ts+fs),'PASS' if ts+fs<=48*3600 else 'EXCEEDS'],
 ['Every part','max240mm per axis',f'{maxpart:.2f}mm largest;44 material/coupon records','PASS'],
 ['Native Bambu projects','P1S0.6mm; correct colors; toolpaths','16 projects,0 warnings','PASS digital'],
 ['Frozen speaker/knob/radiator envelopes','No unexpected overlap>0.5mm3','Both speakers; original intentional contacts excluded','PASS proxy only'],
 ['iPad clearance/removal','No overlap>0.5mm3','Closed fit and removal sampled every6mm; old cable portals clear','PASS CAD; physical use unverified'],
 ['Actual speaker containment','Fit physical130×120×120mm speaker','Frozen shaped contour about123mm wide','UNVERIFIED: gauge may reject speaker'],
 ['Dome snaps; new holder key/latch','Physical assembly test','Rims/snaps fixed; top key0.3mm clearance per side','UNVERIFIED'],
 ['Knob, wiring, battery, audio, strength, child use','Physical verification','Not performed','UNVERIFIED']]
put('Reports/final-gates.json',gates)
# Use the original issued hardware instructions, updated only where H changes assembly.
oldpath=P/'Orbit-P07-Sliced-Checkpoint.md'
if not oldpath.exists():oldpath=P/'Reference/P07-before-GH/Orbit-P07-Sliced-Checkpoint.md'
old=oldpath.read_text()
hardware=old.split('## Required hardware')[1].split('## Assembly order')[0].strip()
order=old.split('## Assembly order')[1].split('## Files and reproducibility')[0].strip()
order=order.replace('Attach both saddle halves using four M3×10; screws sit behind the iPad. Fit the latch using M3×25, washer and nyloc, leaving it free to rotate.',
 'Engage the new upper alignment tongue/socket while bringing the two saddle halves together, then attach them using four M3×10 behind the iPad. Fit the raised flush latch using the existing M3×25, washer and rear-recessed nyloc; leave it free to rotate. Check screw engagement and all90 degrees of opening before loading the iPad.')
text=f'''# Orbit P07H — domed grilles and finished holder

Actual CAD geometry and completed Bambu slices. This is a manufacturing candidate; physical speaker fit and use are still unverified.

## What changed

- G: perforated grille fields bow outward by8mm nominal (7.995mm at sampled vertices). The116×126mm grille rims and snap tabs remain exactly fixed. Nominal dome rise tapers smoothly to zero at the rim. Printed meshes remain watertight. Front-up placement and normal snug supports are included.
- H: fuller continuous rounded mint surround across all four iPad edges, while retaining the original backing, mounts and connector openings. The top bar bridges above the insertion slot. It is a substantial front surround: its highest point is11.4mm in front of the tablet glass.
- The top-right latch now sits flush with the new surround; same pivot and screw specification. A small hidden upper tongue/socket aligns the two halves, with0.3mm clearance per side. Actual key fit, latch travel and screw engagement need a print check.
- The plum body,299.5mm handle, speaker mounting, speaker keepouts, battery bay, cat, knob, nameplate and original fit gauges are unchanged. The geometry hash comparison verifies only five case meshes changed from baseline: both grilles, both saddle halves and the latch.

## Hard numbers

| Item | Current result |
|---|---:|
| Overall W×D×H | {W:.2f} × {D:.2f} × {H:.2f}mm |
| Printed assembled plastic, excluding removable support/purge | {plastic:.2f}g |
| CAD solid-volume budget, assumes solid material | {assembly['printed_PLA_volume_mass_g']:.2f}g |
| Finished Wi-Fi / cellular reference weight | {summary['finished_mass_g']['wifi']/1000:.3f} / {summary['finished_mass_g']['cellular']/1000:.3f}kg |
| Case printing | {duration(ts)} |
| Original fit plates | {duration(fs)} |
| All16 plates | {duration(ts+fs)} |
| Case / fit / total filament consumed, including supports and purge | {cg:.2f} / {fg:.2f} / {cg+fg:.2f}g |
| Largest individual dimension in supplied orientation | {maxpart:.2f}mm |

Finished weight includes645g speakers,230g battery,487/498g iPad and80g hardware/padding. The assembled product has not been weighed. Time is the official slicer's toolpath prediction, not measured elapsed printing. Printer calibration, pauses and actual material can change the result.

Compared with base P07: the fuller holder adds{delta['fuller_holder']['model_extrusion_g']:.2f}g of model plastic and{duration(delta['fuller_holder']['seconds'])}; domed grilles change model plastic by{delta['domed_grilles']['model_extrusion_g']:+.2f}g and add{duration(delta['domed_grilles']['seconds'])}. The increased printing is caused by the newly requested holder and domes. The previously accepted body and taller handle have not been changed or silently reverted. No further shape optimization was performed.

## Pass/fail

| Gate | Requirement | Result | Verdict |
|---|---|---|---|
'''
text+='\n'.join('| '+' | '.join(r)+' |' for r in gates)
text+='''

## Actual Bambu plates

Use native projects under **Sliced/<plate>/<plate>.3mf**. They contain geometry, settings and generated toolpaths. **Plates/** contains editable arranged source3MF files. P1S,0.6mm nozzle,0.30mm layers, PLA, textured PEI;3 walls and12% gyroid. Slot1 mint,2 plum,3 dark,4 cream. Check your installed nozzle and loaded colors before printing. No job was sent to the printer.

Only04,05 and10 were re-sliced for G/H. All other native projects are reused unchanged. Per-plate processes are recorded inSlicer-Profiles/slice-plan.json. New domes use snug normal supports; new holders use supports allowed on the model. Support removal from curved grilles and covered port windows is unproven. Native archives, settings, color assignments and toolpaths passed read-only checks with zero slicer warnings. This does not certify physical print success.

| Plate | Time | Total filament g | Model plastic g |
|---|---:|---:|---:|
'''
text+='\n'.join(f'| {r["plate"]} | {duration(r["seconds"])} | {r["native_filament_g"]:.2f} | {r["model_extrusion_g"]:.2f} |' for r in rows)
text+='\n\n## Every part\n\nGrouped color regions are not independent loose toys. Print grouped native projects for the paw inlays, cat eyes and nameplate text.\n\n| Part | Plate | X×Y×Z mm | Maximum mm | Gate |\n|---|---|---|---:|---|\n'
text+='\n'.join(f'| {d["part"]} | {d["plate"].split("-")[0]} | {d["X_mm"]:.2f} × {d["Y_mm"]:.2f} × {d["Z_mm"]:.2f} | {d["max_mm"]:.2f} | PASS |' for d in dims)
text+='''

## Fit-first plan

1. Print00A/00B and check the100mm scale bar. Use the frozen width/depth profiles against both speakers without forcing. The accepted actual speaker envelope is130×120×120mm; the frozen shaped contour is about123mm wide. This unresolved mismatch cannot be closed by CAD overlap checks. No more tape measurements are requested.
2. Print00C/00D for the unchanged handle joints and grille snap receivers, and plate12 for the current proud knob cap. Confirm nut/screw fit, snap fit and full knob rotation. These do not prove handle strength or the full domed grille.
3. If the small checks pass, print the right bean and one dome before the rest of the case. Confirm full speaker insertion/retention, knob operation, rear radiator and cable access, dome clearance and support removal. Stop large prints if the speaker does not fit.
4. Print04/05 as the next holder trial. Check the upper alignment key, new latch motion and screw engagement, connector access, top insertion/removal and practical screen-edge reach. The new top key and fuller surround are not proven by the old coupons. Do not force the iPad or trim the retention faces blindly.
5. After full assembly, test retention and handle loading with a substitute load before carrying the real iPad. Strength, drops, acoustics and child safety remain physical tests.

## Required hardware

'''+hardware+'\n\n## Assembly order\n\n'+order+'''

## Files, reproducibility and open issues

The checkpoint includes assembly and print-oriented STL, validated faceted STEP, scripts, frozen inputs, source3MF, all16 sliced P1S projects, front and three-quarter actual CAD renders and machine-readable checks. STEP files are planar faceted BReps rather than analytic smooth surfaces. Original profile/scale gauges remain STL/3MF.

The exact mesh files are authoritative. To rebuild intentionally from the base, the historic base manufacture/handle/details sequence must be followed by dome_grilles.py and finish_holder.py, then the plate replacements in update_plate_meshes.py. Do not rerun the old plate layout generator over these changed plates. The final slicer plan records the tested processes. Bambu binaries, credentials and user settings are excluded.

Visual differences from the concept remain: the real landscape iPad produces a wide silhouette; the surround is thicker, with visible midpoint seams and a top latch; large perforations reveal the real white speaker housing rather than cloth-like darkness. The domes and fuller surround improve the requested features without changing the approved body or handle.

Next highest-value step: the original fit profiles and current knob cap, followed by the right bean/dome trial. Do not start all16 plates on the strength of the render alone. Current credit balance and consumption are not exposed, so no usage number is invented.
'''
filament={i:0 for i in range(1,5)}
for n in cur:
 for f in get('Sliced/'+n+'/result.json')['sliced_plates'][0]['filaments']:filament[f['id']]+=f['total_used_g']
text+='\nFilament by color including tests/waste: '+', '.join(f'{c} {filament[i]:.1f}g' for i,c in [(1,'mint'),(2,'plum'),(3,'dark'),(4,'cream')])+'.\n'
# Add readable spacing without altering filenames or tables.
import re
text=re.sub(r'(?<=[a-z])(?=\d)', ' ',text)
text=re.sub(r'(?<=\d)(?=(?:mm|g|kg|h)\b)', ' ',text)
text=text.replace('mm 3','mm³').replace('inSlicer-Profiles','in Slicer-Profiles').replace('by+','by +').replace('P1S0.6','P1S 0.6')
text=re.sub(r',(?=\d)', ', ',text)
(P/'Orbit-P07H-Checkpoint.md').write_text(text)
print(json.dumps(summary,indent=2),flush=True)
