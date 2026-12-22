"""Replace selected meshes in an arranged source3MF, preserving colors and placement."""
from pathlib import Path
import zipfile,xml.etree.ElementTree as E,sys,trimesh,numpy as np
P=Path(__file__).resolve().parent
N='{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}';E.register_namespace('',N[1:-1])
plate=sys.argv[1];names=set(sys.argv[2:]);path=P/'Plates'/(plate+'.3mf')
with zipfile.ZipFile(path) as z:data={n:z.read(n) for n in z.namelist()}
root=E.fromstring(data['3D/3dmodel.model']);done=[]
for obj in root.findall(N+'resources/'+N+'object'):
    name=obj.get('name')
    if name not in names:continue
    m=trimesh.load_mesh(P/'Parts'/(name+'.stl'));assert max(m.extents)<=240.001
    mesh=obj.find(N+'mesh');mesh.clear();vs=E.SubElement(mesh,N+'vertices');fs=E.SubElement(mesh,N+'triangles')
    for v in m.vertices:E.SubElement(vs,N+'vertex',dict(zip(['x','y','z'],[f'{x:.5f}' for x in v])))
    for f in m.faces:E.SubElement(fs,N+'triangle',dict(zip(['v1','v2','v3'],map(str,f))))
    done.append(name)
assert set(done)==names
data['3D/3dmodel.model']=E.tostring(root,encoding='utf-8',xml_declaration=True)
with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,6) as z:
    for n,b in data.items():z.writestr(n,b)
s=trimesh.load(path,force='scene');assert s.bounds[0].min()>=-.001 and s.bounds[1,:2].max()<=250.001
print('Updated only',plate,done,flush=True)
