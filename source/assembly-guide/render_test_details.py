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


reset()
imp("fit_knob_bore","dark",source="Parts",center=(0,0,0))
finish("knob_R1",(1,-2,2))
reset()
imp("fit_pillow_mesh_swatch","blue",source="Parts",center=(0,0,0))
finish("mesh_test",(1,-2,1))
