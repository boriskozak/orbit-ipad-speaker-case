"""Create the fit-first plate and separate color grille plates from current printable meshes."""
from mesh_common import *
import zipfile,xml.etree.ElementTree as E,itertools
N='{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}';E.register_namespace('',N[1:-1])
case=json.loads((P/'case-manifest.json').read_text());gauge=json.loads((P/'Reports/p08-gauge-manifest.json').read_text());allparts={**case,**gauge}
cols=['mint','plum','dark','cream'];hexcols=['#99D1B3FF','#7D2B57FF','#131116FF','#F5DEB3FF']
plans={
 '01-fit-first':[('fit_ring_130',35,15),('fit_ring_131',35,47),('fit_ring_132',35,79),('fit_100mm_reference',35,102),('fit_depth_height_120',35,112),('fit_pillow_mesh_swatch',187,125),('fit_knob_bore',190,190),('fit_adjuster_foot',184,160),('fit_adjuster_bridge',210,160)],
 '11-plum-grille-frames':[('left_grille',31,2),('right_grille',121,122)],
 '12-dark-pillow-mesh':[('left_grille_mesh',65,35),('right_grille_mesh',65,145)]}
checks=[]
for name,entries in plans.items():
 root=E.Element(N+'model',{'unit':'millimeter','{http://www.w3.org/XML/1998/namespace}lang':'en-US'})
 E.SubElement(root,N+'metadata',{'name':'Title'}).text='Orbit P08 '+name+' | arranged source | P1S 0.6 mm'
 res=E.SubElement(root,N+'resources');mats=E.SubElement(res,N+'basematerials',{'id':'1'})
 for c,h in zip(cols,hexcols):E.SubElement(mats,N+'base',{'name':c,'displaycolor':h})
 build=E.SubElement(root,N+'build');settings=E.Element('config');projections=[];names=[]
 for oid,(n,x,y) in enumerate(entries,2):
  m=trimesh.load_mesh(P/'Parts'/f'{n}.stl');assert max(m.extents)<=240.001
  c=cols.index(allparts[n]['color']);o=E.SubElement(res,N+'object',{'id':str(oid),'name':n,'type':'model','pid':'1','pindex':str(c)})
  mesh=E.SubElement(o,N+'mesh');vs=E.SubElement(mesh,N+'vertices');fs=E.SubElement(mesh,N+'triangles')
  for v in m.vertices:E.SubElement(vs,N+'vertex',dict(zip('xyz',[f'{a:.6f}' for a in v])))
  for f in m.faces:E.SubElement(fs,N+'triangle',dict(zip(['v1','v2','v3'],map(str,f))))
  E.SubElement(build,N+'item',{'objectid':str(oid),'transform':f'1 0 0 0 1 0 0 0 1 {x} {y} 0'})
  ob=E.SubElement(settings,'object',{'id':str(oid)});E.SubElement(ob,'metadata',{'key':'name','value':n});E.SubElement(ob,'metadata',{'key':'extruder','value':str(c+1)})
  pa=E.SubElement(ob,'part',{'id':str(oid),'subtype':'normal_part'});E.SubElement(pa,'metadata',{'key':'name','value':n});E.SubElement(pa,'metadata',{'key':'extruder','value':str(c+1)})
  lo=m.bounds[0]+[x,y,0];hi=m.bounds[1]+[x,y,0];assert lo.min()>=-.001 and hi[:2].max()<=250.001
  assert lo[0]>=30 or lo[1]>=40
  projections.append(mf.CrossSection.hull_points(m.vertices[:,:2]).translate((x,y)));names.append(n)
 for (i,a),(j,b) in itertools.combinations(enumerate(projections),2):assert (a^b).area()<.01,(name,names[i],names[j],(a^b).area())
 with zipfile.ZipFile(P/'Plates/02-plum-bean-left.3mf') as z:data={n:z.read(n) for n in ['[Content_Types].xml','_rels/.rels']}
 data['3D/3dmodel.model']=E.tostring(root,encoding='utf-8',xml_declaration=True);data['Metadata/model_settings.config']=E.tostring(settings,encoding='utf-8',xml_declaration=True)
 dest=P/'Plates'/f'{name}.3mf'
 with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,6) as z:
  for n,b in data.items():z.writestr(n,b)
 s=trimesh.load(dest,force='scene');assert len(s.geometry)==len(entries)
 checks.append({'plate':name,'parts':names,'convex_projected_footprints_nonoverlapping':True,'bounds_mm':s.bounds.tolist()});print(name,flush=True)
(P/'Reports/p08-new-plate-checks.json').write_text(json.dumps(checks,indent=2))
d=json.loads((P/'Slicer-Profiles/P08-mesh-0.24.json').read_text());d.update(name='P08 fit-first 0.24',brim_width='8');(P/'Slicer-Profiles/P08-gauge-0.24.json').write_text(json.dumps(d,indent=2))
plan=json.loads((P/'Slicer-Profiles/slice-plan.json').read_text());plan['01-fit-first']='P08-gauge-0.24.json';(P/'Slicer-Profiles/slice-plan.json').write_text(json.dumps(plan,indent=2))
