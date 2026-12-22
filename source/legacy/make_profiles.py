from pathlib import Path
import json
P=Path(__file__).resolve().parent;src=P.parent/'tools-bambu/squashfs-root/resources/profiles/BBL'
index={}
for f in src.rglob('*.json'):
 try:d=json.loads(f.read_text());index[d.get('name',f.stem)]=d;index[f.stem]=d
 except:pass
cache={}
def resolve(n):
 if n in cache:return cache[n].copy()
 d=index[n];o={}
 if d.get('inherits'):o.update(resolve(d['inherits']))
 for inc in d.get('include',[]):o.update(resolve(inc))
 o.update(d)
 for k in ['inherits','include']:o.pop(k,None)
 cache[n]=o;return o.copy()
m=resolve('Bambu Lab P1S 0.6 nozzle')
(P/'Slicer-Profiles/P1S-0.6.json').write_text(json.dumps(m,indent=2))
proc=resolve('0.30mm Standard @BBL X1C 0.6 nozzle')
proc.update({'name':'Orbit P07 0.30mm','from':'user','instantiation':'true','wall_generator':'arachne','wall_loops':'3','sparse_infill_density':'12%','sparse_infill_pattern':'gyroid','top_shell_layers':'4','bottom_shell_layers':'4','enable_support':'1','support_type':'tree(auto)','support_style':'tree_slim','support_on_build_plate_only':'1','support_threshold_angle':'35','support_top_z_distance':'0.30','support_bottom_z_distance':'0.30','brim_type':'outer_only','brim_width':'5','brim_object_gap':'0.15','enable_prime_tower':'0','curr_bed_type':'Textured PEI Plate'})
(P/'Slicer-Profiles/Orbit-0.30.json').write_text(json.dumps(proc,indent=2))
flat=proc.copy();flat.update({'name':'Orbit P07 flat parts','enable_support':'0','brim_width':'0','brim_type':'no_brim'})
(P/'Slicer-Profiles/Orbit-flat-0.30.json').write_text(json.dumps(flat,indent=2))
for color,hx in [('mint','#99D1B3'),('plum','#7D2B57'),('dark','#131116'),('cream','#F5DEB3')]:
 f=resolve('Generic PLA');f.update({'name':'Orbit Generic PLA '+color,'from':'user','filament_settings_id':['Orbit Generic PLA '+color],'filament_colour':[hx]})
 (P/'Slicer-Profiles'/f'PLA-{color}.json').write_text(json.dumps(f,indent=2))
print('flattened official Bambu P1S0.6 + GenericPLA profiles')
