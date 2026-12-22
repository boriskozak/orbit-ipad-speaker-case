# Orbit P08C-R1 — current print plan

Read **Orbit-Visual-Assembly-Guide-R1.pdf** first. It contains the illustrated tests, exact hardware quantities, and assembly order. The old closed knob gauge has been replaced by an open fitting sleeve. All full-case and K1C toolpaths remain unchanged.

## Start with tests

Print K1C K00 in blue Hyper PLA and **P1S 01-fit-first-R1** in dark PLA. Do not use the original P1S plate 01. Check both speakers, the knob sleeve, the adjuster foot seat, calibration bars, and grille swatches before printing the full-size parts. Reuse the test screw and nut in the final case.

## Current colors and spool handoff

- Raspberry: bean body, grille rims **and both mesh inserts**.
- Pink: iPad holder and handle; the small fittings on those plates remain pink.
- Blue: battery tray, lid/bridge, optional spacer, K1C test pieces.
- Black/dark: cat, lettering, P1S test pieces.
- Cream/white: knob, nameplate, paws and eyes.

K05 retains its old `dark-grille-mesh` filename: **print it in raspberry, after K08**. One spool per color is assumed. Finish both large raspberry P1S shells before transferring raspberry to K1C. Finish the pink K1C handle before transferring pink to P1S. Do not print old P1S plates 04, 07, 08, 09, 11 or 12.

P1S uses a **0.6 mm nozzle**. K1C uses **0.4 mm**. Map the old P1S material slots: 1 to pink (blue on plate 10), 2 to raspberry, 3 to dark, 4 to cream. Use the print dialog mapping; the loaded spool need not occupy that physical slot number.

## Sliced queues

Times are slicer predictions, not measured printer runtimes. Manual loading, fit review, cooling, removing supports and overnight gaps add time.

| Printer | Plate | Color | Time | Filament | Earliest start–finish |
|---|---|---|---:|---:|---|
| K1C | K00-spare-checks | Blue | 0h 33m | 3.4 g | 0h 00m–0h 33m |
| K1C | K03-spare-battery-left | Blue | 2h 23m | 87.1 g | 2h 17m–4h 40m |
| K1C | K04-spare-battery-right | Blue | 2h 23m | 87.4 g | 4h 40m–7h 02m |
| K1C | K01-pink-handle-left-crown | Pink | 4h 25m | 106.4 g | 7h 02m–11h 27m |
| K1C | K02-pink-handle-right-sleeves | Pink | 3h 48m | 88.3 g | 11h 27m–15h 16m |
| K1C | K06-raspberry-center | Raspberry | 5h 55m | 116.6 g | 21h 23m–27h 18m |
| K1C | K07-raspberry-left-rim | Raspberry | 1h 12m | 24.3 g | 27h 18m–28h 29m |
| K1C | K08-raspberry-right-rim | Raspberry | 1h 10m | 23.3 g | 28h 29m–29h 39m |
| K1C | K05-dark-grille-mesh | Raspberry | 3h 48m | 19.7 g | 29h 39m–33h 28m |
| P1S | 01-fit-first-R1 | Black/dark | 2h 17m | 40.9 g | 0h 00m–2h 17m |
| P1S | 02-plum-bean-left | Raspberry | 9h 17m | 304.8 g | 2h 17m–11h 34m |
| P1S | 03-plum-bean-right-cream-paws | Raspberry + Cream/white | 9h 49m | 308.9 g | 11h 34m–21h 23m |
| P1S | 05-mint-saddle-left-clips | Pink | 3h 14m | 107.8 g | 21h 23m–24h 37m |
| P1S | 06-mint-saddle-right-fittings | Pink | 3h 21m | 110.0 g | 24h 37m–27h 58m |
| P1S | 10-mint-battery-lid-bridge | Blue | 1h 30m | 63.4 g | 27h 58m–29h 27m |
| P1S | 13-dark-cat-cream-eyes | Black/dark + Cream/white | 1h 25m | 31.1 g | 29h 27m–30h 53m |
| P1S | 14-cream-nameplate-knob | Black/dark + Cream/white | 1h 06m | 29.2 g | 30h 53m–31h 58m |

Parallel earliest finish: **33h 28m**. P1S active time 31h 58m; K1C 25h 36m.

## Filament budget

Includes sliced supports, brims and purge; excludes failed prints and manual loading purge.

| Color | Consumption | Suggested available |
|---|---:|---:|
| Raspberry | 786.7 g | 870 g |
| Pink | 412.5 g | 455 g |
| Blue | 241.3 g | 270 g |
| Black/dark | 66.7 g | 75 g |
| Cream/white | 45.5 g | 55 g |

## Geometry and physical validation

Assembly: **533.075 × 201.824 × 299.505 mm**. Largest printed-part axis: **236 mm**. Sliced finished-case model plastic: **999.7 g**. Calculated assembly mass: **2446.7–2457.7 g**, depending on Wi-Fi/cellular iPad, including the component mass assumptions and 85 g hardware/padding allowance. These are not measured finished weights. Total purchased/consumed filament is higher because supports, purge and test prints do not stay in the case.

Physical fit, speaker/radiator/knob/cable clearances, insertion/removal, acoustics and carry strength remain unverified until tested. The adjuster foot has only about 0.2 mm beneath its screw seat: check it under light padded contact and stop if it cracks, punctures or collapses. Also inspect all production feet printed on P1S plate 06. The real battery and plug clearances must be checked before closing its lid. This is a prototype checkpoint, not a certified children's product.

## Files

K1C GCODE is for the stock 0.4 mm K1C only. Matching OrcaSlicer projects and source STL files are available. P1S files are sliced Bambu Studio projects for the 0.6 mm P1S. Check the preview and filament mapping before sending. No printer has been started remotely.

R1 was re-sliced with Bambu Studio 2.9.2.65 at 0.24 mm layers, supports off. Other P1S projects are retained verified slices. K1C times/settings come from the existing OrcaSlicer 2.5.4 slices. Keep geometry at 100%; do not scale parts to fit the bed.
