"""One plate: three width rings, side envelope, exact curved mesh sample and knob bore."""
from design import *
from mesh_common import manifest
CS=mf.CrossSection
def label(text,size,depth):return mesh_cq(cq.Workplane('XY').text(text,size,depth,font='DejaVu Sans',halign='center',valign='center').val())
for diameter in [130,131,132]:
 r=diameter/2;R=r+3
 ring=(cyl(R,6,(0,0,-3),segments=240)-cyl(r,10,(0,0,-5),segments=240)).rotate((90,0,0)).translate((0,0,R))
 foot=box((52,17,2),(0,0,1))
 text=label(str(diameter),6,.6).translate((0,-5.4,2))
 export(f'fit_ring_{diameter}',ring+foot+text,'dark')
# Convex projection of the exact enlarged speaker-shaped proxy, plus 1mm assembly allowance.
m=trimesh.load_mesh(P/'Reference/measured-speaker-local.stl');points=m.vertices[:,[1,2]];points[:,1]-=12
profile=CS.hull_points(points);inner=profile.offset(1);outer=inner.offset(3)
side=(outer-inner).extrude(3)
# Small opening at rear/base keeps hardwired leads from falsely failing a silhouette check.
bb=side.bounding_box();cut=box((20,14,8),(bb[3]-3,bb[1]+5,2));side=side-cut
export('fit_depth_height_120',side,'dark')
# Exact patch from the current production pillow, with identical holes, curvature and print orientation.
R=trimesh.transformations.rotation_matrix(np.deg2rad(65),[1,0,0])[:3,:3]
full=trimesh.load_mesh(P/'Assembly-STL/left_grille_mesh.stl')
full.vertices=(full.vertices-np.array([-181,ORIGIN[1],ORIGIN[2]]))@R
a=M(mf.Mesh(np.asarray(full.vertices,np.float32),np.asarray(full.faces,np.uint32)))
swatch=a^box((50,35,50),(-10,87.5,85))
# Add a continuous border to the exact-curvature sample; chopped partial holes
# at a test coupon's boundary otherwise create isolated starts in the slicer.
border=CS.square((50,35),center=True)-CS.square((46,31),center=True)
border=border.translate((-10,87.5)).extrude(1.35).translate((0,0,72.65)).refine_to_length(1.5)
t=tm(border);t.vertices[:,2]+=24*np.maximum(0,1-((t.vertices[:,0]+17.7)/50)**2-((t.vertices[:,1]-52)/53)**2)
border=M(mf.Mesh(np.asarray(t.vertices,np.float32),np.asarray(t.faces,np.uint32)))
swatch=swatch+border
swatch=union([s for s in swatch.decompose() if s.volume()>2]).simplify(.01)
export('fit_pillow_mesh_swatch',swatch,'dark',trimesh.transformations.rotation_matrix(np.deg2rad(90),[1,0,0]))
# Full original friction bore and ribs in a shorter open cuff, so no caliper measurement is needed.
cap=load(P/'Parts/cream_knob_cap.stl');bb=cap.bounding_box()
sample=cap^box((60,60,9),((bb[0]+bb[3])/2,(bb[1]+bb[4])/2,4.5))
export('fit_knob_bore',sample,'dark')
bar=box((100,5,2),(50,2.5,1))+label('100 mm',5,.6).translate((50,2.5,2))
export('fit_100mm_reference',bar,'dark')
# Actual frozen adjuster geometry, so the thin blind seat and captive bridge nut
# are tested before the large shells. No extra fasteners are needed for this test.
foot=load(P/'Parts/right_clamp_foot_1.stl');export('fit_adjuster_foot',foot,'dark')
bean=load(P/'Assembly-STL/bean_right.stl').translate((-181,-85,-34)).rotate((-20,0,0)).translate((0,0,12))
bridge=bean^box((16,18,6.2),(30,35,136))
export('fit_adjuster_bridge',bridge,'dark')
(P/'Reports/p08-gauge-manifest.json').write_text(json.dumps(manifest,indent=2))
print('Gauge parts',len(manifest),flush=True)
