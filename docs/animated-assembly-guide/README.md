# Orbit animated assembly guide

**[Open the live animated guide](https://orbit-print-room-boris.bkozak.chatgpt.site/assembly)**

Rotate and explode the actual assembly meshes, play placement animations, identify parts and their print plates, and follow 14 checkable steps from cleanup through final audio checks. Each step includes its hardware, source diagram and relevant PDF page. The wiring diagram shows the three cable connections.

The guide reflects the current build: raspberry shell and grilles, pale pink handle and holder, blue K09 hidden connectors/bridge, K02R2 right handle, P10R2 battery lid, and separate cream P15 paw caps. It includes the original 14-page R1 PDF with clear notes where current instructions supersede it.

**Motion is illustrative, not a collision-checked insertion path or proof of physical fit.** Follow the physical fit checks and stop conditions. Printed geometry and printer files are unchanged.

## Run locally

Download and extract the repository, then run from the repository root:

```sh
python docs/animated-assembly-guide/serve.py
```

Open **http://127.0.0.1:8000/**. Python 3 is the only runtime requirement; no package installation or build is needed. Do not open the HTML using `file://`, because browser module/model loading requires HTTP.

The model is stored in three lossless gzip chunks to fit the GitHub upload transport limit. `serve.py` restores the original GLB and verifies the chunk and model checksums before serving. No printing files are unpacked or modified.

For other static hosting, run `python docs/animated-assembly-guide/serve.py --prepare-only`, then serve this folder. All runtime libraries, diagrams and model assets are included. Three.js is self-hosted; its MIT notice is in `vendor/THREE-LICENSE.txt`.

## Revision files

This addition publishes the animated guide, not new printer jobs. The original public print directories do not yet contain K02R2, K09, P10R2 or P15. Their badges link here rather than to an older substitute. Use the matching revision files from your build delivery; do not print superseded duplicates.

## Files and state

- `index.html`, `assembly.js`, `assembly.css`: interactive guide.
- `assembly-data.js`: steps, hardware counts and source PDF references.
- Plate badges link to the public repository print directories. No printer progress snapshot or private Drive links are included.
- `guide/`: actual assembly model, part manifest, diagrams and original PDF.
- `scripts/build-assembly-model.py`: optional conversion from the source assembly exports; see `SOURCE-NOTES.md`. It is not needed to run this guide.

Checkmarks are saved only in the current browser under `orbit-assembly-v1`. They do not change print completion. The navigation links back to the existing hosted tracker; the tracker application itself is not duplicated here.

Original Orbit content follows the repository's MIT license; third-party software retains its license. Hardware reference shapes are not scans. See `SOURCE-NOTES.md` for provenance and validation limits.
