"""Verify exported native Bambu projects and their actual material assignments."""
from pathlib import Path
import json,zipfile,xml.etree.ElementTree as E,hashlib
P=Path(__file__).resolve().parent
allparts={}
for path in ['case-manifest.json','Reports/p08-gauge-manifest.json']:
    allparts.update(json.loads((P/path).read_text()))
slots={'mint':1,'plum':2,'dark':3,'cream':4};rows=[]
for source in sorted((P/'Plates').glob('*.3mf')):
    n=source.stem;out=P/'Sliced'/n;result=json.loads((out/'result.json').read_text())
    assert result['return_code']==0 and len(result['sliced_plates'])==1,n
    dest=out/(n+'.3mf')
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None,n
        project=json.loads(z.read('Metadata/project_settings.config'))
        assert project['printer_model']=='Bambu Lab P1S',n
        assert project['nozzle_diameter']==['0.6'],n
        plan=json.loads((P/'Slicer-Profiles/slice-plan.json').read_text())
        process=json.loads((P/'Slicer-Profiles'/plan[n]).read_text())
        assert float(project['layer_height'])==float(process['layer_height']),(n,project['layer_height'])
        if n in ['01-fit-first','12-dark-pillow-mesh']:assert str(project['enable_support']) in ['0','False','false'],(n,'mesh support must remain disabled')
        config=E.fromstring(z.read('Metadata/model_settings.config'));parts=[]
        for obj in config.findall('object'):
            default=int(obj.find("metadata[@key='extruder']").attrib['value'])
            for part in obj.findall('part'):
                name=part.find("metadata[@key='name']").attrib['value']
                md=part.find("metadata[@key='extruder']")
                actual=int(md.attrib['value']) if md is not None else default
                assert actual==slots[allparts[name]['color']],(n,name,actual)
                parts.append({'part':name,'filament_slot':actual})
        gcode=z.read('Metadata/plate_1.gcode')
        assert len(gcode)>10000
    q=result['sliced_plates'][0]
    rows.append({'plate':n,'native_zip_crc_ok':True,'printer':'Bambu Lab P1S','nozzle_mm':.6,
        'layer_mm':float(project['layer_height']),'parts':parts,'gcode_bytes':len(gcode),'warning':q['warning_message'],
        'source_geometry_3mf_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
        'native_3mf_sha256':hashlib.sha256(dest.read_bytes()).hexdigest()})
assert len(rows)==14
names=[p['part'] for r in rows for p in r['parts']]
assert sorted(names)==sorted(allparts),(set(names)^set(allparts))
(P/'Reports/native-bambu-audit.json').write_text(json.dumps(rows,indent=2))
print('NATIVE AUDIT',len(rows),'plates',len(names),'material parts; warnings',sum(bool(r['warning']) for r in rows),flush=True)
