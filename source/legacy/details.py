from design import *
# Rounded, open-top saddle; front lips stand clear of the glass and retain only the bezel.
s=saddle();adds=[];cuts=[]
for side in [-1,1]:
 for ly in [25,115]:
  adds.append(tilt(rounded(30,12,4.5,3,(side*119,ly,-2.05))))
  cuts.extend([tilt(cyl(1.7,10,(side*116,ly,-7))),tilt(cyl(3.3,3.4,(side*116,ly,-2.8)))])
 # Short rounded retaining lips; screen edge remains clear.
 adds.append(tilt(rounded(6.5,86,4.2,2,(side*125.75,88,11.0))))
 # Side connector windows keep the rear guide intact.
 for ly in [15.5,160.5]+([88.05] if side==1 else []):cuts.append(tilt(box((20,25,17),(side*133,ly,9.5))))
adds.append(tilt(rounded(250,5,4.2,2,(0,-.5,11.0))))
# One upper-right swing latch, with a captive nut/nyloc and a hidden pivot.
adds.append(tilt(rounded(8,29,12.5,3,(131.5,167.5,4.25))))
adds.append(tilt(cyl(4.5,12.5,(131.5,178.5,-2))))
cuts.append(tilt(cyl(1.7,20,(131.5,178.5,-5))))
# Nameplate is inset, retained with two rear M3x8 screws in side-loaded standard nuts.
cuts.append(tilt(rounded(122.4,20.4,1.2,6.2,(0,-26,9))))
for x in [-46,46]:
 adds.append(tilt(cyl(7,6.7,(x,-26,.5))))
 cuts.extend([tilt(cyl(5.3,10,(x,-26,2.8))),tilt(cyl(1.7,6,(x,-26,-1)))])
s=union([s]+adds)-union(cuts)
# Reapply the insertion channel after adding the guide boss, but retain the raised lips.
s=s-tilt(box((252.8,400,8.6),(0,200,6.1)))
for side in [-1,1]:s=s-face(oval(60.8,65.8,4.7,(side*10,52,65.45)),side)
rot=trimesh.transformations.rotation_matrix(np.deg2rad(-65),[1,0,0])
for side,label in [(-1,'left'),(1,'right')]:export('saddle_'+label,s.trim_by_plane((side,0,0),.15),'mint',rot)
# Latch rotates clockwise90 degrees in the tablet plane to release the top edge.
lever=rounded(22,9,3.2,3,(125,178.5,12.4))+box((7,6,7.8),(119.5,178.5,6.9))
lever=lever-cyl(1.7,20,(131.5,178.5,-1))
export('ipad_swing_latch',tilt(lever),'mint',rot)
opened=lever.translate((-131.5,-178.5,0)).rotate((0,0,-90)).translate((131.5,178.5,0));tm(tilt(opened)).export(P/'Reference/ipad-latch-open.stl')
# Factory iPad envelope, also used for removal checks.
tablet=tilt(rounded(250.6,174.1,7.5,3.4,(0,88.05,5.75)));tm(tablet).export(P/'Reference/ipad-installed.stl')
# Nameplate base with hidden nut pockets and embossed text.
plate=rounded(122,20,2.4,6,(0,-26,9.8))
for x in [-46,46]:
 plate=plate+cyl(5,6,(x,-26,3))
 plate=plate-cyl(1.7,6.1,(x,-26,3))-hexhole(5.8,2.8,(x,-26,5))-box((12,6,2.8),(x-6,-26,6.4))
letters=cq.Workplane('XY').text('Cleo and Lila',9.5,.8,font='DejaVu Sans',kind='bold',combine=False).val().translate((0,-26,11))
rotname=trimesh.transformations.rotation_matrix(np.deg2rad(25),[1,0,0])
export('nameplate_cream',tilt(plate),'cream',rotname,group='nameplate');export('nameplate_text',tilt(mesh_cq(letters)),'dark',rotname,group='nameplate')
# Thin hollow cat with broad paws. One hidden screw, no stalk.
pivot=np.array([194,57,207.]);scale=1.14
def cat_scale(a):return a.translate(-pivot).scale((scale,scale,scale)).translate(pivot)
catouter=cat_scale(cat_preview().translate((0,4,10)))
inner=ell((18.15,12.15,15.15),(194,52,215))+ell((11.15,10.15,15),(194,56,201))
cat=catouter-cat_scale(inner.translate((0,4,10)))
skin=load(P/'Surface/S05-outer.stl')
# Paws conform to the bean and clear the removable grille/bezel rather than intersecting them.
cat=cat-skin-face(oval(60.8,65.8,4.5,(10,52,65.3)),1)-face(oval(58.3,63.3,3.2,(10,52,66.4)),1)
cat=cat+cyl(5.7,12.7,(194,64,204.3))+(capsule((194,64,211),(194,76,211),2)^catouter)
cat=cat-cyl(1.7,17,(194,64,201))-hexhole(5.8,3,(194,64,210))-box((12,6,3),(188,64,211.5))
eyes=[]
for x in [186,202]:
 pupil=cat_scale(ell((2.4,1.8,3.2),(x,41.5,226)));eye=cat_scale(ell((4.1,1.8,4.8),(x,42,226)))-pupil
 eyes.append(eye);cat=(cat-eye)+pupil
cat=cat+cat_scale(ell((1.8,1.1,1.3),(194,41.7,219.5)))
rotcat=trimesh.transformations.rotation_matrix(np.deg2rad(-90),[1,0,0])
export('cat_dark',cat,'dark',rotcat,group='cat');export('cat_eyes',union(eyes),'cream',rotcat,group='cat')
# Oval snap-in grilles. Aperture aligns with the unchanged51mm driver after rigid pitch.
for side,label in [(-1,'left'),(1,'right')]:
 gr=oval(58,63,2.4,(side*10,52,66.4))
 holes=[]
 for j,v in enumerate(np.arange(-57,58,5.6)):
  for u in np.arange(-53,54,5.6)+(j%2)*2.8:
   if (u/53.5)**2+(v/58.5)**2<1:holes.append(cyl(1.8,8,(u+side*10,v+52,62)))
 gr=gr-union(holes)-oval(53.5,58.5,.6,(side*10,52,65.5))
 for ang in ([120,0,240] if side<0 else [60,180,300]):
  th=np.deg2rad(ang);q=np.array([55.6*np.cos(th),60.6*np.sin(th)])
  radial=np.array([np.cos(th)/55.6,np.sin(th)/60.6]);radial/=np.linalg.norm(radial)
  # local X radial, Y tangent; stem relief remains inside the cut aperture.
  stem=box((1.2,6,10),(-.9,0,60.2))
  hook=M.hull_points(np.array([[-.3,-3,61.2],[-.3,3,61.2],[.65,-3,63.1],[.65,3,63.1],[-.3,-3,63.1],[-.3,3,63.1]],float))
  tab=(stem+hook).rotate((0,0,np.rad2deg(np.arctan2(radial[1],radial[0])))).translate((q[0]+side*10,q[1]+52,0))
  gr=gr+tab
 export(label+'_grille',face(gr,side),'plum',trimesh.transformations.rotation_matrix(np.deg2rad(115),[1,0,0]))
save('details')
