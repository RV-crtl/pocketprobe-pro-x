# PocketProbe Pro X — Rev H

Portable, dual-processor diagnostic instrument design, 96 × 84 mm, six copper layers. Designed for low-energy isolated electronics only: no mains, no CAT rating and no galvanic isolation. The intended architecture combines STM32G474 acquisition with ESP32-S3 connectivity, a 1.54-inch ST7789 TFT, eight-channel logic input, protected analogue inputs and selectable regulated 5 V battery/bench power.

## Open the checked project
Download the Rev H workflow artifact from [the successful native run](https://github.com/RV-crtl/pocketprobe-pro-x/actions/runs/46245380875) (the underlying electrical geometry is verified). Extract the complete project and open `hardware/PocketProbeX.kicad_pro` in KiCad 10.0.8. Keep the project file, schematic hierarchy and local libraries together. Native DRC with the configured 0.13 mm clearance, 0.15 mm track minimum and 0.25 mm drill passed with zero reported violations, unconnected items or schematic parity issues. Native ERC reported zero. Bare-board checks without the project settings produce a different result; the separate report is diagnostic, not a substitute for project DRC. Existing ignored checks are recorded in the reports.

## Rev H changes
Reorganised edge connections and navigation; rear battery JST VH, edge USB-C GCT USB4105-GF-A, TL3342 tactile keys, rerouted and normalized copper junctions across sixteen nets. USB-C ground lands shortened 0.12 mm on the locating-peg side compared with the reference 1.15 mm recommendation; verify solderability with the assembler before ordering. Local 3D models are approximate envelopes, not supplier mechanical CAD. The enclosure is a concept.

## Firmware
The Rev G measurement prototype is unchanged: both processor targets previously compiled, portable frame and display tests passed. Target code implements sequential analogue/logic acquisition, INA226 register reads, SPI/CRC and TFT navigation. No physical measurements, calibration, high-rate performance, or completed network/protocol/generator functionality are claimed. Use the target source and build instructions, not the historical firmware integration contract.

## Qualification
Not fabricated or electrically tested. Remaining gates include exact MPN and land-pattern qualification for all parts, copper stack-up and manufacturer review, power/thermal checks, USB integrity, enclosure and panel fit, calibration and hardware bring-up. Do not order or energise an unqualified assembly. No battery charging circuitry on the main board; use a protected regulated 5 V pack only.

## Reproducibility
`bash restore-project.sh`, then `python3 revf/prepare.py project`, `python3 revg/prepare.py project`, `python3 revh/prepare.py project`, `python3 revh/normalize.py project/hardware/PocketProbeX.kicad_pcb` (install shapely 2.1.2 and networkx 3.6.1), and `python3 revh/polish.py project`. See the native CI workflow for refill, final validation and package generation. Prior revisions are historical; use Rev H.

## Competition
For design review only. HeyPCB requires original work designed in HeyPCB and published through Circuit World; confirm imported-project eligibility before entering. No claim of competition acceptance or completed physical instrument.
