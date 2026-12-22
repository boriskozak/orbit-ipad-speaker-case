"""Render current exported production-candidate meshes, without imaginary cosmetic surfaces."""
import bpy as b,json,math,os
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
b.ops.wm.read_factory_settings(use_empty=True);s=b.context.scene;s.render.engine='CYCLES';s.cycles.samples=int(os.environ.get('ORBIT_RENDER_SAMPLES','64'));s.cycles.use_denoising=False
s.render.resolution_x=1600;s.render.resolution_y=1040;s.render.resolution_percentage=100
s.world=b.data.worlds.new('Studio');s.world.color=(.5,.5,.5);s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
def mat(n,c,rough=.48):
 m=b.data.materials.new(n);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=tuple(v**2.2 for v in c)+(1,);p.inputs['Roughness'].default_value=rough;return m
colors={'mint':(.60,.82,.70),'plum':(.49,.17,.34),'dark':(.075,.065,.085),'cream':(.96,.87,.70)}
mats={k:mat(k,v) for k,v in colors.items()};metal=mat('steel',(.36,.37,.39),.3);glass=mat('iPad glass',(.035,.04,.05),.18)
def imported(path,m):
 b.ops.wm.stl_import(filepath=str(path));o=b.context.object;o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 o.data.set_sharp_from_angle(angle=.65)
 return o
manifest=json.loads((P/'case-manifest.json').read_text())
for n,d in manifest.items():imported(P/'Assembly-STL'/f'{n}.stl',mats[d['color']])
for f in (P/'Reference').glob('*-grille-M3x6-*.stl'):imported(f,mats['dark'])
# Accurate tablet reference envelope. Its display is a procedural illustration, not printed geometry.
imported(P/'Reference/ipad-installed.stl',glass)
def tp(x,y,z):
 a=math.radians(65);return Vector((x,-2+math.cos(a)*y-math.sin(a)*z,85+math.sin(a)*y+math.cos(a)*z))
def panel(name,size,loc,m):
 b.ops.mesh.primitive_cube_add(size=1,location=tp(*loc));o=b.context.object;o.name=name;o.dimensions=size;o.rotation_euler[0]=math.radians(65);b.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m);return o
display=mat('illustrative tablet display',(.42,.51,.65),.3)
nodes=display.node_tree.nodes;links=display.node_tree.links;p=nodes.get('Principled BSDF');tex=nodes.new('ShaderNodeTexCoord');sep=nodes.new('ShaderNodeSeparateXYZ');links.new(tex.outputs['Generated'],sep.inputs[0]);r=nodes.new('ShaderNodeValToRGB');links.new(sep.outputs['Y'],r.inputs[0]);r.color_ramp.elements.remove(r.color_ramp.elements[1]);palette=[(0,(.09,.18,.27,1)),(.28,(.27,.38,.5,1)),(.52,(.82,.5,.38,1)),(.7,(.63,.34,.5,1)),(1,(.23,.27,.48,1))]
for i,(q,col) in enumerate(palette):
 e=r.color_ramp.elements[0] if i==0 else r.color_ramp.elements.new(q);e.position=q;e.color=col
links.new(r.outputs['Color'],p.inputs['Base Color']);links.new(r.outputs['Color'],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=.3
panel('screen reference',(207.3,155.4,.08),(0,88.05,9.54),display)
def rod(a,c,r,m):
 a,c=Vector(a),Vector(c);d=c-a;b.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=d.length,location=(a+c)/2);o=b.context.object;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();o.data.materials.append(m)
normal=Vector((0,-math.sin(math.radians(65)),math.cos(math.radians(65))))
q=tp(115.5,88.05,9.6);rod(q,q+normal*.15,4.6,metal);rod(q+normal*.16,q+normal*.2,4,glass)
# Hardware behind the actual perforations. The frozen nominal shapes remain visibly labelled references.
factory=mat('reference factory white',(.89,.89,.86));gold=mat('reference driver',(.63,.48,.27),.3)
A=math.radians(25);N=Vector((0,-math.cos(A),math.sin(A)));V=Vector((0,math.sin(A),math.cos(A)))
for side,label in [(-1,'left'),(1,'right')]:
 imported(P/'Reference'/f'{label}-speaker-installed.stl',factory)
 # The enlarged shaped proxy has its front plane atN42.61 near the driver.
 # Driver center remains a named interface assumption, not a measured coordinate.
 driver_n=43.0 if (P/'parameters-P08.json').exists() else 39
 q=Vector((side*181,66.484,84.871))+V*20+N*driver_n
 rod(q,q+N*.5,34,mats['dark']);rod(q+N*.6,q+N,25.5,gold)
b.ops.mesh.primitive_plane_add(size=3000,location=(0,0,-.06));b.context.object.data.materials.append(mat('floor',(.90,.88,.84)))
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
for pos,power,size in [((-350,-400,650),2600000,500),((450,-50,500),1800000,450),((0,500,600),2200000,430)]:
 b.ops.object.light_add(type='AREA',location=pos);o=b.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;aim(o,(0,75,145))
b.ops.object.camera_add();cam=b.context.object;cam.data.type='ORTHO';cam.data.clip_end=4000;s.camera=cam
for name,pos,scale in [('Front',(0,-1100,149),640),('Three-quarter',(530,-1100,510),660)]:
 if name not in os.environ.get('ORBIT_RENDER_VIEWS','Front,Three-quarter').split(','):continue
 cam.location=pos;aim(cam,(0,75,149));cam.data.ortho_scale=scale;s.render.filepath=str(P/'Renders'/f'{os.environ.get("ORBIT_RENDER_PREFIX","Orbit-P07H")}-{name}.png');b.ops.render.render(write_still=True)
