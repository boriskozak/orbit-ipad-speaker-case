from design import *
from skimage.measure import marching_cubes
import sys,gc
step=float(sys.argv[1]) if len(sys.argv)>1 else 1.4
tag=sys.argv[2] if len(sys.argv)>2 else 'S01'
lo=np.array([-280.,-33.,-3.]);hi=np.array([280.,190.,242.])
xs=np.arange(lo[0],hi[0]+step,step,dtype=np.float32);ys=np.arange(lo[1],hi[1]+step,step,dtype=np.float32);zs=np.arange(lo[2],hi[2]+step,step,dtype=np.float32)
shape=(len(xs),len(ys),len(zs));field=np.empty(shape,np.float32)
def sm(a,b,k):
 h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def ellf(x,y,z,rx,ry,rz):
 k0=np.sqrt((x/rx)**2+(y/ry)**2+(z/rz)**2);k1=np.sqrt((x/rx**2)**2+(y/ry**2)**2+(z/rz**2)**2)
 return np.where(k1>1e-7,k0*(k0-1)/np.maximum(k1,1e-7),-min(rx,ry,rz))
def bf(x,y,z,bx,by,bz,r):
 qx=np.abs(x)-bx+r;qy=np.abs(y)-by+r;qz=np.abs(z)-bz+r
 return np.sqrt(np.maximum(qx,0)**2+np.maximum(qy,0)**2+np.maximum(qz,0)**2)+np.minimum(np.maximum(np.maximum(qx,qy),qz),0)-r
for start in range(0,len(xs),16):
 X=xs[start:start+16,None,None];Y=ys[None,:,None];Z=zs[None,None,:]
 f=ellf(X,Y-87,Z-96,251,83,83)
 f=sm(f,ellf(X,Y-62,Z-69,187,84,59),23)
 for side in [-1,1]:f=sm(f,ellf(X-side*181,Y-73,Z-108,82,105,101),36)
 f=sm(f,bf(X,Y-104,Z-43,123,66,33,10),15)
 n=-(Y-ORIGIN[1])*np.cos(A)+(Z-ORIGIN[2])*np.sin(A)
 f=-sm(-f,-(n-FACE),10)
 bottom=10+12*np.exp(-(X/100)**2)
 f=np.maximum(f,bottom-Z)
 for side in [-1,1]:f=sm(f,ellf(X-side*183,Y-94,Z-9,24,32,11),6)
 field[start:start+16]=np.maximum(f,-Z)
def mesh(arr,name,level=0):
 v,f,*_=marching_cubes(arr,level,spacing=(step,step,step),allow_degenerate=False);v+=lo
 t=trimesh.Trimesh(v,f,process=True)
 if t.volume<0:t.invert()
 assert t.is_watertight
 t.export(P/'Surface'/f'{tag}-{name}.stl');return t
outer=mesh(field,'outer');
# Thin broad skins with thicker front faces; root and joint lands added explicitly later.
Y=ys[None,:,None];Z=zs[None,None,:]
thickness=1.2+.4*np.clip((60-Y)/30,0,1)
inside=mesh(field+thickness,'inner')
print('SURFACE',outer.extents,'skin estimate g',(outer.volume-inside.volume)*.00124,flush=True)
