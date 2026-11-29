# Rev E | Engineering review and release gates

## Changes
- 88 × 64 mm, six layers. The increase of 11.75% in PCB area is intentional to improve connector access, control spacing and routing. Retained the existing removable regulated 5 V battery pack architecture.
- MicroSD J16 on rear, left-edge insertion, centre (7.1,20) mm. Approximate socket envelope ends 0.6 mm from left edge. Exact push-push socket land pattern, card path, eject travel and enclosure cutout must be checked against supplier drawings. Do not manufacture provisional socket.
- Front navigation cluster (coordinates from board top left): SW6 UP (54,40), SW3 BACK (47,47), SW4 OK (61,47), SW5 DOWN (54,54); SW2 CAPTURE (39,47). Functional meanings are firmware assignments; this is a four-way cluster plus separate capture key, not a five-way D-pad IC.
- Five actual schematic child sheets with root overview, widened schematic spacing, native global labels and matching PCB schematic identity paths. No native schematic render/parse validation available.
- HSE crystal Y1 and C44/C45 grouped; decouplers C10–C13 near STM32; USB host switch U2 near port; connector ESD components relocated. Remaining 20 narrow power sections need current qualification.

## STM32 programming and clock
U3 STM32G474RET6: J4 six-pin custom SWD header, not standard STDC14. Pin 1 VTref (3.3 V sense, not supply), 2 SWDIO, 3 SWCLK, 4 NRST, 5 GND, 6 BOOT0. Connect a compatible ST-LINK adapter using a pin-mapped harness; power target separately. Use low SWD clock initially and connect under reset if required. Verify SWDIO/PA13, SWCLK/PA14, PG10/NRST and PB8/BOOT0 against ST datasheet and option-byte configuration. Y1 8 MHz HSE, nominal 8 pF load, C44/C45 12 pF C0G initial values; validate ESR, drive level, stray capacitance and oscillator startup. Intended PLL clock 170 MHz; USB uses HSI48 with CRS. Firmware clock tree and flash programming not demonstrated. **U3 pin 31 GND is disconnected; do not energise.** USB D+ and CC1 incomplete; no USB programming claim.

## BOM
203 physical parts; 85 value-description groups for sourcing review, estimated USD 62.445 (62.45 rounded). Grouped rows do not imply interchangeable parts: package, tolerance, dielectric, voltage, power and approved MPN must match. Major cost contributors: WIZ850io $9, Pololu regulator $7.95, STM32 $5.50, TFT $4.80, ESP32 module $4.40. Retain modules pending verified discrete redesign; no unsupported savings claim. Costs exclude assembly, PCB, enclosure, battery and cables; no supplier quotes or stock checks. All custom footprints remain provisional.

## Verification
140/149 nets fully connected; 638/647 electrically assigned pads in largest respective islands. 3,120 tracks, 518 vias, no modeled cross-net copper or keepout violations, no via-center pairs closer than 0.5 mm. 243 widened power segments. Candidate plane fills GND 4728.47 and 3V3 4652.48 mm². Native zone refill, native ERC/DRC, exact land patterns, high-current qualification, USB differential routing and actual firmware bring-up remain mandatory. See remaining_connections.csv for exact blockers. 20 host C assertions passed. These results are independent structural checks, not proof of electrical function.

## References for qualification
- ST STM32G474 product and datasheet: https://www.st.com/en/microcontrollers-microprocessors/stm32g474re.html
- WIZ850io: https://docs.wiznet.io/Product/ioModule/WIZ850io
- KiCad format documentation: https://dev-docs.kicad.org/en/file-formats/
- Legacy calculations: ENGINEERING.md (earlier architecture assumptions; this revision governs layout/release status).