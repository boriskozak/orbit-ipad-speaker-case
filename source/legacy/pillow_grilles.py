"""P08B removable dark pillow fields in plum frames; fixed body receivers retained."""
from design import *
import hashlib
CS=mf.CrossSection
case=json.loads((P/'case-manifest.json').read_text())
before={n:hashlib.sha256((P/'Assembly-STL'/f'{n}.stl').read_bytes()).hexdigest() for n in case}
RISE=24.;HOLE=1.8;PITCH=2.6;THICK=1.35;BASE=74.;SHIFT=17.7
def circ(r,p=(0,0),q=48):return CS.circle(r,q).translate(p)
def extr(s,h,z):return s.extrude(h).translate((0,0,z))
def relief(u,v):return RISE*np.maximum(0,1-((u-SHIFT)/50)**2-((v-52)/53)**2)
def warp(a):
 t=tm(a);t.vertices[:,2]+=relief(t.vertices[:,0],t.vertices[:,1])
 return M(mf.Mesh(np.asarray(t.vertices,np.float32),np.asarray(t.faces,np.uint32)))
outline=(CS.circle(1,160).scale((61,63)).translate((SHIFT,52))+circ(30,(0,20),96)).hull()
opening=outline.offset(-3.8);field=outline.offset(-4.2)
mounts=[(SHIFT+53*math.cos(a),52+55.5*math.sin(a)) for a in np.deg2rad([0,150,285])]
holes=[];centers=[]
safe=field.offset(-3.0)
for row,v in enumerate(np.arange(-9,116,PITCH*math.sqrt(3)/2)):
 for u in np.arange(-50,80,PITCH)+(row%2)*PITCH/2:
  if any(math.hypot(u-x,v-y)<4.2 for x,y in mounts):continue
  c=circ(HOLE/2,(u,v),16)
  if (c-safe).area()<1e-6:holes.append(c);centers.append((u,v))
perforations=CS.batch_boolean(holes,mf.OpType.Add)
for x,y in mounts:perforations=perforations+circ(1.7,(x,y),32)
flat=extr(field-perforations,THICK,BASE-THICK)
# Refine long boundary triangles before deformation; hole grid already controls most tessellation.
insert=warp(flat.refine_to_length(2.2))
solid_field=warp(extr(field,THICK,BASE-THICK).refine_to_length(1.5))
assert len(insert.decompose())==1 and insert.status()==mf.Error.NoError
frame=extr(outline-opening,6.5,70.5)
for x,y in mounts:
 boss=extr(circ(4.5,(x,y)),5.05,67.3)
 boss=boss-cyl(1.7,20,(x,y,63))-hexhole(5.8,3.8,(x,y,66.8))
 # Short radial bridge to the surrounding frame; kept behind the removable field.
 c=np.array([SHIFT,52]);v=np.array([x,y])-c;q=c+v*1.16
 bridge=capsule((x,y,70.5),(q[0],q[1],70.5),1.5)
 frame=frame+boss+bridge
frame=frame-extr(opening,10,72.35)
localparams={'rise_mm':RISE,'hole_diameter_mm':HOLE,'triangular_pitch_mm':PITCH,'minimum_web_mm':PITCH-HOLE,'nominal_pattern_open_area':math.pi*(HOLE/2)**2/(PITCH**2*math.sqrt(3)/2),'hole_count_per_insert':len(holes),'insert_axial_thickness_mm':THICK,'rim_front_N_mm':77.,'field_edge_front_N_mm':BASE,'frame_fasteners_per_side':'3 M3x6 button head screws and 3 M3 nuts','mount_face_coordinates':mounts,'driver_projection_diameter_mm':51,'driver_center_uv_mm':[0,20],'driver_position_verified':False}
results=[]
for side,label in [(-1,'left'),(1,'right')]:
 def mirror(a):return a.mirror((1,0,0)) if side<0 else a
 old=load(P/'Reference/Flat-grilles'/f'{label}_grille.stl')
 # Preserve original outer rim and snap roots; remove only the obsolete perforated field.
 cut=face(oval(53.6,58.6,30,(side*10,52,79.1)),side)
 root=old-cut
 additions=face(mirror(frame),side)
 for a in np.linspace(0,2*np.pi,12,endpoint=False):
  p=(10+56*math.cos(a),52+61*math.sin(a),66.1)
  q=(SHIFT+59*math.cos(a),52+61*math.sin(a),71.0)
  additions=additions+face(mirror(capsule(p,q,1.3)),side)
 bean=load(P/'Assembly-STL'/f'bean_{label}.stl')
 nearbean=union([bean.translate(p) for p in [(0,0,0),(.25,0,0),(-.25,0,0),(0,.25,0),(0,-.25,0),(0,0,.25),(0,0,-.25)]])
 newframe=(additions-nearbean)+root
 # Open the nut pockets all the way to the rear for actual assembly access.
 # Nuts load before the grille frame snaps onto the body.
 for x,y in mounts:newframe=newframe-face(mirror(hexhole(5.8,20,(x,y,50.6))),side)
 for x,y in mounts:
  # Final bores are cut after unioning bridges so no connecting rib fills them.
  newframe=newframe-face(mirror(cyl(1.7,30,(x,y,55))+cyl(3.1,10,(x,y,73.8))),side)
 # Relieve the inherited rear rim where it clips the projected driver edge.
 # This is internal to the replaceable grille; fixed body receiver stays intact.
 newframe=newframe-face(cyl(25.7,35,(0,20,45)),side)
 dark=face(mirror(insert),side)
 if side>0:
  cat=load(P/'Assembly-STL/cat_dark.stl').simplify(.12)
  paw_clearance=cat.minkowski_sum(M.sphere(.8,12))
  paw_border=cat.minkowski_sum(M.sphere(2.8,12))
  # Close partial perforations at the paw cutout with a 2mm solid border.
  # This joins the thin cut-hole ends without moving the visible outline or cat.
  dark=dark+(face(solid_field,side)^paw_border)
  newframe=newframe-paw_clearance;dark=dark-paw_clearance
 # A separate, replaceable insert leaves the original body mounting untouched.
 export(label+'_grille',newframe,'plum',trimesh.transformations.rotation_matrix(np.deg2rad(-65),[1,0,0]))
 export(label+'_grille_mesh',dark,'dark',trimesh.transformations.rotation_matrix(np.deg2rad(25),[1,0,0]))
 for i,(x,y) in enumerate(mounts,1):
  screw=cyl(1.5,6,(x,y,68))+cyl(2.85,1.65,(x,y,74))
  tm(face(mirror(screw),side)).export(P/'Reference'/f'{label}-grille-M3x6-{i}.stl')
  nut=hexhole(5.5,2.4,(x,y,68.2))-cyl(1.3,3,(x,y,68))
  tm(face(mirror(nut),side)).export(P/'Reference'/f'{label}-grille-nut-{i}.stl')
  path=face(mirror(hexhole(5.5,20,(x,y,50.6))),side)
  assert (path^newframe).volume()<.1,(label,i,'blocked nut loading path')
 results.append({'side':label,'frame_keepout_overlap_mm3':(newframe^load(P/'Reference'/f'{label}-keepout-installed.stl')).volume(),'insert_keepout_overlap_mm3':(dark^load(P/'Reference'/f'{label}-keepout-installed.stl')).volume()})
 assert (newframe^face(cyl(25.5,70,(0,20,45)),side)).volume()<.1,'Solid frame obstructs projected driver'
case.update(manifest)
(P/'case-manifest.json').write_text(json.dumps(case,indent=2))
hits=[]
for n in ['left_grille','right_grille','left_grille_mesh','right_grille_mesh']:
 a=load(P/'Assembly-STL'/f'{n}.stl')
 for other in case:
  if other==n:continue
  v=(a^load(P/'Assembly-STL'/f'{other}.stl')).volume()
  if v>.2:hits.append({'part':n,'other':other,'overlap_mm3':v})
unchanged={n:before[n]==hashlib.sha256((P/'Assembly-STL'/f'{n}.stl').read_bytes()).hexdigest() for n in before if n not in ['left_grille','right_grille','left_grille_mesh','right_grille_mesh']}
assert all(unchanged.values())
report={**localparams,'nut_loading':'Rear-open hex pockets; install nuts and inserts before snapping frames to body; straight loading paths collision-checked','right_upper_paw_relief_mm':.8,'paw_cutout_solid_border_mm':2.,'results':results,'collisions':hits,'all_other_meshes_byte_unchanged':unchanged,'driver_projected_area_outside_field_mm2':(circ(25.5,(0,20),96)-field).area(),'dark_field_projected_area_mm2':field.area(),'projected_hole_area_mm2_before_paw_border':len(holes)*math.pi*(HOLE/2)**2}
(P/'Reports/pillow-grilles.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='all_other_meshes_byte_unchanged'},indent=2),flush=True)
