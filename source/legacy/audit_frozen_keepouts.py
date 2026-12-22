"""Check every current case component against the unchanged frozen speaker proxies."""
from design import *
case=json.loads((P/'case-manifest.json').read_text())
parts={n:load(P/'Assembly-STL'/f'{n}.stl') for n in case}
rows=[]
for side,label in [(-1,'left'),(1,'right')]:
    k=load(P/'Reference'/f'{label}-keepout-installed.stl')
    pins=union([speaker(cyl(2,1.8,(x,y,6.9)),side) for x,y in [(-14,-2),(14,-2),(0,20)]])
    hits=[];intentional=[];residual=[]
    for n,a in parts.items():
        intentional_contact=n.startswith(label+'_base_shim_') or n.startswith(label+'_clamp_foot_') or (side==1 and n=='cream_knob_cap')
        if n.startswith('bean_'):a=a-pins
        v=(a^k).volume()
        if v>.5:
            (intentional if intentional_contact else hits).append({'part':n,'overlap_mm3':v})
        elif v>.001:residual.append({'part':n,'residual_under_threshold_mm3':v})
    assert not hits,(label,hits)
    rows.append({'side':label,'unexpected_structural_overlaps_over0_5mm3':hits,
        'intentional_contact_or_knob_parts':intentional,'numerical_residuals':residual,
        'status':'PASS against frozen proxy; actual speaker fit unverified'})
(P/'Reports/frozen-keepout-final.json').write_text(json.dumps(rows,indent=2))
print('FROZEN KEEPOUT PASS, every component checked, both speakers',flush=True)
