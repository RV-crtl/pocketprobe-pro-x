# PocketProbe Pro X

Portable embedded diagnostics workstation: STM32G474 real-time acquisition, ESP32-S3 communications, dual analogue channels, precision DC and current measurement, logic capture, DAC/PWM, CAN, RS-485, USB-C device, USB-A host, Ethernet, Wi-Fi/BLE, display and microSD. A protected removable regulated 5 V battery pack supports mobile operation.

**Status: engineering prototype candidate, not fabrication-ready.** No physical validation or native ERC/DRC pass has been established. The complete Rev E CAD package is delivered separately in the conversation and needs to be added to this repository; do not mistake this README for the complete project.

## Repository layout after CAD import

- `hardware/` — master KiCad project, schematic, PCB, local libraries and BOM
- `firmware/` — host-tested measurement and packet framing core; target integration pending
- `mechanical/` — enclosure concept
- `tools/` — independent checks and native KiCad validation script
- `validation/` — routing/connectivity and geometry evidence
- `docs/` — design review and renders

## Release gate

1. Verify manufacturer land patterns and all pin assignments.
2. Run native KiCad ERC, refill zones, and run DRC including schematic parity.
3. Complete any outstanding routes and recheck USB signal integrity, power-path current rating, and mechanical fit.
4. Compile target firmware and validate on current-limited bench power before field use.

For isolated low-energy electronics only. Not CAT-rated or intended for mains. Battery pack is charged separately.
