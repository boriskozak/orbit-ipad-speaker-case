from mesh_common import *
import cadquery as cq
D=P/'STEP';D.mkdir(exist_ok=True)
def faceted_step(name,m):
 t=tm(m.simplify(.08));lines=[];i=0
 def e(s):
  nonlocal i;i+=1;lines.append(f'#{i}={s};');return i
 lu=e('(LENGTH_UNIT() NAMED_UNIT(*) SI_UNIT(.MILLI.,.METRE.))');pa=e('(NAMED_UNIT(*) PLANE_ANGLE_UNIT() SI_UNIT($,.RADIAN.))');sa=e('(NAMED_UNIT(*) SI_UNIT($,.STERADIAN.) SOLID_ANGLE_UNIT())')
 un=e(f"UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-06),#{lu},'distance_accuracy_value','')")
 ctx=e(f"(GEOMETRIC_REPRESENTATION_CONTEXT(3) GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT((#{un})) GLOBAL_UNIT_ASSIGNED_CONTEXT((#{lu},#{pa},#{sa})) REPRESENTATION_CONTEXT('',''))")
 ac=e("APPLICATION_CONTEXT('automotive_design')");e(f"APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,#{ac})")
 pc=e(f"PRODUCT_CONTEXT('',#{ac},'mechanical')");prod=e(f"PRODUCT('{name}','{name}','Faceted mesh CAD; source script controls geometry',(#{pc}))");pf=e(f"PRODUCT_DEFINITION_FORMATION('','',#{prod})");dc=e(f"PRODUCT_DEFINITION_CONTEXT('part definition',#{ac},'design')");pd=e(f"PRODUCT_DEFINITION('design','',#{pf},#{dc})");ps=e(f"PRODUCT_DEFINITION_SHAPE('','',#{pd})")
 pts=[e("CARTESIAN_POINT('',("+','.join(f'{float(q):.7f}' for q in v)+'))') for v in t.vertices];faces=[]
 for f in t.faces:
  loop=e("POLY_LOOP('',("+','.join('#'+str(pts[j]) for j in f)+'))');bound=e(f"FACE_OUTER_BOUND('',#{loop},.T.)")
  vv=t.vertices[f];u=vv[1]-vv[0];u/=np.linalg.norm(u);n=np.cross(vv[1]-vv[0],vv[2]-vv[0]);n/=np.linalg.norm(n)
  direction=lambda v:e("DIRECTION('',("+','.join(f'{float(q):.9f}' for q in v)+'))')
  nd=direction(n);ud=direction(u);ax=e(f"AXIS2_PLACEMENT_3D('',#{pts[f[0]]},#{nd},#{ud})");pl=e(f"PLANE('',#{ax})")
  faces.append(e(f"FACE_SURFACE('',(#{bound}),#{pl},.T.)"))
 # Each disconnected material island needs its own closed shell in STEP.
 import networkx as nx
 graph=nx.Graph();graph.add_nodes_from(range(len(t.faces)));graph.add_edges_from(t.face_adjacency)
 breps=[];shells=[]
 for ci,component in enumerate(nx.connected_components(graph)):
  indices=sorted(component);patch=t.submesh([indices],append=True)
  shell=e("CLOSED_SHELL('',("+','.join('#'+str(faces[q]) for q in indices)+'))');shells.append((shell,patch))
 positives=[(q,m) for q,m in shells if m.volume>0];voids={q:[] for q,m in positives}
 for q,m in shells:
  if m.volume>=0:continue
  enclosing=[(o,om) for o,om in positives if np.all(m.bounds[0]>=om.bounds[0]-1e-4) and np.all(m.bounds[1]<=om.bounds[1]+1e-4)]
  assert enclosing,('uncontained STEP void',name)
  outer_id=min(enclosing,key=lambda item:np.prod(item[1].extents))[0]
  voids[outer_id].append(e(f"ORIENTED_CLOSED_SHELL('',*,#{q},.T.)"))
 for ci,(q,m) in enumerate(positives):
  if voids[q]:breps.append(e(f"BREP_WITH_VOIDS('{name}_{ci}',#{q},("+','.join('#'+str(v) for v in voids[q])+'))'))
  else:breps.append(e(f"FACETED_BREP('{name}_{ci}',#{q})"))
 rep=e("ADVANCED_BREP_SHAPE_REPRESENTATION('',("+','.join('#'+str(q) for q in breps)+f'),#{ctx})');e(f'SHAPE_DEFINITION_REPRESENTATION(#{ps},#{rep})')
 dest=D/f'{name}-faceted.step';dest.write_text("ISO-10303-21;\nHEADER;\nFILE_DESCRIPTION(('Orbit P07 mesh-defined CAD checkpoint'),'2;1');\nFILE_NAME('"+dest.name+"','2026-12-21T00:00:00',('Boris Kozak'),('Orbit'),'P07 Python','P07','');\nFILE_SCHEMA(('AUTOMOTIVE_DESIGN'));\nENDSEC;\nDATA;\n"+'\n'.join(lines)+'\nENDSEC;\nEND-ISO-10303-21;\n')
 # Independent OCCT STEP import check. This is faceted geometry, not smooth analytic surfaces.
 s=cq.importers.importStep(str(dest)).val();b=s.BoundingBox();print('STEP',name,'faces',len(s.Faces()),'valid',s.isValid(),'volume',s.Volume(),flush=True)
 assert s.isValid() and abs(s.Volume()-t.volume)/t.volume<.003,(name,'STEP volume mismatch',s.Volume(),t.volume)
 return {'name':name,'facets':len(t.faces),'occt_valid':s.isValid(),'volume_cm3':s.Volume()/1000,'source_simplified_volume_cm3':t.volume/1000,'format':'Planar faceted BRep, voids retained;0.08mm local simplification tolerance'}
if __name__=='__main__':
 import sys
 names=sys.argv[1:] or list(json.loads((P/'case-manifest.json').read_text()))+list(json.loads((P/'Reports/joint-coupons.json').read_text()))
 results=json.loads((P/'Reports/step-checks.json').read_text()) if (P/'Reports/step-checks.json').exists() else []
 results=[r for r in results if r['name'] not in names]
 for n in names:
  results.append(faceted_step(n,load(P/'Assembly-STL'/f'{n}.stl')))
  (P/'Reports/step-checks.json').write_text(json.dumps(results,indent=2))
