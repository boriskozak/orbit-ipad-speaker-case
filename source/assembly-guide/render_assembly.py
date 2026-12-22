import bpy as b, json, math, os
from pathlib import Path
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
ROOT=Path(__file__).resolve().parent
P=ROOT/'Orbit-P08C-Sliced-Checkpoint'
OUT=ROOT/'visuals';OUT.mkdir(exist_ok=True)
COL={'pink':(.90,.52,.65,1),'red':(.58,.025,.12,1),'blue':(.045,.32,.74,1),'dark':(.065,.065,.08,1),'cream':(.95,.83,.60,1),'white':(.88,.89,.90,1),'steel':(.42,.47,.53,1),'green':(.06,.6,.35,1)}
all_labels={};objs=[];marks={}
def reset():
 global objs,marks
 b.ops.wm.read_factory_settings(use_empty=True);objs=[];marks={}
 s=b.context.scene;s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1500;s.render.resolution_y=900;s.render.resolution_percentage=100
 s.render.image_settings.file_format='PNG';s.render.film_transparent=True
 sh=s.display.shading;sh.light='STUDIO';sh.studiolight_rotate_z=.4;sh.color_type='OBJECT';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.curvature_ridge_factor=1.15;sh.curvature_valley_factor=1.0;sh.show_object_outline=True;sh.background_type='WORLD';sh.background_color=(1,1,1)
 s.view_settings.view_transform='Standard'
def imp(n,col,off=(0,0,0),source='Assembly-STL',center=None,marker=None):
 p=P/source/(n+'.stl')
 if n=='fit_knob_bore':p=ROOT/'R1/fit_knob_bore_R1.stl'
 if n=='ipad-latch-open':p=P/'Assembly-STL/ipad_swing_latch.stl'
 b.ops.wm.stl_import(filepath=str(p));o=b.context.object;o.name=n;o.color=COL[col]
 if n=='ipad-latch-open':
  T=Matrix.Translation((0,-2,85))@Matrix.Rotation(math.radians(65),4,'X');pivot=Vector((131.5,178.5,0))
  o.matrix_world=T@Matrix.Translation(pivot)@Matrix.Rotation(-math.pi/2,4,'Z')@Matrix.Translation(-pivot)@T.inverted()
 if center is not None:
  vs=[o.matrix_world@Vector(q) for q in o.bound_box];lo=Vector(tuple(min(v[i] for v in vs) for i in range(3)));hi=Vector(tuple(max(v[i] for v in vs) for i in range(3)))
  o.location+=Vector(center)-Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z))
 o.location+=Vector(off)
 for f in o.data.polygons:f.use_smooth=True
 objs.append(o)
 if marker is not None:marks[str(marker)]=o
 return o
def cyl(name,r,h,xyz,col='steel',vertices=40):
 b.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=r,depth=h,location=xyz);o=b.context.object;o.name=name;o.color=COL[col];objs.append(o);return o
def finish(name,direction=(1,-2,1.3),scale=1.10):
 if os.environ.get('ASSEMBLY_RENDER_ONLY') and name not in os.environ['ASSEMBLY_RENDER_ONLY'].split(','):return
 s=b.context.scene;b.context.view_layer.update()
 if name=='adjuster':s.render.resolution_x=900;s.render.resolution_y=1300
 pts=[o.matrix_world@Vector(q) for o in objs for q in o.bound_box]
 lo=Vector(tuple(min(v[i] for v in pts) for i in range(3)));hi=Vector(tuple(max(v[i] for v in pts) for i in range(3)));c=(lo+hi)/2
 b.ops.object.camera_add(location=c+Vector(direction).normalized()*2000);cam=b.context.object;cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.clip_end=10000;s.camera=cam
 inv=cam.rotation_euler.to_matrix().transposed();pp=[inv@(v-c) for v in pts]
 width=max(v.x for v in pp)-min(v.x for v in pp);height=max(v.y for v in pp)-min(v.y for v in pp)
 cam.data.ortho_scale=max(width,height*s.render.resolution_x/s.render.resolution_y)*scale
 s.render.filepath=str(OUT/(name+'.png'));b.ops.render.render(write_still=True)
 label={}
 for k,o in marks.items():
  pt=sum((o.matrix_world@Vector(q) for q in o.bound_box),Vector())/8
  q=world_to_camera_view(s,cam,pt);label[k]=[q.x,1-q.y]
 all_labels[name]=label
 previous=json.loads((OUT/'labels.json').read_text()) if (OUT/'labels.json').exists() else {}
 previous.update(all_labels);(OUT/'labels.json').write_text(json.dumps(previous,indent=2))

# Gauge inventory. Original printing orientations are preserved.
reset()
for i,d in enumerate([130,131,132]):imp('fit_ring_'+str(d),'dark',source='Parts',center=(-160+i*155,35,0),marker=i+1)
finish('test_rings',(0,-2,.8))
reset()
imp('fit_depth_height_120','dark',source='Parts',center=(-70,30,0),marker=4)
imp('fit_100mm_reference','dark',source='Parts',center=(65,60,0),marker=5)
imp('fit_knob_bore','dark',source='Parts',center=(40,10,0),marker=6)
imp('fit_pillow_mesh_swatch','dark',source='Parts',center=(90,-30,0),marker=7)
imp('fit_adjuster_bridge','dark',source='Parts',center=(0,-65,0),marker=8)
imp('fit_adjuster_foot','dark',source='Parts',center=(35,-65,0),marker=9)
finish('test_small',(0,-1,2.7))

# Actual cropped bridge and foot, with schematic off-the-shelf hardware exploded.
reset()
imp('fit_adjuster_foot','dark',source='Parts',center=(0,0,0),marker=4)
imp('fit_adjuster_bridge','dark',source='Parts',center=(0,0,22),marker=2)
nut=cyl('M3 nut',3.175,2.4,(12,-6,34),vertices=6);marks['3']=nut
shaft=cyl('M3x20 screw shaft',1.5,20,(0,0,49));head=cyl('M3 screw head',2.75,3,(0,0,60.5));marks['1']=head
foam=cyl('2mm foam disc',6.7,2,(0,0,-7),'cream');marks['5']=foam
finish('adjuster',(1,-2,1.05),1.16)

# Right-hand speaker section seen from the open inboard side.
reset()
imp('bean_right','red',marker=1)
imp('right-speaker-installed','white',(-85,0,6),source='Reference',marker=2)
for i in [1,2,3]:imp('right_base_shim_'+str(i),'pink',(0,0,8),marker=3 if i==1 else None)
for i in [1,2]:imp('right_clamp_foot_'+str(i),'pink',(0,0,45),marker=4 if i==1 else None)
imp('right-cable-clearance','green',source='Reference',marker=5)
finish('speaker_insertion',(-1.8,-1,1.4),1.15)

reset()
imp('bean_left','red',(-55,0,0),marker=1);imp('bean_center','red',marker=2);imp('bean_right','red',(55,0,0),marker=3);imp('paw_inlays','cream',(55,0,0))
finish('bean_join',(1,2,1.45))

# Blue battery cartridge. Spacer is shown beside the tray to emphasize optional use.
reset()
imp('battery_bay_left','blue',(-20,0,0),marker=1);imp('battery_bay_right','blue',(20,0,0),marker=2)
imp('V25-reference','steel',(0,22,45),source='Frozen/Reference',marker=3)
imp('battery_bridge','blue',(0,0,52),marker=4)
imp('battery_spacer_6mm','blue',(0,-95,0),marker=5)
imp('battery_cable_bay_lid','blue',(0,0,100),marker=6)
finish('battery',(1,-2,1.35))

reset()
for n in ['bean_left','bean_center','bean_right']:imp(n,'red')
for n in ['battery_bay_left','battery_bay_right','battery_cable_bay_lid']:imp(n,'blue',(0,0,100),marker=1 if n=='battery_cable_bay_lid' else None)
for side in ['left','right']:imp(side+'_battery_front_clip','pink',(0,-45,20),marker=2 if side=='left' else 3)
finish('cartridge_install',(1,-2,1.8))

reset()
imp('handle_left','pink',(-35,0,0),marker=1);imp('handle_crown','pink',(0,0,40),marker=2);imp('handle_right','pink',(35,0,0),marker=3)
imp('handle_sleeve_left','pink',(0,65,0),marker=4);imp('handle_sleeve_right','pink',(0,65,0),marker=5)
finish('handle',(0,2,.8))

reset()
imp('saddle_left','pink',(-20,0,0),marker=1);imp('saddle_right','pink',(20,0,0),marker=2)
imp('nameplate_cream','cream',(0,-50,0),marker=3);imp('nameplate_text','dark',(0,-50,0))
imp('ipad_swing_latch','pink',(20,-10,30),marker=4)
finish('holder',(1,-2,1.1))

reset()
imp('right_grille','red',marker=1)
N=Vector((0,-math.cos(math.radians(25)),math.sin(math.radians(25))))
imp('right_grille_mesh','red',N*48,marker=2)
for i in [1,2,3]:
 imp('right-grille-M3x6-'+str(i),'steel',N*75,source='Reference',marker=3 if i==1 else None)
 imp('right-grille-nut-'+str(i),'steel',-N*24,source='Reference',marker=4 if i==1 else None)
finish('grille',(1.8,-2,1.3),1.16)

reset()
for n in ['saddle_left','saddle_right']:imp(n,'pink')
imp('ipad-latch-open','pink',source='Reference',marker=1)
imp('ipad-installed','dark',(0,25.36,54.38),source='Reference',marker=2)
finish('ipad_removal',(1,-2,1.1))
print('Assembly illustrations complete',flush=True)
