# Erkan Lab-Buddy v15.2: a vintage-Macintosh-style Raspberry Pi 5 lab computer

(Formerly "Retro Pi Mac". File and folder names are now English; see section 2.)

The case measures **270 × 200 × 280 mm** (W × D × H); with the feet the height is **296 mm**. The front face has engraved **"Erkan"** lettering at the bottom left. With the ZipGrid wings open, the overall width is **≈ 502 mm**.

Changes in v15.2 (relative to v15): **the Pi's power input was reworked and the parts list was verified.**
- **Problem:** when a 90° angled USB-C extension is plugged into the Pi facing rearward, the plug body and strain relief (typically 25–30 mm) hit the micro HDMI plug head 21.5 mm behind it. Sellers also do not give the head dimensions of angled plugs.
- **Solution:** an angle adapter with published dimensions and a straight extension:
  - The **Delock 60048** (25 × 12 × 9 mm, 5 A) plugs into the Pi's USB-C port with its female end facing **forward**. It protrudes only ≈ 10 mm from the port.
  - A **straight 5 A extension** (InLine 35776, 0.5 m) plugs into it. The cable makes a U-turn in front of the strain relief, runs back over the plug and, as before, exits through the slot in the Pi sled.
- **What changed in the case** (only `case_left` and `sled_pi5`):
  - The switch side of the Pi bay opening was widened by 2 mm at plug height. A plug head protruding 12.5 mm from the port now passes through together with the sled (the adapter: 10 mm). The ceiling of the opening is now two short bridges of 12 and 8 mm instead of a single 19 mm bridge.
  - The right stiffening rail of the Pi sled was lowered by 3 mm along the 77 mm section where the adapter and plug sit (45° ends).
- **Switch power input:** according to the TP-Link manual it is at the right end of the rear panel, i.e. on the right in the case as seen from the front. The L-shaped DC adapter (Delock 80794) was tested in the model in this position; the cable exits through the slot at the rear right corner.
- **Power button:** TRU COMPONENTS GQ12B-S (the old APEM link was dead). Same hole (Ø12.2).
- **Parts list:** every link was opened individually; the list is in `parts_list.xlsx`. Sections 1 and 4b are generated from that list.
- Filament 933 → 932 g. The cable route image (`renders/cable_routes.png`) and the 3D viewer were updated.

Changes in v15 (relative to v14): **folding carry handle, ZipGrid wings on both sides.**
- **Folding carry handle** (section 5c). A 13.5 mm deep tray replaces the recess on top (X ±64, Y 79–161):
  - When folded down, the U-shaped handle sits recessed 0.5 mm in the tray. When raised, it stands upright directly above the center of gravity (Y 87); the case hangs level.
  - Grip span 111 mm; with the handle raised there is 40.5 mm of finger clearance under the grip bar. Toward the front it stops against the front edge of the tray at ≈ 107°.
  - Hinge: an M3×16 socket head cap screw and a printed flanged bushing into the M3 heat-set inserts at both ends of the tray. The screw clamps the bushing; the arm turns freely on the bushing (0.2 mm axial clearance).
  - Around the tray, the top wall is 1.6 → 2.8 mm. Plate FEM calculation (conservative, 3 g = 65 N): at most 5.7 MPa between layers (load through both hinges) / 8.6 MPa (through a single hinge, worst case), 4.9 / 6.6 MPa within the layers. With a 1.6 mm wall it would be 12.7 / 17.4 MPa. In a gentle lift, one third of these values.
- **ZipGrid side wings** (section 5d), on the right and on the left:
  - A hinge rail screwed to the underside of the case, and a frame that lies on the desk and folds open and closed.
  - The frame holds a 100 × 100 mm ZipGrid tile on three edges (front, rear and case side). The outer edge stays free; further tiles are added with ZipGrid's own edge locks.
  - **Lock pin:** a single knob and 4 attachable tips: D (3.4 mm hole), S (5 mm), M (6.8 mm), L (9.6 mm). It locks all six tile types (dense, small, medium, large, handle, zipper).
  - When folded, it stands upright against the side wall and adds nothing inside the case. In the tilted modes (6° / 12°) the wings are used folded.
- **The 4-way power strip was removed from the list.** The three power adapters plug into existing outlets.
- **Filament:** main plate 911 → 933 g (932 g in v15.2; the tray needs less material than the old deep pocket; the thicker top wall and the ZipGrid pads added material). Because little margin is left on a 1 kg spool, the plate is **also available split in two** (`plate_1_case_halves.3mf`, `plate_2_sleds_panel.3mf`). The handle is on a separate plate (`handle_plate.3mf`, 27 g), and the ZipGrid parts are on a separate plate as well (`zipgrid_wing_plate.3mf`, 120 g).
- The interactive 3D model and the renders were updated with the ZipGrid wings.

Changes in v14 (relative to v13): **HAMTYSAN display, cable plan and cable exits.**
- The display is now the **HAMTYSAN 10.1" HDMI touchscreen** (model HCIK101V.CC, 1024 × 600).
  - The display seat was redrawn for the 235 × 143 × 7.3 mm module. The front window is 228 × 131 mm.
  - On the side edge that carries the connectors (left, Pi side) there are stops only at the corners. Along the 121 mm in between, 14.5 mm of clearance is left for 90° plugs.
  - The display dimensions are seller data. **Measure the display when it arrives** (section 10).
- A **cable plan** was added: for each connection, which cable, where it runs and how long it is (section 1b, `renders/cable_routes.png`).
- Shortcomings found and fixed:
  - The Pi 5's USB-C and micro HDMI ports face the 17.5 mm corridor between the Pi and the switch. Straight plugs did not fit. **90° plugs** are now used; the Pi bay opening was widened by 2 mm, and the sled goes in with these plugs attached.
  - The switch's power input stays **inside** the case. A slot open at the bottom was added at the rear right corner for its cable; if the input is on the left, the cable uses the Pi sled's cable slot.
  - The Pi sled's cable slot is 8 → 9 mm. Five cables pass through it; 20% of the cross-section is filled.
  - Assembly order: **switch sled first, then the Pi sled.**
- The case fan is the **Joy-it SBC-FAN-303010** (30 mm, 5 V). It mounts with `fan_adapter_30mm.stl`.
- The feet are the same as in v13. The main plate dropped from 919 g to 911 g; total ≈ 986 g.

Changes in v13 (relative to v12): tidier feet. All four corners have identically shaped foot pods, and the pads are hidden inside the pods. The folding legs are 8 × 13 mm. The angles (0 / 6° / 12°) and the magnetic catch are unchanged.

Changes in v12 (relative to v11): **feet and display angle.** The case was raised 16 mm off the desk; hinged folding legs at the front let the display tilt back by 6° or 12°; Ø6×2 mm magnets hold the folded legs.

Changes in v11 (relative to v10): **less filament, ≈ 1.02 kg → ≈ 925 g.**
- Wall thickness is **1.6 mm** instead of 1.8 mm (0.4 mm × 4 lines, still fully solid). The decorative grooves are 0.6 mm deep; 1.0 mm of wall remains at the bottom.
- The hub ribs are 1.6 mm instead of 2.0. The ceiling, strip and lips of the display channel were thinned; the display retention checks are unchanged.
- The slots in the floor of the switch sled were enlarged (pointed ends, with a tie in the middle): 72 g → 57 g, and more air gets underneath.
- The outer dimensions of the case, its appearance and all assembly steps are unchanged.

Changes in v10 (relative to v9):
- The display became the official **Raspberry Pi Touch Display 2 (10.1", DSI)** sold at conrad.de. No HDMI cable and no USB for touch are needed.
- The display seat was redrawn: the glass is held on all four edges by a **U channel** (section view: `renders/display_channel.png`).
- **J22** was added to the I/O board for the display's 5 V supply. The 5 V fuse is now **2 A** instead of 1.1 A.
- The horizontal decorative line on the front face moved down from 96 mm to 91 mm (the display recess grew).

Carried over from earlier versions: switch and hub from conrad.de, 8 Ethernet + 7 USB, the communication panel and I/O board on the left side, the case fan and the cooling plan.

| Part | Where | Access |
|---|---|---|
| **HAMTYSAN 10.1"** HDMI, 1024×600, 5-point touch | front, in the recessed "CRT" frame, landscape | HDMI to the Pi (FPC ribbon); power + touch over a single micro USB from the Pi's USB 2 port |
| **TP-Link UH700**: 7 × USB 3.0 | front, "floppy slot" | 7 USB-A ports from the front |
| **Raspberry Pi 5** + Active Cooler | rear left, drawer-style sled | 2 × USB 3, 2 × USB 2 and Ethernet from the rear. There is room for an M.2 HAT+ at the front of the sled. |
| **TP-Link TL-SG108 V4**: 8 × Gigabit | rear, drawer-style sled | 8 ports from the rear. The power input stays inside the case; its cable exits through the slot at the rear. |
| **I/O board** (`io_board/`) | left side panel | I2C, SPI, UART, SWD, 1-Wire, PWM, I2S, GPIO. There is a **MUX** (multiplexer) input for each protocol. |
| **Joy-it SBC-FAN-303010** case fan (30 mm, 5 V) | rear top left, on the 30 mm adapter | blows hot air out |
| **Power button** (12 mm) | rear left | connects to the J2 point on the Pi 5 |

![front](renders/v15_09_top_three_quarter.jpg)

---

## 1. Shopping list

All parts, together with their links and check notes, are in **`parts_list.xlsx`** (in this folder). The links were opened one by one on 15 Dec 2026; prices include VAT and exclude shipping. The tables below are a summary of that list. Check stock again before ordering.

| Item | Where | Price | Note |
|---|---|---|---|
| TP-Link TL-SG108 V4, 8-port gigabit switch | Conrad, order no. 994414 | €22.99 | Goes into the switch sled, which pulls out from the rear. 158 × 101 × 25 mm; the power input stays inside. |
| TP-Link UH700, 7 × USB 3.0 hub | Conrad, order no. 1278726 | €33.99 | Goes into the 'floppy slot' at the front; the 7 ports face forward. The 1 m cable and the 12 V power adapter come in the box. |
| Raspberry Pi Active Cooler (SC1148) | Conrad, order no. 2987280 | €6.49 | Plugs into the Pi 5's own fan connector. |
| Joy-it SBC-FAN-303010 case fan, 30 mm 5 V | voelkner.de (Conrad group), item no. D578771 | €2.36 | Mounts on the rear wall with fan_adapter_30mm and blows the air out. 4 screws + 4 nuts come in the box. |
| 12 mm panel push button, momentary, 1 NO contact (TRU COMPONENTS GQ12B-S) | Conrad, order no. 701256 | €6.49 | Sits in the 12 mm hole in the rear wall; connects with 2 wires to the Pi 5's J2 power-button header. Stainless steel, M12 thread, screw terminals. |
| HAMTYSAN 10.1" HDMI touch display (HCIK101V.CC) | Amazon, ASIN B0B9M5SCG4 | €66.00 | 1024 × 600, 5-point capacitive. Slides sideways into the channel of the left half. The straight cables and the stand from the box are not used. |
| microSD card, SanDisk Ultra A1, 32 GB | BerryBase, 619659184155 | €17.90 | The Pi's operating system. |

**Cables and adapters:**

| Item | Where | Price | Note |
|---|---|---|---|
| FPC HDMI ribbon cable, 50 cm | BerryBase, item no. 125059 | €2.50 | Pi HDMI1 → display. The plug heads are bought separately (the 4 rows below). |
| Micro HDMI (type D) plug head, angled upward | BerryBase, item no. 125054 | €3.90 | Pi side. It is not certain which one turns the cable upward: buy both. |
| Micro HDMI (type D) plug head, angled downward | BerryBase, item no. 125055 | €3.90 | Pi side, backup direction. |
| HDMI (type A) plug head, angled upward | BerryBase, item no. 125046 | €3.90 | Display side. Once the display arrives, use the one that turns the cable toward the back. |
| HDMI (type A) plug head, angled downward | BerryBase, item no. 125047 | €3.90 | Display side, backup direction. |
| Micro USB cable, USB-A → micro-B angled 90° to the right, 1 m (SHIVERPEAKS) | reichelt, SHVP BS1310001 | €3.25 | The display's power + touch connection → Pi USB 2. The cable must turn toward the back of the display. |
| USB-C angle adapter, 90° sideways, 5 A / 100 W (Delock 60048) | Galaxus, 38687387 | €7.47 | Plugs into the Pi's USB-C power input with its female end facing FORWARD. 25 × 12 × 9 mm; protrudes only ≈ 10 mm from the port. |
| USB-C extension, straight, male → female, 0.5 m, 5 A / 100 W (InLine 35776) | Galaxus, 13308518 | €14.10 | Plugs into the angle adapter. The cable makes a U in front of the strain relief and runs back over the plug; the female end stays outside at the rear (the 27 W power adapter plugs into it). |
| DC 90° angle adapter 5.5 × 2.1 mm, male → female (Delock 80794) | Galaxus, 44392489 | €5.87 | Plugs into the switch's power input with its female end facing the middle of the case. Check the plug size (5.5 × 2.1) on the adapter label. |
| Cat6 patch cable, 0.25 m (LogiLink CF2011U) | Conrad, order no. 1018272 | €0.98 | Pi → switch, outside at the rear. |
| Dupont wires, male-female, 30 cm, pack of 40 (Renkforce JKMF403) | Conrad, order no. 2299844 | €2.49 | 2 wires to extend the fan cable to J15 on the I/O board, 2 wires to connect the power button to the Pi's J2 header. |
| 40-pin GPIO ribbon cable, female-female, 15 cm (Joy-it RB-CON+01) | Conrad, order no. 1295581 | €5.48 | Pi GPIO → the rear pin ends of J1 on the I/O board. Route ≈ 10 cm. |

- **Assumed to be already owned:** Raspberry Pi 5, the official 27 W USB-C power adapter (5.1 V 5 A; needed so that the Pi 5 can supply 1.6 A to the display from its USB ports), the Ethernet cable coming from the router.
- Screws, heat-set inserts, magnets and the I/O board's components are in section 4; the links for all of them are in the xlsx file.

The hub and switch dimensions were entered into the model using the values in the table. All 7 ports of the UH700 are on its long front edge. The hub's slot was drawn for this layout.

---

## 1b. Cables, power and outlets

### The cable for each connection

| # | Connection | Cable | Route | Path / cable length | Source |
|---|---|---|---|---|---|
| 1 | Pi **HDMI1** → display HDMI | FPC: micro HDMI "UP" plug head + 50 cm ribbon + HDMI plug head | up beside the Pi to the left edge of the display (inside all the way) | ≈ 32 / 50 cm | buy |
| 2 | Display micro USB → Pi **USB 2** | 90° micro USB → USB-A, 1 m | down from the left edge of the display, through the corridor between the Pi and the switch, out through the Pi sled's cable slot, to the Pi's USB 2 port | ≈ 47 / 100 cm | buy |
| 3 | UH700 Micro-B → Pi **USB 3** (blue) | the hub's own 1 m cable | from the back of the hub into the corridor, out through the slot, to the Pi's blue port | ≈ 30 / 100 cm | in the box |
| 4 | UH700 12 V → outlet | the hub's power adapter | corridor, Pi sled slot | ≈ 31 cm inside | in the box |
| 5 | Switch power → outlet | the switch's power adapter + L-shaped DC adapter (Delock 80794) | input on the right (expected): the adapter's female end faces the center, the cable makes a U-turn and runs along the right side of the switch to the slot at the rear right corner; if it turns out to be on the left: corridor → Pi sled slot | ≈ 25 cm inside | in the box + buy (adapter) |
| 6 | Pi USB-C → outlet | angle adapter (Delock 60048) + straight 5 A extension (0.5 m) + 27 W power adapter | the adapter faces forward; the cable makes a U-turn in front of the strain relief, runs over the plug into the corridor and to the Pi sled slot; the extension's female end is outside at the rear | ≈ 20 / 50 cm | buy |
| 7 | Case fan → I/O board J15 | the Joy-it's 10 cm cable + 2 × 30 cm female-to-male Dupont | along the rear wall to the left side panel | ≈ 14 / 40 cm | with the fan + buy |
| 8 | Active Cooler → Pi fan socket | its own cable | on top of the Pi | — | in the box |
| 9 | Pi GPIO → I/O board J1 | 40-pin IDC ribbon, 15 cm | up from the Pi to the left side panel | ≈ 10 / 15 cm | buy |
| 10 | Power button → Pi J2 | the button's 2 wires | from the rear wall to the Pi | short | with the button |
| 11 | Pi Ethernet → switch | Cat6 patch, 25 cm | outside, at the rear | — | buy |
| 12 | Router / modem → switch | Ethernet cable | outside | depends on your room | on hand |
| 13 | Keyboard, mouse etc. → hub | their own cables | from the front | — | — |

Total: 10 connections inside the case (1–10), 3 outside (11–13). Cables to buy: FPC HDMI kit, 90° micro USB, USB-C angle adapter + straight extension, L-shaped DC adapter, 25 cm Cat6, Dupont set, 40-pin ribbon.

### Power and outlets

| Device | Power adapter | Outlets |
|---|---|---|
| Raspberry Pi 5 (the display, case fan, Active Cooler and I/O board are also powered from the Pi) | official 27 W USB-C, 5.1 V 5 A | 1 |
| TP-Link UH700 | the one in the box, 12 V 2.5 A | 1 |
| TP-Link TL-SG108 V4 | the one in the box; 5 V or 9 V, 0.6 A depending on the version (check the label) | 1 |
| **Total** | **3 power adapters** | **3 outlets** |

- **No separate power strip is needed** (removed from the list in v15). Plug the three power adapters into the existing outlets at your desk. All three are plug-in units (wall adapters); mind the spacing between outlets when plugging them in side by side.
- In normal use the total draw is ≈ 20–25 W. Pi ≈ 10 W (maximum), display ≈ 5 W, switch ≈ 3.3 W, hub ≈ 2 W, plus the USB devices plugged into the hub.
- **The display is powered from the Pi's USB port**; the micro USB carries both power and touch. Once the Pi 5 recognizes the official 5 A power adapter, it supplies a total of 1.6 A to the USB ports; the display draws ≈ 1 A.
  - If the Pi does not recognize the power adapter as 5 A because of the extension cable, a "power supply" warning appears at boot and USB is limited to 600 mA. In that case add `usb_max_current_enable=1` to `config.txt`. Do this only with the official 27 W power adapter.
- To shut down, first turn the Pi off with the power button, then unplug the power adapters (or switch off the outlet).
- J22 on the I/O board (the 5 V header for the old display) is now unused.

### Cable exits and clearance check

![cable routes](renders/cable_routes.png)

*Case cut at Z = 72 mm, viewed from the rear. Red: Pi USB-C extension (gray: angle adapter and plug; the cable makes a U-turn at the front and returns over the top), blue: HDMI FPC, orange: display micro USB, cyan: hub Micro-B, yellow: hub 12 V, purple: switch power (from the front of the switch along its right side, out through the slot at the rear right corner).*

- The cables that leave the case (USB-C extension, display micro USB, hub Micro-B and 12 V; also switch power if its input is on the left) exit through **the 9 mm slot, open at the bottom, in the rear panel of the Pi sled**.
  - The four cables have a cross-section of ≈ 63 mm² (72 mm² with switch power); the free cross-section of the slot is ≈ 341 mm² (21%).
  - The slot is open at the bottom. No plug has to be threaded through it; lay the cables into the slot before pushing the Pi sled in.
- **The switch's power input** is, according to the TP-Link manual, at the right end of the switch's rear panel; in the case it ends up on the right as seen from the front. The female end of the L adapter faces the center (left); the cable makes a U-turn in front of the switch and runs along its right side to **the slot at the rear right corner**. This slot is also open at the bottom (8–13.5 mm wide). The 18 mm gap between the switch and the hub rib is enough for the adapter, the plug and the U-turn.
- **The Pi's side ports** face the 17.5 mm corridor between the Pi and the switch; a straight plug does not fit.
  - The Delock 60048 angle adapter plugs into the USB-C port with its female end facing **forward**. The adapter protrudes 10 mm from the port and reaches 6 mm below the plug axis; that is why the sled's right rail is low in that area.
  - The plug of the straight extension enters the adapter standing on edge (plug + strain relief ≈ 44 mm, in the space in front of the Pi). The cable makes a U-turn in front of the strain relief, runs back over the plug and the adapter and passes beside the HDMI plug head.
  - It cannot be fitted facing rearward: the plug and strain relief hit the HDMI plug head 21.5 mm behind it.
  - The display connects to **HDMI1** (the micro HDMI on the Ethernet side) with the FPC's upward-angled plug head. HDMI0 is left unused because it sits behind the USB-C plug.
  - The adapter, the plug and the HDMI plug head do not touch the switch sled and pass through the rear opening together with the sled.
- **The display's HDMI and micro USB are on its left edge.** The gap between that edge and the side wall is 15.9 mm; a straight plug does not fit, 90° plugs do.
- All cable routes were drawn in the 3D model without colliding with the case, the sleds or the devices. The cables are long enough for the route lengths with a 25% margin (section 9).

### Completeness check
- **Assumed to be on hand:** Raspberry Pi 5, Ethernet cable (router → switch).
- **To buy together with this list:** FPC HDMI kit, USB-C angle adapter + straight extension, 90° micro USB cable, L-shaped DC adapter, 25 cm Cat6, Dupont set (30 cm), 40-pin ribbon, microSD, 27 W power adapter (if you do not have one). For the ZipGrid wings: M3 threaded rod, 4 lock nuts, 4 washers, 6 × M3×12 countersunk screws (section 4).
- **In the box but not used:** the HAMTYSAN's straight HDMI and micro USB cables and its stand.
- **Dropped from the v13 list:** Touch Display 2, 500 mm 22-pin FFC, Noctua fan, jumpers for J22.

---

## 2. Files

| File / folder | Contents |
|---|---|
| `single_plate_420x420.3mf` / `.stl` | 5 parts, **arranged on a 420×420 bed and rotated into print orientation**. Drop it into the slicer and slice it as is. |
| `plate_1_case_halves.3mf`, `plate_2_sleds_panel.3mf` | The single plate split in two, with the same layout (≈ 817 g + ≈ 115 g). **The recommended way.** |
| `feet_plate.3mf` | Foot parts: 2 front foot pods (hinged), 2 rear foot pods, 2 long legs, 2 short legs. Arranged and in print orientation (152 × 112 mm, fits any bed). |
| `handle_plate.3mf` | Folding carry handle and 2 flanged bushings, 157 mm, in print orientation. Print with **4 perimeters, 35% gyroid** (≈ 27 g, ≈ 2 h 25 min). |
| `zipgrid_wing_plate.3mf` | ZipGrid wings: 2 frames, 2 hinge rails, 4 knobs, 2 of each tip (D, S, M, L). 209 × 254 mm, in print orientation. |
| `stl_parts/` | The same parts individually (in print orientation). The foot pods are right/left mirrors (`foot_front_right/left`, `foot_rear_right/left`); `leg_long.stl` and `leg_short.stl` are printed twice each. Folding carry handle: `handle.stl` (1 pc) and `handle_bushing.stl` (2 pcs). ZipGrid parts `zg_*`: `zg_frame_right/left`, `zg_rail_right/left`, `zg_knob` (4 pcs), `zg_tip_D_dense`, `zg_tip_S_small`, `zg_tip_M_medium`, `zg_tip_L_large` (2 pcs each). Also `fan_adapter_30mm.stl` and `fan_adapter_40mm.stl`: for the small Pi fan you have on hand, printed separately and flat (≈ 35 min, 6–7 g). |
| `preview/` | Parts in assembly position, hardware mock-ups (`dummy_*`; including the display's 90° plugs, the Pi's USB-C angle adapter + extension plug and the HDMI plug head) and cable routes (`cable_*.stl`) |
| `build.py` | Parametric source. Regenerates everything. |
| `parts_list.xlsx` | All parts: number, source, quantity, price, link, short description and check status. The links were verified by opening each one on 15 Dec 2026. |
| `io_board/` | The I/O board's KiCad project, production files (`io_board/production/`) and the Python sources that generate the board |
| `verification/` | Collision, assembly and layer check scripts (`handle_check.py`: folding carry handle, its hinge and screws; `zipgrid_check.py`: wings, tiles, pins; `handle_fem.py`: plate FEM calculation for the folding carry handle's tray); `verification/render/` holds the OpenSCAD/matplotlib scripts that generate the images |
| `renders/` | Images. Panel map: `renders/io_panel_map.png`. `v15_*.jpg`: Blender/Cycles renders (with the ZipGrid wings). Section view of the handle: `renders/handle_section.png`. The cable route image shows the v15.2 routing. The exploded view and foot images are from the v14 geometry; they do not show the ZipGrid wings. |

---

## 3. Printing

### Bed and layout
- Including the brim, the parts cover an area of **414 × 381 mm**. The tallest part is **163 mm** (the Pi sled).
- A **420×420** bed is required: printers such as the Neptune 4 Max, Kobra 3 Max or Ender-3 V3 Mega.
- In the G-code, extrusion stays within X 3.3–413.8, Y 22.7–399.5.
- The foot parts are on a separate plate: `feet_plate.3mf`, 152 × 112 mm. Print it with the same settings, supports off. The foot pods print upside down (the face that seats against the case on the bed), the legs lying on their side.
- The folding carry handle is on a separate plate: `handle_plate.3mf`. The handle prints flat, in its folded-down position on the bed; the bushings print upright, flange on the bed. Because it carries the case, print it with 4 perimeters and 35% infill.
- The two case halves sit at the front, both with the side wall on the bed. Behind them, in a single row, are the switch sled, the Pi sled and the I/O panel.
- **No part needs supports.**
- PrusaSlicer 2.7 gives no stability warning, either for the plate or for the individual parts. Details are in section 9.

### Slicer settings (PETG, 0.4 nozzle)
| Setting | Value |
|---|---|
| Layer / first layer | 0.2 / 0.2 mm |
| Perimeters (walls) | 2 |
| Bottom / top layers | 4 / 4 |
| Infill | 10% gyroid |
| Supports | **off** |
| Brim | 3 mm |
| Skirt | **0** (when enabled it extends beyond the 420 bed) |
| Auto-arrange (Arrange) | **do not use** |
| Nozzle / bed | 240 / 80 °C, textured PEI |
| Elephant foot compensation | 0.15–0.2 mm. The labeled face of the I/O panel goes on the bed. |

**Material:** use PETG. The air inside the case and the air blown by the Pi cooler can approach the softening temperature of PLA.

### Material quantity and time (PrusaSlicer 2.7)
| | Value |
|---|---|
| Total filament, main plate | **≈ 932 g PETG** (v14: 911 g; the difference is the thicker top wall around the handle tray and the ZipGrid pads) |
| Split plates | plate 1 ≈ 817 g (3 days 13 h 28 min with the slow profile), plate 2 ≈ 115 g |
| Feet plate | ≈ 74 g; 7 h 12 min with the slow profile, ≈ 3.3 h with the fast profile |
| Handle plate | ≈ 27 g; ≈ 2 h 25 min with the slow profile at 4 perimeters, 35% gyroid |
| ZipGrid wing plate | ≈ 120–122 g; ≈ 11 h 47 min with the slow profile at 4 perimeters, 35% gyroid |
| Everything | **≈ 1,154 g** |
| Time, fast profile (outer perimeter 100 mm/s, infill 250 mm/s, acceleration 5000) | **≈ 45 h** (estimated from the ratio for the slow profile) |
| Time, slow default profile | ≈ 4 days 4 h 44 min (main plate) |

Weight per part:

| Part | Weight |
|---|---|
| right half | 456 g |
| left half | 362 g |
| switch sled | 57 g |
| Pi sled | 38 g |
| I/O panel | 20 g |
| 2 front foot pods (hinged) | 2 × 17 g |
| 2 rear foot pods | 2 × 15 g |
| 4 folding legs | 2 × 2.7 g + 2 × 1.7 g |
| folding carry handle | 26 g (4 perimeters, 35%) |
| 2 ZipGrid frames | 2 × 33 g |
| 2 ZipGrid hinge rails | 2 × 15.5 g |
| 4 knobs + 8 tips | 4 × 3.3 g + 8 × 1.1–1.4 g |

**The single plate only just fits on a 1 kg spool (margin ≈ 67 g).** That is why v15 includes **files split into two plates**; use these:
  - `plate_1_case_halves.3mf`: the two case halves, ≈ 817 g. Print it with a new 1 kg spool (margin ≈ 180 g).
  - `plate_2_sleds_panel.3mf`: the three small parts, ≈ 115 g.
  - Plate 2, the feet plate, the handle plate and the ZipGrid plate come from the second spool: ≈ 340 g.
  - If something goes wrong, you reprint only that plate.
- **Print the feet plate with the default settings** (2 perimeters, 10%). With the 4-perimeter settings, a "Floating bridge anchors" warning appears at the pad pockets of the foot pods. That is why the handle is on its own plate.
- **The handle plate and the ZipGrid plate** are printed with stronger settings: **4 perimeters, 5/5 bottom/top layers, 35% gyroid**, no brim needed (the same as ZipGrid's own recommendation). With these settings the hinge knuckles and the lock tips come out solid.
- In the slicer, **do not set the bottom/top layers below 4.** A 1.6 mm wall is 8 layers; if you set 3/3, the middle of the side walls prints with sparse infill (it saves 38 g but weakens the wall).

Dry the filament (65 °C, 4–6 h). Keep the filament runout sensor and the "resume after power loss" feature enabled.

---

## 4. Screws, cables and other materials

| Item | Qty | Where |
|---|---|---|
| **M3 heat-set insert** (hole Ø4.0, length ≤ 5.7) | 35 | 7 for the right/left half joint, 4 for the sled rails, 4 for the I/O panel (left wall bosses, pressed in from outside), 12 for the foot pod pads under the floor (4 per front foot pod, 2 per rear foot pod), 6 for the ZipGrid rail pads (3 per side), 2 for the handle hinge (into both ends of the handle tray, from the side) |
| **M3×10 socket head cap screw** | 15 | 7 for the half joint, 4 for the sleds, 4 for the I/O panel |
| **M3×12 socket head cap screw** | 12 | foot pods, from below into the floor (4 per front foot pod, 2 per rear foot pod) |
| **M3×45 socket head cap screw** (DIN 912) | 2 | pin of the leg hinge. Enters from the outer end of the front foot pod and cuts its own thread in the inner knuckle. |
| **M3×16 socket head cap screw** (DIN 912) | 2 | hinge of the folding carry handle, into the heat-set inserts at both ends of the tray (the flanged bushing takes the place of a washer) |
| **M3×12 countersunk** (DIN 7991) | 6 | ZipGrid hinge rails, from below into the pads on the floor (3 per side) |
| **M3 threaded rod** (50 cm is enough) | 1 | ZipGrid hinge pin: cut 2 × 128 mm and file the ends |
| **M3 lock nut** (DIN 985) + **M3 washer** | 4 + 4 | on both ends of the hinge pins. Tightness = the friction that holds the wing open/folded. |
| **Ø6×2 mm neodymium disc magnet** | 8 | folded-leg catch: 1 in the tip of each leg, 1 in the foot pod's leg recess. Pocket Ø6.3 × 2.2 mm. |
| Superglue (CA, gel) or 2-part epoxy | small amount | to fix the magnets in their pockets |
| Optional: ≤ 1 mm anti-slip adhesive pad | 4 | under the four foot pods. Reduces the tilt by ≈ 0.3°. |
| **M3×10 + M3 nut** | 4 | to fasten the 30 mm fan adapter to the rear wall (wall hole Ø3.6). The fan itself is fastened to the adapter with the screws from its box. |
| **M2.5×6 socket head cap screw** (DIN 912) | 4 (+4) | Pi, optionally the M.2 HAT+. Cuts its own thread in the Ø2.2 hole in the sled. |
| **M2.5×5 pan head** (DIN 7985) | 4 | I/O board, into the panel's standoffs from behind. Cuts its own thread in the Ø2.2 hole in the standoff. |
| **40-pin IDC female-to-female ribbon cable, 15 cm** (Joy-it RB-CON+01) | 1 | Pi GPIO → the rear pins of J1 on the I/O board. A straight-through (1→1) "GPIO extension" cable. |
| **FPC HDMI kit** (50 cm ribbon, micro HDMI up + down plug heads, HDMI up + down plug heads) | 1 | Pi HDMI1 → display (section 1) |
| **90° micro USB cable, 1 m** | 1 | display → Pi USB 2 |
| **USB-C angle adapter** (Delock 60048, 5 A) | 1 | into the Pi's USB-C port, female end facing forward |
| **Straight USB-C extension (M→F), 0.5 m, 5 A** (InLine 35776) | 1 | from the angle adapter to the rear of the case; the 27 W power adapter plugs into it |
| **L-shaped DC adapter, 5.5 × 2.1 mm, M→F** (Delock 80794) | 1 | the switch's power input; its female end faces the center of the case |
| **Female-to-male Dupont wire, 30 cm** (from the 40-piece set) | 2 | to extend the fan cable to J15 on the I/O board |
| Optional: thin self-adhesive felt tape (tesa 51618, 0.25 mm; two layers) | small amount | on the rear lip, if the glass rattles in the channel |
| Cat6 patch cable, 25 cm | 1 | Pi → switch (at the rear) |
| 12 mm panel push button, normally open (TRU COMPONENTS GQ12B-S) + 2 Dupont wires | 1 | power button (Pi 5 J2); 2 wires from the set on its screw terminals |

**Case fan (Joy-it, 30 mm):**
- Print `fan_adapter_30mm.stl` (separately and flat, ≈ 35 min, 6–7 g).
- Fasten the fan to the inner face of the adapter with its own 4 screws and nuts (adapter holes Ø3.2, 24 mm spacing).
- Fasten the adapter to the inside of the rear wall through the 4 fan holes in the wall, with 4 × M3×10 and nuts. It must blow air **outward** (the arrow on the fan housing must point outward).
- Extend the fan's 10 cm cable with 2 × 30 cm female-to-male Dupont wires and plug it into J15 on the I/O board: red to **pin 2 (5 V)**, black to **pin 1 (GND)**.
- This fan has no PWM lead; it runs at full speed from power-on. No fan line is needed in `config.txt`.
- If you have a 40 mm fan, use `fan_adapter_40mm.stl` in the same way.

The UH700's **own 1 m cable is long enough.** The path from the hub to the Pi's USB 3 port is ≈ 30 cm; coil the excess cable inside. No extension is needed.

---

## 4b. Cost (15 Dec 2026, incl. VAT, excl. shipping)

Section totals of the prices in the parts list (xlsx). The Raspberry Pi 5, the 27 W power adapter and the Ethernet cable coming from the router are not included; they are assumed to be already owned.

| Item | Price |
|---|---|
| **Devices to buy** | |
| TP-Link TL-SG108 V4, 8-port gigabit switch | €22.99 |
| TP-Link UH700, 7 × USB 3.0 hub | €33.99 |
| Raspberry Pi Active Cooler (SC1148) | €6.49 |
| Joy-it SBC-FAN-303010 case fan, 30 mm 5 V | €2.36 |
| 12 mm panel push button, momentary, 1 NO contact (TRU COMPONENTS GQ12B-S) | €6.49 |
| *Subtotal* | *€72.32* |
| **Cables** | |
| FPC HDMI ribbon cable, 50 cm | €2.50 |
| Micro HDMI (type D) plug head, angled upward | €3.90 |
| Micro HDMI (type D) plug head, angled downward | €3.90 |
| HDMI (type A) plug head, angled upward | €3.90 |
| HDMI (type A) plug head, angled downward | €3.90 |
| Micro USB cable, USB-A → micro-B angled 90° to the right, 1 m (SHIVERPEAKS) | €3.25 |
| USB-C angle adapter, 90° sideways, 5 A / 100 W (Delock 60048) | €7.47 |
| USB-C extension, straight, male → female, 0.5 m, 5 A / 100 W (InLine 35776) | €14.10 |
| DC 90° angle adapter 5.5 × 2.1 mm, male → female (Delock 80794) | €5.87 |
| Cat6 patch cable, 0.25 m (LogiLink CF2011U) | €0.98 |
| Dupont wires, male-female, 30 cm, pack of 40 (Renkforce JKMF403) | €2.49 |
| 40-pin GPIO ribbon cable, female-female, 15 cm (Joy-it RB-CON+01) | €5.48 |
| *Subtotal* | *€57.74* |
| **Display and storage** | |
| HAMTYSAN 10.1" HDMI touch display (HCIK101V.CC) | €66.00 |
| microSD card, SanDisk Ultra A1, 32 GB | €17.90 |
| *Subtotal* | *€83.90* |
| **Screws and small hardware** | |
| M3 heat-set insert, M3 × 5.7, pack of 100 (ruthex RX-M3x5.7) | €8.99 |
| M3 × 10 socket head cap screw (DIN 912, A2) | €1.71 |
| M3 × 12 socket head cap screw (DIN 912, A2) | €0.72 |
| M3 × 12 countersunk screw (DIN 7991, A2), pack of 100 | €4.79 |
| M3 × 16 socket head cap screw (DIN 912, A2) | €0.70 |
| M3 × 45 socket head cap screw (DIN 912, A2), pack of 100 | €11.99 |
| M3 nut (DIN 934) | €0.20 |
| M3 lock nut (DIN 985), pack of 100 | €2.29 |
| M3 washer (DIN 125, Ø3.2), pack of 100 (Reyher) | €1.25 |
| M3 threaded rod, 50 cm (Reely 10589) | €1.95 |
| M2.5 × 6 socket head cap screw (DIN 912, A2) | €0.90 |
| M2.5 × 5 pan head screw (DIN 7985) | €0.24 |
| Neodymium disc magnet Ø6 × 2 mm, N45 (pack of 10) | €3.10 |
| Superglue (UHU blitzschnell MINIS gel, 3 × 1 g) | €6.99 |
| Optional: thin adhesive felt (fleece) tape, 0.25 mm × 19 mm × 15 m (tesa 51618) | €10.29 |
| *Subtotal* | *€56.11* |
| **I/O board (to order)** | |
| I/O board PCB: 5 bare boards, 2 of them with SMD assembly (2 layers, 120 × 64 mm) | €60.00 |
| Pi 40-pin stacking header, 8.4 mm socket, 15 mm pins (J1) | €1.60 |
| Pin header, 1 × 40, breakable, 2.54 mm | €1.20 |
| 2 × 5 box header, straight, 2.54 mm | €2.40 |
| 2 × 5 SMD header, 1.27 mm (SWD Cortex-10, J8) | €0.50 |
| *Subtotal* | *€65.70* |
| **Filament** | |
| PETG filament 1.75 mm, 1 kg (3DJAKE easyPETG, black) | €49.98 |
| *Subtotal* | *€49.98* |
| **Total** | **€385.75** |

- €60.00 of the total is the JLCPCB estimate (€50–70; the exact amount is shown in the cart). The optional felt tape (€10.29) is also in the total.
- Without the display, microSD card and cables ≈ €244. Without the I/O board as well ≈ €178.
- Some of the screws are sold as packs of 100 or with a minimum order of 10; the prices are those of the pack bought.
- Shipping: free at Conrad above €59.50; €3 at Galaxus below €30; charged separately at the other shops. Shops: Conrad, BerryBase, reichelt, Galaxus, 3DJake, voelkner, supermagnete, Hornbach, Amazon, JLCPCB.
- The ZipGrid tiles themselves are not included (they are printed from the ZipGrid package).
- 2 × 1 kg of PETG is enough: main plate 932 g + feet 74 g + handle 27 g + ZipGrid wings 122 g ≈ **1,155 g**.

---

## 5. Assembly sequence
1. **Fit the heat-set inserts:**
   - 7 into the blocks on the overlap tongue of the right half (base 3, rear 3, top 1)
   - 4 into the sled rails on the inside of the rear wall (3 in the left half, 1 in the right half)
   - 4 from the outside into the I/O bosses on the left side wall
   - 12 from below into the 12 small foot pod pads under the base (6 per half: 4 at the front, 2 at the rear). The hole in the front pads extends 1 mm into the base; set the insert so its end is flush with the pad.
   - 6 from below into the 6 ZipGrid pads on the bottom edge of the side walls (3 per half). If you are not fitting ZipGrid wings, these can stay empty.
   - 2 from the side into the two ends of the handle tray (1 per half). The hole is horizontal; set the insert so its end is flush with the end face of the tray.
2. Mount **the fan** with its adapter on the rear wall of the left half, from the inside (section 4).
   - The airflow arrow on the fan must point **outward**.
   - Plug in the 2 Dupont extensions and lay the cable along the side wall toward the left side window.
3. Fit **the power button** into the 12 mm hole at the rear.
4. **Display (HAMTYSAN):**
   - Test it on the bench first: connect it to the Pi with the FPC cable and the 90° micro USB cable. The picture (1024 × 600) and touch must work (section 6).
   - Do not use the display's stand or the cables from the box. Nothing is screwed into the screw holes on the back.
   - Hold the display in landscape, with **the edge that carries HDMI and micro USB on the left** (the Pi side). If the connectors face sideways, the picture is the right way up; if it needs rotating, rotate it in software.
   - Plug the FPC's HDMI plug head (Up or Down, whichever one turns the cable toward the back of the display) and the 90° micro USB into the display. Both cables must turn toward the back of the display, pointing down.
   - Slide the display into the channel of the left half from the side. The front glass seats on the flat surface, the back on the lips at the corners and along the top/bottom edges. In the 121 mm gap in the middle, the plugs on the left edge clear the stop.
   - Let the FPC ribbon and the micro USB cable drop down behind the display toward the rear-left corner (the Pi bay). Do not fit the FPC's micro HDMI plug head to its end yet; the ribbon passes through more easily on its own.
   - If the display rattles in the channel, stick a 0.5 mm felt strip on the rear lip.
5. Fit **the hub** into the right half.
   - Place the hub on top of the ribs with its ports facing forward.
   - Push it to the right from the seam side. It must go under the lip at the right end and rest against the end wall.
   - Plug in the Micro-B cable and the 12 V plug from the rear and lay both toward the rear.
   - The rear stop holds only 2.5 mm of the hub's bottom edge. The plugs pass over it.
6. **Join the halves.**
   - Slide the right half, with the hub in it, onto the left half. The hub goes under the lip at the left end.
   - Fit 7 × M3×10: 3 from the base, 3 from the rear, 1 from the floor of the handle tray.
7. **Switch sled first** (the order changed in v14):
   - Plug the L-shaped DC adapter into the switch's power input; its female end must face the **middle** of the case. Plug the plug of the switch's power adapter into it.
   - If the power input is at the **right** end (this is what the TP-Link manual shows; it ends up on the left when you look at the case from the rear): make a U in the cable right behind the plug, take it past the front of the switch to its right side, push the sled in, and seat the cable in the open-bottomed slot in the rear right corner.
   - If the power input turns out to be at the **left** end: the cable will run through the corridor between the Pi and the switch. Push the sled in and leave the cable in the corridor; in step 9, bring it out through the slot of the Pi sled.
   - Secure with 2 × M3×10.
8. **Prepare the Pi sled.**
   - Mount the Pi on the sled (4 × M2.5×6) and fit the Active Cooler.
   - If you want, mount an M.2 HAT+ on the posts in front of it.
   - Plug **the 40-pin ribbon cable** into the Pi (red wire at pin 1). Fold the cable forward and upward.
   - Connect the J2 button wires (the 2 Dupont wires coming from the button's screw terminals). J2 on the Pi 5 is only 2 bare holes: first solder 2 pins from the spare 1 × 40 header into it.
   - Plug **the USB-C angle adapter** (Delock 60048) into the Pi's USB-C port; its female end must face the **front** of the sled (if it faces the rear, the plug collides with the HDMI plug head).
   - Plug the male plug of **the straight extension** into the adapter. Turn the cable back in a wide U just in front of the strain relief and run it to the rear **over** the plug and the adapter; fix it on top of the plug with a cable tie or tape. If the U is too tight, lay the cable over the front section of the sled (the HAT position).
   - Past the adapter, shift the cable toward the switch side so it passes beside the HDMI1 port (the HDMI plug head will be plugged in there).
9. Push **the Pi sled** into the left bay from the rear.
   - Stop when ≈ 7 cm of the sled is still outside the bay. Pull the end of the FPC ribbon out through the rear opening, fit the micro HDMI "UP" plug head to the ribbon, then plug the head into the Pi's **HDMI1** port (the micro HDMI on the Ethernet side). The ribbon runs upward. If you plug it in with the sled further out, the 50 cm ribbon may not reach.
   - Stack the cables that will exit the case (the USB-C extension, the display's micro USB, the hub's Micro-B and 12 V cables; also the switch's power cable if it is on the left) on the floor of the bay, in line with the **open-bottomed 9 mm slot** in the sled panel.
   - Push the sled all the way in. Gather the excess FPC ribbon upward, behind the display; it must not get under the sled. Secure with 2 × M3×10.
   - Outside: plug the hub's Micro-B cable into the Pi's blue (USB 3) port and the display's micro USB into the Pi's black (USB 2) port. Connect the patch cable between the Pi and the switch.
   - Plug the 27 W power adapter into the female end of the USB-C extension.
10. **I/O panel:**
    - Fasten the I/O board to the panel's 4 standoffs from behind with 4 × M2.5×5.
    - Pull the end of the ribbon cable inside the case out through the side window and plug it onto the **rear** pins of J1. The red wire must be on the pin 1 side, which is marked on the panel with an orange dot.
    - Plug the fan cable into J15 on the back of the board (red pin 2, black pin 1).
    - J22 stays unused.
    - Insert the panel into the window and secure with 4 × M3×10.
11. Edit `config.txt` as described in section 6.
12. **Feet** (prepare the front foot pods as described in section 5b), then fit the four foot pods from below:
    - Front: `foot_front_right` on the right, `foot_front_left` on the left. The pin side goes to the front and the head of the pin screw faces the side wall of the case. 4 × M3×12.
    - Rear: `foot_rear_right` on the right, `foot_rear_left` on the left. 2 × M3×12.
    - The pockets in the top face of the foot pod seat on the pads in the correct orientation only; the foot pod must sit against the base with no gap.
13. **ZipGrid wings** (optional, section 5d): assemble the hinge on each side and fasten the rail from below with 3 × M3×12 countersunk screws.
14. **Folding carry handle** (section 5c): lay the handle in the tray and fasten its two ends to the ends of the tray with 2 bushings and 2 × M3×16.

![exploded view](renders/exploded.png)

---

## 5b. Feet and display angle

![tilt modes](renders/tilt_legs.png)

| Setting | Which legs are open | Display |
|---|---|---|
| level | all folded | upright, case 16 mm above the desk |
| 6° | the two **short** legs (inner recesses) | tilted back 6° |
| 12° | the two **long** legs (outer recesses) | tilted back 12° |

For a given setting, open the same leg on both front foot pods. If both pairs are open at once, the long legs carry the load and the result is 12°.

**Use:**
- **To open:** lift the front of the case a few cm. Pull the free end of the leg down from below with a fingernail; the magnet lets go. Stop when the leg rests against the stop, then set the case down.
- An open leg is not vertical; it leans **4° forward**. The weight of the case presses it against the stop, so the leg does not close by itself.
- **To close:** lift the front of the case and push the leg toward the rear. The magnet holds the leg in its recess.
- Opening a leg at its free end takes ≈ 3–4.5 N (easy with a fingernail). One magnet pair pulls with ≈ 4–5 N; the leg's own weight is only ≈ 0.02 N.

![12 degrees, from below](renders/legs_12_from_below.png)

*12°: long legs open. All four foot pods have the same shape; the pads and screws are inside the foot pod.*

![front foot pod](renders/foot_detail.png)

*Right front foot pod turned upside down: short leg open, long leg folded. The silver discs are the magnets.*

**Preparing the front foot pods (per foot pod):**
1. **Fit the magnets.**
   - Glue one magnet into each of the Ø6.3 pockets in the ceilings of the foot pod's two recesses.
   - **Polarity matters.** Let a second magnet drop onto the magnet you glued into the foot pod; it attaches itself with the correct face. Mark the exposed (top) face of this second magnet with a pen.
   - Glue it into the pocket at the free end of the leg so that the marked face is **at the bottom of the pocket**.
   - Do the same for each of the four legs. Do not fit the legs before the glue has set.
2. **Place the legs in the recesses.**
   - The long leg goes into the recess near the outer end, where the pin screw enters; the short leg goes into the inner recess.
   - The leg must be in the folded position: knuckle toward the front, free end toward the rear, magnet face toward the ceiling of the recess. The leg enters the recess in this orientation only.
3. **Fit the pin.**
   - Push the M3×45 screw through the countersunk hole at the outer end of the foot pod. The screw passes through the knuckles of both legs and cuts its own thread in the last knuckle.
   - Stop when the head seats; do not overtighten, or the plastic thread strips.
   - Both legs must rotate freely, resting against the stop when open and against the magnet when folded.

---

## 5c. Folding carry handle

![handle section](renders/handle_section.png)

There is a shallow tray on top. When folded down, the U-shaped handle sits recessed in the tray. When raised, its hinge is directly above the center of gravity (Y 87); the case hangs level without tipping forward or backward.

| | Dimension |
|---|---|
| Tray | X ±64, Y 79–161, 13.5 mm deep; top edge with a 1 mm chamfer |
| Handle thickness (folded down) | 12 mm; 0.5 mm below the top surface when folded down |
| Arms | 8 mm thick, 55 mm from the hinge to the grip bar |
| Grip bar | 16 × 12 mm, top edges rounded |
| Grip span (between the arms) | 111 mm |
| Finger clearance (under the bar with the handle raised) | 40.5 mm |
| Finger gap at the rear (for gripping the folded handle) | 11 mm |
| Hinge | Y 87, Z 273.5; M3 heat-set insert + M3×16 + flanged bushing, at each end |
| Top wall around it | 2.8 mm (rest of the case 1.6 mm); X ends of the thick region at 45° |

- Toward the front, the handle rests against the front edge of the tray at ≈ 107°. This is the natural stop; when released, it drops back into the tray.
- The slots in the tray floor remain as hot-air outlets.
- The top screw of the joint between the halves is fitted through the tray floor (X −7.5, Y 120). The folded handle does not cover it.

**Printing:**
- The handle is in `handle_plate.3mf` and prints flat, lying on the bed in its folded position. The underside of the hinge end of the arms is flat and the holes are teardrop-shaped; no supports are needed.
- The bushings print upright, flange on the bed.
- Because the handle carries the case, print it with **4 walls, 35% gyroid**.
- Because the case prints with X vertical, the end walls of the tray flare out at 45° on the outside. The holes for the hinge inserts are vertical during printing.

**Strength** (`verification/handle_fem.py`):
- Load: 2.2 kg case, **3 g → 65 N** for abrupt lifting and jolts.
- Model: the top wall as a Kirchhoff plate (Morley element, 1.5 mm mesh), simply supported along its edges. The tray (a 13.5 mm deep box and its end wedges) was treated as a rigid region, and the load was spread over the top footprint of the end wedges. The stiffness of the side, front and rear walls was not taken into account. The results are therefore conservative (the real stress is lower).
- Because the case prints with X vertical, stress in the X direction is **interlayer** (the weak direction) and stress in the Y direction is **in-layer**.

  | Top wall | Interlayer (X): through two hinges / through one hinge | In-layer (Y): two / one |
  |---|---|---|
  | 1.6 mm | 12.7 / 17.4 MPa | 11.6 / 17.2 MPa |
  | **2.8 mm (v15)** | **5.7 / 8.6 MPa** | **4.9 / 6.6 MPa** |

  ![handle tray stress](renders/handle_stress.png)

- "Through one hinge" is the worst case: even with your hand at one end of the bar, the two hinges share the load.
- Typical PETG values: ≈ 45–50 MPa in-layer, ≈ 15–25 MPa interlayer if printed well.
  - In a hard 3 g jolt the highest interlayer stress is 8.6 MPa: a margin factor of ≈ 1.7 even against the lower limit.
  - In a gentle lift (1 g) the stresses are one third of that (≈ 3 MPa).
- The limits depend on layer adhesion. Print the case halves at 240–250 °C with the part cooling fan at 30% at most.

**Assembly:**
1. Fit one M3 heat-set insert from the side into each end of the tray (section 5, step 1). The hole is horizontal; set the insert so its end is flush with the end face of the tray.
2. Fit the bushing into the hole of the arm with **the flange facing the middle of the tray**. The flange takes the place of a washer.
3. Lay the handle in the tray. Pass the M3×16 through the bushing and tighten it into the insert. Because the screw is horizontal, the short end of the L-shaped hex key goes in horizontally and the long end sticks up out of the tray.
4. Once the screws are tight, the bushing is clamped against the end of the tray and the arm rotates freely on the bushing (0.2 mm axial clearance). If the arm binds, lightly sand the flange side of the bushing.

**Use:**
- For carrying, fold the folding legs and the ZipGrid wings.
- Raise the handle using the finger gap at the rear. Once it is upright, grip it and lift.
- When released, the handle drops back into the tray.

**Test it before carrying the case for the first time.** Lift it sharply by the handle a few times with the case empty, then with it fully loaded. If there is any whitening or crackling around the hinge, at the tray edge or in the top wall, do not use it.

---

## 5d. ZipGrid side wings

![ZipGrid wing](renders/v15_11_zipgrid_right_detail.jpg)

Each side has a hinge rail (screwed to the case) and a frame (lying on the desk). The frame holds one ZipGrid tile (100 × 100 × 8 mm) at desk level:
- **its front and rear edges** with 3.6 mm lips
- **its case-side edge** with the inner rail and the tongue above it
- **its outer edge is free.** More tiles are added outward with ZipGrid's own edge locks and rest on the desk.

| Part | Qty | Print |
|---|---|---|
| `zg_frame_right`, `zg_frame_left` | 1 + 1 | upside down (top face on the bed), 101 × 116 × 12 mm |
| `zg_rail_right`, `zg_rail_left` | 1 + 1 | upright (bottom face on the bed), pad pockets open at the top |
| `zg_knob` (knob) | 4 | upside down (top face on the bed) |
| `zg_tip_D_dense`, `_S_small`, `_M_medium`, `_L_large` | 2 each | upside down (lettered face on the bed) |

**Dimensions:**
- The hinge axis is 8 mm outside the side wall of the case and 6 mm above the desk. There are 7 knuckles (4 on the frame, 3 on the rail) with 0.4 mm between them.
- The rail rises to the bottom edge of the case. The 3 pads on the side wall seat in the rail's pockets and are not visible from outside.
- When open, the tile starts 15.8 mm from the side of the case; total width ≈ 502 mm.
- When folded, the frame stands upright against the side wall with a 2 mm gap between them. Its top end is 103 mm above the desk, 11 mm below the left I/O panel. The side air intakes and the I/O panel remain clear.

**Lock pin: one knob, four tips.**
- The tongue has a single slot parallel to the inner edge of the tile (15.6 mm wide, spanning 5–95 mm of the tile). The tip seats in the slot and cannot rotate. The eccentric peg on its underside enters the hole in the tile, so the tile cannot slide outward.
- The knob (Ø24, grooved) is a tight fit on top of every tip.
- Tips:

  | Tip | Tile | Hole | Distance of the hole from the tile edge |
  |---|---|---|---|
  | **D** | dense | 3.4 mm | 12 mm |
  | **S** | small, handle, zipper | 5 mm | 12 mm |
  | **M** | medium | 6.8 mm | 15 mm |
  | **L** | large | 9.6 mm | 20 mm |

- The arrow on top of the tip points to the side where the peg is. The tip drops into the hole in the correct orientation only.
- 2 pins per wing are enough. They can be fitted at any row along the slot that has a hole.
- If the knob is too tight, lightly sand the top edge of the tip; if it is loose, wrap one turn of tape around the tip.

**Tile orientation:** On ZipGrid tiles the hole grid is offset toward one corner. The two near edges are 12 mm (dense, small), 15 mm (medium) or 20 mm (large) from the holes; the opposite edges are farther away. Put **one of the near edges on the case side**; the pins are dimensioned for this edge.

**Assembly (for each side):**
1. Cut 128 mm off the threaded rod and file the ends.
2. Place the frame and the rail side by side so that the knuckles interleave (the two outermost knuckles belong to the frame). Pass the rod through and fit a washer and a lock nut on each end.
3. Tighten the nuts just enough that the folded wing does not open under its own weight but still turns easily by hand.
4. Place the rail under the case: the three pads enter the rail's pockets. Fasten from below with 3 × M3×12 countersunk screws. Right parts go on the right (viewed from the front), left parts on the left.

**Use:**
- **Fitting a tile:** open the wing, slide the tile from the outside toward the case under the lips, and stop when it reaches the inner rail. Fit the pins through the slot into the holes.
- **Folding:** remove the pins and the tile, then lift the outer end of the frame. At 90° it stands parallel to the side wall.
- **Tilted modes (6° / 12°):** fold the wings first, then open the legs. When the case is tilted, the hinge axis tilts too and the frame does not sit flat on the desk.
- **When carrying**, fold the wings; an open wing hangs down.

---

## 6. Communication panel and I/O board (`io_board/`)

![panel map](renders/io_panel_map.png)

In the map:
- The panel is shown from the outside; the front of the case is on the right.
- **The orange dot marks pin 1.**
- The labels are engraved into the panel with a 45° V profile. This way no bridges are needed when the panel is printed face down.

### Ports
| Ref | Label | Pins (1 → n) | Pi GPIO |
|---|---|---|---|
| J3, J4 | I2C1 (Qwiic) | GND, 3V3, SDA, SCL | 2, 3 |
| J5 | I2C3 (Qwiic) | GND, 3V3, SDA, SCL. The board has 4.7 k pull-up resistors (can be disconnected with JP4/JP5). | 22, 23 |
| J6 | I2C1 (2.54) | GND, 3V3, SDA, SCL | 2, 3 |
| J7 | UART0 | GND, CTS, 3V3, TX, RX, RTS. Acts like the Pi's FTDI cable. | 14, 15, 16, 17 |
| J8 | SWD | Cortex-10 (1.27 mm): 1 VTref, 2 SWDIO, 4 SWCLK, 10 nRESET, 3/5/9 GND. JP7 for VTref (open). | 27, 6 |
| J9 | 1-Wire | GND, DQ (4.7 k pull-up, JP6), 3V3 | 26 |
| J14 | PWM | GND, 5V, PWM0 (servo pinout) | 12 |
| J12 | PWR | GND, 3V3 (0.5 A PTC), 5V (2 A PTC, shared with the fan, J14 and J22), GND | — |
| J22 | 5V output (**on the back of the board**, inside the case; not on the panel) | 5V, 5V, GND. Powered the display in v13; unused in v14. | — |
| J10 | SPI0 | GND, 3V3, SCLK, MOSI, MISO, CE0, CE1, CS2 | 11, 10, 9, 8, 7, 24 |
| J11 | SPI1 / I2S | GND, 3V3, SCLK/DOUT, MOSI/DIN, MISO/LRCLK, CE0/BCLK | 21, 20, 19, 18 |
| J13 | CTRL | GND, 3V3, DUT_RST, DUT_BOOT, EXP4…EXP7 | TCA9555 |
| J1 | GPIO 40 | Identical to the Pi's 40 pins. Viewed from outside, the top row is odd (1, 3 … 39) and the bottom row even (2 … 40); pin 1 is at the top left. | all |

### MUX (multiplexer) inputs J16–J21
All six are the same **2×5 keyed IDC socket** (2.54 mm):

| Pin | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| | 3V3 | GND | A | B | C | D | SEL0 | SEL1 | SEL2 | EN |

| Port | A | B | C | D | EN (TCA9555) | Example multiplexer |
|---|---|---|---|---|---|---|
| **I2C** (J16) | SDA1 | SCL1 | SDA3 | SCL3 | P0.0 | TCA9548A (8-channel I2C switch, EN → RESET) |
| **SPI0** (J17) | SCLK | MOSI | MISO | CS3 (GPIO25) | P0.1 | 74HC138 (SEL → 8 separate CS, EN → E̅) |
| **SPI1/I2S** (J18) | SCLK | MOSI | MISO | CE0 | P1.2 | 74HC138 / 74HC4051 |
| **UART** (J19) | TX2 (GPIO4) | RX2 (GPIO5) | DUT_RST | DUT_BOOT | P1.1 | 74HC4052 (4 DUTs) or 2 × 74HC4051 (8 DUTs) |
| **SWD** (J20) | SWCLK | SWDIO | DUT_RST | DUT_BOOT | P1.3 | 74HC4052 / TS3A5018 |
| **1W/PWM** (J21) | 1-Wire (GPIO26) | PWM0 | — | — | P1.4 | 74HC4051 (8:1) |

- SEL0–SEL2 are common to all MUX ports (TCA9555 P1.7, P1.6, P1.5). Each port has its own EN line.
- In a multi-channel test fixture, for example with 8 DUTs, a single 3-bit address routes all protocols to the same DUT.

### On-board expander
- **TCA9555 on I2C1 at address 0x27.** The address is changed with JP1–JP3.
- Pin assignment:

| TCA9555 pin | Connection |
|---|---|
| P0.0 | EN_I2C |
| P0.1 | EN_SPI0 |
| P0.2 | DUT_RST |
| P0.3 | DUT_BOOT |
| P0.4–P0.7 | EXP4–EXP7 (J13) |
| P1.0 | fan tach (checks whether it is spinning) |
| P1.1 | EN_UART |
| P1.2 | EN_SPI1 |
| P1.3 | EN_SWD |
| P1.4 | EN_1WPWM |
| P1.5 | SEL2 |
| P1.6 | SEL1 |
| P1.7 | SEL0 |

- **DUT_RST / DUT_BOOT must be used as open-drain.** To release the line, set it as an input; to assert it, set output = 0:
  ```
  gpioset --drive=open-drain -c <pca9555 chip> 2=0
  ```
  The DUT's own pull-up resistor pulls the line high.

### `/boot/firmware/config.txt`
```
dtparam=i2c_arm=on                      # I2C1: Qwiic J3/J4, J6, TCA9555
dtoverlay=pca953x,pca9555,addr=0x27     # the expander appears as a gpiochip
dtoverlay=i2c3-pi5,pins_22_23           # I2C3: Qwiic J5
dtparam=spi=on                          # SPI0 (CE0/CE1). CS2/CS3 (GPIO24/25) are driven in software
dtoverlay=spi1-1cs                      # SPI1, CE0 = GPIO18 (do not enable this if you will use I2S)
dtoverlay=uart0-pi5,ctsrts              # UART0 (GPIO14/15, CTS/RTS 16/17)
dtoverlay=uart2-pi5                     # UART2 (GPIO4/5), UART MUX port
dtoverlay=w1-gpio,gpiopin=26            # 1-Wire
dtoverlay=pwm-gpio-fan,fan_gpio=13,fan_temp0=45000,fan_temp0_speed=100,fan_temp1=55000,fan_temp1_speed=150,fan_temp2=65000,fan_temp2_speed=200,fan_temp3=72000,fan_temp3_speed=255
```
The display (HAMTYSAN) needs no extra line; it reports its resolution itself over HDMI. When testing on the bench:
- If there is no picture or the resolution is wrong, append `video=HDMI-A-2:1024x600@60` to the end of the line in `/boot/firmware/cmdline.txt`. Because the display is on **HDMI1**, its name is `HDMI-A-2`.
- If a "power supply" warning appears at boot or the display cannot draw enough current from USB, add `usb_max_current_enable=1` to `config.txt` (section 1b). Only with the official 27 W power adapter.
- Touch works as USB HID without a driver.
- **If the picture needs rotating:** on the desktop, *Preferences → Control Centre → Screens*, right-click the `HDMI-A-2` rectangle → *Orientation*. Without a desktop: `video=HDMI-A-2:1024x600@60,rotate=180`. If you rotate it, you may also have to rotate touch the same way (the desktop does this by itself).
- If you want to use hardware PWM for PWM0 (J14, GPIO12):
  ```
  dtoverlay=pwm-2chan,pin=12,func=4,pin2=13,func2=4
  ```
  Enabling this also turns GPIO13 into hardware PWM. In that case remove the `pwm-gpio-fan` line and drive the fan using option B in section 7.
- **SWD (OpenOCD):**
  ```
  adapter driver linuxgpiod
  adapter gpio swclk 6 -chip N
  adapter gpio swdio 27 -chip N
  transport select swd
  ```
  The value of `N` is the chip that appears as `pinctrl-rp1` in the `gpiodetect` output. Because nRESET is on the expander, reset with: `gpioset … 2=0` → `gpioset … 2=1`.

### Warnings
- **All signals are 3.3 V; there is no level shifter.** Connect 5 V or 1.8 V DUTs through a level shifter (see the additional equipment list).
- There is a self-resetting fuse of **0.5 A on the 3V3 output and 2 A on the 5V output**. The 5 V rail is shared by the case fan (0.12 A), J12, J14 and J22. Because the display is no longer powered from here, you can draw ≈ 1.5 A from J12/J14; the total through the Pi's GPIO 5V pins must not exceed that. The total 3V3 load must not exceed ≈ 300 mA, because it shares the Pi's 3.3 V regulator.
- **Do not plug a real FTDI cable into J7.** J7 already behaves as the "cable side"; it connects to the DUT's FTDI header with a straight 6-way cable. Pin 3 of an FTDI cable is 5 V and back-feeds the Pi's 3.3 V rail.

### Ordering the board (JLCPCB)
- **Gerber:** `io_board/production/io_board_gerber_JLCPCB.zip`. 2 layers, 1.6 mm, 120 × 64 mm, 4 × M2.5 corner holes.
- **SMD assembly:** upload `io_board_BOM_JLCPCB_SMD.csv` and `io_board_CPL_JLCPCB_SMD.csv` to JLCPCB. They contain only the 36 SMD parts to be assembled, with their LCSC numbers (12 part types; 5 of them "extended"). The list of all parts is `io_board_BOM.csv`.
  - Order: 5 boards, 2 of them assembled, "Economic" assembly, top side only. Estimated cost including VAT and customs ≈ €60 (section 4b).
  - **The Qwiic sockets** (JST BM04B-SRSS-TB, LCSC C160390) were out of stock at LCSC on 15 Dec 2026. If they are still not in stock, select C2904986 instead (DEALON 1.0-4PS; SH-series equivalent, 6 mm body) and check the footprint in the assembly preview.
  - For shipping, choose "DDP" or "Global Standard Direct Line"; otherwise the carrier charges at least €15 extra for customs.
  - In the 3D preview, **check the rotations**, especially TCA9555, SOT-23-5, the Qwiic sockets and the SWD header.
  - The Samtec FTSH-105-01-L-DV-K land pattern was used for the Cortex-10 header. If you choose an equivalent header, compare the pad dimensions.
- **To be hand-soldered:**
  - All available at reichelt (links in the xlsx, €5.70 in total).
  - J1: 2×20 *stacking* socket (reichelt RPI HEADER 40: 8.4 mm socket, 15 mm pins). The female side is at the front; the long pins stick out at the back.
  - Pin headers (cut from 2 × 1×40 strips) and 6 pcs of 2×5 box header (BKL 10120554).
  - J8 SWD header (W+P 46-7072-010, 1.27 mm SMD). This header has no keying; watch pin 1 when plugging in the cable. If you want the keyed Samtec, JLCPCB can assemble it (LCSC C5155080, ≈ +€5).
  - J15 fan socket: on the **back** of the board; 4 pins from the pin strip are enough (the fan connects with Dupont wires). Trim the pin ends if they are longer than 3 mm.
  - J22 display power header (1×3, 2.54 mm, on the **back** of the board; plastic body at the back, short ends at the front). The ends on the front side must not exceed 2 mm; the panel has a 0.6 mm pocket.
- **Verification of the board design:**
  - 65 parts, 79 nets. (v10: J22 added, F2 = Bourns MF-NSMF200-2.)
  - KiCad 7 DRC: **0 unconnected pads**, no clearance violations. The remaining 65 entries are only "library not registered on this computer" warnings, not design errors.
  - Routing was done with a grid router I wrote myself (A* + PathFinder). Freerouting could not be run in this environment.
  - Result: 1378 track segments, 174 vias, GND pour on both sides. The 5 V trace of J22 (0.8 mm, front side) was added by hand from the 5 V pin of J12; the rest of the routing is identical to v9.
  - The netlist exported from the schematic and the pad nets on the board match exactly.
- **To regenerate** (requires KiCad 7 and the pcbnew Python module), run in order inside `io_board/`:
  1. `gcc -O2 -shared -fPIC astar.c -o libastar.so` (the C core of the router)
  2. `design.py`
  3. `gen_sch.py`
  4. `kicad-cli sch export netlist`
  5. `gen_pcb.py`
  6. `router2.py 2 routes_s2.json`
  7. `finalize.py routes_s2_td2.json` (= `routes_s2.json` + J22 trace)
  8. `export_outputs.py`

---

## 7. Cooling plan

**Airflow path:**
- Intake from the front and from below:
  - floor slots under and behind the hub
  - floor slots in front of the Pi sled
  - slots in the lower front corner of both side walls
- Air rises past the hub, Pi, switch, I/O board and the back of the display. Behind the display, beyond a depth of 15.5 mm, there is at least ≈ 150 mm of free air.
- Exhaust at the top rear: **the Joy-it 30 mm fan blows outward**. The slots in the floor of the handle tray also act as a passive chimney.
- The fan grille is ≈ 42% open. The bars are braced with two vertical ties so they do not break during printing.

**Heat load (approximate):**

| Source | Power |
|---|---|
| Pi 5 at full load | ≈ 10 W |
| Display (HAMTYSAN, 5 V ≈ 1 A) | ≈ 5 W |
| TL-SG108 | ≈ 4 W |
| UH700 | ≈ 2 W |
| Other | ≈ 1 W |
| **Total** | **≈ 22 W** |

**How much does the air inside the case heat up?**
- Calculation: ΔT ≈ Q / (ρ·c<sub>p</sub>·V̇ + wall loss ≈ 2 W/K).
- The catalog does not give the flow rate of the Joy-it 30 mm fan. Fans of this size and speed typically deliver ≈ 6–10 m³/h. Because of the 28 mm opening in front of the 60 mm grille, ≈ 50–60% of that is usable.

| Condition | Effective flow rate | Internal air, above room temperature |
|---|---|---|
| Joy-it at full speed (7500 rpm, always on) | ≈ 3–5 m³/h | **≈ +6–7 K** |
| Fan off (chimney only) | — | ≈ +10 K on average, more in the upper region |
| For comparison: the Noctua NF-A6x15 from v13 at full speed | ≈ 14 m³/h | ≈ +3–4 K |

In open air with the Active Cooler, the Pi 5 SoC stays at around ≈ 60–65 °C at full load. Inside the case, expect ≈ 6–7 K above that (≈ 67–72 °C); this stays below the 85 °C at which the Pi 5 starts to throttle. If you plan to run the Pi at full load continuously, or the room is hot, a 40 mm fan (`fan_adapter_40mm.stl`) or the 60 mm PWM fan from v13 keeps it cooler; the 60 mm fan mounts directly on the wall holes.

**Fan control:**
- The Joy-it fan is connected to the 5 V and GND pins of J15; it has no PWM lead and always runs at full speed.
- The PWM circuit on the I/O board (GPIO13 → 74LVC1G07 → PWM pin of J15) and the tacho line (TCA9555 P1.0) are in place. If you fit a 4-wire PWM fan later:
  - **A:** the `pwm-gpio-fan` line in `config.txt`. The fan adjusts itself to the Pi's temperature curve: 40% at 45 °C, 100% at 72 °C. Requires Raspberry Pi OS kernel ≥ 6.6.62.
  - **B (quiet, 25 kHz hardware PWM):** the `pwm-2chan` line, followed by a script that writes `period = 40000` and a temperature-dependent `duty_cycle` to `/sys/class/pwm/pwmchipX/pwm1`.
  - If a PWM fan is left unconfigured, it **stops** (GPIO13 is pulled down by default).
- With the Joy-it, the `pwm-gpio-fan` line is unnecessary but harmless; remove it if you want GPIO13 free for other use.
- The Active Cooler is independent of this. It runs from the Pi's own fan socket, on its own curve (`dtparam=fan_temp0…`).

---

## 8. Additional equipment (for test, verification and firmware)

| Equipment | Used for |
|---|---|
| Qwiic / STEMMA QT cables (JST-SH 4-pin) | I2C1/I2C3 sensors and boards |
| Dupont jumpers (F-F, M-F) | 2.54 mm headers |
| 2×5 IDC ribbon cable (2.54 mm) + female IDC socket | from the MUX ports to multiplexer boards |
| Cortex-10 (2×5, 1.27 mm) SWD cable + 1.27 → 2.54 adapter | SWD targets |
| Level shifter: TXS0108E / TXB0104 (push-pull), PCA9306 or BSS138 board (I2C) | 1.8 V / 5 V DUTs |
| TCA9548A I2C multiplexer | I2C devices with the same address |
| 74HC4051 / CD74HC4067 analog multiplexer, 74HC4052 | fanning out UART, SWD, 1-Wire and PWM to 4–16 DUTs |
| 74HC138 decoder | 8 separate CS lines on SPI |
| MCP2515 / MCP2518FD CAN board (SPI), MAX3485 RS-485 board (UART) | CAN / RS-485 targets |
| ADS1115 16-bit ADC (I2C) | voltage measurement |
| Logic analyzer (8 channels, ≥ 24 MHz) | protocol debugging |
| Raspberry Pi 5 camera FFC cable (22 → 15 pin) | the Pi's **CAM/DISP 0** or **1** socket (both free; the display is on HDMI), out through the FFC slot in the sled's rear panel |
| M.2 HAT+ (PCIe) | the 4 posts at the front of the sled |
| Optional: 0.5 m USB 3.0 A–Micro-B | to shorten the hub cable |

---

## 9. How it was verified
- **Mesh:** all 22 parts (5 main parts, 4 foot pods, 2 leg types, the handle and its bushing, 9 ZipGrid parts) are closed (watertight). The single plate was sliced both as 3MF and as STL.
- **Reproducibility:** `build.py` was run from scratch in an empty folder; all 77 STL files came out byte-for-byte identical to the delivered ones (v15.2).
- **Slicing (PrusaSlicer 2.7):**
  - The main plate, the two split plates, the feet plate (default settings), the handle plate and the ZipGrid plate (4 perimeters, 35% gyroid), and every part on its own, were sliced. **No support or stability warnings** (v15).
  - Warnings from earlier attempts, their causes and fixes:

    | Warning | Cause | Fix |
    |---|---|---|
    | "thin fragile part" | the long floor slots under the sleds and the 2 mm fan grille bars | slots shortened, vertical ties added to the grille |
    | "long bridge" | the flat-bottomed engraved lettering on the panel | lettering changed to a V-section |
    | "thin fragile part" | the lattice openings in the ribs | lattice removed, ribs are solid 2 mm |
    | "stability issue" (v15) | the handle bushing on its own without a flange: a thin 6 mm tube standing upright | a 9 mm flange was added to the bushing; it prints with the flange on the bed |
    | "Floating bridge anchors" (v15) | the pad pockets of the foot pods when the feet plate is sliced with 4 perimeters | the feet plate is printed with default settings; the handle was moved to its own plate |
- **Layer-by-layer overhang check:** same list as v9. The new display channel in v14, the widened Pi bay, the right rear DC slot and the sled's cable slot added no new overhangs (right half 16, left half 9, Pi sled 6 entries; same as v13). This is why the top edge of the DC slot is V-shaped. What remains are the small single-layer hole ceilings that were already present in the previous version and the 19 mm bridge of the Pi bay.
  - The foot pod pads and the relocated floor slots added no new overhangs to the case's list (the list is identical to v12); the insert holes in the pads have a teardrop cross-section.
  - The folding legs have no overhangs. On the foot pods the only overhangs are the 8 × 8 mm bridged ceilings of the pad pockets and 3 single-layer bridges, ≤ 1.1 mm wide, around the pin hole.
  - The layer check now offsets the section planes by 0.001 mm: when a plane landed exactly on the top of a cylinder, the section came out corrupted and reported a false overhang.
- **Folding carry handle (v15, `verification/handle_check.py`, 14 checks, 0 issues):**
  - Folded flat, the handle does not touch the case, the bushings or the screws; it sits 0.5 mm below the top surface. Clearances in the tray: 2.0 at the front, 11.0 at the rear (finger gap), 0.4 mm at the sides.
  - It touches nothing while being raised from 0° to 90° in 2.5° steps. Going forward, it comes to rest against the front edge of the tray at ≈ 107°.
  - Raised: 40.5 mm finger clearance under the grip bar, grip width 111 mm. The hinge axis is at the same Y as the center of gravity; the tilt when hanging is 0.0°.
  - The bushing sits in the arm's hole with 0.2 mm radial and 0.2 mm axial clearance; the arm does not bind. Pushed by 0.05 mm, the bushing bears against the end of the tray.
  - The tip of the M3×16 ends at X 70.6, the insert hole at 72.5; thread engagement ≈ 6.6 mm. There is at least 1.5 mm of material around the insert in every direction (100% solid).
  - The screw head does not touch the tray floor or the handle. The top screw of the case-half joint is in the tray (X −7.5, Y 120); the folded handle does not cover it.
  - `assembly_check.py` reports 0 issues with the handle included (15 screws OK), `zipgrid_check.py` 0 issues.
  - The overhang list of the case halves is the same as v14 (right half 16, left half 9 entries); the tray's end walls are at 45° on the outside. The handle and the bushing have no overhangs.
  - Strength: the plate FEM table in Section 5c.
- **ZipGrid wings (v15, `verification/zipgrid_check.py`, 0 issues):**
  - The rails do not touch the case, the foot pods or the legs (in all 3 modes); their top faces seat on the three pads, leaving 0.3 mm clearance to the case floor. The rail is 3 mm above the desk.
  - The pads do not touch the floor ventilation slots or the foot pods, and the insert holes do not break through the floor (1.0 mm remains above). Below the floor, no part of the case lies outside the foot pods and rails.
  - The head of the M3×12 countersunk screw is recessed into the rail; its tip is 6 mm inside the insert and ends before the bottom of the hole.
  - While folding from 0° to 90° in 2.5° steps, the frame does not touch the case, the rail, the foot pods or the left I/O panel (with its connectors) at any step. The test is sensitive: forced to 125°, it hits the wall.
  - Folded: 2.0 mm clearance to the side wall, top end at Z 87 (the I/O panel starts at 98), side air intakes clear.
  - In the tilted modes the rail and the folded wing are 5.1 mm (6°) and 8.6 mm (12°) above the desk. The case's next-closest point to the desk is at 14.2 / 15.0 mm (same as v14).
  - All six tile types (the ZipGrid package's own STLs) seat in both wings without touching the frame. Lifted by 0.25 mm they bear against the lips, pushed inward by 0.35 mm against the inner rail, and pushed ±0.35 mm front-to-back against the rails.
  - Pins: the 4 tip types, at 2 positions on each tile (24 pins across the two wings), enter the tile's hole and the slot in the tongue without touching. Pushed outward by 0.4 mm, they bear against both the tile and the slot (tile locked).
  - None of the new parts has any layer-by-layer overhang. The letter and arrow on the tips were engraved with a V-section; a flat-bottomed engraving produced a single-layer bridge.
- **Feet and tilt:**
  - The four foot pods only make contact with the floor; below the floor, no part of the case lies outside the foot pods (the pads are completely hidden).
  - The foot pods do not block any floor ventilation slot.
  - The 4 legs do not touch the case or the foot pods in any of the 3 settings (flat, 6°, 12°).
  - Stops: when a leg tries to rotate 1° beyond the open position or 3° above the folded position, it bears against the foot pod.
  - The tilt was found by resting the actual case geometry on the desk: **6.0°** with the short legs, **12.0°** with the long legs. When tilted, the point of the case, sleds and devices closest to the desk is 14.2 mm (6°) and 15.0 mm (12°) above it.
  - Standing flat, the floor is 16 mm above the desk and the underside of the sleds 17.6 mm.
  - Tipping: mass ≈ 2.2 kg (estimate). At 12° the center of gravity is 76 mm in front of the rear contact edge. The case does not tip backward without a horizontal push of ≈ 9 N (≈ 0.9 kg) on the center of the display.
  - The magnets sit in their pockets without touching them. When folded they face each other and are coaxial, with 0.75 mm between them. With the leg open they touch nothing.
  - Magnet force (surface charge model, Br 1.25 T): ≈ 4 N at a 0.75 mm gap, ≈ 1.8 N at 2 mm.
- **Assembly simulation:**
  - Motions checked:
    - sliding the hub into the right half
    - sliding the display (module + rear board + 90° plugs on the left edge) into the channel of the left half
    - mating the right half, together with the hub, onto the left half
    - first, pushing in the switch sled
    - then, pushing in the Pi sled (with the Pi, IDC plug, M.2 HAT, **USB-C angle adapter, extension plug and micro HDMI plug head**)
    - fitting the I/O panel, together with its board, from the side
  - Result: throughout these motions there are **no collisions.**
- **The hardware mock-ups do not touch each other or the case.** Mock-ups:
  - HAMTYSAN: 235 × 143 × 7.3 mm module, driver board region behind it, and a 90° HDMI and micro USB plug region protruding 14.5 mm on the left edge
  - beside the Pi 5: USB-C angle adapter (10.2 × 27.5 × 12.4 mm envelope), the extension's plug (30 mm) and strain relief (14 mm), upward-angled micro HDMI plug head
  - at the switch's power input: L-shaped DC adapter and the power adapter's plug (input on the right)
  - TL-SG108, UH700 and its rear plugs, front USB plugs
  - Pi 5 and Active Cooler, IDC plug, M.2 HAT
  - case fan (60 × 60 × 15 mm envelope; the Joy-it + adapter, 30 × 30 × 14 mm, stays inside it)
  - I/O board: front connectors, J1 rear pin ends and IDC, J15 fan plug
- **The hub is retained:** when shifted by 1 mm, it bears against the case in all six directions.
- **The display is retained:**
  - When shifted by 1 mm, the module bears against the case in all six directions (flat surface toward the front, lips toward the rear, stops at the sides; on the connector side, the stops in the corners).
  - Front bearing area ≈ 3,740 mm², rear lip area ≈ 2,160 mm². At the front the module rests on its edges over 3.5 mm horizontally and 6.0 mm vertically.
  - There is at least 1 mm of clearance around the driver board at the back in every direction.
  - On the connector edge there is 14.5 mm of clearance along 121 mm: the 90° HDMI and micro USB plugs touch nothing.
  - The window (228 × 131) does not clip the active area (222.72 × 125.28), even if the active area is offset by 1.5 mm relative to the module. Margin: 2.6 horizontally, 2.9 mm vertically.
  - Section view: `renders/display_channel.png`.
- **I/O connectors:** all 19 connectors pass through the panel cutouts without touching. All of them can be reached straight-on from outside.
  - The pin headers protrude 4 mm from the panel face, the keyed IDC sockets 4.5 mm.
  - The Qwiic and SWD sockets sit 0.1–0.2 mm below the surface. Plugs can be inserted.
- **Screws:** for each of the 15 screws, the pass-through, the material around the insert, head seating, tip clearance and tool access were checked.
- **Foot screws:** the M3×12 goes 4.9 mm into the insert on the front foot pod and 6.6 mm on the rear foot pod; the tip ends before the bottom of the hole. The hole of the front pads extends 1 mm into the floor, leaving 0.6 mm of floor above it. The M3×45 pin screw engages ≈ 5 mm of thread in the inner knuckle, with 0.5 mm clearance at its tip.
- **Cable routes:** each cable was drawn in the 3D model as a tube running between the case, the sleds and the devices; apart from the plugs at its ends it touches nothing (≤ 0.1 mm³, rounding). Lengths were checked with a 25% margin.

  | Cable | Route | Available | Status |
  |---|---|---|---|
  | Pi USB-C → angle adapter + straight extension | ≈ 20 cm inside | 50 cm | OK |
  | HDMI1 → display, FPC | ≈ 32 cm | 50 cm | OK (plugged in with the Pi sled 7 cm out) |
  | Display micro USB → Pi USB 2 | ≈ 47 cm | 1 m | OK |
  | UH700 Micro-B → Pi USB 3 | ≈ 30 cm | 1 m | OK |
  | UH700 12 V (inside) | ≈ 31 cm | ≈ 1.5 m | OK |
  | Switch power, input on the right / left (inside) | ≈ 25 / 21 cm | ≈ 1.5 m | OK |
  | Fan → J15 | ≈ 14 cm | 10 + 30 cm | OK |
  | 40-pin ribbon | ≈ 10 cm when plugged in | 15 cm | OK |

- **Cable exits:** at most 5 cables pass through the Pi sled's slot, filling 21% of its cross-section (72 / 341 mm²). The right rear DC slot is 3% full.
- **Pi power input (v15.2):**
  - A plug head that protrudes 12.5 mm from the port and is 12.4 mm high passes through the Pi bay opening; the adapter is 10.2 mm.
  - The zone where the USB-C cable makes its U-turn (in front of the strain relief, Y 36–59) and the two spare zones (above the front section of the sled, in front of the switch) are clear.
  - The sled touches nothing while being pushed in together with the adapter, the plug and the HDMI plug head.
- **The switch's L adapter:** with the input on the right, there is no contact in place or while the sled is pushed in. If the input turns out to be on the left, the body of the adapter plug must be at most Ø10 mm (0.5 mm remains to the seam block).

---

## 10. What to measure yourself before printing or buying
- **UH700 rear plugs:** the rear stop holds only 2.5 mm of the hub's bottom edge. The bottom edge of the Micro-B and 12 V plugs must be ≥ 2.5 mm above the base of the hub. That is expected to be the case, but I cannot guarantee it without measuring.
- **HAMTYSAN display (the most important one):** the dimensions given by the seller were used (module 235 × 143 × 7.3 mm, active area 222.72 × 125.28). The connector positions were inferred from reviews and product photos.
  - **Measure before printing:** the module's width, height and thickness (`PANEL_W`, `PANEL_H`, `GLASS_T`); the width of the black bezel on each edge at the front (the offset of the active area relative to the module).
  - **Which edge the HDMI and micro USB are on, and where along that edge:** the model assumes 90° plugs on the left edge, at least 10 mm in from the corners and protruding at most 14.5 mm beyond the edge (`PORT_SIDE`, `PORT_CORNER`, `PORT_REACH`). If the connectors are on the right edge, set `PORT_SIDE = +1`; the display can then be mounted upside down and the image rotated 180° in software, or the cables run around the right side of the case.
  - **Rear board thickness:** behind the module there is free space beyond a depth of `BODY_T` (7.3 mm). If there is a thicker component at the back, measure it.
  - If you changed a value, run `build.py` and check with `verification/assembly_check.py`.
- **FPC plug heads:** once your display arrives, check which plug head (HDMI Up / Down) on the display side turns the cable toward the back of the display. On the micro HDMI side, the "UP" plug head exits upward relative to the Pi sled.
- **USB-C extension plug:** the model assumes a 30 mm molded body + 14 mm strain relief (InLine 35776: 29.6 mm). If you buy a different extension, plug + strain relief should not exceed 50 mm; if it does, the space for the U-turn gets tight.
- **Switch power input:** the TP-Link manual shows the input at the right end of the rear panel (drawing of an older hardware version; V4 is expected to be the same). Check when the switch arrives; if it turns out to be on the left, choose the other route in step 7 of Section 5. The adapter's voltage (5 V / 9 V) is printed on its label.
- **TL-SG108 hardware version:** modeled with the V4 dimensions (158 × 101 × 25).
- **Magnets:** the pockets measure Ø6.3 × 2.2 mm. If the magnets you buy are not Ø6×2, change `MAG_D`, `MAG_T`, `MAG_PD`, `MAG_PT` and run `verification/assembly_check.py`.
- **I/O board:** be sure to check the part rotations in JLCPCB's assembly preview.

## 11. Adapting to your own dimensions (top of `build.py`)
```
HUB_W, HUB_D, HUB_H, HUB_X, HUB_Z0      # hub
SW_W, SW_D, SW_H, SW_X                   # switch
PANEL_W, PANEL_H, GLASS_T, GLASS_FIT     # display module (width, height, thickness) and channel clearance
BODY_IN, BODY_T, PANEL_T, PANEL_LIP      # rear board's distance from the edge and its thickness, channel depth, lip width
PORT_SIDE, PORT_CORNER, PORT_REACH       # edge with the display connectors (-1 left, +1 right), corner stop length, 90° plug allowance
VIEW_W, VIEW_H, SCREEN_ZC                # front window and display height
IO_YC, IO_ZC, IO_GAP, IO_LABELS          # I/O panel position, board-to-panel gap, labels
FAN_X, FAN_Z                             # case fan
NAME_TEXT, NAME_CAP_H, NAME_X, NAME_Z    # front lettering
PLATE_X, PLATE_Y, GAP, BRIM              # single plate
T, RIB_T, SH, STRIP                      # wall, hub rib, display channel thicknesses (filament)
SW_DC_SLOT, BAY_PI                       # (in the middle of the file) switch power cable slot, Pi bay opening
FOOT_H, PAD_H, PAD_HF                    # height from the desk to the underside of the floor, height of the rear / front foot pod pads
POD_Y, POD_R, POD_C                      # foot pod Y range, corner radius, bottom edge chamfer
LEGS                                     # (name, length, beta) the two leg types; target tilt = beta + 4°
HB_XOUT, HB_SCREW_Y, RP_SCREWS           # outer face of the foot pod (X), front and rear foot pod screw positions
PIN_Y, PIN_Z, LEG_TL, LEG_R, LEG_CL      # hinge axis, leg thickness, knuckle radius, recess clearance
MAG_D, MAG_T, MAG_PD, MAG_PT             # magnet and pocket dimensions
PK_Y0, PK_Y1, PK_DEPTH, PK_XV, PK_XB    # handle tray: Y range, depth, half-width of the cavity, outer half-width of the end wall
HANDLE_PY, HANDLE_PZ, HANDLE_T, HANDLE_AW, HANDLE_L, HANDLE_BW, HANDLE_BUSH, HANDLE_FL   # folding handle and bushing: hinge, thickness, arm, arm length, bar, bushing, flange
TOP_T, TOP_ZONE                          # thick top wall around the handle tray and its zone
ZG_ENABLE                                # False: case without ZipGrid pads
ZG_AX, ZG_AZ, ZG_Y0, ZG_Y1, ZG_KR        # ZipGrid hinge axis, Y range, knuckle radius
ZG_PAD_Y, ZG_TX0, ZG_X1                  # Y positions of the rail pads, inner edge of the tile, outer end of the frame
ZG_SLOT, ZG_TIPS, ZG_KEY                 # slot in the tongue, tip types (hole, tip diameter, edge distance), key size
```
If you change the leg length, `verification/assembly_check.py` recalculates the tilt; adjust the length until you get the angle you want.
```
pip install manifold3d trimesh numpy matplotlib scipy networkx lxml
python3 build.py
```
`build.py` stops with an error in these cases:
- panel labels touch each other or the cutouts
- the plate does not fit on the bed

**The four-piece (220 mm bed) version was dropped with this release.** The new side panel, the case-length ribs and the switch bay spanning both halves were incompatible with the horizontal split.
