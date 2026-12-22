from design import *
outer=htube();inner=htube(True)
h=(outer-inner).trim_by_plane((0,0,1),155.3)
# Captive nut feet sit on the shell's internal seats. Four M3x12 screws from inside.
for side in [-1,1]:
 c=np.array([side*220,132,155.3]);plate=cyl(20.8,5,c)
 for dx in [-13,13]:plate=plate-cyl(1.7,8,c+[dx,0,-1])-hexhole(5.8,6,c+[dx,0,2.4])
 h=h+plate
# Curved internal sleeves and back-facing fasteners join the three handle segments.
def tube_radius(r):
 ts=np.linspace(0,np.pi,81);return union([capsule(hpoint(a),hpoint(b),r) for a,b in zip(ts[:-1],ts[1:])])
sr=tube_radius(12.8);st=sr-tube_radius(10.6)
sleeves=[];holes=[];seams=[]
for side in [-1,1]:
 sx=side*75.;theta=np.arccos(sx/220);p=hpoint(theta);seams.append(p.tolist())
 sleeve=st^box((36,65,60),p)
 for dx in [-9,9]:
  q=hpoint(np.arccos((sx+dx)/220))
  sleeve=(sleeve+cyl(5.5,10,q+[0,3,0],(0,1,0)))^sr
  sleeve=sleeve-cyl(1.7,25,q+[0,-3,0],(0,1,0))-hexhole(5.8,3,q+[0,3,0],(0,1,0))
  h=h+cyl(5.2,4,q+[0,13,0],(0,1,0))
  holes.append(cyl(1.7,30,q+[0,-4,0],(0,1,0)))
 sleeves.append(sleeve)
h=h-union(holes)
rot=trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0])
for n,a in [('handle_left',h.trim_by_plane((-1,0,0),75.15)),('handle_crown',h.trim_by_plane((1,0,0),-74.85).trim_by_plane((-1,0,0),-74.85)),('handle_right',h.trim_by_plane((1,0,0),75.15))]:export(n,a,'mint',rot)
for lab,a in zip(['left','right'],sleeves):export('handle_sleeve_'+lab,a,'mint',rot)
save('handle')
(P/'Reports/handle-joints.json').write_text(json.dumps({'joint_centers':seams,'sleeve_radial_clearance_mm':.4,'handle_wall_mm':1.8,'root_M3x12':4,'sleeve_M3x16':4,'load_test':'not performed; horizontal print orientation; proof-load after assembly'},indent=2))
