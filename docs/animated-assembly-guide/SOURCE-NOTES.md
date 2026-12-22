# Orbit assembly studio

The static `index.html` page adds a step-by-step, interactive Three.js viewer to the existing print tracker. Assembly checkmarks use `orbit-assembly-v1`. This public guide includes no tracker snapshot, printer connection, or private Drive links.

## Sources
- Original Orbit repository, commit `8e59b4f17649f89530c5c35ce6af32f78ee1b18a`: Assembly-STL, Reference, Frozen and R1 visual guide.
- Current P15 cream caps: Orbit-Cream-Paw-Overlays Reference meshes. Their plate coordinates are rigidly transformed into assembly coordinates. Source-to-world registration residual <0.000015 mm; exactly half of each cap's vertices coincide with its original paw underside vertices to 0.001 mm.
- Battery V25 reference is translated by (0,22,26) mm, as in the source manufacture script.
- Three.js r170, official distribution, self-hosted; MIT license in dist/vendor.

The generated GLB preserves source mesh vertices and printed geometry. It is a visualization, not a print export. Gray speaker, tablet and battery objects are reference shapes. Movement and exploded offsets are illustrative, not collision-checked paths or physical fit validation.

Current build notes override obsolete R1 PDF plate references: blue K09 bridge/sleeves; K02R2 right handle only; P10R2 lid only; raspberry K05 mesh; P15 separate cream glue-on caps.

## Verification
- Existing 10 tracker scheduling/state tests pass.
- Browser checked actual CAD loading, guide navigation, handle/grille playback, original P15 illustration, wiring diagram, assembly checkmark persistence across reload, reset of test checkmark and tracker navigation.
- Static responsive layout and reduced-motion support. No physical fit or load testing performed.
- Printable files and printer settings are unchanged.
