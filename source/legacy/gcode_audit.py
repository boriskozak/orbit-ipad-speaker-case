"""Read-only extrusion accounting of official Bambu G-code, never modify G-code."""
from pathlib import Path
import json,zipfile,re,math,collections
P=Path(__file__).resolve().parent
WORDS=re.compile(r'([A-Z])([-+]?\d*\.?\d+)')
WASTE={'Custom','Brim','Skirt','Support','Support interface','Support transition','Prime tower','Flush'}
def audit(path):
    with zipfile.ZipFile(path) as z:
        names=[n for n in z.namelist() if re.fullmatch(r'Metadata/plate_\d+\.gcode',n)]
        assert len(names)==1
        code=z.read(names[0]).decode()
    grams=collections.defaultdict(float);relative=False;last_e=0;debt=0;feature='Custom';flush=False
    factor=math.pi*(1.75/2)**2*1.24/1000
    for line in code.splitlines():
        if line.startswith('; FEATURE: '):feature=line[11:].strip()
        if 'FLUSH_START' in line:flush=True
        if 'FLUSH_END' in line:flush=False
        line=line.split(';',1)[0].strip()
        if not line:continue
        cmd=line.split()[0];w={k:float(v) for k,v in WORDS.findall(line)}
        if cmd=='M83':relative=True
        elif cmd=='M82':relative=False
        elif cmd=='G92' and 'E' in w:last_e=w['E']
        elif cmd in ['G0','G1','G2','G3'] and 'E' in w:
            de=w['E'] if relative else w['E']-last_e
            last_e=w['E'] if not relative else last_e+de
            if de<0:debt-=de;continue
            paid=min(debt,de);debt-=paid;fresh=de-paid
            if 'X' in w or 'Y' in w:grams['Flush' if flush else feature]+=fresh*factor
    return dict(grams)
def collect(root=None):
    root=root or P/'Sliced';rows=[]
    for f in sorted(root.glob('*/result.json')):
        j=json.loads(f.read_text());n=f.parent.name
        if not j.get('sliced_plates') or n=='smoke':continue
        q=j['sliced_plates'][0];g=f.parent/(n+'.3mf')
        a=audit(g);total=sum(x['total_used_g'] for x in q['filaments'])
        rows.append({'plate':n,'seconds':q['total_predication'],'native_filament_g':total,
            'native_main_g':sum(x['main_used_g'] for x in q['filaments']),
            'model_extrusion_g':sum(v for k,v in a.items() if k not in WASTE),
            'feature_grams':a,'extrusion_accounting_delta_g':sum(a.values())-total,
            'main_extrusion_accounting_delta_g':sum(a.values())-sum(x['main_used_g'] for x in q['filaments']),
            'native_flush_g':total-sum(x['main_used_g'] for x in q['filaments']),
            'filament_changes':q['filament_change_times'],'warning':q.get('warning_message',''),
            'return_code':j['return_code']})
    return rows
if __name__=='__main__':
    rows=collect();(P/'Reports/gcode-feature-audit.json').write_text(json.dumps(rows,indent=2))
    for r in rows:print(r['plate'],round(r['seconds']/3600,2),round(r['native_filament_g'],2),round(r['model_extrusion_g'],2),'delta',round(r['extrusion_accounting_delta_g'],3),flush=True)
