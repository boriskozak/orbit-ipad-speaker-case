from mesh_common import *
import cadquery as cq
LIFT=14.;SX=181.;IPAD_ANGLE=65.;IPAD_ORIGIN=(0,-2,85)
A=np.deg2rad(25);N=np.array([0,-np.cos(A),np.sin(A)]);V=np.array([0,np.sin(A),np.cos(A)])
ORIGIN=np.array([0,66.484,84.871])
FACE=66.7

def tilt(a):return a.rotate((IPAD_ANGLE,0,0)).translate(IPAD_ORIGIN)
def face(a,side=1):return a.rotate((65,0,0)).translate((side*SX,ORIGIN[1],ORIGIN[2]))
def speaker(a,side=1):return a.translate((0,0,-12)).rotate((20,0,0)).translate((side*SX,85,34))
def oldpart(a,side=1):return a.translate((-side*200,-85,-20)).rotate((20,0,0)).translate((side*SX,85,34))
def cqload(path):return mesh_cq(cq.Shape.importBrep(str(path)))
def rounded(w,h,d,r,p=(0,0,0)):
 return union([box((w-2*r,h,d)),box((w,h-2*r,d))]+[cyl(r,d,(x,y,-d/2)) for x in [-w/2+r,w/2-r] for y in [-h/2+r,h/2-r]]).translate(p)
def oval(rx,ry,d,p=(0,0,0)):
 return cyl(1,d,(0,0,-d/2),segments=96).scale((rx,ry,1)).translate(p)
def rod(a,b,r):
 a,b=np.array(a),np.array(b);return cyl(r,np.linalg.norm(b-a),a,b-a)
def capsule(a,b,r):return rod(a,b,r)+ell((r,r,r),a)+ell((r,r,r),b)
def hpoint(t):return np.array([220*np.cos(t),132+14*np.sin(t),155+129.5*np.sin(t)])
def htube(inner=False,delta=0):
 ts=np.linspace(0,np.pi,81);seq=[]
 for t0,t1 in zip(ts[:-1],ts[1:]):
  t=(t0+t1)/2;r=15+6*np.cos(t)**10-(1.8 if inner else 0)+delta
  seq.append(capsule(hpoint(t0),hpoint(t1),r))
 return union(seq)
def saddle():
 outer=rounded(269,225,23.2,27,(0,71,-2.6))
 inner=rounded(265.4,221.4,24,25.2,(0,71,-4.9))
 outer=outer-inner
 # Deeper skirt only along lower lip, to meet the curved bean without a floating gap.
 outer=outer-box((300,300,30),(0,150,-17))
 # central screen aperture, upper insertion track remains open at the top
 window=rounded(247.4,171.4,30,7.5,(0,88.05,14))
 slot=box((252.8,400,9.3),(0,200,6.55))
 top=box((253,40,30),(0,190,7))
 return tilt(outer-window-slot-top)
def cat_preview():
 a=ell((20,14,17),(194,52,215))+ell((13,12,11),(194,56,203))
 for x in [181,207]:a=a+ell((7,9,5),(x,40,202))
 for x,sg in [(181,-1),(207,1)]:
  e=M.hull_points(np.array([[x-sg*5,45,224],[x+sg*5,49,238],[x+sg*8,58,222],[x-sg*5,58,222]],float));a=a+e
 return a
