from pathlib import Path
import numpy as np,json,math,trimesh,manifold3d as mf
P=Path(__file__).resolve().parent
M=mf.Manifold
manifest={}
def load(path):
 t=trimesh.load_mesh(path,process=True)
 if t.volume<0:t.invert()
 a=M(mf.Mesh(np.asarray(t.vertices,dtype=np.float32),np.asarray(t.faces,dtype=np.uint32)))
 assert a.status()==mf.Error.NoError,(path,a.status())
 return a

def tm(a):
 m=a.to_mesh();return trimesh.Trimesh(np.asarray(m.vert_properties)[:,:3],np.asarray(m.tri_verts),process=True)
def union(xs):return M.batch_boolean(xs,mf.OpType.Add)
def box(size,p=(0,0,0)):return M.cube(size,center=True).translate(p)
def axis_transform(axis,p):
 T=trimesh.geometry.align_vectors([0,0,1],np.array(axis)/np.linalg.norm(axis));T[:3,3]=p;return T[:3,:]
def cyl(r,h,p=(0,0,0),axis=(0,0,1),segments=48):return M.cylinder(h,r,quality=segments).transform(axis_transform(axis,p))
def hexhole(af,h,p,axis=(0,0,1)):return cyl(af/(2*math.cos(math.pi/6)),h,p,axis,6)
def ell(r,p):return M.sphere(1,64).scale(r).translate(p)
def tilt(a):return a.rotate((84,0,0)).translate((0,12,26))
def mesh_cq(s):
 v,f=s.tessellate(.07,.12);t=trimesh.Trimesh(np.asarray([a.toTuple() for a in v]),np.asarray(f),process=True);return M(mf.Mesh(np.asarray(t.vertices,np.float32),np.asarray(t.faces,np.uint32)))
def export(name,a,color='mint',rotation=None,group=None):
 assert a.status()==mf.Error.NoError,(name,a.status())
 cs=a.decompose()
 if not group and len(cs)>1 and sum(c.volume() for c in cs if c.volume()<2)<2:
  print('Removing disconnected nonfunctional surface crumbs',name,[c.volume() for c in cs if c.volume()<2],flush=True);a=union([c for c in cs if c.volume()>=2])
 t=tm(a);assert t.is_watertight and t.volume>0,(name,t.is_watertight,t.volume)
 comps=a.decompose();large=[c for c in comps if c.volume()>.01]
 assert len(large)==1 or group,(name,[(round(c.volume(),2),c.bounding_box()) for c in large])
 t.export(P/'Assembly-STL'/f'{name}.stl');pr=t.copy()
 if rotation is not None:pr.apply_transform(rotation)
 pr.apply_translation(-pr.bounds[0]);assert max(pr.extents)<=240.001,(name,pr.extents)
 pr.export(P/'Parts'/f'{name}.stl')
 manifest[name]={'color':color,'print_bounds_mm':pr.extents.tolist(),'solid_PLA_g':a.volume()*.00124,'volume_cm3':a.volume()/1000,'group':group,'watertight':True,'components':len(large)}
 print('PART',name,pr.extents.round(2),round(a.volume()*.00124,2),'g',flush=True)
def save(stage):
 (P/'Reports'/f'{stage}.json').write_text(json.dumps(manifest,indent=2))
