"""P08C spacing correction only; no part geometry changes."""
from pathlib import Path
import zipfile,xml.etree.ElementTree as E,trimesh
P=Path(__file__).resolve().parent;N='{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}';E.register_namespace('',N[1:-1])
f=P/'Plates/09-mint-battery-bay.3mf'
with zipfile.ZipFile(f) as z:d={n:z.read(n) for n in z.namelist()}
r=E.fromstring(d['3D/3dmodel.model']);names={o.get('id'):o.get('name') for o in r.findall(N+'resources/'+N+'object')}
for i in r.findall(N+'build/'+N+'item'):
 n=names[i.get('objectid')];x,y=(0,42) if n=='battery_bay_left' else (132,122);i.set('transform',f'1 0 0 0 1 0 0 0 1 {x} {y} 0')
d['3D/3dmodel.model']=E.tostring(r,encoding='utf-8',xml_declaration=True)
with zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED,6) as z:
 for n,b in d.items():z.writestr(n,b)
s=trimesh.load(f,force='scene');assert s.bounds[0].min()>=-.001 and s.bounds[1,:2].max()<=250.001
print('Battery halves spaced for support clearance',s.bounds.tolist())
