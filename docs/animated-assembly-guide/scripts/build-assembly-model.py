"""Convert source assembly STLs to a web-viewable scene; no print geometry edits."""
from pathlib import Path
import json, sys, trimesh, numpy as np
root=Path(sys.argv[1]); out=Path(__file__).resolve().parents[1]/'guide'
scene=trimesh.Scene(); manifest={}
def add(path,name,color,kind='printed',translation=None,transform=None):
    mesh=trimesh.load_mesh(path,process=True)
    if transform is not None: mesh.apply_transform(transform)
    if translation is not None: mesh.apply_translation(translation)
    bounds=mesh.bounds.copy(); center=mesh.bounds.mean(axis=0)
    mesh.apply_translation(-center)
    mesh.visual=trimesh.visual.ColorVisuals(mesh=mesh)
    scene.add_geometry(mesh,node_name=name,geom_name=name,transform=trimesh.transformations.translation_matrix(center))
    manifest[name]={'name':name,'color':color,'kind':kind,'bounds':bounds.round(3).tolist(),'faces':len(mesh.faces)}
for path in sorted((root/'unpacked'/'Assembly-STL').glob('*.stl')):
    n=path.stem
    if n.startswith('fit_'):continue
    color='#e7abc2'
    if n.startswith(('bean','left_grille','right_grille')) or n=='paw_inlays':color='#b72c59'
    if n.startswith(('battery','handle_sleeve')):color='#3075df'
    if n in ['nameplate_cream','cream_knob_cap','cat_eyes']:color='#f0dfb9'
    if n in ['nameplate_text','cat_dark']:color='#2a2730'
    add(path,n,color)
for n in ['left-speaker-installed','right-speaker-installed','ipad-installed']:
    add(root/'unpacked'/'Reference'/(n+'.stl'),n,'#c2c9d2' if 'speaker' in n else '#202c3c','reference')
add(root/'unpacked'/'Frozen'/'Reference'/'V25-reference.stl','battery-reference','#84919c','reference',translation=[0,22,26])
for path in sorted((root/'unpacked'/'Reference').glob('*-grille-*.stl')):
    add(path,path.stem,'#8d919c','hardware')
for path in sorted((root/'unpacked'/'Reference').glob('*_clamp_foot_*-installed.stl')):
    add(path,path.stem,'#8d919c','hardware')
# P15 reference meshes use the source plate's pre-arrangement coordinates.
# Rigid registration against matching source paw triangles: max residual 0.000015 mm.
paw_transform=trimesh.transformations.rotation_matrix(np.radians(65),[1,0,0])
paw_transform[:3,3]=[94.1499994375,57.2165374146,227.6072147080]
for path in sorted((root/'paws'/'Orbit-Cream-Paw-Overlays'/'Reference').glob('*-assembled.stl')):
    add(path,'overlay-'+path.stem.replace('-assembled',''),'#f0dfb9',transform=paw_transform)
out.mkdir(exist_ok=True,parents=True)
(out/'orbit-assembly.glb').write_bytes(scene.export(file_type='glb',include_normals=True))
(out/'model-parts.json').write_text(json.dumps(manifest,indent=2))
(out/'model-parts.js').write_text('export default '+json.dumps(manifest,indent=2)+';\n')
production=trimesh.util.concatenate([g for g in scene.dump()])
print(json.dumps({'nodes':len(manifest),'triangles':sum(p['faces'] for p in manifest.values()),'glb_bytes':(out/'orbit-assembly.glb').stat().st_size,'bounds':production.bounds.round(2).tolist()}))
