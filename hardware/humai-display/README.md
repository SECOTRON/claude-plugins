# Humai: open-source smart display

> **Confidential: for internal use only.** Do not share outside the Humai team.

**Humai** comes from _human_ + _AI_. Say it as "hu-MAI", or as
"Who'm I".

A 10.1" smart display you build yourself, an open alternative to the Echo Show
11 and the Pixel Tablet dock. It has a fabric-wrapped speaker base, oiled wood
end caps and a wood frame that floats above the base and leans back 18°. It runs
Home Assistant with local voice.

- `case/humai.scad`: parametric OpenSCAD model of every part
- `home-assistant/themes/humai.yaml`: matching HA theme (light and dark)
- `home-assistant/dashboard.yaml`: kiosk dashboard for 1280 × 800
- `render/index.html`: interactive 3D render with switchable wood, fabric and
  screen modes

## Overall size

280 × 128 × 256 mm (W × D × H).

## Parts list (approximate, EUR)

| Part                   | Suggestion                                               | €        |
| ---------------------- | -------------------------------------------------------- | -------- |
| Computer               | Raspberry Pi 5, 4 or 8 GB, active cooler                 | 70–95    |
| Display                | 10.1" 1280 × 800 IPS touch, DSI or HDMI, glass front     | 70–110   |
| Microphones            | ReSpeaker XVF3800 (or another array with AEC)            | 50–60    |
| Amplifier              | 2 × 15 W class-D board, I2S DAC HAT or USB DAC           | 15–30    |
| Speakers               | 2 × 2" (50 mm) full-range drivers                        | 15–25    |
| Power                  | USB-C PD panel socket and PD trigger (5 V 5 A for Pi 5)  | 10–15    |
| Mute switch            | Slide switch wired to the mic array mute pin or a GPIO   | 2        |
| Shell and bottom plate | PETG filament (about 300 g)                              | 8        |
| Wood                   | Walnut, oak or ash board, 25 mm thick, about 300 × 400   | 25–45    |
| Fabric                 | Acoustically transparent speaker or upholstery fabric    | 10–20    |
| Small parts            | M3 heat-set inserts, screws, rubber feet, spray adhesive | 10       |
| **Total**              |                                                          | ≈285–420 |

**Fabric test:** hold the fabric against your mouth and blow through it. If the
air passes easily, sound will too. Wool blends (Kvadrat-style upholstery) and
proper speaker cloth work well.

## Build

1. **Measure your display** and set `lcd_w`, `lcd_h`, `lcd_t`, `view_w` and
   `view_h` at the top of `humai.scad`. Also check `mic_spacing` against your
   mic board.
2. **Print** `part = "base"` and `part = "bottom"` in PETG. Use 3 walls and 15 %
   gyroid infill, with supports only for the stem sleeve.
3. **Cut the wood.** Export `frame`, `cap_left` and `cap_right` as STL and
   carve them on a CNC router (a 6 mm flat bit for roughing, then a 3 mm ball
   bit for the edges). Without a CNC, glue the frame up from four mitred strips
   and cut the pocket with a router. Sand to 240 grit and finish with hardwax
   oil.
4. **Wrap the shell.** Use spray adhesive on the shell, start the seam along
   the bottom opening and pull the fabric tight over the curves. Trim it flush
   at the ends; the cap tongues clamp the edges.
5. **Fit the parts.** Mount the speakers behind the grilles, the mic array
   under the top holes, and the Pi and amplifier on the bottom plate. Feed the
   display cable down through the stem channel.
6. **Close it up.** Press in the caps (glue or screw them through the
   tongues), slide the frame stem into its sleeve, and screw on the bottom
   plate.

## Software

1. Raspberry Pi OS Lite (64-bit) with Chromium in kiosk mode pointed at the
   dashboard, and the screen dimmed or turned off at night.
2. Linux Voice Assistant or a Wyoming satellite for wake word and voice, linked
   to HA Assist (Whisper or Speech-to-phrase, plus Piper).
3. Squeezelite or Snapcast so Music Assistant can play music on the device.
4. In HACS install **Mushroom**, **card-mod** and **kiosk-mode**, copy the theme
   to `/config/themes/` and paste `dashboard.yaml` into a new dashboard.
5. For the theme's font, add
   `https://fonts.googleapis.com/css2?family=Manrope:wght@300;500;700&display=swap`
   as a dashboard resource of type _stylesheet_.

## Status

This is a concept design. The OpenSCAD file has not been printed or test-fitted
yet, so check the fit of the stem, caps and display pocket on a test print
before cutting wood.
