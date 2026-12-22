"""Read-only sensitivity check. Does not alter the approved case or frozen proxies."""
from design import *
case=json.loads((P/'case-manifest.json').read_text())
parts={n:load(P/'Assembly-STL'/f'{n}.stl').simplify(.03) for n in case}
nom=cqload(P/'Frozen/Reference/speaker-body.brep');t=tm(nom);bb=t.bounds
anchor=np.array([0,(bb[0,1]+bb[1,1])/2,bb[0,2]])
scale=np.array([130,120,120])/t.extents
large=nom.translate(-anchor).scale(scale).translate(anchor)
out={'type':'diagnostic only; a scaled rounded surrogate is not a measurement of the full surface','nominal_WDH_mm':t.extents.tolist(),'measured_WDH_mm':[130,120,120],'scale_anchor_mm':anchor.tolist(),'case_files_modified':False,'tests':[]}
for side,label in [(-1,'left'),(1,'right')]:
 for name,local in [('nominal',nom),('measured-envelope-rounded-surrogate',large)]:
  installed=speaker(local,side);b=tm(installed).bounds;hits=[]
  for n,a in parts.items():
   ab=tm(a).bounds
   if np.any(np.minimum(b[1],ab[1])-np.maximum(b[0],ab[0])<.001):continue
   v=(installed^a).volume()
   if v>.5:hits.append({'part':n,'overlap_mm3':v})
  out['tests'].append({'side':label,'shape':name,'overlaps':hits})
  print(label,name,hits,flush=True)
(P/'Reports/measured-envelope-diagnostic.json').write_text(json.dumps(out,indent=2))
