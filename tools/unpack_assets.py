"""Restore byte-identical STEP, reference meshes and K1C GCODE from .gz files."""
from pathlib import Path
import gzip,hashlib,json
root=Path(__file__).resolve().parents[1]
manifest=json.loads((root/'reports/packed-assets.json').read_text())
for row in manifest:
    src=root/row['path'];dest=src.with_suffix('')
    if not src.exists():
        print('Skipped optional archived asset:', src.relative_to(root)); continue
    data=gzip.decompress(src.read_bytes())
    assert hashlib.sha256(data).hexdigest()==row['uncompressed_sha256'],src
    if dest.exists():
        assert dest.read_bytes()==data, f'Refusing to overwrite different file: {dest}'
    else:
        dest.write_bytes(data)
    print(dest.relative_to(root))
# Three large native projects are split only for the upload transport limit.
for row in json.loads((root/'reports/split-projects.json').read_text()):
    data=b''.join((root/name).read_bytes() for name in row['chunks'])
    assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256'],row['path']
    dest=root/row['path']
    if dest.exists():
        assert dest.read_bytes()==data, f'Refusing to overwrite different file: {dest}'
    else:
        dest.write_bytes(data)
    print(dest.relative_to(root))
print('All available packed assets restored and verified. Geometry and toolpaths are unchanged.')
