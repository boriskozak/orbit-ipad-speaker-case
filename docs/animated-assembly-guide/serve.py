#!/usr/bin/env python3
"""Restore the exact model and serve the guide locally. Python 3, no packages."""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
import argparse, gzip, hashlib, json

ROOT = Path(__file__).resolve().parent

def restore_model():
    manifest = json.loads((ROOT / 'guide/model-archive.json').read_text())
    model = ROOT / 'guide/orbit-assembly.glb'
    expected = manifest['decompressed_sha256']
    if model.exists():
        if hashlib.sha256(model.read_bytes()).hexdigest() != expected:
            raise SystemExit('Existing model differs. Preserve it and move it aside before restoring.')
        return model
    chunks = []
    for part in manifest['parts']:
        data = (ROOT / 'guide' / part['name']).read_bytes()
        if hashlib.sha256(data).hexdigest() != part['sha256']:
            raise SystemExit('Archive checksum failed: ' + part['name'])
        chunks.append(data)
    data = gzip.decompress(b''.join(chunks))
    if hashlib.sha256(data).hexdigest() != expected:
        raise SystemExit('Restored model checksum failed.')
    temporary = model.with_suffix('.glb.tmp')
    temporary.write_bytes(data)
    temporary.replace(model)
    return model

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8000)
    parser.add_argument('--prepare-only', action='store_true')
    args = parser.parse_args()
    restore_model()
    if args.prepare_only:
        print('Model restored and checksum verified.')
        return
    server = ThreadingHTTPServer(('127.0.0.1', args.port), partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
    print(f'Open http://127.0.0.1:{args.port}/ — Ctrl+C to stop.', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

if __name__ == '__main__':
    main()
