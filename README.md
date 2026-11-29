# PocketProbe Pro X | Rev G
Portable, dual-processor diagnostics workstation design with integrated 1.54-inch 240 × 240 TFT.

## Verified CAD status
Native KiCad 10.0.8, 29 November 2026, [run 46239862568](https://github.com/RV-crtl/pocketprobe-pro-x/actions/runs/46239862568): ERC 0 errors / 0 warnings; DRC 0 errors / 0 warnings, 0 unconnected pads, 0 schematic parity issues. Native zone refill completed. 88 × 64 mm, six layers, 203 parts. Existing configured checks and 0.13 mm clearance / 0.25 mm drill profile retained; physical fabrication tolerance and land patterns are not certified. No fabrication approval.

## Reconstruct and open
```sh
bash restore-project.sh
python3 revf/prepare.py project
python3 revg/prepare.py project
cp -r revg/target project/firmware/target
```
Open project/hardware/PocketProbeX.kicad_pro in KiCad 10.0.8. The original Rev E ZIP is historical and unchanged. Native CI provides the refilled board, ERC/DRC reports and renders as [RevG-native artifact](https://github.com/RV-crtl/pocketprobe-pro-x/actions/runs/46239862568/artifacts/15301776155).

## Display
Rev G includes target source for sequential analogue measurements, INA226 current and power, digital samples, SPI transport, ST7789 rendering and physical keys. See [firmware bring-up](revg/target/README.md). Target compilation is checked independently; neither hardware nor calibrated performance is demonstrated. Full network/USB/storage/bus protocol modes and waveform generation are still architecture targets.

## Manufacturing gate
All local footprints are provisional. Specifically J2 generic USB-C footprint does not match the USB4105-GF-A recommended physical pad arrangement; do not order this board for that connector. Verify every selected vendor footprint including module pin pitch/orientation and connector cutouts, approved board stackup, thermal/current handling and supply protection before fabrication. Existing ERC/DRC exclusions (courtyard missing, via centring, symbol footprint filter etc.) are visible in raw reports. No new checks disabled for Rev G. Low-energy isolated electronics only, no mains/CAT rating. Confirm competition eligibility for externally designed and imported CAD.
