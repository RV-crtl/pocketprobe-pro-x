# PocketProbe Pro X — Rev F review / Rev E baseline

**Capture. Diagnose. Generate. Connect.**

Portable embedded diagnostics workstation — STM32G474 acquisition engine and ESP32-S3 communications; dual analogue channels, 16-bit precision measurement, logic capture, waveform generation, CAN-FD, RS-485, USB-C, USB-A, Ethernet, Wi-Fi/BLE, TFT, microSD and removable regulated rechargeable 5 V battery pack.

## Download and open
[KiCad import archive](PocketProbeX_RevE_KiCad_Import.zip) contains the editable project, five hierarchical schematic sheets, PCB, local symbols and footprints, approximate 3D models, pin netlist and BOM. Extract together and open PocketProbeX.kicad_pro in KiCad 8 or compatible.

SHA-256: `51db39b46c2276a60476809dd3be5c0bdc17182772fcd5f037c172f09cc3b279`

## Rev E status
88 × 64 mm; 6 layers; 203 parts. Rear edge-facing SD socket, directional navigation cluster and dedicated capture, SWD header, 8 MHz HSE, grouped BOM.
140/149 nets connected; 638/647 electrical pads connected to largest respective net island. 3,120 tracks, 518 vias. Independent structural/geometric checks pass within their modeled scope. Native KiCad 10.0.8: ERC 0, baseline DRC 1,000 reported violations, nine unconnected items and 18 parity issues. The independent checks are not a substitute for native DRC. **Nine nets remain incomplete, including STM32 VSS pin 31, USB CC1 and D+. Do not power or fabricate.** Exact footprints and zone refill required. Target firmware and physical validation outstanding. Estimated electronics BOM USD 62.45, not a supplier quote.

See [engineering review](docs/REV_E.md) for blockers and the SWD pin map. Safe only for isolated low-energy electronics; no CAT/mains rating. Battery pack charged separately. HeyPCB entry eligibility must be confirmed with organiser.

## Complete project archive
The complete project is stored in seven verified binary parts under `archive/`. On Linux, macOS (with `sha256sum` installed) or Git Bash, run `bash restore-project.sh` from the repo root to reconstruct, checksum and extract all 334 original files into `project/`. The KiCad-only ZIP is also directly downloadable. Native verification workflow is configured to fail on real violations; no fabrication-ready DRC pass has been established.

## Rev F review candidate (not a release)
The [Rev F overlay](revf/REVIEW.md) adds a portable standalone display UI and intentional no-connect parity fixes, provisional fabrication-profile reconciliation and enclosure aperture/silk changes. Build with `bash restore-project.sh` then `python3 revf/prepare.py project`. The overlay deliberately preserves the original archive. [Native candidate verification and downloadable artifact](https://github.com/RV-crtl/pocketprobe-pro-x/actions/runs/46236391220). Physical screen, target firmware and nine incomplete routes are still outstanding; no fabrication or functional release claim.
