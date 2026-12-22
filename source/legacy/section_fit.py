"""Exact mesh sections through the measured-envelope candidate; no image generation."""
from design import *
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.path import Path as PlotPath
from matplotlib.patches import PathPatch,Patch
case=json.loads((P/'case-manifest.json').read_text())
names=['bean_right','bean_center','right_battery_front_clip','right_clamp_foot_1','right_clamp_foot_2','right_base_shim_1','right_base_shim_2','right_base_shim_3','battery_bay_right','battery_cable_bay_lid','cream_knob_cap']
if 'right_grille_mesh' in case:names+=['right_grille','right_grille_mesh']
parts={n:load(P/'Assembly-STL'/f'{n}.stl') for n in names}
parts['speaker']=load(P/'Reference/right-speaker-installed.stl')
parts['margin']=load(P/'Reference/right-keepout-installed.stl')
parts['cables']=load(P/'Reference/right-cable-clearance.stl')
for i in [1,2]:parts['screw_'+str(i)]=load(P/'Reference'/f'right_clamp_foot_{i}-M3x20-installed.stl')
for i in [1,2]:parts['nut_'+str(i)]=load(P/'Reference'/f'right_clamp_foot_{i}-nut-installed.stl')
def local(a):return a.translate((-181,-85,-34)).rotate((-20,0,0)).translate((0,0,12))
def section(a,kind,station):
 a=local(a)
 if kind=='width':a=a.rotate((-90,0,0));h=-station
 else:a=a.transform(np.array([[0,1,0,0],[0,0,1,0],[1,0,0,0]],float));h=station
 return a.slice(h).to_polygons()
def draw(ax,polys,color,alpha=1,zorder=2,lw=.7):
 verts=[];codes=[]
 for p in polys:
  q=np.array(p).copy();q[:,1]-=12
  verts.extend([*q,q[0]]);codes.extend([PlotPath.MOVETO]+[PlotPath.LINETO]*(len(q)-1)+[PlotPath.CLOSEPOLY])
 if verts:ax.add_patch(PathPatch(PlotPath(np.array(verts),codes),facecolor=color,edgecolor=color,alpha=alpha,lw=lw,zorder=zorder))
fig,axes=plt.subplots(1,3,figsize=(17.4,8),constrained_layout=True)
for ax,(kind,station,title) in zip(axes,[('width',0,'Width section: speaker center'),('width',35,'Width section: fixed clamp axes'),('depth',0,'Depth section: knob and cable exit')]):
 for n in ['margin','speaker',*names,'cables','screw_1','screw_2','nut_1','nut_2']:
  c='#b8ddd7' if n=='margin' else ('#6c8ebc' if n=='speaker' else ('#8c406b' if n.startswith('bean_') else ('#e2cba5' if n=='cream_knob_cap' else ('#2171b5' if n=='cables' else ('#444444' if n.startswith('screw_') else '#3d9c7a')))))
  draw(ax,section(parts[n],kind,station),c,.4 if n in ['margin','cables'] else .95,zorder=1 if n=='margin' else 2)
 ax.set_title(title,fontsize=13,pad=13);ax.set_aspect('equal');ax.set_ylim(-22,170);ax.set_xlim((-94,94) if kind=='width' else (-105,120));ax.grid(alpha=.18)
 ax.axhline(0,color='#888888',ls='--',lw=.7);ax.set_xlabel('Left / right from speaker center (mm)' if kind=='width' else 'Front / rear from speaker datum (mm)');ax.set_ylabel('Height above speaker base (mm)')
 if kind=='width' and station==0:
  ax.annotate('',xy=(-65,-10),xytext=(65,-10),arrowprops={'arrowstyle':'<->','color':'#23395b'});ax.text(0,-17,'130 mm body width',ha='center',fontsize=11)
 if kind=='depth':
  sp=tm(local(parts['speaker']));lo,hi=sp.bounds[:,1]
  ax.annotate('',xy=(lo,-10),xytext=(hi,-10),arrowprops={'arrowstyle':'<->','color':'#23395b'});ax.text((lo+hi)/2,-17,'120 mm body depth',ha='center',fontsize=11)
fig.suptitle('P08C — measured speaker, bridge-nut adjusters and pillow grille sections',fontsize=18)
fig.legend(handles=[Patch(color='#8c406b',label='Unchanged plum body / mounts'),Patch(color='#6c8ebc',label='130 × 120 × 120 mm shaped proxy'),Patch(color='#b8ddd7',label='5 mm clearance zone'),Patch(color='#3d9c7a',label='Battery / adjustable feet'),Patch(color='#e2cba5',label='Knob cap'),Patch(color='#2171b5',label='Assumed cable route')],loc='outside lower center',ncol=3,fontsize=11)
prefix=os.environ.get('ORBIT_SECTION_PREFIX','Orbit-P08C')
fig.savefig(P/'Renders'/f'{prefix}-Speaker-Sections.png',dpi=160)
fig.savefig(P/'Renders'/f'{prefix}-Speaker-Sections.pdf')
print('SECTION VIEWS SAVED',flush=True)
