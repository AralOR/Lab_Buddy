# Lab Buddy

A vintage-Macintosh-style **Raspberry Pi 5 lab computer**: a fully 3D-printable case that holds a Pi 5, a 10.1" touchscreen, an 8-port gigabit switch, a 7-port USB 3.0 hub and a custom I/O board that breaks out I2C, SPI, UART, SWD, 1-Wire, PWM, I2S and GPIO on a side panel. It has a folding carry handle, tilting legs (0° / 6° / 12°) and optional fold-out ZipGrid organizer wings on both sides.

![Lab Buddy, three-quarter view](renders/v15_09_top_three_quarter.jpg)

| | |
|---|---|
| Version | v15.2 |
| Size | 270 × 200 × 280 mm (296 mm with feet, ≈ 502 mm wide with wings open) |
| Filament | ≈ 1.15 kg PETG in total |
| Parts cost | ≈ €412 (Dec 2026, incl. VAT, excl. Pi 5 and its power supply) |
| Supports | none needed |
| Model | fully parametric Python (`build.py`) |

> **The full build guide is in [`BUILD_GUIDE.md`](BUILD_GUIDE.md)**: cable plan, assembly sequence, I/O board pinout, cooling plan, verification results and what to measure before printing. This page is the short version.

## What goes inside

| Part | Where |
|---|---|
| Raspberry Pi 5 + Active Cooler | rear left, pull-out sled |
| HAMTYSAN 10.1" HDMI touchscreen (1024 × 600) | front, in the "CRT" frame |
| TP-Link TL-SG108 V4, 8 × Gigabit | rear, pull-out sled |
| TP-Link UH700, 7 × USB 3.0 | front, in the "floppy slot" |
| I/O board (`io_board/`, KiCad) | left side panel |
| Joy-it 30 mm 5 V fan | rear top, exhaust |
| 12 mm power button | rear, wired to the Pi 5 J2 header |

## Bill of materials

The complete list (every part, source, quantity, price, link and check status) is in **[`parts_list.xlsx`](parts_list.xlsx)**. Summary:

- **Devices:** TP-Link TL-SG108 V4 switch, TP-Link UH700 hub, Raspberry Pi Active Cooler, Joy-it SBC-FAN-303010 fan, 12 mm momentary push button, HAMTYSAN 10.1" HDMI touch display, 32 GB microSD.
- **Cables and adapters:** FPC HDMI ribbon + angled plug heads, 90° micro-USB cable, Delock 60048 USB-C angle adapter + straight 5 A extension, Delock 80794 DC angle adapter, short Cat6 patch cable, Dupont wires, 40-pin GPIO ribbon cable.
- **Hardware:** 35 M3 heat-set inserts, M3 and M2.5 screws, M3 threaded rod and lock nuts, 8 Ø6×2 mm magnets (full list in `BUILD_GUIDE.md` section 4).
- **I/O board:** ordered from JLCPCB with the files in `io_board/production/` (Gerbers, BOM, CPL).
- **Assumed already owned:** Raspberry Pi 5, official 27 W USB-C power supply, Ethernet cable.

Prices and stock were checked on 15 Dec 2026; check again before ordering. Below the total, the sheet has a **price calculator**: type the number of units and choose whether filament and screws are included; pack sizes and minimum orders are taken into account.

**Building several?** [`parts_list_5x.xlsx`](parts_list_5x.xlsx) has the quantities for 5 units, rounded up to real pack sizes, with an order per shop. Buying for 5 at once costs ≈ €1,524 (≈ €305 per unit, excl. Pi 5 and power supply). One JLCPCB order (≈ €65) gives all five I/O boards assembled, since JLCPCB makes boards in batches of 5 anyway.

## Printing

Recommended: print the split plates.

| File | Contents | Approx. |
|---|---|---|
| `plate_1_case_halves.3mf` | both case halves | 817 g |
| `plate_2_sleds_panel.3mf` | Pi sled, switch sled, I/O panel | 115 g |
| `feet_plate.3mf` | foot pods and folding legs | 74 g |
| `handle_plate.3mf` | carry handle + bushings (4 perimeters, 35 % gyroid) | 27 g |
| `zipgrid_wing_plate.3mf` | optional ZipGrid wings (4 perimeters, 35 % gyroid) | 120 g |
| `single_plate_420x420.3mf` / `.stl` | everything for the main body on one 420 × 420 bed | 932 g |
| `stl_parts/` | every part individually, in print orientation | |

**A 420 × 420 mm bed is required** for the case halves (e.g. Neptune 4 Max, Kobra 3 Max, Ender-3 V3 Mega).

| Setting (PETG, 0.4 nozzle) | Value |
|---|---|
| Layer height | 0.2 mm |
| Perimeters | 2 (handle and ZipGrid parts: 4) |
| Top / bottom layers | 4 / 4 (never less) |
| Infill | 10 % gyroid (handle and ZipGrid parts: 35 %) |
| Supports | off |
| Brim / skirt | 3 mm / 0 |
| Nozzle / bed | 240 / 80 °C, textured PEI |
| Auto-arrange | do not use |

Use **PETG**, not PLA: the air inside the case can approach PLA's softening point. Dry the filament first (65 °C, 4–6 h).

## Setup

1. Order the parts in `parts_list.xlsx` and the I/O board from JLCPCB (`io_board/production/`).
2. **Measure the display and devices when they arrive** and compare them with the model (`BUILD_GUIDE.md` section 10). If something differs, change the dimensions at the top of `build.py` and regenerate.
3. Print the plates above.
4. Assemble following `BUILD_GUIDE.md` section 5 (heat-set inserts, fan, button, display, switch sled, then Pi sled, I/O panel, feet, handle, wings).
5. Add the I/O board settings to `/boot/firmware/config.txt` as shown in `BUILD_GUIDE.md` section 6.

### Regenerating the model

```bash
pip install manifold3d trimesh numpy matplotlib scipy networkx lxml
python3 build.py
```

This rebuilds `stl_parts/`, `preview/` and all `.3mf` plates. Dimensions and options (including the front lettering, `NAME_TEXT`) are at the top of `build.py`. The I/O board is generated by the scripts in `io_board/` (KiCad + Python). The checks in `verification/` test assembly collisions, layer stability and the handle's strength.

## Images

| | |
|---|---|
| ![ZipGrid wing](renders/v15_11_zipgrid_right_detail.jpg) | ![Inside layout](renders/inside_layout.png) |
| ![Exploded view](renders/exploded.png) | ![I/O panel map](renders/io_panel_map.png) |
| ![Cable routes](renders/cable_routes.png) | ![Tilt legs](renders/tilt_legs.png) |

All images are renders of the model.

## Repository layout

```
build.py                 parametric model (generates all printable files)
BUILD_GUIDE.md           full build guide
parts_list.xlsx          bill of materials with links and prices
parts_list_5x.xlsx       the same for building 5 units
*.3mf, single_plate_*    ready-to-slice print plates
stl_parts/               individual parts in print orientation
preview/                 parts and hardware mock-ups in assembly position
io_board/                KiCad project, generator scripts, production files
verification/            assembly, layer and FEM check scripts
renders/                 images
```

## License

- **Code** (`build.py`, all `*.py`, `*.c`, `*.sh`, `*.scad` scripts) is licensed under the [MIT License](LICENSE).
- **Hardware and design files** (STL, 3MF, KiCad files, Gerbers, renders, documentation and the parts list) are licensed under [Creative Commons Attribution-ShareAlike 4.0](LICENSE-HARDWARE) (CC BY-SA 4.0).

Product names and trademarks mentioned (Raspberry Pi, TP-Link, Delock and others) belong to their owners. The ZipGrid wings hold tiles from the separate ZipGrid desk organizer project.
