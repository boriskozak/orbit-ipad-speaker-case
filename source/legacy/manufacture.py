"""P07 mechanical candidate. All dimensions mm. No physical strength or fit certification."""
from design import *
import shutil
TAG='S05'
outer=load(P/'Surface/S05-outer.stl').simplify(.035)
body=load(P/'Surface/S05-shell.stl').simplify(.035)
keep={s:speaker(cqload(P/'Frozen/Reference'/f'{l}-keepout.brep'),s) for s,l in [(-1,'left'),(1,'right')]}
rad={s:speaker(cqload(P/'Frozen/Reference/radiator-access.brep'),s) for s in [-1,1]}
adds=[];cuts=[];joints=[];contacts=[]
# Three shell pieces; M3x20 screws have heads accessible in the central cavity.
for side in [-1,1]:
 for yy,zz in [(12,36),(157,96),(139,158)]:
  p=np.array([side*94,yy,zz]);joints.append(p.tolist())
  land=cyl(5.5,24,p+[-12,0,0],(1,0,0))
  # A thin web reaches the actual rear/front skin, not a floating cylinder.
  web=box((18,48,2.0),p+[0,0,-4.1])
  adds.extend([(land+web)^outer])
  cuts.extend([cyl(1.7,40,p+[-20,0,0],(1,0,0)),cyl(3.3,16,p+[-side*20,0,0],(side,0,0)),hexhole(5.8,3,p+[side*7,0,0],(side,0,0))])
# Internal shelf uses the frozen cartridge's floor, avoiding a second full floor skin.
shelf=(rounded(240,124,16,18,(0,104,18))-rounded(232,116,20,16,(0,104,18)))^outer
adds.append(shelf)
for xx in [-75,75]:adds.append(box((3,124,4),(xx,104,24)))
# Rear hold-downs are permanent. Front supports drop in AFTER speaker insertion.
for side,label in [(-1,'left'),(1,'right')]:
 for yy in [55,153]:
  post=box((2.4,12,58.1),(side*120.3,yy,53.05))
  arm=box((22,12,2.4),(side*110.5,yy,83.3))-cyl(1.7,8,(side*107,yy,80))
  if yy==153:adds.extend([post,arm])
  else:
   socket=box((10,18,8.8),(side*123.8,yy,17.6))-box((6.4,12.4,10),(side*123.8,yy,19.3))
   adds.append(socket^outer)
   foot=box((5.8,11.8,7.4),(side*123.8,yy,18.3))
   link=box((6.4,11.8,3),(side*123.5,yy,23.5))
   export(label+'_battery_front_clip',(post+arm+foot+link)-keep[side],'mint',trimesh.transformations.rotation_matrix(np.pi/2,[0,1,0]))
# Feet contact points retain the original P05 speaker fit and adjustment geometry.
for side,label in [(-1,'left'),(1,'right')]:
 for i,(x,y) in enumerate([(-14,-2),(14,-2),(0,20)],1):
  seat=speaker(cyl(6.2,27,(x,y,-20)),side)^outer
  adds.append(seat)
  contacts.append(speaker(cyl(2,1.8,(x,y,6.9)),side))
  export(f'{label}_base_shim_{i}',oldpart(cqload(P/'Frozen'/f'{label}_base_shim_{i}.brep'),side),'mint',trimesh.transformations.rotation_matrix(np.deg2rad(-20),[1,0,0]))
 for i in [1,2]:
  export(f'{label}_clamp_foot_{i}',oldpart(cqload(P/'Frozen'/f'{label}_clamp_foot_{i}.brep'),side),'mint',trimesh.transformations.rotation_matrix(np.deg2rad(-20),[1,0,0]))
 bridge_local=union([box((110,2.4,6),(0,y,136)) for y in [30.2,39.8]]+[cyl(5.2,6,(x,35,133)) for x in [-30,30]]+[box((2.4,12,6),(0,35,136))])
 bridge=speaker(bridge_local,side)
 for x in [-30,30]:
  bridge=bridge-speaker(cyl(1.7,20,(x,35,128))+hexhole(5.8,3,(x,35,134))+box((6.8,10,3),(x,30,135.5)),side)
 # Inner bridge end goes to the rear skin; outer end goes to the outer shoulder.
 bt=tm(bridge);bb=bt.bounds
 for xx in [side*181-52,side*181+52]:
  outboard=(xx*side>181)
  target=(side*252,76,164) if outboard else (side*128,173,163)
  aa=np.array([xx,75.5,162.5]);bb=np.array(target);dd=(bb-aa)/np.linalg.norm(bb-aa)
  strut=capsule(aa,bb,3.2)-rod(aa+dd*5,bb-dd*5,1.8)
  adds.append(strut^outer)
 adds.append(bridge)
 # Rounded outer ribs carry the handle roots into the lower shell outside the hardware.
 pts=[(side*232,105,25),(side*250,120,90),(side*238,140,150)]
 adds.append(union([capsule(a,b,3) for a,b in zip(pts[:-1],pts[1:])])^outer)
# Handle roots: hidden M3 bolts from inside, with captive nuts in the mint foot plates.
for side in [-1,1]:
 c=np.array([side*220,132,155.])
 flange=(cyl(28,5,c+[0,0,-5])-cyl(14,8,c+[0,0,-6]))^outer
 for dx in [-13,13]:
  flange=flange+(cyl(5.2,5,c+[dx,0,-5])^outer)
  cuts.append(cyl(1.7,12,c+[dx,0,-8]))
 adds.append(flange)
 # Only the portion above the concealed foot seat is opened.
 neck=(htube()+M()) if False else cyl(21.3,90,c+[0,0,.15])
 # Root tube moves inboard as it rises; full handle clearance will be cut below.
# Saddle nut lands and short diagonal links to the front shell, all hidden by the iPad.
for side in [-1,1]:
 for ly in [25,115]:
  pad=tilt(cyl(5.2,5.2,(side*116,ly,-9.8)))
  aa=tilt(ell((1,1,1),(side*116,ly,-8))).bounding_box()
  p0=np.mean(np.array(aa).reshape(2,3),axis=0) if False else None
  localbeam=capsule((side*116,ly,-8),(side*138,ly,-8),2.6)+capsule((side*138,ly,-8),(side*145,ly,4),2.6)
  adds.extend([pad,tilt(localbeam)])
  cuts.extend([tilt(cyl(1.7,12,(side*116,ly,-12))),tilt(hexhole(5.8,3,(side*116,ly,-10)))])
# Apply clearances to structural additions. Frozen contact pins are added afterwards.
body=union([body]+adds)-union(cuts)-union(list(keep.values()))-union(list(rad.values()))
# Mint tube bore clears shell above its internal flange, preserving an actual foot seat.
hout=htube();hclear=htube(delta=.3)
for side in [-1,1]:body=body-(hclear ^ box((90,100,200),(side*220,132,255.15)))
body=body+union(contacts)
# Cat underside land and concealed M3x20 screw; the cat sits directly on the shoulder.
catc=(194,53,199)
catland=cyl(8,19,(194,64,195))^outer
body=body+catland-cyl(1.7,28,(194,64,190))-cyl(5.9,20,(194,64,204))
# Recessed oval seats: a1.6mm back flange and0.3mm radial clearance for snap grilles.
for side in [-1,1]:
 ring=face(oval(60.5,65.5,3.7,(side*10,52,65.25))-oval(55.6,60.6,12,(side*10,52,65.25)),side)
 body=(body+ring)-face(oval(58.3,63.3,12,(side*10,52,71.0)),side)
 body=body-face(oval(55.6,60.6,24,(side*10,52,73.8)),side)
# Clear the complete frozen battery cartridge and lid, including their rounded corners.
body=body-rounded(236.6,120.6,56.4,18.3,(0,104,53.9))
body=body-union(list(keep.values()))+union(contacts)
body=body-face(cyl(15.4,30,(0,-29.5,65)),1)
for side in [-1,1]:
 body=body-box((6.8,12.8,10),(side*123.8,55,19.1))-box((3.2,12.8,8),(side*120.3,55,26))
# Narrow rear ventilation slots keep the middle back light; outer load paths remain solid.
for x in range(-80,81,10):body=body-rounded(7.0,106,100,3.4,(x,115,0)).rotate((90,0,0)).translate((0,160,0))
# Body split positions deliberately behind the mint saddle.
parts={
 'bean_left':body.trim_by_plane((-1,0,0),94.15),
 'bean_center':body.trim_by_plane((1,0,0),-93.85).trim_by_plane((-1,0,0),-93.85),
 'bean_right':body.trim_by_plane((1,0,0),94.15)}
# Two small cream paw inlays are AMS regions of the right shell, never loose glue-on toes.
paws=[]
for u,v in [(42,-25),(58,-9)]:
 paw=oval(4,3.4,10,(u,v,65.5))
 for du,dv in [(-4.2,4),(-1.5,5.7),(1.6,5.7),(4.2,4)]:paw=paw+oval(1.65,2,10,(u+du,v+dv,65.5))
 paws.append(face(paw,1))
cream=(union(paws)^parts['bean_right'])
parts['bean_right']=parts['bean_right']-cream
for n,a in parts.items():
 side=-1 if n.endswith('left') else (1 if n.endswith('right') else 0)
 rot=trimesh.transformations.rotation_matrix(np.deg2rad(-side*90),[0,1,0]) if side else None
 export(n,a,'plum',rot,group='right-bean' if side==1 else None)
export('paw_inlays',cream,'cream',trimesh.transformations.rotation_matrix(np.deg2rad(-90),[0,1,0]),group='right-bean')
# Frozen cartridge, bridge, lid and cap: rigid transforms only.
for n in ['battery_bay_left','battery_bay_right','battery_bridge','battery_spacer_6mm','battery_cable_bay_lid']:
 a=cqload(P/'Frozen'/f'{n}.brep').translate((0,22,26));export(n,a,'mint',trimesh.transformations.rotation_matrix(np.pi,[1,0,0]) if n.endswith('lid') else None)
# The original cap bore and insertion stops remain exact; only the outer grip grows.
cap=oldpart(cqload(P/'Frozen/cream_knob_cap.brep'),1)
grip=(cyl(19,6,(0,-29.5,68.4))-cyl(14.6,4.3,(0,-29.5,68.4)))
for th in np.linspace(0,2*np.pi,12,endpoint=False):grip=grip-cyl(1.1,6.2,(19*np.cos(th),-29.5+19*np.sin(th),68.3))
link=cyl(15,1.9,(0,-29.5,66.8))-cyl(12,2,(0,-29.5,66.7))
cap=cap+face(grip+link,1)
export('cream_knob_cap',cap,'cream',trimesh.transformations.rotation_matrix(np.deg2rad(115),[1,0,0]))

save('body-manufacturing')
(P/'Reports/body-joints.json').write_text(json.dumps({'seam_x':[-94,94],'gap_mm':.3,'M3x20_body_axes':joints,'speaker_rigid_rotation_X_deg':20,'bay_translation_mm':[0,22,26],'nominal_body_wall_mm':'1.2 / 1.6 face; explicit reinforcing lands and ribs','print_status':'mechanical candidate; physical fit and load testing required'},indent=2))
