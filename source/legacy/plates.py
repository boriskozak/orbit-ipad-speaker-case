"""P1S arranged geometry plates. UNSLICED: no printer motion is generated here."""
from mesh_common import *
import xml.etree.ElementTree as ET,zipfile,csv,shutil,itertools
case=json.loads((P/'case-manifest.json').read_text());coupons=json.loads((P/'Reports/joint-coupons.json').read_text());gauge=json.loads((P/'Frozen/gauge-manifest.json').read_text());allparts={**case,**coupons,**gauge}
(P/'Plates').mkdir(exist_ok=True)
for n in gauge:shutil.copy2(P/'Frozen/Fit-first'/f'{n}.stl',P/'Parts'/f'{n}.stl')
groups={}
for key,names,ang,axis in [('cat',['cat_dark','cat_eyes'],-90,[1,0,0]),('nameplate',['nameplate_cream','nameplate_text'],-65,[1,0,0]),('right-bean',['bean_right','paw_inlays'],115,[1,0,0]),('bean_left',['bean_left'],115,[1,0,0]),('bean_center',['bean_center'],90,[0,1,0])]:
 data=[]
 for n in names:
  m=trimesh.load_mesh(P/'Assembly-STL'/f'{n}.stl');m.apply_transform(trimesh.transformations.rotation_matrix(np.deg2rad(ang),axis));data.append((n,m))
 low=np.min([m.bounds[0] for n,m in data],0)
 for n,m in data:m.apply_translation(-low)
 groups[key]=data
# Rotation only for the left frozen bay, enabling both halves on one plate.
m=trimesh.load_mesh(P/'Parts/battery_bay_left.stl');m.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[0,0,1]));m.apply_translation(-m.bounds[0]);groups['battery_bay_left']=[('battery_bay_left',m)]
plans=[
 ('00A-speaker-width-gauge',[('fit_width_height_profile',35,15),('fit_100mm_scale_bar',35,160)]),
 ('00B-speaker-depth-gauge',[('fit_depth_knob_radiator_profile',35,15)]),
 ('00C-mint-handle-joint-tests',[('handle_joint_lower_coupon',35,15),('handle_joint_upper_coupon',75,15),('handle_joint_sleeve_coupon',115,15)]),
 ('01-plum-bean-left',[('bean_left',41,26)]),
 ('02-plum-bean-right-cream-paws',[('right-bean',41,26)]),
 ('03-plum-bean-center',[('bean_center',48,34)]),
 ('04-mint-saddle-left-clips',[('saddle_left',30,12),('left_battery_front_clip',175,20),('right_battery_front_clip',175,50)]),
 ('05-mint-saddle-right-fittings',[('saddle_right',30,12),('ipad_swing_latch',180,12)]),
 ('06-mint-handle-left-crown',[('handle_left',35,10),('handle_crown',35,160)]),
 ('07-mint-handle-right-sleeves',[('handle_right',35,10),('handle_sleeve_left',35,165),('handle_sleeve_right',85,165)]),
 ('08-mint-battery-bay',[('battery_bay_left',5,50),('battery_bay_right',130,50)]),
 ('09-mint-battery-lid-bridge',[('battery_cable_bay_lid',10,45),('battery_bridge',10,185),('battery_spacer_6mm',170,185)]),
 ('10-plum-grilles',[('left_grille',5,45),('right_grille',127,45)]),
 ('11-dark-cat-cream-eyes',[('cat',90,80)]),
 ('12-cream-nameplate-knob',[('nameplate',35,45),('cream_knob_cap',165,80)])]
for j,n in enumerate([n for n in case if '_base_shim_' in n or '_clamp_foot_' in n]):plans[7][1].append((n,180+(j//7)*27,45+(j%7)*25))
plans.append(('00D-plum-grille-snap-tests',[('grille_snap_coupon',35,80),('grille_receiver_coupon',65,80)]))
NS='http://schemas.microsoft.com/3dmanufacturing/core/2015/02';ET.register_namespace('',NS)
def tag(n):return '{'+NS+'}'+n
cols=['mint','plum','dark','cream'];hexcols=['#99D1B3FF','#7D2B57FF','#131116FF','#F5DEB3FF'];rows=[];placed=[];checks=[]
for pname,entries in plans:
 model=ET.Element(tag('model'),{'unit':'millimeter','{http://www.w3.org/XML/1998/namespace}lang':'en-US'})
 ET.SubElement(model,tag('metadata'),{'name':'Title'}).text='Orbit P07 '+pname+' | UNSLICED geometry | P1S 0.6 mm'
 res=ET.SubElement(model,tag('resources'));mats=ET.SubElement(res,tag('basematerials'),{'id':'1'})
 for n,c in zip(cols,hexcols):ET.SubElement(mats,tag('base'),{'name':n,'displaycolor':c})
 build=ET.SubElement(model,tag('build'));idx=2;mass=0;objnames=[];boxes=[]
 settings=ET.Element('config')
 for key,px,py in entries:
  data=groups.get(key) or [(key,trimesh.load_mesh(P/'Parts'/f'{key}.stl'))];cids=[];lows=[];highs=[]
  for n,m in data:
   d=allparts[n];mass+=d['solid_PLA_g'];placed.append(n);objnames.append(n)
   obj=ET.SubElement(res,tag('object'),{'id':str(idx),'name':n,'type':'model','pid':'1','pindex':str(cols.index(d['color']))});cids.append(idx);idx+=1
   mesh=ET.SubElement(obj,tag('mesh'));vs=ET.SubElement(mesh,tag('vertices'));fs=ET.SubElement(mesh,tag('triangles'))
   for v in m.vertices:ET.SubElement(vs,tag('vertex'),dict(zip(['x','y','z'],[f'{q:.5f}' for q in v])))
   for f in m.faces:ET.SubElement(fs,tag('triangle'),dict(zip(['v1','v2','v3'],map(str,f))))
   bounds=m.bounds+np.array([px,py,0]);assert min(bounds[0])>=-1e-5 and max(bounds[1,:2])<=250.001,(pname,n,bounds);lows.append(bounds[0]);highs.append(bounds[1])
  lo=np.min(lows,0);hi=np.max(highs,0);assert lo[0]>=30 or lo[1]>=40,(pname,key,'front-left keepout');boxes.append((key,lo,hi))
  if len(cids)>1:
   parent=ET.SubElement(res,tag('object'),{'id':str(idx),'name':key+'-AMS-group','type':'model'});cc=ET.SubElement(parent,tag('components'))
   for child in cids:ET.SubElement(cc,tag('component'),{'objectid':str(child)})
   bid=idx;idx+=1
  else:bid=cids[0]
  ET.SubElement(build,tag('item'),{'objectid':str(bid),'transform':f'1 0 0 0 1 0 0 0 1 {px} {py} 0'})
  ob=ET.SubElement(settings,'object',{'id':str(bid)})
  ET.SubElement(ob,'metadata',{'key':'name','value':key})
  # Bambu ignores a part-level extruder on an imported single-volume object.
  # Set the object default as well, including the base color for multipart supports.
  ET.SubElement(ob,'metadata',{'key':'extruder','value':str(cols.index(allparts[data[0][0]]['color'])+1)})
  for cid,(n,m) in zip(cids,data):
   part=ET.SubElement(ob,'part',{'id':str(cid),'subtype':'normal_part'});ET.SubElement(part,'metadata',{'key':'name','value':n});ET.SubElement(part,'metadata',{'key':'extruder','value':str(cols.index(allparts[n]['color'])+1)})
 for (a,al,ah),(bb,bl,bh) in itertools.combinations(boxes,2):assert not np.all(np.minimum(ah[:2],bh[:2])-np.maximum(al[:2],bl[:2])>0),(pname,a,bb,'XY bounding overlap')
 content=b'<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/><Default Extension="config" ContentType="application/xml"/></Types>'
 rel=b'<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'
 dest=P/'Plates'/f'{pname}.3mf'
 with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,6) as z:z.writestr('[Content_Types].xml',content);z.writestr('_rels/.rels',rel);z.writestr('3D/3dmodel.model',ET.tostring(model,encoding='utf-8',xml_declaration=True));z.writestr('Metadata/model_settings.config',ET.tostring(settings,encoding='utf-8',xml_declaration=True))
 loaded=trimesh.load(dest,force='scene');assert len(loaded.geometry)>=len(objnames)
 bb=loaded.bounds;assert min(bb[0])>=-1e-4 and max(bb[1,:2])<=250.01
 # Explicit analytical estimate; support and purge are NOT measured by a slicer.
 isfit=pname.startswith('00');low_extra=.03;high_extra=.12
 if any(q in pname for q in ['bean','handle','clips']):low_extra=.08;high_extra=.25
 lowg=mass*(1+low_extra);highg=mass*(1+high_extra)
 if 'cream-paws' in pname:lowg+=30;highg+=100
 if 'details' in pname:lowg+=20;highg+=70
 lowh=lowg/1.24*1000/10/3600*1.12+.08;highh=highg/1.24*1000/6/3600*1.25+.15
 if 'cream-paws' in pname:lowh+=1;highh+=4
 if 'details' in pname:lowh+=.5;highh+=2
 rows.append({'plate':pname,'parts':'; '.join(objnames),'fit_coupon_only':isfit,'part_solid_g':round(mass,2),'filament_g_low':round(lowg),'filament_g_high':round(highg),'time_h_low':round(lowh,1),'time_h_high':round(highh,1),'status':'UNSLICED analytical estimate; supports, purge, bridging and color assignment must be checked in Bambu Studio'})
 checks.append({'plate':pname,'roundtrip_3mf':True,'xy_bounds':bb[:,:2].tolist(),'objects':len(objnames),'xy_bounding_boxes_nonoverlap':True});print(pname,round(mass,1),round(lowh,1),round(highh,1),flush=True)
assert sorted(placed)==sorted(allparts),(set(allparts)-set(placed),len(placed),len(set(placed)))
for file,arr in [('plate-estimates',rows),('plate-checks',checks)]:(P/'Reports'/f'{file}.json').write_text(json.dumps(arr,indent=2))
with (P/'Reports/plate-estimates.csv').open('w') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
with (P/'Reports/parts-list.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['part','quantity','color','print_X_mm','print_Y_mm','print_Z_mm','solid_PLA_g','group'])
 for n,d in allparts.items():w.writerow([n,1,d['color'],*[round(v,2) for v in d['print_bounds_mm']],round(d['solid_PLA_g'],2),d.get('group')])
print('PLATES COMPLETE',flush=True)
