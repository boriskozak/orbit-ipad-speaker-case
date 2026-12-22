# Orbit — an iPad speaker case

A raspberry bean-shaped case, pink removable-iPad cradle and carry handle, and two intact Creative Pebble 2.0 USB speakers. Designed around the iPad 9 and a hidden Voltaic V25 battery, with no soldering.

![Actual CAD render](docs/images/Orbit-Raspberry-Pink.jpg)

**Prototype / physical validation pending.** Print the small tests before the full case. CAD checks and sliced toolpaths do not establish actual fit, sound quality or carry strength. In particular, the adjuster-foot screw seat is thin and must pass its light-contact test.

## Start here

1. [Illustrated assembly guide — 14 pages](docs/Orbit-Visual-Assembly-Guide-R1.pdf)
2. [Hardware-store list](docs/Orbit-Hardware-Store-List.md)
3. [Two-printer queues, colors, filament and times](docs/Orbit-P08C-Two-Printer-Guide.md)
4. [R1 gauge correction](docs/R1-CHANGELOG.md)

P1S: **0.6 mm nozzle**. K1C: **stock 0.4 mm nozzle**. Raspberry is used for the body, rims and mesh. Pink is used for the holder and handle. Hidden battery parts are blue; cat black; knob and nameplate cream. The existing K05 filename says dark but its current print color is raspberry.

Assembly dimensions: **533.075 × 201.824 × 299.505 mm**. Largest part axis: **236 mm**. Sliced case plastic: **999.7 g**. Calculated assembled weight with the specified components: **2.447–2.458 kg**; not physically weighed. See the print plan for the roughly 33.5-hour ideal parallel schedule and spool handoffs.

## Repository contents

- `cad/Parts`: current part meshes in print coordinates. Use `fit_knob_bore_R1.stl`; the faulty closed gauge is deliberately excluded.
- `cad/Assembly-STL`: assembled-coordinate meshes for inspection/rendering.
- `cad/STEP`: faceted STEP exchange snapshots, not a native editable feature tree.
- `cad/Frozen` and `cad/Reference`: preserved BREP/proxy and interface references. Proxy shapes are not scans of production hardware.
- `docs`: current guide, print queues, hardware, actual CAD illustrations.
- `reports`: geometry/slice audits; these distinguish calculated checks from physical validation.
- `source/legacy`: original iterative CAD scripts, preserved as development history. Several depend on earlier local checkpoints not included here. They are **not a verified one-command rebuild** of the final case. Exported current part meshes are the fabrication reference.
- `source/assembly-guide`: guide rendering and R1 repair scripts with original workspace-relative paths; adaptation is required to run from this repository layout.

Pre-sliced printer bundles accompany the project distribution. The guide defines exactly which plates to run. Do not run both printer queues' superseded duplicates. Check any supplied project in the appropriate slicer before printing, and do not scale models.

## Contributing

Report the revision, printer/nozzle, material and measurements when reporting fit issues. Prefer a small gauge correction and physical confirmation before changing full-case interfaces. Do not describe an untested iteration as print-ready.

## License

Original Orbit project code, geometry and documentation are provided under the MIT license. Third-party software, hardware brands and any embedded slicer metadata retain their respective rights. No printer software or device firmware is included. This is an independent project, not affiliated with Apple, Creative, Bambu Lab, Creality or Voltaic.
