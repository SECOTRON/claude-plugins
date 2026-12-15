# Haard Lean hybrid alpha: build guide (v0.2)

This guide matches `cad/haard_alpha.py` v0.2. The model checks itself every
time it runs: every module fits, the bezel and the dock base can go on along
their real paths, and the screw columns line up with their inserts. It cannot
check what only a real part shows, so **step 0 is not optional**.

![Printed parts](../cad/preview/alpha-v0.2-parts.png)

## 0. Before you print: measure and update

These dimensions are estimates (marked `EST` in `P` at the top of
`cad/haard_alpha.py`). Measure each part with calipers, update the value, run
the script again and check that it still ends with `RESULT all checks passed`.

| Part                                 | Parameter(s)                    | What to measure                             |
| ------------------------------------ | ------------------------------- | ------------------------------------------- |
| Waveshare 10.1DP-CAPLCD driver board | `drv_w`, `drv_h`, `drv_t`       | Board outline, tallest part, hole positions |
| Radxa ROCK 4D (ports removed)        | `cpu_t`                         | Height with the heatsink fitted             |
| Overlander 2S battery pack           | `bat_w`, `bat_h`, `bat_t`       | Pack outline including wires and BMS        |
| IP2368 board + buck                  | `pwr_w`, `pwr_h`                | Combined footprint                          |
| Adafruit 5469 magnetic connector     | `pogo_w`, `pogo_h`              | Face outline of both halves                 |
| Dayton ND65-PR passive radiator      | `pr_od`, `pr_cut`, hole pattern | Flange, cut-out, screw holes                |
| Coil magnet (N52 + cup + coil)       | `mag_d`, `mag_t`                | Finished diameter and height after winding  |
| Louder-ESP32-mini, Olimex ESP32-ADF  | `AMP`, `BAY` boxes              | Outline and height                          |
| Switches (tact, rocker, slide)       | side openings                   | Actuator size and height above the board    |

Then print a **test coupon** first (about €20–40, see section 1): one tablet
corner with the volume opening, the pogo holder, one magnet window and one
driver ring. Check the fit with the real parts before printing the big pieces.

## 1. Printed parts

| Part             | Qty | Material                | How                                                | Notes                                         |
| ---------------- | --- | ----------------------- | -------------------------------------------------- | --------------------------------------------- |
| `tablet_shell`   | 1   | PA12 (MJF) or PETG      | MJF service, or a 320 mm bed (Bambu H2D, Prusa XL) | 258 × 177 mm: too big for a 256 mm bed        |
| `light_ring`     | 1   | Translucent PETG, white | 320 mm bed, or SLA clear resin service             | Prints flat, no supports                      |
| `tablet_bezel`   | 1   | PA12 (MJF) or PETG      | MJF service, or a 320 mm bed                       | Front face down, supports only in pockets     |
| `tablet_hatch`   | 1   | PETG                    | Any printer                                        | Ribs up                                       |
| `loop_clip`      | 2   | PETG                    | Any printer                                        |                                               |
| `dock_shell`     | 1   | PETG or PA12            | 256 mm bed (diagonal is not needed)                | Open bottom down, tree supports under the top |
| `dock_base`      | 1   | PETG                    | 256 mm bed                                         | Cradles up                                    |
| `bay_hatch`      | 1   | PETG                    | Any printer                                        |                                               |
| `sensor_chamber` | 1   | PETG                    | Any printer                                        | Open side down                                |

Export with `python haard_alpha.py out` (STEP + STL in `cad/out/`).
Wall settings for FDM: 4 perimeters, 25 % gyroid infill, 0.2 mm layers.

## 2. Fasteners and small parts

| Item                                       | Qty | Where                                            |
| ------------------------------------------ | --- | ------------------------------------------------ |
| M2.5 heat-set insert, 3.5 mm OD × 5 mm     | 14  | 10 in the bezel, 4 in the dock shell columns     |
| M2 heat-set insert, 3.2 mm OD × 3 mm       | 6   | 4 hatch ledge bosses, 2 bay ledge bosses         |
| M2.5 × 25 pan head                         | 10  | Tablet: shell → bezel                            |
| M2.5 × 8 countersunk                       | 4   | Dock: base → shell                               |
| M2 × 4 pan head                            | 6   | Battery hatch (4), bay hatch (2)                 |
| M2.5 × 6 self-tapping (plastite)           | 11  | Compute board (4), driver board (4), XVF3800 (3) |
| M2 × 5 self-tapping                        | 6   | Switch boards                                    |
| M2 × 4 self-tapping                        | 4   | Loop clips (longer screws come out the front)    |
| M3 × 8 + nut                               | 4   | Passive radiator                                 |
| Steel strike plates 26 × 16 × 1.2 mm       | 4   | Inside the tablet back, glued                    |
| VHB tape 1 mm, 5 mm wide                   | 1 m | Glass to bezel ledge                             |
| Neutral-cure silicone                      | 1   | Sensor chamber, driver flanges                   |
| Flat HDMI ribbon kit (mini/micro adapters) | 1   | ROCK 4D → display driver board                   |
| Short USB-A/C to micro-USB cable (≈ 15 cm) | 1   | Display touch → ROCK 4D                          |
| 2 × 10 F 2.7 V supercapacitor + balancing  | 1   | Release reserve for the coil magnets             |
| Silicone feet 22 × 14 × 2 mm               | 4   | Dock base                                        |
| Foam pad 70 × 40 × 2 mm                    | 1   | Under the battery                                |

## 3. Tools

Soldering iron with a heat-set insert tip, small Phillips and Torx drivers,
calipers, side cutters, hot glue, a multimeter, a USB-C PD tester, and a
lab power supply with current limit for the first power-on.

## 4. Inserts first

1. Bezel: press the 10 M2.5 inserts into the screw holes from the back.
2. Tablet shell: press the 4 M2 inserts into the hatch ledge bosses.
3. Dock shell: press the 4 M2.5 inserts into the column bottoms.
4. Dock base: press the 2 M2 inserts into the bay ledge bosses.

Let each cool before the next step; a crooked insert misaligns the screw.

## 5. Tablet

![Tablet exploded](../cad/preview/alpha-v0.2-tablet-exploded.png)

1. **Bezel, front:** clean the glass ledge, lay VHB tape on it, and press the
   display (glass and panel are one unit) in from the front until the glass
   is flush. The panel passes through the window.
2. **Bezel, back:** fit the top-band modules into their pockets and fix them
   with a drop of hot glue: radar (left), mic L, camera (centre, lens on the
   hole), mic R, light sensor, TSOP. Push the three IR LEDs into their holes.
3. **Light ring:** glue the RGBW strip to the inside of the ring wall, LEDs
   facing out, starting and ending at the cable notch (bottom right).
4. **Shell, floor:** glue the 4 steel strike plates into their pockets. Fit
   the pogo connector into its holder (face out through the floor), the
   speaker into its ring, and the USB-C breakout, power board and XIAO C6 into
   their cradles with double-sided tape.
5. **Shell, standoffs:** screw the ROCK 4D (4 × M2.5 × 6) onto the low
   standoffs, and the display driver board (4 × M2.5 × 6) onto the tall ones.
6. **Switches:** screw the three small switch boards onto their posts
   (M2 × 5) so the actuators sit in the openings.
7. **Wiring:** connect everything (section 7). Keep wires flat; nothing may
   be higher than 25 mm above the back (the panel sits at 25.4 mm).
8. **Loop clips:** from outside push the clip tabs through the slots, with
   the knit loop ends in the clip slots; from inside screw them on (2 × M2 × 4
   each).
9. **Close:** put the light ring on the shell, then lower the bezel straight
   down onto the screw columns. Feed the display cables through without
   pinching. Screw the 10 × M2.5 × 25 in from the back.
10. **Battery last:** with the tablet face down, put the foam pad and the
    battery through the hatch opening between the ribs, connect it to the
    power board, and screw the hatch on (4 × M2 × 4).

## 6. Dock

![Dock exploded](../cad/preview/alpha-v0.2-dock-exploded.png)

Work with the shell upside down.

1. **Magnets:** push the 4 coil magnets into the face pockets from inside
   (face side of the cup towards the knit). A drop of epoxy holds each one.
2. **Pogo and hall sensor:** fit the dock half of the pogo connector into the
   face opening and the hall sensor into its pocket above it.
3. **Drivers:** seat each 40 mm driver against its angled ring from inside,
   with a thin bead of silicone round the flange.
4. **Microphone board:** screw the XVF3800 to the 3 posts under the top
   (M2.5 × 6), mics up, aligned with the 4 holes.
5. **Base, top side:** lay the steel ballast in its pocket, mount the passive
   radiator over its opening (4 × M3 × 8 with nuts), and tape the amplifier
   and the controller perfboard (XIAO C6, H-bridge, supercaps) into their
   cradles. Glue the sensor chamber over the air sensors, its open side to
   the rear vents, and seal it with silicone.
6. **Base, underside:** glue the RGBW strip into the front groove, the badge
   into its recess, and 3 feet into their recesses (the 4th goes on the bay
   hatch).
7. **Wiring:** connect everything (section 7) and route the cable for the
   plug-in board to the bay.
8. **Knit:** pull the knit cover over the shell and fold its edges inwards
   round the bottom opening.
9. **Close:** lower the base into the opening (it pinches the knit edge) and
   screw it on (4 × M2.5 × 8 countersunk).
10. **Plug-in:** flash the Olimex ESP32-ADF, set it into the bay from below,
    connect it, and screw on the bay hatch (2 × M2 × 4).

## 7. Wiring overview

A full wiring diagram is the next document. Overview:

| From                 | To                                                                                        | How                                |
| -------------------- | ----------------------------------------------------------------------------------------- | ---------------------------------- |
| Battery (2S)         | IP2368 board → 5 V 5 A buck                                                               | Fused (5 A), XT30 or JST-VH        |
| 5 V buck             | ROCK 4D, display driver, XIAO C6                                                          | Short 0.5 mm² wires                |
| USB-C port (side)    | IP2368 input                                                                              | Charging from any USB-C PD charger |
| Pogo (8 pins)        | IP2368 input (2 × power, 2 × GND), USB D+/D− to ROCK 4D, loop sensor and mute to the dock |                                    |
| ROCK 4D              | Display driver (flat HDMI), touch (USB), camera (USB), MAX98357A (I2S), mics (I2S)        |                                    |
| XIAO C6 (tablet)     | Radar (UART), light, IMU, LED strip, IR, loop touch chip, mute switch                     | I2C + GPIO                         |
| Dock USB-C PD (20 V) | PD trigger → 5 V / 12 V rails, pogo power, amplifier                                      | Fused                              |
| XIAO C6 (dock)       | H-bridge (coils), hall sensor, RGBW strip, air sensors (I2C)                              | Supercaps on the coil supply       |
| XVF3800 (USB)        | Pogo USB lines → ROCK 4D                                                                  | Through the pogo connector         |
| Amplifier            | Drivers + passive radiator path                                                           | Line in from the plug-in board     |

## 8. First power-on and battery safety

1. Power the tablet from the lab supply (7.4 V, 1 A limit) **before** the
   battery goes in. Check the 5 V rail, then each board.
2. Fit the battery only after the power board charges and stops correctly.
3. Never leave a LiPo charging unattended in a prototype. Keep a LiPo bag
   nearby.

## 9. Still open

- Wiring diagram with pin assignments (next).
- Exact hole patterns of the driver board, radiator and switches (step 0).
- Thermal test: the ROCK 4D under load inside the closed shell.
- Firmware for both XIAO C6 boards and the plug-in.
