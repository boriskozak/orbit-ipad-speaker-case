from design import *
tag="S05"
outer=load(P/'Surface'/'S05-outer.stl');inner=load(P/'Surface'/'S05-inner.stl')
keep=[];ports=[]
for side,label in [(-1,'left'),(1,'right')]:
 k=speaker(cqload(P/'Frozen/Reference'/f'{label}-keepout.brep'),side);keep.append(k)
 tm(k).export(P/'Reference'/f'{label}-keepout-installed.stl')
 body=speaker(cqload(P/'Frozen/Reference/speaker-body.brep'),side);tm(body).export(P/'Reference'/f'{label}-speaker-installed.stl')
 ports.append(speaker(cqload(P/'Frozen/Reference/radiator-access.brep'),side))
 ports.append(speaker(rounded(32,22,80,5,(0,49,14)).rotate((90,0,0)),side)) if False else None
 ports.append(speaker(box((32,100,26),(0,72,17)),side))
 ports.append(face(oval(53.6,57.6,40,(side*10,47,66.7)),side))
# Open entire centre access behind inset saddle, preventing duplicate front skin.
opening=tilt(rounded(269.6,225.6,23.8,27.3,(0,71,-2.6)))
ports.append(opening)
ports.append(tilt(rounded(253,175,120,8,(0,88.05,-8))))
# The unchanged battery cartridge is the floor within this hidden underside opening.
ports.append(rounded(232,116,45,16,(0,104,4)))
# Rear charging access to the cartridge's original opening.
ports.append(box((60,60,24),(0,178,50)))
# Tight front cap hole; preserve wider hidden knob halo.
ports.append(face(cyl(15.4,80,(0,-29.5,50)),1))
shell=outer-inner-union(ports)-union(keep)

# Built-in plum lips seat the oval grilles against the curved outer shell.
for side in [-1,1]:
 bezel=face(oval(58.5,62.5,2.8,(side*10,47,65.6))-oval(53.6,57.6,10,(side*10,47,65.6)),side)
 shell=shell+bezel
tm(shell).export(P/'Surface'/f'{tag}-shell.stl')
items={'bean':('plum',shell),'mint_saddle':('mint',saddle()),'mint_handle':('mint',htube()-htube(True)),'cat':('dark',cat_preview())}
for side,label in [(-1,'left'),(1,'right')]:
 gr=oval(56,60,2.4,(side*10,47,66.0))
 holes=[]
 for j,v in enumerate(np.arange(-54,55,5.6)):
  for u in np.arange(-51,52,5.6)+(j%2)*2.8:
   if (u/51.5)**2+(v/55.5)**2<1:holes.append(cyl(1.8,8,(u+side*10,v+47,62)))
 gr=face(gr-union(holes),side)
 items[f'grille_{label}']=('dark',gr)
cap=oldpart(cqload(P/'Frozen/cream_knob_cap.brep'),1);items['knob']=('cream',cap)
plate=tilt(rounded(108,17,2.4,6,(0,-26,9.8)));items['nameplate']=('cream',plate)
letters=cq.Workplane('XY').text('Cleo and Lila',8,0.65,font='DejaVu Sans',kind='bold',combine=False).val().translate((0,-26,11))
items['name_text']=('dark',tilt(mesh_cq(letters)))
cat=cat_preview();eyes=[]
for x in [186,202]:
 pupil=ell((2.4,1.8,3.2),(x,37.5,216))
 eye=ell((4.1,1.8,4.8),(x,38,216))-pupil
 eyes.append(eye);cat=(cat-eye)+pupil
items['cat']=('dark',cat);items['eyes']=('cream',union(eyes))
for n,(c,a) in items.items():tm(a).export(P/'Surface'/f'{tag}-{n}.stl')
(P/'Surface'/f'{tag}-items.json').write_text(json.dumps({n:c for n,(c,a) in items.items()},indent=2))
(P/'Surface'/f'{tag}-notes.json').write_text(json.dumps({'stage':'rough surface, not print release','speaker_rigid_pitch_deg':20,'driver_installed_up_angle_deg':25,'speaker_shift_x_mm':19,'speaker_raise_mm':14,'nominal_body_wall_mm':'1.2 broad skin / 1.6 front; reinforced at load paths','speaker_keepout_boolean_intrusion_mm3':[(shell^k).volume() for k in keep],'body_skin_PLA_g':shell.volume()*.00124,'body_extents_mm':list(tm(shell).extents),'bounds':tm(shell).bounds.tolist(),'main_body_splits_x_mm':[-94,94],'frozen_fit_geometry':'rigid transforms only; gauges unchanged'},indent=2))
print('ROUGH SHELL',shell.volume()*.00124,'g; components',len(shell.decompose()),flush=True)
