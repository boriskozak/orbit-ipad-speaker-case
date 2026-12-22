"""P07H: rounded continuous iPad surround, retaining the body, mounts and grilles."""
from design import *
import hashlib,shutil
case=json.loads((P/'case-manifest.json').read_text())
old=P/'Reference/Holder-before';old.mkdir(exist_ok=True)
for name in ['saddle_left','saddle_right','ipad_swing_latch']:
    if not (old/(name+'.stl')).exists():shutil.copyfile(P/'Assembly-STL'/(name+'.stl'),old/(name+'.stl'))
before={n:hashlib.sha256((P/'Assembly-STL'/(n+'.stl')).read_bytes()).hexdigest() for n in case}
def boundary(w,h,r,cy):
    pts=[]
    for (x,y),start in [((w/2-r,cy+h/2-r),0),((-w/2+r,cy+h/2-r),90),((-w/2+r,cy-h/2+r),180),((w/2-r,cy-h/2+r),270)]:
        for a in np.linspace(start,start+90,17):pts.append((x+r*np.cos(np.radians(a)),y+r*np.sin(np.radians(a))))
    return np.array(pts)
def ring_loft(profiles):
    verts=[]
    for z,ow,oh,orr,iw,ih,ir in profiles:
        for w,h,r,cy in [(ow,oh,orr,86),(iw,ih,ir,88.05)]:
            xy=boundary(w,h,r,cy);verts.extend(np.c_[xy,np.full(len(xy),z)])
    n=68;faces=[]
    for k in range(len(profiles)-1):
        for inner in [0,1]:
            a=k*2*n+inner*n;b=(k+1)*2*n+inner*n
            for j in range(n):
                q=(j+1)%n;pair=[[a+j,a+q,b+q],[a+j,b+q,b+j]]
                faces.extend([f[::-1] for f in pair] if inner else pair)
    for k in [0,len(profiles)-1]:
        a=k*2*n;b=a+n
        for j in range(n):
            q=(j+1)%n;pair=[[a+j,b+j,b+q],[a+j,b+q,a+q]]
            faces.extend([f[::-1] for f in pair] if k else pair)
    m=trimesh.Trimesh(np.array(verts),np.array(faces),process=True);m.fix_normals()
    if m.volume<0:m.invert()
    assert m.is_watertight
    a=M(mf.Mesh(np.asarray(m.vertices,np.float32),np.asarray(m.faces,np.uint32)));assert a.status()==mf.Error.NoError
    return a
profiles=[(8.4,267,192,14,247.4,171.4,7.5),(10.8,271,196,16,246.6,170,7.2),
    (15.8,274,199,17.5,245.6,168,7),(19.2,271,196,16,247.6,170,8),
    (20.4,268,193,14.5,250,173,9),(20.9,264,189,12.5,253,176,10)]
front=ring_loft(profiles)
# Full original connector portals are retained; a curved roof conceals them from the front.
portals=[]
for side in [-1,1]:
    for y in [15.5,160.5]+([88.05] if side==1 else []):portals.append(box((20,25,17),(side*133,y,9.5)))
front=front-union(portals)-box((252.8,400,8.6),(0,200,6.1))
full=load(old/'saddle_left.stl')+load(old/'saddle_right.stl')+tilt(front)
# Raise the same-axis latch into a shallow recess; its retention stem still reaches z=3.
cap=rounded(22,9,3.2,3,(125,178.5,19.3))
stem=box((7,6,14.7),(119.5,178.5,10.35))
lever=(cap+stem)-cyl(1.7,32,(131.5,178.5,-5))
clear=rounded(22.6,9.6,3.8,3.3,(125,178.5,19.3))+box((7.6,6.6,15.3),(119.5,178.5,10.35))
swept=union([clear.translate((-131.5,-178.5,0)).rotate((0,0,a)).translate((131.5,178.5,0)) for a in np.linspace(0,-90,19)])
full=full+tilt(cyl(4.5,19.4,(131.5,178.5,-2)))
full=full-tilt(swept)-tilt(cyl(1.7,35,(131.5,178.5,-6)))
# Recess the existing nyloc from the back, retaining the specified M3x25 fastener.
full=full-tilt(hexhole(5.8,3.5,(131.5,178.5,-2)))
# Alignment key behind the top rim; four existing body screws lock the saddle halves.
key=rounded(10,5,3,1,(2,177.5,15));socket=rounded(10.6,5.6,3.6,1.3,(2,177.5,15))
left=full.trim_by_plane((-1,0,0),.15)+tilt(key)
right=full.trim_by_plane((1,0,0),.15)-tilt(socket)
rot=trimesh.transformations.rotation_matrix(np.deg2rad(-65),[1,0,0])
for n,a in [('saddle_left',left),('saddle_right',right),('ipad_swing_latch',tilt(lever))]:export(n,a,'mint',rot)
opened=lever.translate((-131.5,-178.5,0)).rotate((0,0,-90)).translate((131.5,178.5,0))
tm(tilt(opened)).export(P/'Reference/ipad-latch-open.stl')
new={n:load(P/'Assembly-STL'/(n+'.stl')) for n in manifest}
parts={n:new.get(n) or load(P/'Assembly-STL'/(n+'.stl')) for n in case}
collisions=[]
for n,a in new.items():
    for m,b in parts.items():
        if m==n or (m in new and m<n):continue
        v=(a^b).volume()
        if v>.5:collisions.append({'a':n,'b':m,'volume_mm3':v})
ipad=load(P/'Reference/ipad-installed.stl');direction=np.array([0,np.cos(np.radians(65)),np.sin(np.radians(65))])
obs=union([a for n,a in parts.items() if n!='ipad_swing_latch'])+tilt(opened)
sweep=[]
for d in range(0,241,6):
    v=(obs^ipad.translate(d*direction)).volume()
    if v>.5:sweep.append([d,v])
closed=(union(list(new.values()))^ipad).volume()
slots=[(full^tilt(a)).volume() for a in portals]
unchanged={n:before[n]==hashlib.sha256((P/'Assembly-STL'/(n+'.stl')).read_bytes()).hexdigest() for n in case if n not in manifest}
data={'only_changed_parts':list(manifest),'all_other_parts_byte_unchanged':unchanged,
    'added_solid_PLA_g':sum(manifest[n]['solid_PLA_g']-case[n]['solid_PLA_g'] for n in manifest),
    'part_collisions_over0_5mm3':collisions,'ipad_closed_overlap_mm3':closed,'ipad_removal_sweep_6mm_steps':sweep,
    'original_connector_portal_overlap_mm3':slots,'front_rim_peak_above_tablet_glass_mm':11.4,
    'top_key_clearance_per_side_mm':.3,'latch_screw':'Existing M3x25 retained; rear nyloc recess3.5mm; physical engagement unverified'}
(P/'Reports/holder-finish-checks.json').write_text(json.dumps(data,indent=2))
assert all(unchanged.values()) and not collisions and closed<.5 and not sweep and max(slots)<.5,data
case.update(manifest);(P/'case-manifest.json').write_text(json.dumps(case,indent=2))
details=json.loads((P/'Reports/details.json').read_text());details.update(manifest);(P/'Reports/details.json').write_text(json.dumps(details,indent=2))
print(json.dumps(data,indent=2),flush=True)
