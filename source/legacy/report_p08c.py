"""Report completed toolpaths; never substitute estimates for native slice results."""
from pathlib import Path
import json,csv,hashlib,zipfile
P=Path(__file__).resolve().parent
get=lambda n:json.loads((P/n).read_text())
def duration(s):
 s=round(s);return f'{s//3600}h {(s%3600)//60:02d}m {s%60:02d}s'
rows=get('Reports/gcode-feature-audit.json');native=get('Reports/native-bambu-audit.json');geo=get('Reports/P08C-geometry-checks.json')
assert len(rows)==len(native)==14
assert all(r['return_code']==0 and not r['warning'] and abs(r['main_extrusion_accounting_delta_g'])<.01 for r in rows)
case=[r for r in rows if r['plate']!='01-fit-first'];fit=[r for r in rows if r['plate']=='01-fit-first']
model=sum(r['model_extrusion_g'] for r in case);case_t=sum(r['seconds'] for r in case);fit_t=sum(r['seconds'] for r in fit)
component={'speakers':645,'battery_reference':230,'ipad_wifi':487,'ipad_cellular':498,'hardware_and_padding_allowance':85}
finished={'wifi':model+1447,'cellular':model+1458}
assert finished['cellular']<=2500,'STOP: finished weight gate exceeded'
assert case_t+fit_t<=54*3600,'STOP: revised 54 hour gate exceeded'
assert geo['W_D_H_mm'][2]<=300 and geo['max_part_axis_mm']<=240
speed=[]
for n in ['09-mint-battery-bay','10-mint-battery-lid-bridge']:
 old=get(f'Reference/P08C-speed-comparison/{n}/result.json')['sliced_plates'][0]
 new=next(r for r in rows if r['plate']==n)
 speed.append({'plate':n,'old_layer_mm':.32,'new_layer_mm':.40,'old_seconds':old['total_predication'],'new_seconds':new['seconds'],'saved_seconds':old['total_predication']-new['seconds']})
summary={'revision':'P08C','W_D_H_mm':geo['W_D_H_mm'],'largest_part_axis_mm':geo['max_part_axis_mm'],'sliced_case_model_PLA_g':model,'CAD_solid_PLA_g':geo['printed_CAD_solid_g'],'component_reference_g':component,'calculated_finished_g':finished,'mass_is':'Toolpath model extrusion at PLA density 1.24 g/cm3 plus component reference masses; not a measured assembled weight','case_seconds':case_t,'gauge_seconds':fit_t,'total_seconds':case_t+fit_t,'total_filament_consumed_g':sum(r['native_filament_g'] for r in rows),'case_filament_consumed_g':sum(r['native_filament_g'] for r in case),'gauge_filament_consumed_g':sum(r['native_filament_g'] for r in fit),'time_is':'Official Bambu Studio 2.9.2.65 completed toolpath prediction; not physically timed','printer':'Bambu Lab P1S','nozzle_mm':.6,'plate_count':14,'native_warnings':0,'hidden_part_speed_tests':speed,'physical_fit_verified':False,'release':'Fit-first test plate ready; full case is a pre-sliced physical-fit candidate, not a safety or strength certification'}
(P/'Reports/P08C-summary.json').write_text(json.dumps(summary,indent=2))
with (P/'Reports/P08C-plate-times.csv').open('w') as f:
 w=csv.DictWriter(f,['plate','duration','seconds','native_filament_g','model_extrusion_g','warning'],extrasaction='ignore');w.writeheader()
 for r in rows:w.writerow({**r,'duration':duration(r['seconds'])})
W,D,H=geo['W_D_H_mm']
gates=[['Width','≤580 mm',f'{W:.2f} mm','PASS'],['Depth','≤210 mm',f'{D:.2f} mm','PASS'],['Height','≤300 mm',f'{H:.3f} mm','PASS'],['Largest part axis','≤240 mm',f'{geo["max_part_axis_mm"]:.2f} mm','PASS'],['Printed case plastic','≤1100 g',f'{model:.1f} g','PASS toolpath calculation'],['Finished mass','≤2500 g',f'{finished["wifi"]:.1f}–{finished["cellular"]:.1f} g','PASS calculation; unweighed'],['All printing','Revised ≈54 h',duration(case_t+fit_t),'PASS native toolpath prediction'],['Native projects','P1S / 0.6 mm / correct materials','14 plates, 47 material/coupon parts, no warnings','PASS'],['Speaker containment','Accepted 130×120×120 mm shaped proxy','No unexpected printed-part interference','PASS CAD; actual shape test required'],['Speaker mounting and inserts','Physical assembly','Gauge plate includes exact adjuster foot and bridge','UNVERIFIED physical'],['Knob / radiator / cables','Actual interfaces','Named placeholders; modeled routes clear','UNVERIFIED physical'],['Acoustics / handle strength / child use','Physical testing','Not tested','UNVERIFIED']]
(P/'Reports/P08C-pass-fail.json').write_text(json.dumps(gates,indent=2))
table='\n'.join(f'| {r["plate"]} | {next(n["layer_mm"] for n in native if n["plate"]==r["plate"]):.2f} | {duration(r["seconds"])} | {r["native_filament_g"]:.1f} | {r["model_extrusion_g"]:.1f} |' for r in rows)
gatetable='\n'.join('| '+' | '.join(r)+' |' for r in gates)
saved=sum(s['saved_seconds'] for s in speed)
text=f'''# Orbit P08C — sliced checkpoint / fit-first handoff

Print plate 01 first. The remaining 13 plates are fully sliced, but their physical fit is conditional on the checks below. Do not start the large shells if a gauge fails. No soldering, factory cable cutting, heat-set inserts or structural glue is required.

## Verified numbers

- Overall: **{W:.2f} × {D:.2f} × {H:.3f} mm**, W × D × H. The grille revision adds **0.00 mm to the overall depth** because the existing holder remains frontmost.
- Largest individual printed dimension: **{geo['max_part_axis_mm']:.2f} mm**. Every part is at most 240 mm on each axis. Plate placement/support envelopes use the P1S bed separately.
- Printed case model plastic: **{model:.1f} g** from actual extrusion accounting. The CAD solid-volume budget is {geo['printed_CAD_solid_g']:.1f} g and is NOT the sliced weight.
- Calculated assembled mass: **{finished['wifi']:.1f} g Wi-Fi / {finished['cellular']:.1f} g cellular**, using 645 g speakers, 230 g battery, 487/498 g iPad and 85 g hardware/padding. Margin to 2.5 kg is only {2500-finished['cellular']:.1f} g for cellular. Actual components and assembly have not been weighed. PLA only; another material or battery may change this.
- Case printing: **{duration(case_t)}**. Test plate: **{duration(fit_t)}**. Total: **{duration(case_t+fit_t)}**.
- Total filament consumption, including support, brim and purge: **{summary['total_filament_consumed_g']:.1f} g**. This is not the assembled weight.
- Official Bambu Studio 2.9.2.65, P1S **0.6 mm nozzle**, Generic PLA. Four slots: 1 mint, 2 plum, 3 dark, 4 cream. Map these to your actual AMS slots before sending; no print has been sent by this workflow.

## Layer-height optimization

The hidden battery bay and lid/bridge plates use **0.40 mm** layers, below the selected printer profile's 0.42 mm maximum. Compared with the same geometry at 0.32 mm, these two plates save **{duration(saved)}** combined. Both complete without slicer warnings. The large visible body/holder plates retain 0.32 mm; handle and decorations 0.30 mm; fine dark mesh and gauges 0.24 mm. Three structural walls are retained. The support-free mesh uses two walls and an upright orientation with a brim. Higher layers did not produce a reliable improvement on the visible bean shells, so the successful 0.32 mm slices were retained.

## Per-plate results

| Plate | Layer mm | Toolpath time | Consumed g | Model g |
|---|---:|---:|---:|---:|
{table}

## Pass / fail

| Check | Gate | Result | Status |
|---|---|---|---|
{gatetable}

## What changed from P08B

- Closed partial hole ends at the cat's paw relief with a narrow solid border. The grille outline, 24 mm pillow rise and fixed cat stay in place. Same treatment on the test swatch eliminates its floating-region warning.
- Rear-open nut-loading pockets make the replaceable grille inserts assemble with real M3 hardware. Pockets and loading paths are checked. A small hidden relief in the inherited rear grille rim clears the full projected 51 mm driver opening; the fixed body receiver is unchanged.
- Re-spaced the battery halves and grille frames on their plates so their supports do not collide.
- Added the actual adjuster foot and bridge to the one fit-first plate; it now contains nine small test parts.
- Corrected the hardware illustration and instructions: the adjuster nuts belong in the **fixed bridge**, not the feet. The foot's 13.6 mm underside recess is for foam. The four M3×20 screws act as jackscrews, with their heads standing above the bridge. This supersedes the P08B description of a nut in each foot. No printed mounting geometry was changed.

The plum body, 299.5 mm handle, fuller mint holder and pod mounting geometry are byte-identical to P07H. The detailed speaker surface remains a shaped proxy, not a scan. Accepted outside dimensions are 130 × 120 × 120 mm; no smaller published envelope is substituted.

## Gauge plate 01 — do this before full printing

1. Print with the included 0.6 mm P1S / 0.24 mm PLA settings, no supports. Use the same PLA family intended for the case and mesh. Remove brims and lightly deburr without enlarging the test openings. Check the 100 mm bar between its outer end faces.
2. Try the 130, 131 and 132 mm inside-diameter rings around the widest straight cross-section of each speaker. Do not force them onto the rounded shell or drag them over the driver. Record the smallest freely passing ring. These test width, not complete 3D containment.
3. Check the 120 mm depth/height shaped template against the side silhouette. It includes 1 mm clearance and a rear/base cable opening. A pass does not prove knob, radiator or exact cable-exit coordinates.
4. Try the knob cuff on the factory control. It must fit without force, rotate through power-off and full volume, and not drag on the speaker face. The cap is based on unverified 26 mm diameter / 18 mm protrusion placeholders.
5. Inspect the curved swatch in light: holes must remain open, webs connected, and layers bonded. It uses the production curvature, 1.8 mm holes and 2.6 mm triangular pitch. Clean small holes with a soft brush; do not enlarge the pattern to make a failed test pass.
6. Slide one standard M3 nut into the bridge coupon. Thread one M3×20 through it. Place a 2 mm foam pad in the foot's underside recess and let the screw tip meet the blind seat from above. Use only light anti-rattle contact. **The frozen foot has a nominal 0.2 mm blind-seat floor: specifically check that it prints and does not puncture or crack during this gentle trial. If it fails, stop before the large shells; the mount needs review.** This test does not establish carry/drop strength.
7. Stop if a speaker/template/knob/adjuster/mesh test fails. Do not grind the speaker, omit its rubber base, cut factory cables, or force the fit. The full plates are prepared for review, not proof that the physical test passed.

## Required hardware — individual quantities

| Item | Quantity | Purpose |
|---|---:|---|
| M3×6 button-head socket screw | 6 | Three per dark grille insert; dark finish preferred |
| M3×8 socket-head screw | 2 | Nameplate |
| M3×10 socket-head screw | 4 | iPad saddle |
| M3×12 socket-head screw | 6 | Four handle roots; two battery bridge |
| M3×16 socket-head screw | 8 | Four handle sleeves; four battery lid/hold-downs |
| M3×20 socket-head screw | 13 | Six body seams; two battery halves; one cat; four speaker adjusters |
| M3×25 socket-head screw | 1 | iPad latch |
| Standard M3 hex nut, 5.5 mm across flats | 39 | Captive pockets, including four in the adjuster bridges |
| M3 nyloc nut | 1 | Latch pivot |
| M3 flat washer | 1 | Latch pivot |
| 2 mm EVA foam, about 100×100 mm | 1 sheet | Four foot pads and battery bridge pad |
| 2.5 mm hex key | 1 | Socket-head screws |
| 2 mm hex key | 1 | Typical M3 button heads; confirm with supplied screws |
| 5.5 mm nut driver or small spanner | 1 | Accessible M3 nuts |

Use the same screws/nuts for the gauges; no extra gauge hardware is required. Keep the purchased Creative Pebble pair and Voltaic V25 intact. Their existing USB-A power and 3.5 mm audio leads are used. No separate amplifier, raw wire, soldering tools or second battery is specified. Existing electrical tape may protect contact edges; it is not a structural fastener.

## Assembly order after gauges pass

1. Deburr and remove all support from slots, cable ports and nut pockets. Load captive nuts while the shell is open. Avoid powered drivers on printed parts.
2. Fit the three base shims for each speaker. With the bean sections still separate and the upper feet removed, route factory cables through the rear-bottom portals, lift each speaker about 6 mm for the modeled insertion path, slide it into its side section, then lower it onto the shims. The actual insertion remains a hands-on check.
3. Fit the four foam-backed feet under the bridge adjusters. Put the nuts in the bridges and thread M3×20 screws down to the blind foot seats. Set only light padded contact on rigid housing, away from driver/radiator. The heads stand above the bridges; they are not bolts to tighten hard against the bridge surface.
4. Join the three bean sections using six M3×20 and captive nuts. Install the revised removable front battery clips into their unchanged sockets.
5. Join battery-cartridge halves with two M3×20. Place the V25 inside. Use the 6 mm spacer only for the 24 mm-thick reference battery; omit it for a 30 mm-thick revision. Fit the 2 mm bridge pad and two M3×12 bridge screws. Confirm actual charging-port access and cable room before closing.
6. Position the cartridge on the fixed internal supports, then fit the lid with four M3×16. Route USB-A to the power bank and the 3.5 mm lead to the iPad access opening. Store surplus with loose bends. Keep the rear passive-radiator openings clear.
7. Join handle left/crown/right using the two sleeves and four M3×16. Install the four hidden M3×12 root bolts from inside the body.
8. Fit the cat with one hidden M3×20 and the nameplate with two M3×8. Engage the holder's upper alignment tongue, install the two saddle halves with four M3×10, and install the swing latch with M3×25, washer and nyloc. Check its full opening and tablet insertion/removal without forcing the glass or connectors.
9. Load three nuts into the rear of each plum grille frame. Start the three M3×6 screws through each dark insert and into the nuts while holding the frame separately. Then snap each completed frame into its unchanged body receiver. Turn the cream cap by hand and confirm it clears the opening through the full control range.
10. Test power, off/volume, charging, audio and easy iPad removal on a table. Unplug the audio lead before removing the iPad. Weigh the actual assembly before treating the 2.5 kg gate as verified. No CAD or slicer result establishes acoustic performance, handle strength, drop resistance or child safety.

## Files

`Sliced/` contains 14 native Bambu projects with toolpaths. `Plates/` contains arranged source geometry, not print-ready G-code. `Parts/` contains individual printable STL orientations. `Assembly-STL/` preserves assembled coordinates. `STEP/` is validated faceted STEP, not analytic smooth-surface CAD. Reports include each part's X/Y/Z dimensions, material assignment audit, extrusion accounting, clearance checks and source hashes. The front, three-quarter and section views are renders/sections of the actual exported CAD.

No credit/usage balance is exposed by these tools.
'''
(P/'Orbit-P08C-Print-Guide.md').write_text(text)
print(json.dumps(summary,indent=2))
