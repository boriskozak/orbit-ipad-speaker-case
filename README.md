# Orbit — an iPad speaker case

A raspberry bean-shaped case, pink removable-iPad cradle and carry handle, and two intact Creative Pebble 2.0 USB speakers. Designed around the iPad 9 and a hidden Voltaic V25 battery, with no soldering.

![Actual CAD render](docs/images/Orbit-Raspberry-Pink.jpg)

**Prototype / physical validation pending.** Print the small tests before the full case. CAD checks and sliced toolpaths do not establish actual fit, sound quality or carry strength. In particular, the adjuster-foot screw seat is thin and must pass its light-contact test.

## Left-shell repair notice

**The original plate 02 left shell is superseded for new printing following a support-removal cracking report.** Its broad wall was approximately 1.2–1.6 mm. R2 retains the original exterior and interfaces while increasing the main skin target to 3.0 mm. The selected P1S 0.6 mm / 0.32 mm slice uses critical-region tree supports: about 36 g of support, 353 g total, and 9 h 36 min predicted time. The matching small support/overhang sample must pass before a full reprint. Physical release, full-size print quality, fit and carry strength remain unverified. The old files below are archival; changing their slicer wall count alone will not thicken the CAD skin.

With R2 replacing only the left shell, calculated printed case mass is about 1.146 kg and assembled mass is about 2.593–2.604 kg. The original totals below describe P08C, not R2. The separately delivered R2 print checkpoint is not yet mirrored in this repository.

## Start here

**[Animated 3D assembly guide](https://orbit-print-room-boris.bkozak.chatgpt.site/assembly)** — rotate/explode the actual parts, play assembly steps, and follow hardware lists and checklists. [Source and local-running instructions](docs/animated-assembly-guide/README.md).

1. [Illustrated assembly guide — 14 pages](docs/Orbit-Visual-Assembly-Guide-R1.pdf)
2. [Hardware-store list](docs/Orbit-Hardware-Store-List.md)
3. [Two-printer queues, colors, filament and times](docs/Orbit-P08C-Two-Printer-Guide.md)
4. [R1 gauge correction](docs/R1-CHANGELOG.md)

P1S: **0.6 mm nozzle**. K1C: **stock 0.4 mm nozzle**. Raspberry is used for the body, rims and mesh. Pink is used for the holder and handle. Hidden battery parts are blue; cat black; knob and nameplate cream. The existing K05 filename says dark but its current print color is raspberry.

Assembly dimensions: **533.075 × 201.824 × 299.505 mm**. Largest part axis: **236 mm**. Sliced case plastic: **999.7 g**. Calculated assembled weight with the specified components: **2.447–2.458 kg**; not physically weighed. See the print plan for the roughly 33.5-hour ideal parallel schedule and spool handoffs.

## Repository contents

- `cad/Parts`: current part meshes in print coordinates. Use `fit_knob_bore_R1.stl`; the faulty closed gauge is deliberately excluded.
- `cad/Assembly-STL*.zip`: assembled-coordinate meshes for inspection/rendering.
- `cad/STEP*.zip`: faceted STEP exchange snapshots, not a native editable feature tree.
- `cad/Frozen.zip` and `cad/Reference.zip`: preserved BREP/proxy and interface references. Proxy shapes are not scans of production hardware.
- `docs`: current guide, print queues, hardware, actual CAD illustrations.
- `reports`: geometry/slice audits; these distinguish calculated checks from physical validation.
- `source/legacy`: original iterative CAD scripts, preserved as development history. Several depend on earlier local checkpoints not included here. They are **not a verified one-command rebuild** of the final case. Exported current part meshes are the fabrication reference.
- `source/assembly-guide`: guide rendering and R1 repair scripts with original workspace-relative paths; adaptation is required to run from this repository layout.

Pre-sliced printer files are in [`print/P1S`](print/P1S), [`print/K1C/Projects`](print/K1C/Projects), and [`print/K1C/GCODE`](print/K1C/GCODE). The guide defines exactly which plates to run. Do not run both printer queues' superseded duplicates. Check any supplied project in the appropriate slicer before printing, and do not scale models.

## Downloading the print files

Use GitHub **Code → Download ZIP**, then extract the repository. Unsplit P1S and K1C `.3mf` projects are directly usable in their matching slicers. Three larger projects (K1C K01, P1S 02 and P1S 03) exceed the upload transport limit and are stored as numbered `.3mf.partNNN` chunks. The restore script below joins them into byte-identical native projects and verifies their SHA-256 checksums. Do not open or send the numbered chunks directly. Large STEP/reference assets and the separate K1C GCODE are losslessly compressed as `.gz` to keep transfers smaller. First extract the CAD ZIPs into `cad/` if you need those optional exchange/reference files. Then run `python tools/unpack_assets.py` from the downloaded repository to restore and checksum-verify all of them, or extract an individual `.gz` with a gzip-capable archive tool. Never send a `.gz` file directly to a printer. The script preserves the packed files and refuses to overwrite a different local file.

For the P1S, begin with [`01-fit-first-R1.3mf`](print/P1S/01-fit-first-R1.3mf). The old closed gauge is excluded. For the K1C, begin with K00; source project and GCODE are provided. Follow the [queue and color plan](docs/Orbit-P08C-Two-Printer-Guide.md), especially the raspberry mesh color and single-spool handoff.

External concept-source images are omitted from this public snapshot.

## Contributing

Report the revision, printer/nozzle, material and measurements when reporting fit issues. Prefer a small gauge correction and physical confirmation before changing full-case interfaces. Do not describe an untested iteration as print-ready.

## License

Original Orbit project code, geometry and documentation are provided under the MIT license. Third-party software, hardware brands and any embedded slicer metadata retain their respective rights. No printer software or device firmware is included. This is an independent project, not affiliated with Apple, Creative, Bambu Lab, Creality or Voltaic.
